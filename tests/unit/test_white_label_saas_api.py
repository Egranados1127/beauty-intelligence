"""Pruebas E2E de Integración Local para la Plataforma Multi-Tenant White-Label SaaS.
Verifica:
1. Creación multi-tenant de nuevos salones independientes + aislamiento cross-tenant (404).
2. Personalización total de marca: logo propio, nombre, eslogan, colores, ubicación, WhatsApp y PWA manifest dinámico.
3. Probador Virtual con Foto real: strip EXIF, consentimiento obligatorio (403 si falta) y análisis colorimétrico CIE Lab.
4. Agendamiento real: cálculo de horarios, creación de cita, bloqueo anti-doble reserva (409) y visibilidad en Agenda Admin.
5. Candados de cumplimiento en catálogo: DLP Skin Studio (422) y Bioseguridad Res. 2827 (422).
6. Cruce de IDs HTML <-> JS en client.js / index.html y admin.js / admin.html.
"""
from __future__ import annotations

import base64
import io
import re
from datetime import date, timedelta
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from src.pilot_api import router as pilot_router
from src.pilot_api import store as pilot_store
from src.pilot_api.store import MultiTenantStudioStore
from src.shared_kernel import entrypoint


@pytest.fixture
def isolated_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    test_store = MultiTenantStudioStore(state_path=tmp_path / "test_saas_state.json")
    monkeypatch.setattr(pilot_store, "get_saas_store", lambda: test_store)
    monkeypatch.setattr(pilot_router, "get_saas_store", lambda: test_store)
    monkeypatch.setattr(entrypoint, "get_saas_store", lambda: test_store)
    return TestClient(entrypoint.app)


def _next_business_day_iso() -> str:
    d = date.today() + timedelta(days=1)
    while d.weekday() == 6:  # Evitar domingo
        d += timedelta(days=1)
    return d.isoformat()


def _make_sample_jpeg_data_url() -> str:
    from PIL import Image

    img = Image.new("RGB", (60, 60), color=(218, 174, 145))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _superadmin_headers(client: TestClient) -> dict[str, str]:
    auth = client.post("/api/v1/superadmin/auth", json={"pin": "ADAMO-2026"})
    assert auth.status_code == 200
    return {"X-Superadmin-Token": auth.json()["superadmin_token"]}


def _owner_headers(client: TestClient, slug: str, pin: str = "1234") -> dict[str, str]:
    auth = client.post(f"/api/v1/admin/tenants/{slug}/verify-pin", json={"pin": pin})
    assert auth.status_code == 200
    return {"X-Admin-Token": auth.json()["admin_token"]}


def test_multi_tenant_creation_brand_customization_and_pwa_manifest(isolated_client: TestClient):
    sup_hdr = _superadmin_headers(isolated_client)
    # 1. Crear un salón completamente nuevo y personalizable (solo Superadmin Adamo)
    resp_create = isolated_client.post(
        "/api/v1/tenants",
        headers=sup_hdr,
        json={
            "brand_name": "Yuliana Studio Caldas",
            "owner_name": "Deicy Yuliana",
            "municipality": "Caldas, Antioquia",
            "slogan": "Tu belleza, tu estilo en Caldas",
            "whatsapp_e164": "+573001234567",
            "primary_color": "#7A1C32",
        },
    )
    assert resp_create.status_code == 201
    created = resp_create.json()
    slug = created["slug"]
    assert slug == "yuliana-studio-caldas"
    own_hdr = _owner_headers(isolated_client, slug)

    # 2. Subir logo propio y actualizar eslogan + colores como Dueño
    fake_logo = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    resp_brand = isolated_client.put(
        f"/api/v1/admin/tenants/{slug}/brand",
        headers=own_hdr,
        json={
            "brand_name": "Deicy Yuliana Atelier",
            "slogan": "Uñas y cejas hechas con amor en Caldas",
            "logo_data_url": fake_logo,
            "theme": {"primary_color": "#1F5E4B", "accent_color": "#C5A880", "bg_color": "#F7FAF8"},
        },
    )
    assert resp_brand.status_code == 200
    assert resp_brand.json()["logo_data_url"] == fake_logo

    # 3. Link directo de WhatsApp (/s/{slug}) incluye Open Graph dinámico y manifest PWA propio
    resp_html = isolated_client.get(f"/s/{slug}")
    assert resp_html.status_code == 200
    assert "Deicy Yuliana Atelier" in resp_html.text
    assert "Uñas y cejas hechas con amor en Caldas" in resp_html.text
    assert f"/s/{slug}/manifest.webmanifest" in resp_html.text

    resp_manifest = isolated_client.get(f"/s/{slug}/manifest.webmanifest")
    assert resp_manifest.status_code == 200
    manifest = resp_manifest.json()
    assert manifest["name"] == "Deicy Yuliana Atelier"
    assert manifest["theme_color"] == "#1F5E4B"
    assert manifest["start_url"] == f"/s/{slug}"

    # 4. Acceso a salón inexistente devuelve 404 limpio
    assert isolated_client.get("/s/salon-que-no-existe").status_code == 404


