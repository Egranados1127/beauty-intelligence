"""Libro Mayor de Créditos de IA (Double-Entry Ledger) y Control Anti-Abuso FinOps.
Fuente Única de Verdad: SPEC.md (REQ-10, TASK-29, CONTRATOS/ai/plan_quotas_finops.json).
Invariante: Doble entrada (HOLD/COMMIT/ROLLBACK). Cuotas 25/100/220/450. Hard-cap público 2 anon + 3 OTP.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional
from uuid import UUID, uuid4

from src.shared_kernel.domain.exceptions import ProblemDetails

PLAN_MONTHLY_CREDITS: Dict[str, int] = {
    "STARTER_SOLO": 25,
    "BOUTIQUE_PRO": 100,
    "ESTUDIO_CRECIMIENTO": 220,
    "MULTISEDE": 450,
}

MAX_ANONYMOUS_TRYONS = 2
MAX_OTP_EXTRA_TRYONS = 3


class AICreditExhaustedError(ProblemDetails):
    """Error cuando el salón o el portal público agotan los créditos asignados."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Créditos de IA Insuficientes",
            status=402,
            detail=detail,
            type_uri="urn:problem:ai-credits-exhausted",
        )


class AntiAbuseLimitReachedError(ProblemDetails):
    """Error cuando un usuario anónimo o verificado excede el hard-cap de pruebas públicas."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Límite de Pruebas Gratuitas Alcanzado",
            status=429,
            detail=detail,
            type_uri="urn:problem:anti-abuse-limit-reached",
        )


class CreditEntryType(str, Enum):
    GRANT = "GRANT"
    HOLD = "HOLD"
    COMMIT = "COMMIT"
    ROLLBACK = "ROLLBACK"


@dataclass
class CreditLedgerEntry:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    entry_type: CreditEntryType = CreditEntryType.HOLD
    capability_code: str = "HD_VISUAL_TRYON"
    credits_delta: int = -1
    correlation_id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class AICreditLedger:
    """Gestiona el saldo y reservas de créditos de IA con garantía de consistencia matemática."""

    def __init__(self, tenant_id: UUID, plan_name: str = "BOUTIQUE_PRO"):
        self.tenant_id = tenant_id
        self.plan_name = plan_name.upper()
        self._entries: List[CreditLedgerEntry] = []
        # Asignar cuota inicial del plan
        initial_quota = PLAN_MONTHLY_CREDITS.get(self.plan_name, 25)
        self._entries.append(
            CreditLedgerEntry(
                tenant_id=tenant_id,
                entry_type=CreditEntryType.GRANT,
                credits_delta=initial_quota,
                capability_code="PLAN_INCLUSION",
            )
        )

    @property
    def total_balance(self) -> int:
        """Balance neto: suma de todos los créditos otorgados menos los consumidos."""
        return sum(e.credits_delta for e in self._entries if e.entry_type in (CreditEntryType.GRANT, CreditEntryType.COMMIT))

    @property
    def active_holds(self) -> int:
        """Créditos actualmente bloqueados en inferencia en curso."""
        holds = sum(abs(e.credits_delta) for e in self._entries if e.entry_type == CreditEntryType.HOLD)
        committed = sum(abs(e.credits_delta) for e in self._entries if e.entry_type == CreditEntryType.COMMIT)
        rollbacks = sum(abs(e.credits_delta) for e in self._entries if e.entry_type == CreditEntryType.ROLLBACK)
        return holds - committed - rollbacks

    @property
    def available_balance(self) -> int:
        """Créditos disponibles para iniciar nuevas inferencias."""
        return self.total_balance - self.active_holds

    def hold_credit(self, correlation_id: UUID, capability_code: str = "HD_VISUAL_TRYON", credits: int = 1) -> CreditLedgerEntry:
        """Bloquea preventivamente créditos antes de disparar la llamada al GPU Cloud."""
        if self.available_balance < credits:
            raise AICreditExhaustedError(
                f"El salón no dispone de créditos de IA suficientes. Saldo disponible: {self.available_balance}, requeridos: {credits}."
            )

        entry = CreditLedgerEntry(
            tenant_id=self.tenant_id,
            entry_type=CreditEntryType.HOLD,
            credits_delta=-credits,
            capability_code=capability_code,
            correlation_id=correlation_id,
        )
        self._entries.append(entry)
        return entry

    def commit_credit(self, correlation_id: UUID, capability_code: str = "HD_VISUAL_TRYON", credits: int = 1) -> CreditLedgerEntry:
        """Consolida el consumo tras éxito en la generación visual."""
        entry = CreditLedgerEntry(
            tenant_id=self.tenant_id,
            entry_type=CreditEntryType.COMMIT,
            credits_delta=-credits,
            capability_code=capability_code,
            correlation_id=correlation_id,
        )
        self._entries.append(entry)
        return entry

    def rollback_credit(self, correlation_id: UUID, capability_code: str = "HD_VISUAL_TRYON", credits: int = 1) -> CreditLedgerEntry:
        """Libera la reserva en caso de fallo o timeout de la GPU sin descontar crédito al salón."""
        entry = CreditLedgerEntry(
            tenant_id=self.tenant_id,
            entry_type=CreditEntryType.ROLLBACK,
            credits_delta=credits,
            capability_code=capability_code,
            correlation_id=correlation_id,
        )
        self._entries.append(entry)
        return entry


class PublicTryOnAntiAbuseGate:
    """Controla los límites estrictos de pruebas gratuitas en el portal público (2 anon + 3 OTP)."""

    def __init__(self):
        # identifier -> trial_count
        self._trials: Dict[str, int] = {}

    def record_anonymous_trial(self, turnstile_token: str) -> int:
        current = self._trials.get(turnstile_token, 0)
        if current >= MAX_ANONYMOUS_TRYONS:
            raise AntiAbuseLimitReachedError(
                "Has alcanzado el límite de 2 pruebas virtuales anónimas. Ingresa tu número de WhatsApp para desbloquear 3 pruebas adicionales.",
            )
        self._trials[turnstile_token] = current + 1
        return self._trials[turnstile_token]

    def record_otp_trial(self, phone_e164: str) -> int:
        current = self._trials.get(phone_e164, 0)
        if current >= MAX_OTP_EXTRA_TRYONS:
            raise AntiAbuseLimitReachedError(
                "Has alcanzado el límite máximo de pruebas virtuales para este número. Agenda tu cita en el salón para vivir la experiencia completa.",
            )
        self._trials[phone_e164] = current + 1
        return self._trials[phone_e164]
