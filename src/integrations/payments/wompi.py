"""Adaptador Wompi BYO (Pure Redirect SAQ A), Generador QR Bre-B y Webhook HMAC.
Fuente Única de Verdad: SPEC.md (REQ-08, TASK-20, TASK-21, SEC-MVP-09, SEC-MVP-14, VETO-08).
Invariante: Zero PAN/CVV en servidor. Expiration time = hold - 60s. Validación HMAC SHA-256 en tiempo constante.
"""
from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
from urllib.parse import urlencode
from uuid import UUID

from src.shared_kernel.domain.exceptions import ProblemDetails
from src.shared_kernel.domain.money import MoneyCOP


class PaymentSecurityError(ProblemDetails):
    """Error de seguridad en validación de pasarela de pagos."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Fallo de Seguridad en Pagos",
            status=401,
            detail=detail,
            type_uri="urn:problem:payment-security-error",
            extensions={"code": "SEC-MVP-09"},
        )


@dataclass(frozen=True)
class WompiCheckoutSession:
    redirect_url: str
    reference: str
    amount_in_cents: int
    expiration_time_iso: str
    signature: str


class WompiBYOAdapter:
    """Gestiona el flujo Pure Redirect SAQ A con Wompi (BYO credenciales del salón).
    Garantiza que el servidor de BEAUTY INTELLIGENCE jamás reciba, transmita ni almacene datos de tarjetas (PAN/CVV).
    """

    def __init__(self, public_key: str, integrity_secret: str, checkout_base_url: str = "https://checkout.wompi.co/p/"):
        self.public_key = public_key
        self.integrity_secret = integrity_secret
        self.checkout_base_url = checkout_base_url

    def generate_integrity_signature(self, reference: str, amount_in_cents: int, currency: str = "COP") -> str:
        """Calcula el hash de integridad exigido por Wompi:
        SHA-256(reference + amount_in_cents + currency + integrity_secret)
        """
        raw_string = f"{reference}{amount_in_cents}{currency}{self.integrity_secret}"
        return hashlib.sha256(raw_string.encode("utf-8")).hexdigest()

    def create_checkout_session(
        self,
        reference: str,
        amount_cop: MoneyCOP,
        hold_expires_at: datetime,
        redirect_url: str,
    ) -> WompiCheckoutSession:
        """Crea una sesión de pago por redirección segura.
        Invariante: expiration_time = hold_expires_at - 60s para prevenir que el pago
        se apruebe cuando el hold de la agenda ya se ha liberado.
        """
        amount_in_cents = int(amount_cop.amount * 100)
        currency = "COP"

        # Calcular expiration_time con margen de seguridad de 60 segundos
        expiration_time = hold_expires_at - timedelta(seconds=60)
        # Formato ISO 8601 con UTC
        expiration_time_iso = expiration_time.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        signature = self.generate_integrity_signature(reference, amount_in_cents, currency)

        params = {
            "public-key": self.public_key,
            "currency": currency,
            "amount-in-cents": str(amount_in_cents),
            "reference": reference,
            "signature:integrity": signature,
            "redirect-url": redirect_url,
            "expiration-time": expiration_time_iso,
        }

        full_redirect = f"{self.checkout_base_url}?{urlencode(params)}"
        return WompiCheckoutSession(
            redirect_url=full_redirect,
            reference=reference,
            amount_in_cents=amount_in_cents,
            expiration_time_iso=expiration_time_iso,
            signature=signature,
        )


class BreBQRGenerator:
    """Generador server-side de payload QR para el sistema interoperable Bre-B de Colombia.
    Tarifa: 1% + IVA. Permite pago inmediato cuenta a cuenta vía Nequi, Daviplata, Bancolombia, etc.
    """

    @staticmethod
    def generate_qr_payload(
        merchant_key: str,
        reference: str,
        amount_cop: MoneyCOP,
        merchant_name: str = "BEAUTY INTELLIGENCE",
        city: str = "BOGOTA",
    ) -> str:
        """Genera el string compatible con el estándar EMVCo Bre-B."""
        amount_cents = int(amount_cop.amount * 100)
        # Estructura EMVCo resumida para interoperabilidad bancaria colombiana
        payload = (
            f"000201"
            f"010212"
            f"26{len(merchant_key):02d}{merchant_key}"
            f"52047299"
            f"5303170"
            f"54{len(str(amount_cents)):02d}{amount_cents}"
            f"5802CO"
            f"59{len(merchant_name):02d}{merchant_name}"
            f"60{len(city):02d}{city}"
            f"62{len(reference) + 4:02d}05{len(reference):02d}{reference}"
        )
        return payload


class WompiWebhookHandler:
    """Valida y procesa eventos entrantes de Wompi con checksum criptográfico."""

    @staticmethod
    def verify_event_checksum(
        transaction_id: str,
        status: str,
        amount_in_cents: int,
        timestamp: int,
        events_secret: str,
        received_checksum: str,
    ) -> bool:
        """Valida el checksum del evento según especificación oficial de Wompi:
        SHA-256(transaction.id + transaction.status + transaction.amount_in_cents + timestamp + events_secret)
        Usa hmac.compare_digest para prevenir ataques de temporización (timing attacks).
        """
        raw_concat = f"{transaction_id}{status}{amount_in_cents}{timestamp}{events_secret}"
        calculated_checksum = hashlib.sha256(raw_concat.encode("utf-8")).hexdigest()
        return hmac.compare_digest(calculated_checksum.lower(), received_checksum.lower())

    @classmethod
    def process_webhook_payload(
        cls,
        payload: Dict[str, Any],
        events_secret: str,
        received_checksum: str,
    ) -> Dict[str, Any]:
        """Procesa el cuerpo del webhook verificando autenticidad."""
        data = payload.get("data", {})
        tx = data.get("transaction", {})

        tx_id = str(tx.get("id", ""))
        status = str(tx.get("status", ""))
        amount_in_cents = int(tx.get("amount_in_cents", 0))
        timestamp = int(payload.get("timestamp", 0))

        is_valid = cls.verify_event_checksum(
            transaction_id=tx_id,
            status=status,
            amount_in_cents=amount_in_cents,
            timestamp=timestamp,
            events_secret=events_secret,
            received_checksum=received_checksum,
        )

        if not is_valid:
            raise PaymentSecurityError("Firma criptográfica inválida en webhook de Wompi (X-Event-Checksum).")

        return {
            "transaction_id": tx_id,
            "reference": tx.get("reference"),
            "status": status,
            "amount_cop": MoneyCOP.from_amount(str(amount_in_cents / 100)),
            "payment_method": tx.get("payment_method_type"),
        }
