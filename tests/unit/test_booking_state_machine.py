"""Pruebas Unitarias para Máquina de Estados de Citas (TASK-11, TASK-14 / OPS-MVP-03 / DEC-OPS-01).
"""
from datetime import datetime, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo
import pytest

from src.booking_ops.domain.models import Appointment, AppointmentStatus
from src.booking_ops.domain.state_machine import AppointmentStateMachine, InvalidStateTransitionError
from src.shared_kernel.domain.calendar import COLOMBIA_TZ


def test_appointment_state_machine_valid_lifecycle():
    app = Appointment(id=uuid4(), status=AppointmentStatus.DRAFT)

    # DRAFT -> PENDING_TECH_VALIDATION
    AppointmentStateMachine.transition(app, AppointmentStatus.PENDING_TECH_VALIDATION)
    assert app.status == AppointmentStatus.PENDING_TECH_VALIDATION
    assert app.validation_expires_at is not None

    # PENDING_TECH_VALIDATION -> HOLD_PENDING_PAYMENT
    AppointmentStateMachine.transition(app, AppointmentStatus.HOLD_PENDING_PAYMENT)
    assert app.status == AppointmentStatus.HOLD_PENDING_PAYMENT
    assert app.hold_expires_at is not None

    # HOLD_PENDING_PAYMENT -> CONFIRMED
    AppointmentStateMachine.transition(app, AppointmentStatus.CONFIRMED)
    assert app.status == AppointmentStatus.CONFIRMED

    # CONFIRMED -> CHECKED_IN
    AppointmentStateMachine.transition(app, AppointmentStatus.CHECKED_IN)
    assert app.status == AppointmentStatus.CHECKED_IN
    assert app.checked_in_at is not None

    # CHECKED_IN -> IN_PROGRESS
    AppointmentStateMachine.transition(app, AppointmentStatus.IN_PROGRESS)
    assert app.status == AppointmentStatus.IN_PROGRESS

    # IN_PROGRESS -> COMPLETED
    AppointmentStateMachine.transition(app, AppointmentStatus.COMPLETED)
    assert app.status == AppointmentStatus.COMPLETED


def test_appointment_state_machine_invalid_transition_rejected():
    app = Appointment(id=uuid4(), status=AppointmentStatus.COMPLETED)
    # Intento de reabrir cita COMPLETED -> DRAFT debe ser rechazado
    with pytest.raises(InvalidStateTransitionError) as exc_info:
        AppointmentStateMachine.transition(app, AppointmentStatus.DRAFT)
    assert "No se permite transicionar" in exc_info.value.detail


def test_dynamic_hold_expiration_weekday_vs_weekend():
    # Jueves (día normal) -> TTL 30 minutos
    thursday = datetime(2026, 7, 16, 14, 0, tzinfo=COLOMBIA_TZ)
    exp_thu = AppointmentStateMachine.calculate_hold_expiration(thursday)
    diff_thu = (exp_thu - thursday).total_seconds() / 60
    assert diff_thu == 30

    # Sábado (día pico) -> TTL 15 minutos
    saturday = datetime(2026, 7, 18, 14, 0, tzinfo=COLOMBIA_TZ)
    exp_sat = AppointmentStateMachine.calculate_hold_expiration(saturday)
    diff_sat = (exp_sat - saturday).total_seconds() / 60
    assert diff_sat == 15
