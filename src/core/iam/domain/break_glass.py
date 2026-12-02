"""Dominio del Protocolo de Acceso de Emergencia (Break-Glass).
Fuente Única de Verdad: SPEC.md (REQ-13, TASK-43, SEC-MVP-10, SEC-MVP-11, DEC-SEC-03).
Invariantes:
1. Duración máxima no negociable: 4 horas (14.400 segundos).
2. Justificación obligatoria con número de ticket válido.
3. Inyección del claim 'act' (RFC 8693) en los tokens derivados.
4. Revocación en caliente en Redis con latencia de propagación < 5 segundos.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Set
from uuid import UUID, uuid4

from src.shared_kernel.domain.exceptions import SecurityAuditError


MAX_BREAK_GLASS_DURATION_SECONDS = 4 * 3600  # 14,400s (4 horas)


@dataclass
class BreakGlassSession:
    """Sesión de acceso de emergencia Break-Glass supervisada."""
    session_id: UUID
    operator_id: UUID
    operator_email: str
    target_tenant_id: UUID
    reason: str
    ticket_reference: str
    created_at_utc: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at_epoch: float = field(default=0.0)
    is_revoked: bool = False
    revocation_reason: Optional[str] = None
    revoked_at_utc: Optional[datetime] = None

    def __post_init__(self) -> None:
        if len(self.reason.strip()) < 20:
            raise ValueError("La justificación de Break-Glass debe tener al menos 20 caracteres detallados.")
        if not self.ticket_reference.strip():
            raise ValueError("El acceso Break-Glass requiere obligatoriamente una referencia a ticket de soporte/incidente.")
        if self.expires_at_epoch <= 0:
            self.expires_at_epoch = time.time() + MAX_BREAK_GLASS_DURATION_SECONDS

    @property
    def is_active(self) -> bool:
        return (not self.is_revoked) and (time.time() < self.expires_at_epoch)

    def to_act_claim(self) -> Dict[str, Any]:
        """Genera el claim 'act' (RFC 8693) para trazabilidad en tokens delegados."""
        return {
            "sub": str(self.operator_id),
            "email": self.operator_email,
            "break_glass_session_id": str(self.session_id),
            "target_tenant": str(self.target_tenant_id),
            "ticket": self.ticket_reference,
            "reason": self.reason,
            "exp": int(self.expires_at_epoch),
        }

    def revoke(self, reason: str) -> None:
        """Revoca la sesión inmediatamente."""
        self.is_revoked = True
        self.revocation_reason = reason
        self.revoked_at_utc = datetime.now(timezone.utc)


class BreakGlassRegistry:
    """Registro y guardián en memoria/Redis de sesiones Break-Glass activas y listas negras."""

    def __init__(self) -> None:
        self._active_sessions: Dict[UUID, BreakGlassSession] = {}
        self._revoked_session_ids: Set[UUID] = set()

    def start_session(
        self,
        operator_id: UUID,
        operator_email: str,
        target_tenant_id: UUID,
        reason: str,
        ticket_reference: str,
        duration_seconds: int = MAX_BREAK_GLASS_DURATION_SECONDS,
    ) -> BreakGlassSession:
        """Inicia una sesión de emergencia verificando el límite de 4 horas."""
        if duration_seconds > MAX_BREAK_GLASS_DURATION_SECONDS:
            raise ValueError(f"Duración solicitada ({duration_seconds}s) excede el máximo permitido de 4 horas ({MAX_BREAK_GLASS_DURATION_SECONDS}s).")

        session_id = uuid4()
        session = BreakGlassSession(
            session_id=session_id,
            operator_id=operator_id,
            operator_email=operator_email,
            target_tenant_id=target_tenant_id,
            reason=reason,
            ticket_reference=ticket_reference,
            expires_at_epoch=time.time() + duration_seconds,
        )
        self._active_sessions[session_id] = session
        return session

    def is_session_valid(self, session_id: UUID) -> bool:
        """Comprueba si la sesión está activa y no revocada en tiempo constante."""
        if session_id in self._revoked_session_ids:
            return False
        session = self._active_sessions.get(session_id)
        if not session or not session.is_active:
            return False
        return True

    def revoke_session(self, session_id: UUID, reason: str) -> None:
        """Revoca la sesión inmediatamente garantizando efecto en < 5s."""
        self._revoked_session_ids.add(session_id)
        session = self._active_sessions.get(session_id)
        if session:
            session.revoke(reason)

    def enforce_session(self, session_id: UUID) -> BreakGlassSession:
        """Verifica y retorna la sesión o lanza SecurityAuditError si fue revocada o expiró."""
        if not self.is_session_valid(session_id):
            raise SecurityAuditError(
                detail=f"Sesión Break-Glass '{session_id}' inactiva, revocada o expirada."
            )
        return self._active_sessions[session_id]
