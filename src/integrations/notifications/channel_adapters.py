"""Adaptadores Multicanal de Notificaciones (Resend Email, WebPush PWA y SMS Emergencia).
Fuente Única de Verdad: SPEC.md (REQ-09, TASK-26, DEC-INT-02).
Invariante: Hard-caps mensuales de SMS de emergencia por plan (1 / 4 / 12 mes) para blindaje FinOps.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict
from uuid import UUID

from src.shared_kernel.domain.exceptions import ProblemDetails

SMS_MONTHLY_LIMITS_BY_PLAN: Dict[str, int] = {
    "STARTER_SOLO": 1,
    "BOUTIQUE_PRO": 4,
    "ESTUDIO_CRECIMIENTO": 12,
    "MULTISEDE": 12,
}


class NotificationQuotaExceededError(ProblemDetails):
    """Exceso de cuota mensual de notificaciones de emergencia."""
    def __init__(self, plan: str, limit: int) -> None:
        super().__init__(
            title="Cuota de SMS de Emergencia Agotada",
            status=429,
            detail=f"El plan '{plan}' tiene un límite estricto de {limit} SMS de emergencia por mes. Utilice WhatsApp o Email.",
            type_uri="urn:problem:sms-quota-exceeded",
            extensions={"plan": plan, "monthly_limit": limit},
        )


class ResendEmailAdapter:
    """Adaptador de Email Transaccional vía Resend (confirmaciones, comprobantes, PDFs)."""

    def __init__(self, api_key: str, default_from: str = "citas@beautyintelligence.co"):
        self.api_key = api_key
        self.default_from = default_from

    def send_transactional_email(self, to_email: str, subject: str, html_body: str) -> Dict[str, str]:
        # Simulación o despacho a API de Resend
        return {"status": "QUEUED", "to": to_email, "subject": subject}


class EmergencySMSGateway:
    """Pasarela de SMS reservada exclusivamente para contingencias críticas con control FinOps."""

    def __init__(self):
        # tenant_id -> sms_count_this_month
        self._monthly_usage: Dict[UUID, int] = {}

    def send_emergency_sms(self, tenant_id: UUID, plan: str, to_phone: str, message: str) -> Dict[str, str]:
        limit = SMS_MONTHLY_LIMITS_BY_PLAN.get(plan.upper(), 1)
        used = self._monthly_usage.get(tenant_id, 0)

        if used >= limit:
            raise NotificationQuotaExceededError(plan=plan, limit=limit)

        self._monthly_usage[tenant_id] = used + 1
        return {"status": "SENT", "phone": to_phone, "remaining_quota": str(limit - used - 1)}