def test_real_availability_booking_conflict_and_admin_sync(isolated_client: TestClient):
    slug = "deicy-yuliana"
    boot = isolated_client.get(f"/api/v1/public/tenants/{slug}/bootstrap").json()
    srv_id = boot["services"][0]["id"]
    target_date = _next_business_day_iso()

    # 1. Consultar horarios reales
    avail_resp = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/availability",
        json={"date": target_date, "service_ids": [srv_id]},
    )
    assert avail_resp.status_code == 200
    slots = avail_resp.json()["slots"]
    assert len(slots) > 0
    chosen_time = slots[0]["start_time"]

    # 2. Agendar cita real
    book_resp = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/appointments",
        json={
            "date": target_date,
            "start_time": chosen_time,
            "service_ids": [srv_id],
            "client_name": "Paula Andrea Gómez",
            "client_phone": "3112223344",
            "payment_method": "BRE_B",
            "look_reference": {"name": "Glazed Perla Luminosa", "hex": "#F2E2DC"},
        },
    )
    assert book_resp.status_code == 201
    apt = book_resp.json()
    assert apt["client_name"] == "Paula Andrea Gómez"
    assert apt["payment_checkout"]["method"] == "BRE_B"

    # 3. Intentar doble reserva en el mismo horario debe devolver HTTP 409 Conflict
    dup_resp = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/appointments",
        json={
            "date": target_date,
            "start_time": chosen_time,
            "service_ids": [srv_id],
            "client_name": "Otra Clienta",
            "client_phone": "3109998877",
        },
    )
    assert dup_resp.status_code == 409

    # 4. La cita aparece inmediatamente en el Panel Admin del dueño y soporta +15 min y completar
    own_hdr = _owner_headers(isolated_client, slug)
    dash = isolated_client.get(f"/api/v1/admin/tenants/{slug}/dashboard", headers=own_hdr).json()
    assert dash["role_scope"] == "OWNER"
    assert dash["all_tenants"] == []
    assert any(a["id"] == apt["id"] for a in dash["appointments"])

    ext_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/appointments/{apt['id']}/action",
        headers=own_hdr,
        json={"action": "extend_15m"},
    )
    assert ext_resp.status_code == 200
    assert ext_resp.json()["end_time"] != apt["end_time"]

    comp_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/appointments/{apt['id']}/action",
        headers=own_hdr,
        json={"action": "complete"},
    )
    assert comp_resp.status_code == 200
    assert comp_resp.json()["status"] == "COMPLETED"


def test_tryon_photo_privacy_consent_and_colorimetry(isolated_client: TestClient):
    slug = "deicy-yuliana"
    sample_img = _make_sample_jpeg_data_url()

    # 1. Sin consentimiento explícito -> bloqueado con HTTP 403 (SEC-MVP-04)
    blocked = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/tryon-analyze",
        json={
            "vertical_code": "NAIL_STUDIO",
            "image_base64": sample_img,
            "consent_biometric": False,
            "consent_ephemeral": False,
            "consent_zdr": False,
        },
    )
    assert blocked.status_code == 403

    # 2. Con consentimiento explícito -> limpia EXIF, analiza piel en CIE Lab y ordena alternativas
    ok = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/tryon-analyze",
        json={
            "vertical_code": "NAIL_STUDIO",
            "image_base64": sample_img,
            "consent_biometric": True,
            "consent_ephemeral": True,
            "consent_zdr": True,
        },
    )
    assert ok.status_code == 200
    body = ok.json()
    assert body["exif_gps_stripped"] is True
    assert body["retention_ttl_minutes"] == 15
    assert body["skin_analysis"]["undertone"] in ("CALIDO", "FRIO", "NEUTRO")
    assert len(body["alternatives"]) >= 4


def test_admin_service_creation_enforces_dlp_and_biosafety(isolated_client: TestClient):
    slug = "deicy-yuliana"
    own_hdr = _owner_headers(isolated_client, slug)

    # VETO-06: Intento de crear servicio invasivo (botox) en SKIN_STUDIO -> HTTP 422
    dlp_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/services",
        headers=own_hdr,
        json={
            "vertical_code": "SKIN_STUDIO",
            "name": "Aplicación de Botox Facial",
            "description": "Inyectable médico",
            "price_cop": 450000,
            "work_duration_min": 45,
            "cleanup_buffer_min": 15,
        },
    )
    assert dlp_resp.status_code == 422

    # OPS-MVP-07: Intento de crear servicio de uñas con buffer de bioseguridad 0 min -> HTTP 422
    bio_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/services",
        headers=own_hdr,
        json={
            "vertical_code": "NAIL_STUDIO",
            "name": "Esmaltado Express",
            "price_cop": 35000,
            "work_duration_min": 30,
            "cleanup_buffer_min": 0,
        },
    )
    assert bio_resp.status_code == 422


