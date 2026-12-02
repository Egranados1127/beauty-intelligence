"""Motor de Disponibilidad Multi-Recurso y Factor de Velocidad Profesional (alpha_p).
Fuente Única de Verdad: SPEC.md (REQ-05, TASK-12, TASK-15, OPS-MVP-01, OPS-MVP-09, OPS-MVP-10).
Invariante: alpha_p escala WORK_TIME y FINISH_TIME pero NUNCA altera PROCESSING_GAP_TIME ni CLEANUP_BUFFER.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, time
from typing import Dict, List, Optional, Set
from uuid import UUID

from src.booking_ops.domain.models import AppointmentStageAllocation, ResourceStation, StageType, TimeSlot


@dataclass
class ProfessionalProfile:
    id: UUID
    display_name: str
    skills: Set[str]
    alpha_p: float = 1.0  # Factor de velocidad: 0.8 = 20% más rápido; 1.2 = 20% más lento
    shift_start: time = time(8, 0)
    shift_end: time = time(18, 0)

    def calculate_stage_duration(self, base_duration_min: int, stage_type: StageType) -> int:
        """Aplica alpha_p respetando el invariante OPS-MVP-09.
        - WORK_TIME y FINISH_TIME: escalados por alpha_p (mínimo 5 min).
        - PROCESSING_GAP_TIME y CLEANUP_BUFFER: INMUTABLES (tiempo químico y bioseguridad fijos).
        """
        if stage_type in (StageType.PROCESSING_GAP_TIME, StageType.CLEANUP_BUFFER):
            return base_duration_min

        # Escalar trabajo activo
        scaled = max(5, int(round(base_duration_min * self.alpha_p)))
        return scaled


class MultiResourceAvailabilitySolver:
    """Calcula disponibilidad cruzada en tiempo real verificando profesional + estación física."""

    def __init__(
        self,
        existing_allocations: List[AppointmentStageAllocation],
        resource_stations: List[ResourceStation],
        professionals: List[ProfessionalProfile],
    ) -> None:
        self.allocations = existing_allocations
        self.stations = {s.id: s for s in resource_stations if s.is_active}
        self.professionals = {p.id: p for p in professionals}

    def is_slot_available_for_pro(self, pro_id: UUID, slot: TimeSlot) -> bool:
        pro = self.professionals.get(pro_id)
        if not pro:
            return False

        # Verificar turno laboral
        slot_start_time = slot.start_time.time()
        slot_end_time = slot.end_time.time()
        if slot_start_time < pro.shift_start or slot_end_time > pro.shift_end:
            return False

        # Verificar traslapes con asignaciones activas (emulación GIST)
        for alloc in self.allocations:
            if not alloc.is_active_lock:
                continue
            if alloc.professional_id == pro_id and alloc.time_slot.overlaps(slot):
                return False
        return True

    def find_available_station(self, resource_type: str, slot: TimeSlot) -> Optional[ResourceStation]:
        """Encuentra la primera estación física libre del tipo requerido para el slot especificado."""
        matching_stations = [s for s in self.stations.values() if s.resource_type == resource_type]

        for station in matching_stations:
            has_conflict = False
            for alloc in self.allocations:
                if not alloc.is_active_lock:
                    continue
                if alloc.resource_station_id == station.id and alloc.time_slot.overlaps(slot):
                    has_conflict = True
                    break
            if not has_conflict:
                return station
        return None

    def find_available_slots_for_service(
        self,
        service_stages: List[tuple[str, StageType, int, Optional[str]]],  # (code, type, base_dur, req_resource)
        pro_id: UUID,
        target_date_start: datetime,
        target_date_end: datetime,
        slot_step_min: int = 15,
    ) -> List[datetime]:
        """Encuentra slots de inicio disponibles para una secuencia de etapas de servicio."""
        pro = self.professionals.get(pro_id)
        if not pro:
            return []

        available_starts: List[datetime] = []
        current_cursor = target_date_start

        while current_cursor < target_date_end:
            # Evaluar si la secuencia completa de etapas cabe a partir de current_cursor
            stage_cursor = current_cursor
            all_stages_fit = True

            for code, s_type, base_dur, req_resource in service_stages:
                eff_dur = pro.calculate_stage_duration(base_dur, s_type)
                slot = TimeSlot(stage_cursor, stage_cursor + timedelta(minutes=eff_dur))

                # 1. Si requiere profesional activo, verificar pro
                if s_type != StageType.PROCESSING_GAP_TIME:
                    if not self.is_slot_available_for_pro(pro_id, slot):
                        all_stages_fit = False
                        break

                # 2. Si requiere estación física, verificar estación
                if req_resource:
                    station = self.find_available_station(req_resource, slot)
                    if not station:
                        all_stages_fit = False
                        break

                stage_cursor = slot.end_time

            if all_stages_fit:
                available_starts.append(current_cursor)

            current_cursor += timedelta(minutes=slot_step_min)

        return available_starts
