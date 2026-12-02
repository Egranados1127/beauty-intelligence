"""Modelos de Dominio de Reservas (booking_ops).
Fuente Única de Verdad: SPEC.md (REQ-05, TASK-11, OPS-MVP-03).
Jerarquía de 4 niveles reconciliada: Appointment -> Item -> Stage -> Allocation (GIST Exclude).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID, uuid4

from src.shared_kernel.domain.money import MoneyCOP


class AppointmentStatus(str, Enum):
    DRAFT = "DRAFT"
    PENDING_TECH_VALIDATION = "PENDING_TECH_VALIDATION"
    HOLD_PENDING_PAYMENT = "HOLD_PENDING_PAYMENT"
    CONFIRMED = "CONFIRMED"
    CHECKED_IN = "CHECKED_IN"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    NO_SHOW = "NO_SHOW"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"


class StageType(str, Enum):
    WORK_TIME = "WORK_TIME"
    PROCESSING_GAP_TIME = "PROCESSING_GAP_TIME"
    FINISH_TIME = "FINISH_TIME"
    CLEANUP_BUFFER = "CLEANUP_BUFFER"


@dataclass(frozen=True)
class TimeSlot:
    """Intervalo de tiempo continuo con verificación de traslape."""
    start_time: datetime
    end_time: datetime

    def __post_init__(self) -> None:
        if self.start_time >= self.end_time:
            raise ValueError(f"start_time ({self.start_time}) debe ser estrictamente anterior a end_time ({self.end_time}).")

    @property
    def duration_min(self) -> int:
        return int((self.end_time - self.start_time).total_seconds() // 60)

    def overlaps(self, other: "TimeSlot") -> bool:
        """Determina si dos slots de tiempo se intersecan (análogo al operador && de PostgreSQL)."""
        return max(self.start_time, other.start_time) < min(self.end_time, other.end_time)


@dataclass
class ResourceStation:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    branch_id: UUID = field(default_factory=uuid4)
    resource_type: str = "NAIL_DESK"  # NAIL_DESK, SHAMPOO_BOWL, HAIR_STATION, BARBER_CHAIR, FACIAL_BED, LASH_BED
    label: str = ""
    is_active: bool = True


@dataclass
class AppointmentStageAllocation:
    """Asignación atómica de profesional y/o estación física protegida por EXCLUDE USING gist."""
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    appointment_stage_id: UUID = field(default_factory=uuid4)
    branch_id: UUID = field(default_factory=uuid4)
    time_slot: TimeSlot = field(default_factory=lambda: TimeSlot(datetime.now(timezone.utc), datetime.now(timezone.utc)))
    professional_id: Optional[UUID] = None
    resource_station_id: Optional[UUID] = None
    is_active_lock: bool = True

    def __post_init__(self) -> None:
        if self.professional_id is None and self.resource_station_id is None:
            raise ValueError("Allocation requiere al menos un professional_id o un resource_station_id.")


@dataclass
class AppointmentStage:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    appointment_item_id: UUID = field(default_factory=uuid4)
    stage_code: str = ""
    stage_type: StageType = StageType.WORK_TIME
    requires_pro_active: bool = True
    time_slot: TimeSlot = field(default_factory=lambda: TimeSlot(datetime.now(timezone.utc), datetime.now(timezone.utc)))
    allocations: List[AppointmentStageAllocation] = field(default_factory=list)


@dataclass
class AppointmentItem:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    appointment_id: UUID = field(default_factory=uuid4)
    service_definition_id: UUID = field(default_factory=uuid4)
    vertical_code: str = "NAIL_STUDIO"
    net_amount_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    tip_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    stages: List[AppointmentStage] = field(default_factory=list)


@dataclass
class Appointment:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    branch_id: UUID = field(default_factory=uuid4)
    client_id: UUID = field(default_factory=uuid4)
    status: AppointmentStatus = AppointmentStatus.DRAFT
    total_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    deposit_required_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    hold_expires_at: Optional[datetime] = None
    validation_expires_at: Optional[datetime] = None
    checked_in_at: Optional[datetime] = None
    items: List[AppointmentItem] = field(default_factory=list)
    version: int = 1
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
