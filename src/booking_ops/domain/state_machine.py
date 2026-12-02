"""Máquina de Estados de Citas y Gestión de Ciclo de Vida (AppointmentStateMachine).
Fuente Única de Verdad: SPEC.md (REQ-05, TASK-14, OPS-MVP-03, DEC-OPS-01).
Invariante: Transiciones determinísticas y cálculo dinámico de TTLs de HOLD (30m normal / 15m vie-sáb).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Set
from zoneinfo import ZoneInfo

from src.booking_ops.domain.models import Appointment, AppointmentStatus
from src.shared_kernel.domain.calendar import COLOMBIA_TZ
from src.shared_kernel.domain.exceptions import ProblemDetails


class InvalidStateTransitionError(ProblemDetails):
    """Error al intentar una transición no permitida en la máquina de estados de citas."""
    def __init__(self, from_status: str, to_status: str, detail: str) -> None:
        super().__init__(
            title="Transición de Estado Inválida",
            status=422,
            detail=detail,
            type_uri="urn:problem:invalid-state-transition",
            extensions={"from_status": from_status, "to_status": to_status},
        )


class AppointmentStateMachine:
    """Gobierna las transiciones válidas de estado en la cita."""

    VALID_TRANSITIONS: Dict[AppointmentStatus, Set[AppointmentStatus]] = {
        AppointmentStatus.DRAFT: {
            AppointmentStatus.PENDING_TECH_VALIDATION,
            AppointmentStatus.HOLD_PENDING_PAYMENT,
            AppointmentStatus.CONFIRMED,
            AppointmentStatus.CANCELLED,
        },
        AppointmentStatus.PENDING_TECH_VALIDATION: {
            AppointmentStatus.HOLD_PENDING_PAYMENT,
            AppointmentStatus.CONFIRMED,
            AppointmentStatus.CANCELLED,
            AppointmentStatus.EXPIRED,
        },
        AppointmentStatus.HOLD_PENDING_PAYMENT: {
            AppointmentStatus.CONFIRMED,
            AppointmentStatus.EXPIRED,
            AppointmentStatus.CANCELLED,
        },
        AppointmentStatus.CONFIRMED: {
            AppointmentStatus.CHECKED_IN,
            AppointmentStatus.NO_SHOW,
            AppointmentStatus.CANCELLED,
        },
        AppointmentStatus.CHECKED_IN: {
            AppointmentStatus.IN_PROGRESS,
            AppointmentStatus.CANCELLED,
        },
        AppointmentStatus.IN_PROGRESS: {
            AppointmentStatus.COMPLETED,
        },
        AppointmentStatus.COMPLETED: set(),  # Terminal inmutable
        AppointmentStatus.NO_SHOW: set(),    # Terminal
        AppointmentStatus.CANCELLED: set(),  # Terminal
        AppointmentStatus.EXPIRED: set(),    # Terminal
    }

    @classmethod
    def calculate_hold_expiration(cls, reference_time: Optional[datetime] = None) -> datetime:
        """Calcula el tiempo de expiración del HOLD según el día de la semana.
        - Lunes a Jueves: 30 minutos.
        - Viernes y Sábados (Días pico de alta demanda): 15 minutos.
        - Domingos: 30 minutos.
        """
        ref = reference_time or datetime.now(timezone.utc)
        col_ref = ref.astimezone(COLOMBIA_TZ)
        weekday = col_ref.weekday()  # 4=Viernes, 5=Sábado

        ttl_minutes = 15 if weekday in (4, 5) else 30
        return ref + timedelta(minutes=ttl_minutes)

    @classmethod
    def calculate_validation_expiration(cls, reference_time: Optional[datetime] = None, hours: int = 4) -> datetime:
        """Calcula la expiración para PENDING_TECH_VALIDATION (por defecto 4 horas)."""
        ref = reference_time or datetime.now(timezone.utc)
        return ref + timedelta(hours=hours)

    @classmethod
    def transition(cls, appointment: Appointment, target_status: AppointmentStatus, current_time: Optional[datetime] = None) -> Appointment:
        now = current_time or datetime.now(timezone.utc)
        current = appointment.status
        allowed = cls.VALID_TRANSITIONS.get(current, set())

        if target_status not in allowed:
            raise InvalidStateTransitionError(
                from_status=current.value,
                to_status=target_status.value,
                detail=f"No se permite transicionar la cita desde '{current.value}' hacia '{target_status.value}'. Transiciones válidas: {[s.value for s in allowed]}.",
            )

        # Reglas de transición específicas
        if target_status == AppointmentStatus.HOLD_PENDING_PAYMENT:
            appointment.hold_expires_at = cls.calculate_hold_expiration(now)

        elif target_status == AppointmentStatus.PENDING_TECH_VALIDATION:
            appointment.validation_expires_at = cls.calculate_validation_expiration(now)

        elif target_status == AppointmentStatus.CHECKED_IN:
            appointment.checked_in_at = now

        appointment.status = target_status
        appointment.version += 1
        return appointment