def test_unified_spa_routes_and_no_legacy_html_js(isolated_client: TestClient):
    """SPEC v2.2 CU-18: todas las rutas UI sirven apps/web/dist/index.html sin HTML/JS legacy."""
    public_dir = Path("apps/web/public")
    legacy_files = ["index.html", "client.js", "admin.html", "admin.js", "launcher.html", "studio_engine.js", "styles.css"]
    for name in legacy_files:
        assert not (public_dir / name).exists(), f"Archivo legacy aún presente en public/: {name}"

    for route in ["/", "/s/deicy-yuliana", "/admin", "/s/deicy-yuliana/admin"]:
        resp = isolated_client.get(route)
        assert resp.status_code == 200, f"Fallo en ruta {route}"
        assert "/assets/" in resp.text, f"Ruta {route} no sirve el bundle moderno Vite"


def test_studio_catalog_and_design_brief_tech_validation(isolated_client: TestClient):
    slug = "deicy-yuliana"
    boot = isolated_client.get(f"/api/v1/public/tenants/{slug}/bootstrap").json()
    assert "studio_catalog" in boot
    nail_cat = boot["studio_catalog"]["NAIL_STUDIO"]
    assert len(nail_cat["shapes"]) == 5
    assert len(nail_cat["designs"]) == 10
    total_nail_colors = sum(len(f["colors"]) for f in nail_cat["color_families"])
    assert total_nail_colors == 30

    srv_id = boot["services"][0]["id"]
    target_date = _next_business_day_iso()

    # Consultar disponibilidad incluyendo +20 min y +$15.000 de diseño personalizado
    avail = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/availability",
        json={"date": target_date, "service_ids": [srv_id], "extra_minutes": 20, "extra_price_cop": 15000},
    ).json()
    assert len(avail["slots"]) > 0
    chosen_time = avail["slots"][0]["start_time"]

    # Agendar con Design Brief completo y validación previa del especialista
    book_resp = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/appointments",
        json={
            "date": target_date,
            "start_time": chosen_time,
            "service_ids": [srv_id],
            "client_name": "Sara Lucía Mejía",
            "client_phone": "3125556677",
            "extra_minutes": 20,
            "extra_price_cop": 15000,
            "needs_tech_validation": True,
            "design_brief": {
                "vertical_code": "NAIL_STUDIO",
                "name": "Baby Boomer · Vino Borgoña",
                "hex": "#6E1423",
                "chips": ["Almendra", "Largo #4-5", "Semipermanente", "Baby Boomer"],
                "preview_snapshot_data_url": "data:image/jpeg;base64,/9j/4AAQSkZJRg==",
            },
        },
    )
    assert book_resp.status_code == 201
    apt = book_resp.json()
    assert apt["status"] == "PENDING_TECH_VALIDATION"
    assert apt["design_brief"]["name"] == "Baby Boomer · Vino Borgoña"

    # El Panel Admin refleja 1 diseño pendiente de validación
    own_hdr = _owner_headers(isolated_client, slug)
    dash = isolated_client.get(f"/api/v1/admin/tenants/{slug}/dashboard", headers=own_hdr).json()
    assert dash["metrics"]["pending_validations_count"] == 1

    # Deicy aprueba y suma +15 min en un solo toque
    act = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/appointments/{apt['id']}/action",
        headers=own_hdr,
        json={"action": "approve_and_extend_15m"},
    )
    assert act.status_code == 200
    assert act.json()["status"] == "CONFIRMED"
    assert act.json()["end_time"] != apt["end_time"]


