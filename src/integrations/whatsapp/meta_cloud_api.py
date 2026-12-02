"""Adaptador Meta Cloud API (WhatsApp Business Platform) y Validación Criptográfica Webhook.
Fuente Única de Verdad: SPEC.md (REQ-09, TASK-23, TASK-24, SEC-MVP-09, DEC-INT-01).
Invariante: Consolidación estricta a 1 BURBUJA POR TURNO. Validación X-Hub-Signature-256 en tiempo constante.
Detección de smb_message_echoes para pausar el bot ante intervención humana (Coexistence).
"""
from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from uuid import UUID

from src.shared_kernel.domain.exceptions import ProblemDetails


class WhatsAppWebhookSecurityError(ProblemDetails):
    """Fallo en verificación de firma criptográfica de Meta."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Firma Inválida en Webhook de WhatsApp",
            status=401,
            detail=detail,
            type_uri="urn:problem:whatsapp-signature-error",
            extensions={"code": "SEC-MVP-09"},
        )


@dataclass
class WhatsAppOutgoingMessage:
    recipient_phone_e164: str
    consolidated_body: str
    message_type: str = "text"  # text, interactive_button, interactive_list
    interactive_buttons: Optional[List[Dict[str, str]]] = None


class MetaCloudAPIAdapter:
    """Adaptador para el envío de mensajes por Meta Cloud API (WhatsApp Business)."""

    def __init__(self, phone_number_id: str, access_token: str, app_secret: str):
        self.phone_number_id = phone_number_id
        self.access_token = access_token
        self.app_secret = app_secret

    @classmethod
    def consolidate_turn_message(cls, text_fragments: List[str]) -> str:
        """Invariante DEC-INT-01 / test_wa_1_bubble:
        Consolida múltiples fragmentos conversacionales en exactamente 1 sola burbuja de texto.
        Previene spam al cliente y optimiza la ventana de 24 horas.
        """
        if not text_fragments:
            return ""
        # Limpiar y unir con salto de párrafo
        cleaned = [f.strip() for f in text_fragments if f.strip()]
        return "\n\n".join(cleaned)

    def verify_webhook_signature(self, raw_body: bytes, received_signature_header: str) -> bool:
        """Valida X-Hub-Signature-256 de Meta sobre el raw body de la solicitud.
        Formato del header: 'sha256=hash_hex'
        """
        if not received_signature_header.startswith("sha256="):
            return False

        received_hash = received_signature_header[len("sha256="):]
        expected_hash = hmac.new(
            self.app_secret.encode("utf-8"),
            raw_body,
            hashlib.sha256,
        ).hexdigest()

        return hmac.compare_digest(expected_hash.lower(), received_hash.lower())

    def parse_incoming_webhook(self, raw_body: bytes, signature_header: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Procesa y valida la carga útil de un webhook entrante de Meta."""
        if not self.verify_webhook_signature(raw_body, signature_header):
            raise WhatsAppWebhookSecurityError("La firma X-Hub-Signature-256 no coincide con el app_secret.")

        # Inspeccionar si contiene mensajes o ecos
        entry = payload.get("entry", [{}])[0]
        changes = entry.get("changes", [{}])[0]
        value = changes.get("value", {})

        # Detección de smb_message_echoes (un humano escribió desde el celular del salón)
        is_echo = False
        statuses = value.get("statuses", [])
        messages = value.get("messages", [])

        if not messages and "metadata" in value and "contacts" not in value:
            is_echo = True

        return {
            "phone_number_id": value.get("metadata", {}).get("phone_number_id"),
            "messages": messages,
            "statuses": statuses,
            "is_smb_echo": is_echo,
        }
