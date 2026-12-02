"""Pruebas Unitarias para Meta Cloud API y Consolidación 1 Burbuja (TASK-23, TASK-24 / test_wa_1_bubble).
"""
import hashlib
import hmac
import json
import pytest

from src.integrations.whatsapp.meta_cloud_api import (
    MetaCloudAPIAdapter,
    WhatsAppWebhookSecurityError,
)


def test_whatsapp_1_bubble_per_turn_consolidation():
    """Invariante DEC-INT-01 / test_wa_1_bubble:
    Múltiples fragmentos de respuesta se consolidan en exactamente 1 sola burbuja de texto.
    """
    fragments = [
        "¡Hola Valentina! Bienvenida a Nails & Beauty.",
        "Tu cita para *Manicura Rusa* está agendada para el sábado 18 de julio a las 10:00 AM.",
        "Por favor confirma respondiendo SI o cancela respondiendo NO.",
    ]

    consolidated = MetaCloudAPIAdapter.consolidate_turn_message(fragments)
    # Debe ser una única cadena con saltos de párrafo
    assert consolidated.count("\n\n") == 2
    assert "¡Hola Valentina!" in consolidated
    assert "Manicura Rusa" in consolidated
    assert "confirma respondiendo SI" in consolidated


def test_meta_webhook_x_hub_signature_verification():
    app_secret = "meta_app_secret_beauty_2026"
    adapter = MetaCloudAPIAdapter(
        phone_number_id="109988776655",
        access_token="EAAX...",
        app_secret=app_secret,
    )

    raw_body = json.dumps({"entry": [{"id": "1", "changes": []}]}).encode("utf-8")
    valid_hash = hmac.new(app_secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    valid_header = f"sha256={valid_hash}"

    # Firma válida
    assert adapter.verify_webhook_signature(raw_body, valid_header) is True

    # Firma inválida o con secreto adulterado
    invalid_header = "sha256=abcdef1234567890"
    assert adapter.verify_webhook_signature(raw_body, invalid_header) is False

    with pytest.raises(WhatsAppWebhookSecurityError):
        adapter.parse_incoming_webhook(raw_body, invalid_header, {})