def test_client_registration_in_app_lifecycle_and_isolation(isolated_client: TestClient):
    slug = "deicy-yuliana"

    # 1. Poka-Yoke: rechazo 422 si no acepta Ley 1581
    bad_reg = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/clients/register",
        json={
            "full_name": "Laura Gómez",
            "phone_e164": "3001112233",
            "client_pin": "2468",
            "accept_ley1581": False,
        },
    )
    assert bad_reg.status_code == 422

    # 2. Registro exitoso Clienta A + sesión recordada (0 biometría VETO-09)
    reg_a = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/clients/register",
        json={
            "full_name": "Laura Gómez",
            "phone_e164": "3001112233",
            "client_pin": "2468",
            "accept_ley1581": True,
            "marketing_opt_in": False,
        },
    )
    assert reg_a.status_code == 201
    token_a = reg_a.json()["client_session_token"]
    assert "photo" not in reg_a.json()["client"]

    # Registro Clienta B
    reg_b = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/clients/register",
        json={
            "full_name": "Camila Ruiz",
            "phone_e164": "3159998877",
            "client_pin": "1357",
            "accept_ley1581": True,
        },
    )
    assert reg_b.status_code == 201
    token_b = reg_b.json()["client_session_token"]

    boot = isolated_client.get(f"/api/v1/public/tenants/{slug}/bootstrap").json()
    srv_id = boot["services"][0]["id"]
    target_date = _next_business_day_iso()
    avail = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/availability",
        json={"date": target_date, "service_ids": [srv_id]},
    ).json()
    chosen_time = avail["slots"][0]["start_time"]

    # 3. Clienta A reserva sin usar cámara/IA (VETO-03) usando X-Client-Token
    apt_resp = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/appointments",
        headers={"X-Client-Token": token_a},
        json={
            "date": target_date,
            "start_time": chosen_time,
            "service_ids": [srv_id],
            "client_name": "Laura Gómez",
            "client_phone": "3001112233",
            "needs_tech_validation": True,
        },
    )
    assert apt_resp.status_code == 201
    apt = apt_resp.json()

    # 4. Admin propone ajuste (+15 min, +$10.000) -> PENDING_CLIENT_APPROVAL
    own_hdr = _owner_headers(isolated_client, slug)
    prop_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/appointments/{apt['id']}/action",
        headers=own_hdr,
        json={
            "action": "propose_adjustment",
            "extra_minutes": 15,
            "extra_price_cop": 10000,
            "tech_note": "Efecto chrome adicional en 4 uñas.",
        },
    )
    assert prop_resp.status_code == 200
    assert prop_resp.json()["status"] == "PENDING_CLIENT_APPROVAL"

    # 5. Clienta A ve su cita en Mis Citas y aprueba el ajuste 100% In-App
    my_apts = isolated_client.get(
        f"/api/v1/public/tenants/{slug}/clients/me/appointments",
        headers={"X-Client-Token": token_a},
    )
    assert my_apts.status_code == 200
    assert len(my_apts.json()["appointments"]) == 1

    dec_resp = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/clients/me/appointments/{apt['id']}/design-decision",
        headers={"X-Client-Token": token_a},
        json={"decision": "APPROVE_ADJUSTMENT", "comment": "Perfecto, así la quiero."},
    )
    assert dec_resp.status_code == 200
    assert dec_resp.json()["status"] == "CONFIRMED"
    assert dec_resp.json()["total_cop"] == apt["total_cop"] + 10000

    # 6. Chat In-App + VETO-01 PEP 404 (Clienta B intentando ver cita de Clienta A -> 404)
    cross_msg = isolated_client.get(
        f"/api/v1/public/tenants/{slug}/clients/me/appointments/{apt['id']}/messages",
        headers={"X-Client-Token": token_b},
    )
    assert cross_msg.status_code == 404

    # 7. ARCO In-App Ley 1581 desde Perfil
    arco_resp = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/clients/me/arco",
        headers={"X-Client-Token": token_a},
        json={"request_type": "ACCESO_CONSULTA", "reason": "Ver historial"},
    )
    assert arco_resp.status_code == 201
    assert "due_date" in arco_resp.json()


def test_dist_bundle_mediapipe_assets_and_whatsapp_zero_redirect(isolated_client: TestClient):
    dist_index = Path("apps/web/dist/index.html")
    assert dist_index.exists(), "El build de producción Vite debe existir en apps/web/dist/index.html"

    # Cero enlaces salientes a WhatsApp en toda la app de clientas (WhatsApp es solo el link inicial en Admin)
    app_dir = Path("apps/web/src/app")
    for tsx in app_dir.rglob("*.ts*"):
        if tsx.name == "AdminApp.tsx":
            continue
        content = tsx.read_text(encoding="utf-8")
        assert "wa.me" not in content and "api.whatsapp.com" not in content, f"Fuga a WhatsApp encontrada en {tsx}"

    # Verificar que FastAPI :8000 sirve la SPA compilada + Open Graph + WASM/modelos MediaPipe locales
    page = isolated_client.get("/s/deicy-yuliana")
    assert page.status_code == 200
    assert "Deicy Yuliana" in page.text
    assert "/assets/" in page.text

    hand_model = Path("apps/web/public/mediapipe/models/hand_landmarker.task")
    wasm_bin = Path("apps/web/public/mediapipe/wasm/vision_wasm_internal.wasm")
    assert hand_model.exists() and wasm_bin.exists()


