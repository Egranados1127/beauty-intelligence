"""Lista de Espera Inteligente Reactiva (Smart Waitlist — OPS-MVP-06 / TASK-18).
Fuente Única de Verdad: SPEC.md (REQ-06, TASK-18, OPS-MVP-06).
Invariante: Máximo 3 notificaciones Utility por cancelación y filtrado estricto por duración factible.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID, uuid4


@dataclass
class WaitlistEntry:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    branch_id: UUID = field(default_factory=uuid4)
    client_id: UUID = field(default_factory=uuid4)
    client_phone_e164: str = ""
    vertical_code: str = "NAIL_STUDIO"
    requested_duration_min: int = 45
    preferred_pro_id: Optional[UUID] = None
    notified_count: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class SmartWaitlistManager:
    """Gestiona el emparejamiento reactivo de cancelaciones con clientes en lista de espera."""

    @classmethod
    def find_eligible_candidates(
        cls,
        entries: List[WaitlistEntry],
        released_gap_min: int,
        branch_id: UUID,
        vertical_code: str,
        max_wave_size: int = 3,
    ) -> List[WaitlistEntry]:
        """Filtra y retorna hasta 3 candidatos cuya duración solicitada quepa en el hueco liberado."""
        candidates = [
            e for e in entries
            if e.branch_id == branch_id
            and e.vertical_code == vertical_code
            and e.requested_duration_min <= released_gap_min
            and e.notified_count < 3
        ]
        # Ordenar por tiempo de registro (FIFO)
        candidates.sort(key=lambda x: x.created_at)
        return candidates[:max_wave_size]
