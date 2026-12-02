"""Gestor de Consentimientos Informados y Enrutador LiteLLM Zero Data Retention (ZDR).
Fuente Única de Verdad: SPEC.md (REQ-10, TASK-28, SEC-MVP-04, Ley 1581 de 2012).
Invariante: 5 checkboxes desmarcados por defecto. Prohibido bloquear la reserva normal ante rechazo de IA.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

from src.shared_kernel.domain.exceptions import ProblemDetails


class BiometricConsentError(ProblemDetails):
    """Error cuando se intenta ejecutar una prueba virtual sin consentimiento informado explícito."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Consentimiento Biométrico No Otorgado",
            status=403,
            detail=detail,
            type_uri="urn:problem:biometric-consent-required",
            extensions={"code": "SEC-MVP-04"},
        )


@dataclass
class ConsentRecord:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    # anyOf: cliente anónimo (turnstile_token) o cliente autenticado (client_id)
    client_id: Optional[UUID] = None
    turnstile_token: Optional[str] = None

    # Invariante SEC-MVP-04: 5 checkboxes desmarcados estrictamente por defecto (opt-in explícito)
    biometric_tryon_consent: bool = False
    ephemeral_storage_consent: bool = False
    commercial_recommendations_consent: bool = False
    cloud_zdr_transfer_consent: bool = False
    marketing_general_consent: bool = False

    ip_hash: str = ""
    user_agent_hash: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if not self.client_id and not self.turnstile_token:
            raise ValueError("ConsentRecord requiere o client_id (autenticado) o turnstile_token (anónimo).")

    @property
    def is_ai_tryon_authorized(self) -> bool:
        """La prueba virtual exige simultáneamente consentimiento de rasgos visuales, almacenamiento efímero y ZDR."""
        return (
            self.biometric_tryon_consent
            and self.ephemeral_storage_consent
            and self.cloud_zdr_transfer_consent
        )


class LiteLLMZeroDataRetentionRouter:
    """Enrutador de inferencia de IA que garantiza Zero Data Retention (ZDR/MAM)."""

    @classmethod
    def prepare_inference_headers(cls, consent: ConsentRecord) -> Dict[str, str]:
        """Prepara las cabeceras de seguridad para LiteLLM y Azure OpenAI / Vertex AI."""
        if not consent.is_ai_tryon_authorized:
            raise BiometricConsentError(
                detail="No es posible enviar la imagen a los motores generativos: faltan consentimientos obligatorios de procesamiento visual efímero.",
            )

        # Invariante ZDR: Ningún dato del cliente se utiliza para entrenar ni se conserva en logs
        headers = {
            "X-Zero-Data-Retention": "true",
            "X-MAM-Content-Logging": "false",
            "X-Client-Consent-Id": str(consent.id),
        }
        return headers

    @classmethod
    def can_proceed_with_standard_booking(cls, consent: ConsentRecord) -> bool:
        """Invariante Inviolable SEC-MVP-04:
        Incluso si el cliente rechaza todos los consentimientos de IA, la reserva tradicional
        del servicio de belleza en el salón procede al 100% sin ningún bloqueo.
        """
        return True