def test_design_search_and_hd_tryon_finops_privacy(isolated_client: TestClient, monkeypatch: pytest.MonkeyPatch):
    import base64
    import io
    from PIL import Image
    from src.pilot_api.hd_tryon import detect_configured_hd_provider
    from src.pilot_api.store import get_saas_store

    # Verificar detección automática multi-proveedor (fal.ai Nano Banana / OpenRouter / OpenAI / Gemini)
    for var in ("FAL_KEY", "OPENROUTER_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    assert detect_configured_hd_provider() is None
    monkeypatch.setenv("OPENROUTER_API_KEY", "or-test-key")
    assert detect_configured_hd_provider() == ("openrouter-nano-banana", "or-test-key")
    monkeypatch.setenv("FAL_KEY", "fal-test-key")
    assert detect_configured_hd_provider() == ("fal-nano-banana", "fal-test-key")
    for var in ("FAL_KEY", "OPENROUTER_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.delenv(var, raising=False)

    slug = "deicy-yuliana"

    # 1. Buscador especializado 100% in-app + 24+ diseños + alimentador generativo AI
    all_nails = isolated_client.get("/api/v1/public/designs/search?vertical=NAIL_STUDIO")
    assert all_nails.status_code == 200
    assert len(all_nails.json()["curated"]) >= 24

    gen_res = isolated_client.post(
        "/api/v1/public/designs/generate-ai",
        json={"vertical_code": "NAIL_STUDIO", "theme": "flores secas", "count": 4},
    )
    assert gen_res.status_code == 200
    assert len(gen_res.json()["generated"]) == 4

    search_res = isolated_client.get("/api/v1/public/designs/search?vertical=NAIL_STUDIO&q=frances")
    assert search_res.status_code == 200
    sdata = search_res.json()
    assert len(sdata["curated"]) >= 1
    assert len(sdata["quick_tags"]) >= 8
    assert sdata["external_portals"] == []
    # Proxy SSRF bloqueo estricto ante URL arbitraria interna y en import-url
    ssrf_block = isolated_client.get("/api/v1/public/designs/image-proxy?url=http://127.0.0.1:8000/admin")
    assert ssrf_block.status_code == 404
    ssrf_import = isolated_client.post("/api/v1/public/designs/import-url", json={"url": "https://127.0.0.1/secret.png"})
    assert ssrf_import.status_code == 404

    # Crear imagen JPEG de prueba en memoria
    buf = io.BytesIO()
    Image.new("RGB", (120, 120), (210, 170, 145)).save(buf, format="JPEG")
    photo_b64 = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    # 2. Vertical no soportada en Cloud HD (SKIN_STUDIO) -> HTTP 422 RFC 9457
    bad_vert = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/tryon-hd",
        json={"vertical_code": "SKIN_STUDIO", "photo_base64": photo_b64, "consent": {"consent_biometric": True, "consent_ephemeral": True, "consent_zdr": True}},
    )
    assert bad_vert.status_code == 422

    # 3. Sin consentimientos explícitos -> HTTP 403 SEC-MVP-04
    no_consent = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/tryon-hd",
        json={"vertical_code": "NAIL_STUDIO", "photo_base64": photo_b64, "consent": {"consent_biometric": False, "consent_ephemeral": False, "consent_zdr": False}},
    )
    assert no_consent.status_code == 403

    # 4. Sin clave Cloud configurada -> 200 Fallback fotométrico seguro + ROLLBACK (0 créditos cobrados)
    ok_fallback = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/tryon-hd",
        json={
            "vertical_code": "NAIL_STUDIO",
            "photo_base64": photo_b64,
            "design_spec": {"design_name": "Vino Velvet", "target_hex": "#7A1C32"},
            "consent": {"consent_biometric": True, "consent_ephemeral": True, "consent_zdr": True},
        },
    )
    assert ok_fallback.status_code == 200
    fdata = ok_fallback.json()
    assert fdata["status"] == "FALLBACK_NO_PROVIDER_KEY"
    assert fdata["privacy"]["exif_tags_remaining"] == 0
    assert fdata["privacy"]["zdr_enforced"] is True
    assert fdata["finops"]["credit_action"] == "ROLLBACK"
    assert fdata["finops"]["credits_charged"] == 0

    # 5. SVG curado en /tryon-hd no falla en Pillow + soporta 5 verticales + límite 3 pruebas / 15 días (4ta -> 429)
    svg_b64 = "data:image/svg+xml;base64," + base64.b64encode(b"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'></svg>").decode("ascii")
    ok_svg_nail = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/tryon-hd",
        json={
            "vertical_code": "LASH_STUDIO",
            "photo_base64": photo_b64,
            "reference_image_base64": svg_b64,
            "design_spec": {"design_name": "Foxy Eye Curva L", "design_code": "CAT_EYE", "curl": "L", "length": "10-13", "target_hex": "#1C1817"},
            "consent": {"consent_biometric": True, "consent_ephemeral": True, "consent_zdr": True},
        },
    )
    assert ok_svg_nail.status_code == 200
    assert ok_svg_nail.json()["finops"]["visitor_hd_limit"] == 3

    # Verificar endpoint /tryon-quota y catálogo enriquecido por vertical
    q_resp = isolated_client.get(f"/api/v1/public/tenants/{slug}/tryon-quota", headers={"X-Visitor-Id": "vis-test-15d"})
    assert q_resp.status_code == 200
    assert q_resp.json()["limit"] == 3
    assert q_resp.json()["window_days"] == 15

    for vert_check in ("BROW_STUDIO", "LASH_STUDIO", "HAIR_STUDIO", "BARBER_STUDIO"):
        srch = isolated_client.get(f"/api/v1/public/designs/search?vertical={vert_check}")
        assert srch.status_code == 200
        assert len(srch.json()["curated"]) >= 12

    store = get_saas_store()
    tenant = store.get_tenant_or_404(slug)
    ledger = store.get_tenant_ledger(tenant)
    start_bal = ledger.available_balance

    # Rollback ante fallo del proveedor -> saldo intacto y cupo intacto
    res_err = store.run_hd_tryon(
        slug,
        {
            "vertical_code": "NAIL_STUDIO",
            "photo_base64": photo_b64,
            "reference_image_base64": svg_b64,
            "consent": {"consent_biometric": True, "consent_ephemeral": True, "consent_zdr": True},
            "turnstile_token": "tok-err-rollback",
            "_mock_cloud_renderer": lambda *_: (_ for _ in ()).throw(RuntimeError("GPU timeout")),
        },
    )
    assert res_err["status"] == "FALLBACK_PROVIDER_ERROR_ROLLBACK"
    assert res_err["finops"]["credit_action"] == "ROLLBACK"
    assert res_err["finops"]["visitor_hd_remaining"] == 3
    assert ledger.available_balance == start_bal

    # 3 éxitos en 15 días (incluyendo Barbería y Pestañas con plantilla SVG) y el 4to bloqueado con 429
    for v_step in ("NAIL_STUDIO", "LASH_STUDIO", "BARBER_STUDIO"):
        ok_hd = store.run_hd_tryon(
            slug,
            {
                "vertical_code": v_step,
                "photo_base64": photo_b64,
                "reference_image_base64": svg_b64,
                "design_spec": {"design_name": "Estilo Test", "cut_style": "MID_FADE", "beard_style": "PERFILADA_FADE", "target_hex": "#231F20"},
                "consent": {"consent_biometric": True, "consent_ephemeral": True, "consent_zdr": True},
                "turnstile_token": "tok-user-3-15d",
                "_mock_cloud_renderer": lambda *_: photo_b64,
            },
        )
        assert ok_hd["status"] == "CLOUD_HD_SUCCEEDED"
        assert ok_hd["finops"]["credits_charged"] == 1

    import pytest
    from src.ai_engine.finops.credit_ledger import AntiAbuseLimitReachedError
    with pytest.raises(AntiAbuseLimitReachedError):
        store.run_hd_tryon(
            slug,
            {
                "vertical_code": "NAIL_STUDIO",
                "photo_base64": photo_b64,
                "consent": {"consent_biometric": True, "consent_ephemeral": True, "consent_zdr": True},
                "turnstile_token": "tok-user-3-15d",
                "_mock_cloud_renderer": lambda *_: photo_b64,
            },
        )


