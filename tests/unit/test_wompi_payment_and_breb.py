"""Pruebas Unitarias para Wompi BYO (Pure Redirect SAQ A) y QR Bre-B (TASK-20, TASK-21).
"""
from datetime import datetime, timedelta, timezone
import pytest

from src.integrations.payments.wompi import (
    BreBQRGenerator,
    PaymentSecurityError,
    WompiBYOAdapter,
    WompiWebhookHandler,
)
from src.shared_kernel.domain.money import MoneyCOP


def test_wompi_byo_pure_redirect_and_expiration():
    adapter = WompiBYOAdapter(
        public_key="pub_test_12345",
        integrity_secret="sec_integrity_999",
    )

    hold_expires = datetime(2026, 7, 16, 14, 30, tzinfo=timezone.utc)
    amount = MoneyCOP.from_amount("150000")

    session = adapter.create_checkout_session(
        reference="RES-2026-001",
        amount_cop=amount,
        hold_expires_at=hold_expires,
        redirect_url="https://beautyintelligence.co/checkout/result",
    )

    # 1. URL de redirección segura a Wompi (Zero PAN en backend)
    assert "https://checkout.wompi.co/p/" in session.redirect_url
    assert "pub_test_12345" in session.redirect_url
    assert session.amount_in_cents == 15000000

    # 2. Invariante: expiration_time = hold_expires - 60s
    expected_exp = hold_expires - timedelta(seconds=60)
    assert session.expiration_time_iso == expected_exp.strftime("%Y-%m-%dT%H:%M:%SZ")

    # 3. Firma de integridad presente
    assert len(session.signature) == 64  # SHA-256


def test_bre_b_qr_payload_generation():
    qr = BreBQRGenerator.generate_qr_payload(
        merchant_key="MERCHANT-BEAUTY-01",
        reference="RES-001",
        amount_cop=MoneyCOP.from_amount("85000"),
    )
    # Debe contener cabecera EMVCo y moneda COP (170)
    assert qr.startswith("000201")
    assert "5303170" in qr
    assert "8500000" in qr


def test_wompi_webhook_checksum_verification():
    events_secret = "secret_events_wompi_xyz"
    tx_id = "111-222-333"
    status = "APPROVED"
    amount_in_cents = 12000000
    timestamp = 1752670000

    # Checksum legítimo
    import hashlib
    raw = f"{tx_id}{status}{amount_in_cents}{timestamp}{events_secret}"
    valid_checksum = hashlib.sha256(raw.encode("utf-8")).hexdigest()

    payload = {
        "timestamp": timestamp,
        "data": {
            "transaction": {
                "id": tx_id,
                "status": status,
                "amount_in_cents": amount_in_cents,
                "reference": "RES-999",
                "payment_method_type": "NEQUI",
            }
        }
    }

    # Validación exitosa
    result = WompiWebhookHandler.process_webhook_payload(payload, events_secret, valid_checksum)
    assert result["status"] == "APPROVED"
    assert result["amount_cop"].amount == 120000

    # Checksum falso o manipulado -> Rechazado
    with pytest.raises(PaymentSecurityError):
        WompiWebhookHandler.process_webhook_payload(payload, events_secret, "fake_checksum_tampered")
