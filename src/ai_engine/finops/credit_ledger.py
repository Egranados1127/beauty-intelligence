"""Libro Mayor de Créditos de IA (Double-Entry Ledger) y Control Anti-Abuso FinOps.
Fuente Única de Verdad: SPEC.md (REQ-10, TASK-29, CONTRATOS/ai/plan_quotas_finops.json).
Invariante: Doble entrada (HOLD/COMMIT/ROLLBACK). Cuotas 25/100/220/450. Hard-cap público 2 anon + 3 OTP.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from src.shared_kernel.domain.exceptions import ProblemDetails

PLAN_MONTHLY_CREDITS: Dict[str, int] = {
    "STARTER_SOLO": 25,
    "BOUTIQUE_PRO": 100,
    "ESTUDIO_CRECIMIENTO": 220,
    "MULTISEDE": 450,
}

MAX_USER_HD_PER_15_DAYS = 3
HD_QUOTA_WINDOW_DAYS = 15
# Compatibilidad nominal con referencias históricas
MAX_ANONYMOUS_TRYONS = MAX_USER_HD_PER_15_DAYS
MAX_OTP_EXTRA_TRYONS = MAX_USER_HD_PER_15_DAYS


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
    """Controla el límite estricto FinOps: máximo 3 generaciones IA por usuario cada 15 días."""

    def __init__(self, backing_store: Optional[Dict[str, List[float]]] = None):
        # identifier -> lista de epoch timestamps UTC dentro de los últimos 15 días
        self._window_hits: Dict[str, List[float]] = backing_store if backing_store is not None else {}

    def _prune(self, identifier: str, now_ts: Optional[float] = None) -> List[float]:
        now_val = now_ts if now_ts is not None else datetime.now(timezone.utc).timestamp()
        cutoff = now_val - (HD_QUOTA_WINDOW_DAYS * 86400)
        kept = [float(ts) for ts in self._window_hits.get(identifier, []) if float(ts) >= cutoff]
        if kept:
            self._window_hits[identifier] = kept
        else:
            self._window_hits.pop(identifier, None)
        return kept

    def get_quota_status(self, identifier: str, now_ts: Optional[float] = None) -> Dict[str, Any]:
        hits = self._prune(identifier, now_ts)
        used = len(hits)
        remaining = max(0, MAX_USER_HD_PER_15_DAYS - used)
        next_reset_at: Optional[str] = None
        if hits and used >= MAX_USER_HD_PER_15_DAYS:
            oldest = min(hits)
            reset_dt = datetime.fromtimestamp(oldest, tz=timezone.utc) + timedelta(days=HD_QUOTA_WINDOW_DAYS)
            next_reset_at = reset_dt.isoformat()
        return {
            "limit": MAX_USER_HD_PER_15_DAYS,
            "used": used,
            "remaining": remaining,
            "window_days": HD_QUOTA_WINDOW_DAYS,
            "next_reset_at": next_reset_at,
        }

    def record_user_trial(self, identifier: str, now_ts: Optional[float] = None) -> int:
        now_val = now_ts if now_ts is not None else datetime.now(timezone.utc).timestamp()
        hits = self._prune(identifier, now_val)
        if len(hits) >= MAX_USER_HD_PER_15_DAYS:
            raise AntiAbuseLimitReachedError(
                "Alcanzaste tu límite de 3 diseños con IA cada 15 días. Se renovará automáticamente al cumplir 15 días o puedes agendar tu cita directa en el salón.",
            )
        hits.append(now_val)
        self._window_hits[identifier] = hits
        return len(hits)

    def rollback_last_trial(self, identifier: str) -> None:
        hits = self._window_hits.get(identifier)
        if hits:
            hits.pop()
            if not hits:
                self._window_hits.pop(identifier, None)

    def record_anonymous_trial(self, turnstile_token: str, now_ts: Optional[float] = None) -> int:
        return self.record_user_trial(turnstile_token, now_ts=now_ts)

    def record_otp_trial(self, phone_e164: str, now_ts: Optional[float] = None) -> int:
        return self.record_user_trial(phone_e164, now_ts=now_ts)