def test_v32_three_role_separation_studio_backdrop_and_pedicure(isolated_client: TestClient):
    import base64
    import io
    from PIL import Image

    # 1. Roles anónimos o sin clave bloqueados en /tenants y /admin (HTTP 401)
    assert isolated_client.get("/api/v1/tenants").status_code == 401
    assert isolated_client.post("/api/v1/tenants", json={"brand_name": "Hack Salon"}).status_code == 401
    assert isolated_client.get("/api/v1/admin/tenants/deicy-yuliana/dashboard").status_code == 401

    # 2. Superadmin Adamo puede listar, crear salones y auditar todo
    sup_hdr = _superadmin_headers(isolated_client)
    create_b = isolated_client.post(
        "/api/v1/tenants",
        headers=sup_hdr,
        json={"brand_name": "Salón Vecino B", "admin_pin": "9876"},
    )
    assert create_b.status_code == 201
    slug_b = create_b.json()["slug"]

    list_all = isolated_client.get("/api/v1/tenants", headers=sup_hdr)
    assert list_all.status_code == 200
    assert len(list_all.json()["tenants"]) >= 2

    sup_dash = isolated_client.get(f"/api/v1/admin/tenants/{slug_b}/dashboard", headers=sup_hdr)
    assert sup_dash.status_code == 200
    assert sup_dash.json()["role_scope"] == "SUPERADMIN"
    assert len(sup_dash.json()["all_tenants"]) >= 2

    # 3. Dueño del Salón B solo ve SU local y NO puede saltar a deicy-yuliana (HTTP 404 PEP) ni listar /tenants (401)
    own_b = _owner_headers(isolated_client, slug_b, pin="9876")
    own_dash = isolated_client.get(f"/api/v1/admin/tenants/{slug_b}/dashboard", headers=own_b)
    assert own_dash.status_code == 200
    assert own_dash.json()["role_scope"] == "OWNER"
    assert own_dash.json()["all_tenants"] == []

    assert isolated_client.get("/api/v1/tenants", headers=own_b).status_code == 401
    assert isolated_client.get("/api/v1/admin/tenants/deicy-yuliana/dashboard", headers=own_b).status_code == 404

    # 4. Aislamiento Fondo Blanco Estudio (#FAFAFA) sobre imagen con EXIF
    buf = io.BytesIO()
    Image.new("RGB", (160, 120), (140, 100, 80)).save(buf, format="JPEG")
    photo_b64 = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    iso = isolated_client.post(
        "/api/v1/public/designs/isolate-studio-backdrop",
        json={"image_base64": photo_b64, "zone_hint": "hand"},
    )
    assert iso.status_code == 200
    assert iso.json()["backdrop_hex"] == "#FAFAFA"
    assert iso.json()["clean_data_url"].startswith("data:image/jpeg;base64,")

    # 5. Catálogo Pies (Pedicure) con 12+ estilos propios y /tryon-hd con zone=PIES
    pies_srch = isolated_client.get("/api/v1/public/designs/search?vertical=NAIL_STUDIO&zone=PIES")
    assert pies_srch.status_code == 200
    assert pies_srch.json()["vertical_code"] == "NAIL_STUDIO_PIES"
    assert len(pies_srch.json()["curated"]) >= 12

    pies_hd = isolated_client.post(
        "/api/v1/public/tenants/deicy-yuliana/tryon-hd",
        json={
            "vertical_code": "NAIL_STUDIO",
            "photo_base64": photo_b64,
            "design_spec": {"zone": "PIES", "design_name": "Francés Pies", "design_code": "FRANCES_CLASICO", "target_hex": "#F5DCE0"},
            "consent": {"consent_biometric": True, "consent_ephemeral": True, "consent_zdr": True},
        },
    )
    assert pies_hd.status_code == 200


