"""Pruebas Unitarias para Contratos Frontend, WCAG 2.2 AA y Ergonomía PWA (TASK-36..41).
"""
import pytest

from src.experience_web.brand_kit import (
    DEFAULT_BRAND_KIT,
    calculate_wcag_contrast_ratio,
    ensure_wcag22_aa_contrast,
)
from src.experience_web.in_app_guard import detect_in_app_browser
from src.experience_web.widgets import VERTICAL_WIDGET_CONFIGS
from src.experience_web.hybrid_checkout import (
    assert_zero_pan_cvv_inputs_in_dom,
    create_checkout_session,
)
from src.experience_web.edge_ai import evaluate_device_capabilities
from src.experience_web.pwa import (
    MIN_TOUCH_TARGET_SIZE_PX,
    OfflinePwaStore,
    get_thumb_zone_target_style,
)
from src.experience_web.financial_cards import (
    calculate_financial_cards,
    export_receipts_to_csv,
    generate_internal_receipt,
)


def test_brand_kit_wcag22_aa_contrast():
    # Texto primario sobre fondo marfil en Brand Kit por defecto
    ratio = calculate_wcag_contrast_ratio(
        DEFAULT_BRAND_KIT["textPrimary"]["l"],
        DEFAULT_BRAND_KIT["background"]["l"],
    )
    # Exigencia WCAG 2.2 AA: ratio >= 4.5
    assert ratio >= 4.5, f"Contraste insuficiente: {ratio} < 4.5"

    # Caso de contraste deficiente: texto gris claro sobre fondo claro
    low_contrast_fg = {"l": 0.85, "c": 0.01, "h": 80.0}
    adjusted_fg = ensure_wcag22_aa_contrast(
        foreground=low_contrast_fg,
        background=DEFAULT_BRAND_KIT["background"],
        is_large_text_or_ui=False,
    )
    new_ratio = calculate_wcag_contrast_ratio(adjusted_fg["l"], DEFAULT_BRAND_KIT["background"]["l"])
    assert new_ratio >= 4.5, f"El autocorrector falló en alcanzar 4.5: {new_ratio}"


def test_in_app_browser_detection():
    ig_ua = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Instagram 300.0.0.0"
    res_ig = detect_in_app_browser(ig_ua)
    assert res_ig["is_in_app_browser"] is True
    assert res_ig["browser_name"] == "Instagram"

    tiktok_ua = "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36 Bytelocale/es-CO App_version/32.1.2 TikTok"
    res_tt = detect_in_app_browser(tiktok_ua)
    assert res_tt["is_in_app_browser"] is True
    assert res_tt["browser_name"] == "TikTok"

    chrome_ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    res_chrome = detect_in_app_browser(chrome_ua)
    assert res_chrome["is_in_app_browser"] is False


def test_vertical_widgets_declarative_registry():
    assert len(VERTICAL_WIDGET_CONFIGS) == 6
    assert "NAIL_STUDIO" in VERTICAL_WIDGET_CONFIGS
    assert "SKIN_STUDIO" in VERTICAL_WIDGET_CONFIGS

    nail_cfg = VERTICAL_WIDGET_CONFIGS["NAIL_STUDIO"]
    field_ids = [f["id"] for f in nail_cfg["fields"]]
    assert "nail_shape" in field_ids
    assert "nail_art_tier" in field_ids


def test_zero_pan_cvv_in_checkout_dom():
    session = create_checkout_session("apt-123", 150000, "WOMPI_REDIRECT")
    assert session["idempotency_key"].startswith("idemp-")

    # Mock de formulario limpio
    clean_form = type("MockForm", (), {"query_selector_all": lambda self, sel: []})()
    assert assert_zero_pan_cvv_inputs_in_dom(clean_form) is True

    # Mock de formulario con campo malicioso
    dirty_form = type("MockForm", (), {"query_selector_all": lambda self, sel: ["<input name='pan'>"] if "pan" in sel else []})()
    with pytest.raises(ValueError, match="VETO-08 VIOLATION"):
        assert_zero_pan_cvv_inputs_in_dom(dirty_form)


def test_edge_ai_low_memory_photo_first_fallback():
    # Teléfono de gama baja (2GB RAM)
    low_end_nav = {"device_memory": 2, "hardware_concurrency": 2}
    cap_low = evaluate_device_capabilities(low_end_nav)
    assert cap_low["should_fallback_to_photo_first"] is True

    # Teléfono de gama alta (8GB RAM)
    high_end_nav = {"device_memory": 8, "hardware_concurrency": 8}
    cap_high = evaluate_device_capabilities(high_end_nav)
    assert cap_high["should_fallback_to_photo_first"] is False


def test_pwa_thumb_zone_and_offline_queue():
    style = get_thumb_zone_target_style()
    assert MIN_TOUCH_TARGET_SIZE_PX >= 48
    assert style["minWidth"] == "48px"
    assert style["minHeight"] == "48px"

    store = OfflinePwaStore()
    act = store.enqueue_extension_15_min("apt-555")
    assert act["action"] == "EXTEND_15_MIN"
    assert len(store.get_pending_queue()) == 1

    store.mark_synced(act["id"])
    assert len(store.get_pending_queue()) == 0


def test_financial_cards_and_internal_receipt_iva():
    cards = calculate_financial_cards(
        completed_services_total=500000.0,
        cash_and_gateway_receipts_total=450000.0,
    )
    assert cards["accrual_revenue_cop"] == 500000.0
    assert cards["cash_collected_cop"] == 450000.0
    assert cards["gap_cop"] == 50000.0

    items = [
        {"service_name": "Balayage Master", "price_with_tax_cop": 238000.0},
        {"service_name": "Matizante", "price_with_tax_cop": 59500.0},
    ]
    receipt = generate_internal_receipt("REC-001", "María Paula", "Studio Glow", items, tip_cop=15000.0)

    # 238000 + 59500 = 297500 bruto
    # base = 297500 / 1.19 = 250000
    # iva = 47500
    # total = 297500 + 15000 = 312500
    assert receipt["subtotal_cop"] == 250000.0
    assert receipt["iva_19_cop"] == 47500.0
    assert receipt["total_cop"] == 312500.0
    assert receipt["is_official_dian_invoice"] is False

    csv_out = export_receipts_to_csv([receipt])
    assert "Numero,Cliente,Subtotal,IVA_19,Propina,Total" in csv_out
    assert "REC-001" in csv_out
