"""Resolvedor de Compatibilidad DAG, Asignación de Recursos y Habilidades Profesionales.
Fuente Única de Verdad: SPEC.md (REQ-03, REQ-05, TASK-08, TASK-09, OPS-MVP-02, OPS-MVP-07).
Invariante: Verificación de precedencias DAG, exclusión mutua HARD_MUTEX y buffers de bioseguridad.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Set

from src.shared_kernel.domain.exceptions import ProblemDetails
from src.verticals.domain.manifest import VerticalManifest


class DAGSchedulingConflictError(ProblemDetails):
    """Error cuando un intento de agendamiento viola una regla de precedencia o exclusión mutua."""
    def __init__(self, detail: str, rule_id: Optional[str] = None) -> None:
        super().__init__(
            title="Conflicto de Compatibilidad de Etapas (DAG)",
            status=422,
            detail=detail,
            type_uri="urn:problem:dag-scheduling-conflict",
            extensions={"rule_id": rule_id},
        )


@dataclass
class ScheduledStageRequest:
    stage_code: str
    vertical_code: str
    sequence_order: int
    duration_min: int


class StageAllocationSolver:
    """Valida la coherencia de agendamiento multi-vertical de acuerdo con los manifiestos."""

    @staticmethod
    def validate_precedence(
        manifests: Dict[str, VerticalManifest],
        stages: List[ScheduledStageRequest],
    ) -> None:
        """Verifica que las etapas programadas respeten las reglas de precedencia DAG.
        Ejemplo: HAIR_WASH_STAGE debe ejecutarse antes de NAIL_PREP_AND_ART.
        """
        # Mapear código de etapa a su posición en la secuencia
        order_map: Dict[str, int] = {st.stage_code: st.sequence_order for st in stages}

        for manifest in manifests.values():
            for rule in manifest.compatibility_dag.precedence_rules:
                b_stage = rule.before_stage
                a_stage = rule.after_stage
                # Si ambas etapas están en la solicitud, b_stage DEBE ocurrir antes de a_stage
                if b_stage in order_map and a_stage in order_map:
                    if order_map[b_stage] >= order_map[a_stage]:
                        raise DAGSchedulingConflictError(
                            detail=f"Violación de precedencia biosegura/técnica ({rule.rule_id}): la etapa '{b_stage}' debe ejecutarse estrictamente ANTES de '{a_stage}'.",
                            rule_id=rule.rule_id,
                        )

    @staticmethod
    def validate_hard_mutex(
        manifests: Dict[str, VerticalManifest],
        active_verticals: Set[str],
    ) -> None:
        """Verifica que ninguna de las verticales activas tenga exclusión mutua (HARD_MUTEX) con otra."""
        for v_code in active_verticals:
            manifest = manifests.get(v_code)
            if not manifest:
                continue
            for mutex_target in manifest.compatibility_dag.hard_mutex_with:
                if mutex_target in active_verticals:
                    raise DAGSchedulingConflictError(
                        detail=f"Conflicto de incompatibilidad absoluta (HARD_MUTEX): las especialidades '{v_code}' y '{mutex_target}' no pueden combinarse en la misma sesión.",
                    )

    @staticmethod
    def validate_professional_skills(
        manifest: VerticalManifest,
        professional_skills: Set[str],
    ) -> List[str]:
        """Comprueba si un profesional cuenta con todas las habilidades requeridas por la vertical.
        Retorna las habilidades faltantes (si está vacía, cumple 100%).
        """
        required = set(manifest.required_capabilities)
        missing = required - set(professional_skills)
        return sorted(list(missing))

    @staticmethod
    def validate_station_resources(
        manifest: VerticalManifest,
        available_resources: Set[str],
    ) -> List[str]:
        """Comprueba si la sucursal dispone de los tipos de estaciones requeridos por la vertical."""
        required = set(manifest.required_resources)
        missing = required - set(available_resources)
        return sorted(list(missing))
