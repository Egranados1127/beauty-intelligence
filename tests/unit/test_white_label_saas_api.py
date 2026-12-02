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
from src.pilot_api.store import MultiTenantStudioStore
from src.shared_kernel import entrypoint


@pytest.fixture
def isolated_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    test_store = MultiTenantStudioStore(state_path=tmp_path / "test_saas_state.json")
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


def test_multi_tenant_creation_brand_customization_and_pwa_manifest(isolated_client: TestClient):
    # 1. Crear un salón completamente nuevo y personalizable
    resp_create = isolated_client.post(
        "/api/v1/tenants",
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

    # 2. Subir logo propio y actualizar eslogan + colores
    fake_logo = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    resp_brand = isolated_client.put(
        f"/api/v1/admin/tenants/{slug}/brand",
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

    # 4. La cita aparece inmediatamente en el Panel Admin y soporta +15 min y completar
    dash = isolated_client.get(f"/api/v1/admin/tenants/{slug}/dashboard").json()
    assert any(a["id"] == apt["id"] for a in dash["appointments"])

    ext_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/appointments/{apt['id']}/action",
        json={"action": "extend_15m"},
    )
    assert ext_resp.status_code == 200
    assert ext_resp.json()["end_time"] != apt["end_time"]

    comp_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/appointments/{apt['id']}/action",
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

    # VETO-06: Intento de crear servicio invasivo (botox) en SKIN_STUDIO -> HTTP 422
    dlp_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/services",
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
        json={
            "vertical_code": "NAIL_STUDIO",
            "name": "Esmaltado Express",
            "price_cop": 35000,
            "work_duration_min": 30,
            "cleanup_buffer_min": 0,
        },
    )
    assert bio_resp.status_code == 422


def test_html_js_id_cross_reference():
    """Regla 4 AGENTS.md: cruce mecánico de IDs entre HTML y JS (cero IDs huérfanos)."""
    public_dir = Path("apps/web/public")
    pairs = [
        ("index.html", "client.js"),
        ("admin.html", "admin.js"),
    ]
    for html_name, js_name in pairs:
        html_text = (public_dir / html_name).read_text(encoding="utf-8")
        js_text = (public_dir / js_name).read_text(encoding="utf-8")

        html_ids = set(re.findall(r'id="([^"]+)"', html_text))
        js_refs = set(re.findall(r"\$\(\s*'([^']+)'\s*\)", js_text))
        # Ignorar prefijos dinámicos con template literals
        static_js_refs = {r for r in js_refs if "${" not in r}
        missing = static_js_refs - html_ids
        assert not missing, f"IDs referenciados en {js_name} pero ausentes en {html_name}: {missing}"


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
    dash = isolated_client.get(f"/api/v1/admin/tenants/{slug}/dashboard").json()
    assert dash["metrics"]["pending_validations_count"] == 1

    # Deicy aprueba y suma +15 min en un solo toque
    act = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/appointments/{apt['id']}/action",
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
    prop_resp = isolated_client.post(
        f"/api/v1/admin/tenants/{slug}/appointments/{apt['id']}/action",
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

    # Cero enlaces salientes a WhatsApp en la app React cliente (WhatsApp es solo el link inicial)
    app_dir = Path("apps/web/src/app")
    for tsx in app_dir.rglob("*.ts*"):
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

