"""Compuerta de Cumplimiento Ley 2300 de 2023 y Gestión de Opt-Out Inmediato.
Fuente Única de Verdad: SPEC.md (REQ-09, TASK-25, SEC-MVP-07, Ley 2300 de 2023, RNE CRC).
Invariante: Comando "STOP" procesado en < 1s. Bloqueo estricto de campañas comerciales masivas sin RNE.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional, Set
from uuid import UUID

from src.shared_kernel.domain.calendar import ColombiaCalendarService
from src.shared_kernel.domain.exceptions import Ley2300ComplianceError

STOP_KEYWORDS: Set[str] = {"STOP", "PARAR", "CANCELAR", "NO MAS", "BAJA", "DESUSCRIBIR"}


class Ley2300ComplianceGate:
    """Asegura el cumplimiento de la Ley 2300 de 2023 para canales de mensajería (WhatsApp, SMS, Email)."""

    def __init__(self, rules_path: Optional[Path] = None):
        self.rules_path = rules_path or (
            Path(__file__).resolve().parents[3] / "CONTRATOS" / "compliance" / "ley2300_colombia_rules.json"
        )
        self._rules = self._load_rules()
        # Registro en memoria de teléfonos con STOP activo
        self._opt_out_registry: Dict[str, datetime] = {}

    def _load_rules(self) -> Dict:
        if not self.rules_path.exists():
            return {"marketing_bulk_campaigns": {"enabled_in_mvp": False}}
        return json.loads(self.rules_path.read_text(encoding="utf-8"))

    @classmethod
    def is_stop_command(cls, message_text: str) -> bool:
        """Determina si un mensaje entrante corresponde a una orden de desistimiento comercial."""
        clean = message_text.strip().upper()
        return clean in STOP_KEYWORDS

    def record_opt_out(self, phone_e164: str) -> datetime:
        """Registra el opt-out inmediato en < 1s. Bloquea futuros envíos comerciales."""
        now = datetime.now(timezone.utc)
        self._opt_out_registry[phone_e164.strip()] = now
        return now

    def is_opted_out(self, phone_e164: str) -> bool:
        return phone_e164.strip() in self._opt_out_registry

    def validate_outbound_message(
        self,
        recipient_phone_e164: str,
        intent: str,
        attempt_dt: Optional[datetime] = None,
    ) -> None:
        """Verifica legalidad de envío antes de despachar el mensaje por WhatsApp o SMS.
        Lanza Ley2300ComplianceError (HTTP 403 RFC 9457) si no cumple las reglas legales.
        """
        now = attempt_dt or datetime.now(timezone.utc)
        intent_upper = intent.upper()

        # 1. Si el cliente envió STOP, ningún mensaje de MARKETING puede ser enviado
        if self.is_opted_out(recipient_phone_e164) and intent_upper == "MARKETING":
            raise Ley2300ComplianceError(
                detail=f"El destinatario {recipient_phone_e164} ejerció su derecho de revocatoria (STOP) y tiene bloqueados los mensajes de marketing.",
                attempt_timestamp=now.isoformat(),
            )

        # 2. Validación de ventana horaria y festivos en Colombia (Ley 2300)
        if not ColombiaCalendarService.is_allowed_contact_time(now, intent=intent_upper):
            raise Ley2300ComplianceError(
                detail=f"Intento de contacto en horario no hábil ({now.isoformat()}). La Ley 2300 prohíbe contacto comercial fuera de L-V 07-19h y Sáb 08-15h o en domingos/festivos.",
                attempt_timestamp=now.isoformat(),
            )

        # 3. Invariante SEC-MVP-07: Campañas masivas de marketing bloqueadas en MVP sin RNE CRC
        if intent_upper in ("MARKETING", "MARKETING_BROADCAST"):
            bulk_enabled = self._rules.get("marketing_bulk_campaigns", {}).get("enabled_in_mvp", False)
            if not bulk_enabled:
                raise Ley2300ComplianceError(
                    detail="Campañas masivas de marketing bloqueadas en MVP por VETO-07 (falta integración con el Registro de Números Excluidos - RNE de la CRC).",
                    attempt_timestamp=now.isoformat(),
                )
