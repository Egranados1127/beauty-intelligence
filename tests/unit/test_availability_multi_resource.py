"""Pruebas Unitarias para Disponibilidad Multi-Recurso y Factor alpha_p (TASK-12 / OPS-MVP-01 / OPS-MVP-09 / OPS-MVP-10).
"""
from datetime import datetime, timedelta, timezone, time
from uuid import uuid4
import pytest

from src.booking_ops.domain.availability import MultiResourceAvailabilitySolver, ProfessionalProfile
from src.booking_ops.domain.models import AppointmentStageAllocation, ResourceStation, StageType, TimeSlot


def test_alpha_p_scales_work_time_but_preserves_processing_and_cleanup():
    """Invariante OPS-MVP-09: alpha_p escala WORK/FINISH pero NUNCA PROCESSING_GAP_TIME ni CLEANUP_BUFFER."""
    # Profesional senior: 20% más rápido (alpha_p = 0.8)
    pro = ProfessionalProfile(id=uuid4(), display_name="Mariana Senior", skills={"nail_acrylic"}, alpha_p=0.8)

    # 1. WORK_TIME: 60 min * 0.8 = 48 min
    eff_work = pro.calculate_stage_duration(60, StageType.WORK_TIME)
    assert eff_work == 48

    # 2. PROCESSING_GAP_TIME: 30 min inmutable
    eff_gap = pro.calculate_stage_duration(30, StageType.PROCESSING_GAP_TIME)
    assert eff_gap == 30

    # 3. CLEANUP_BUFFER: 10 min inmutable
    eff_cleanup = pro.calculate_stage_duration(10, StageType.CLEANUP_BUFFER)
    assert eff_cleanup == 10


def test_multi_resource_conflict_detection():
    branch_id = uuid4()
    pro_id = uuid4()
    station_id = uuid4()

    pro = ProfessionalProfile(
        id=pro_id,
        display_name="Carlos Barber",
        skills={"barber_cut"},
        alpha_p=1.0,
        shift_start=time(8, 0),
        shift_end=time(18, 0),
    )
    station = ResourceStation(id=station_id, branch_id=branch_id, resource_type="BARBER_CHAIR", label="Silla 1")

    # Cita existente de 10:00 a 11:00
    base_dt = datetime(2026, 7, 16, 10, 0, tzinfo=timezone.utc)
    busy_slot = TimeSlot(base_dt, base_dt + timedelta(minutes=60))
    existing_alloc = AppointmentStageAllocation(
        branch_id=branch_id,
        professional_id=pro_id,
        resource_station_id=station_id,
        time_slot=busy_slot,
        is_active_lock=True,
    )

    solver = MultiResourceAvailabilitySolver(
        existing_allocations=[existing_alloc],
        resource_stations=[station],
        professionals=[pro],
    )

    # Slot que se traslapa con la cita ocupada (10:30 a 11:15) -> No disponible
    overlap_slot = TimeSlot(base_dt + timedelta(minutes=30), base_dt + timedelta(minutes=75))
    assert solver.is_slot_available_for_pro(pro_id, overlap_slot) is False

    # Slot libre (11:00 a 12:00) -> Disponible
    free_slot = TimeSlot(base_dt + timedelta(minutes=60), base_dt + timedelta(minutes=120))
    assert solver.is_slot_available_for_pro(pro_id, free_slot) is True