def test_v33_owner_calendar_duration_aware_slots_and_schedule_agreement(
    isolated_client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    from datetime import datetime
    import src.pilot_api.store as store_mod

    slug = "deicy-yuliana"
    own_hdr = _owner_headers(isolated_client, slug)
    target_date = _next_business_day_iso()
    target_d = date.fromisoformat(target_date)

    # 1. Dueña ajusta duración del primer servicio a 50 min (+10 min limpieza = 60 min total)
    dash = isolated_client.get(f"/api/v1/admin/tenants/{slug}/dashboard", headers=own_hdr).json()
    srv_long = dash["services"][0]
    upd_srv = isolated_client.put(
        f"/api/v1/admin/tenants/{slug}/services/{srv_long['id']}",
        headers=own_hdr,
        json={"work_duration_min": 50, "cleanup_buffer_min": 10},
    )
    assert upd_srv.status_code == 200
    assert upd_srv.json()["work_duration_min"] == 50

    # Crear servicio rápido (20m + 10m cleanup = 30m exactos) para probar contraste de tiempos en el mismo día
    fast_srv = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/services",
        headers=own_hdr,
        json={
            "vertical_code": "NAIL_STUDIO",
            "name": "Retoque Express 20m",
            "price_cop": 22000,
            "work_duration_min": 20,
            "cleanup_buffer_min": 10,
        },
    )
    assert fast_srv.status_code == 201
    fast_srv_id = fast_srv.json()["id"]

    # 2. Dueña edita calendario: bloquea 10:00 -> desaparece de disponibilidad -> vuelve a habilitar
    cal_put = isolated_client.put(
        f"/api/v1/admin/tenants/{slug}/calendar",
        headers=own_hdr,
        json={"date": target_date, "is_open": True, "open_time": "08:00", "close_time": "19:00", "blocked_slots": ["10:00"]},
    )
    assert cal_put.status_code == 200
    assert any(s["time"] == "10:00" and s["state"] == "BLOCKED" for s in cal_put.json()["slots"])

    av_blocked = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/availability",
        json={"date": target_date, "service_ids": [srv_long["id"]]},
    ).json()
    assert all(s["start_time"] != "10:00" for s in av_blocked["slots"])

    isolated_client.put(
        f"/api/v1/admin/tenants/{slug}/calendar",
        headers=own_hdr,
        json={"date": target_date, "is_open": True, "open_time": "08:00", "close_time": "19:00", "blocked_slots": []},
    )

    # 3. Cita a las 15:00 + reloj simulado a las 14:30 -> servicio >30 min NO ve 14:30; servicio <=30m SÍ ve 14:30
    reg_a = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/clients/register",
        json={"full_name": "Camila Horario", "phone_e164": "3005559988", "client_pin": "1234", "accept_ley1581": True},
    )
    assert reg_a.status_code == 201
    tok_a = reg_a.json()["client_session_token"]

    apt_3pm = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/appointments",
        headers={"X-Client-Token": tok_a},
        json={
            "date": target_date,
            "start_time": "15:00",
            "service_ids": [srv_long["id"]],
            "client_name": "Camila Horario",
            "client_phone": "3005559988",
        },
    )
    assert apt_3pm.status_code == 201

    monkeypatch.setattr(
        store_mod,
        "_now_bogota",
        lambda: datetime(target_d.year, target_d.month, target_d.day, 14, 30, tzinfo=store_mod.COLOMBIA_TZ),
    )

    av_long = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/availability",
        json={"date": target_date, "service_ids": [srv_long["id"]]},
    ).json()
    long_times = [s["start_time"] for s in av_long["slots"]]
    assert "14:30" not in long_times, "14:30 no cabe cuando a las 15:00 hay cita y el trabajo dura >30 min"
    assert av_long["smart_suggestions"]["blocked_by_duration_count"] >= 1
    assert av_long["smart_suggestions"]["recommended_slot"] is not None
    assert av_long["smart_suggestions"]["recommended_slot"]["start_time"] >= "16:00"

    av_fast = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/availability",
        json={"date": target_date, "service_ids": [fast_srv_id]},
    ).json()
    assert "14:30" in [s["start_time"] for s in av_fast["slots"]]

    # 4. Flujo completo de Acuerdo de Horario In-App Cliente <-> Dueña y Confirmación 1-Clic
    sreq = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/schedule-requests",
        headers={"X-Client-Token": tok_a},
        json={
            "requested_date": target_date,
            "preferred_time_hint": "Hoy 6:30 PM",
            "service_ids": [srv_long["id"]],
            "message": "No alcanzo a llegar temprano, ¿me atiendes a las 6:30 PM por favor?",
        },
    )
    assert sreq.status_code == 201
    req_id = sreq.json()["id"]

    reply_owner = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/schedule-requests/{req_id}/messages",
        headers=own_hdr,
        json={"body": "¡Claro que sí Camila! Te abro un espacio especial a las 6:30 PM."},
    )
    assert reply_owner.status_code == 201

    confirm_req = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/schedule-requests/{req_id}/confirm",
        headers=own_hdr,
        json={"date": target_date, "start_time": "18:30", "owner_note": "Acordado 6:30 PM en la app."},
    )
    assert confirm_req.status_code == 200
    assert confirm_req.json()["schedule_request"]["status"] == "CONFIRMED"
    assert confirm_req.json()["appointment"]["start_time"] == "18:30"

    my_reqs = isolated_client.get(
        f"/api/v1/public/tenants/{slug}/clients/me/schedule-requests",
        headers={"X-Client-Token": tok_a},
    )
    assert my_reqs.status_code == 200
    assert my_reqs.json()["schedule_requests"][0]["status"] == "CONFIRMED"
    assert len(my_reqs.json()["schedule_requests"][0]["messages"]) == 3

    # 5. Bloqueo DLP en mensajes de acuerdo para vertical SKIN_STUDIO (HTTP 422)
    skin_srv = next((s for s in dash["services"] if s["vertical_code"] == "SKIN_STUDIO"), None)
    if skin_srv is None:
        skin_srv = isolated_client.post(
            f"/api/v1/admin/tenants/{slug}/services",
            headers=own_hdr,
            json={
                "vertical_code": "SKIN_STUDIO",
                "name": "Limpieza Facial Hidratante",
                "price_cop": 90000,
                "work_duration_min": 45,
                "cleanup_buffer_min": 15,
            },
        ).json()
    dlp_req = isolated_client.post(
        f"/api/v1/public/tenants/{slug}/schedule-requests",
        headers={"X-Client-Token": tok_a},
        json={
            "requested_date": target_date,
            "service_ids": [skin_srv["id"]],
            "message": "Quiero botox facial hoy a las 6pm",
        },
    )
    assert dlp_req.status_code == 422


