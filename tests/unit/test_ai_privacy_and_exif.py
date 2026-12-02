"""Pruebas Unitarias para Privacidad de IA, Desinfección EXIF y Consentimientos (TASK-27, TASK-28).
"""
from uuid import uuid4
import pytest

from src.ai_engine.privacy.consent_manager import (
    BiometricConsentError,
    ConsentRecord,
    LiteLLMZeroDataRetentionRouter,
)
from src.ai_engine.privacy.exif_stripper import (
    ImagePrivacySanitizer,
    ImageRetentionTier,
)


def test_exif_sanitization_and_sas_max_ttl():
    import io
    from PIL import Image

    # Crear una imagen JPEG real en memoria
    buf = io.BytesIO()
    img = Image.new("RGB", (30, 30), color="pink")
    img.save(buf, format="JPEG")
    real_image_bytes = buf.getvalue()

    sanitized = ImagePrivacySanitizer.ingest_and_sanitize(
        real_image_bytes,
        retention_tier=ImageRetentionTier.TRYON_EPHEMERAL,
    )

    # 1. Metadatos depurados
    assert sanitized.blob_id is not None
    assert sanitized.mime_type == "image/jpeg"

    # 2. Invariante SAS <= 10 min
    assert "se=" in sanitized.sas_url
    assert "sp=r" in sanitized.sas_url

    # Intento de solicitar SAS > 10 min debe fallar
    with pytest.raises(ValueError):
        ImagePrivacySanitizer.generate_ephemeral_sas(sanitized.blob_id, ttl_minutes=15)


def test_consent_five_checkboxes_unchecked_by_default():
    consent = ConsentRecord(
        tenant_id=uuid4(),
        turnstile_token="turnstile_test_token_abc",
    )

    # Invariante SEC-MVP-04: 5 checkboxes estrictamente False por defecto
    assert consent.biometric_tryon_consent is False
    assert consent.ephemeral_storage_consent is False
    assert consent.commercial_recommendations_consent is False
    assert consent.cloud_zdr_transfer_consent is False
    assert consent.marketing_general_consent is False
    assert consent.is_ai_tryon_authorized is False

    # Intento de llamar a LiteLLM sin consentimiento biométrico debe fallar
    with pytest.raises(BiometricConsentError):
        LiteLLMZeroDataRetentionRouter.prepare_inference_headers(consent)


def test_zero_blocking_for_standard_booking():
    """Invariante Inviolable SEC-MVP-04: Rechazar IA NO bloquea la reserva de citas en el salón."""
    consent_declined = ConsentRecord(
        tenant_id=uuid4(),
        client_id=uuid4(),
        biometric_tryon_consent=False,
    )
    # Debe permitir agendar normalmente
    assert LiteLLMZeroDataRetentionRouter.can_proceed_with_standard_booking(consent_declined) is True
