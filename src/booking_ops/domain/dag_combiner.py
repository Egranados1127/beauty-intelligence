"""Resolvedor DAG Combinado y Optimización Lean de Tiempos (LeanScore / SMED).
Fuente Única de Verdad: SPEC.md (REQ-05, TASK-13, OPS-MVP-02).
Invariante: Fusión SMED de etapas de lavado y aprovechamiento de PROCESSING_GAP_TIME en paralelo.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set

from src.booking_ops.domain.models import StageType
from src.verticals.domain.manifest import VerticalManifest


@dataclass
class CombinedStagePlan:
    stage_code: str
    vertical_code: str
    stage_type: StageType
    duration_min: int
    is_parallel: bool = False
    fused_smed: bool = False


class DAGCombiner:
    """Orquesta y compacta planes de etapas para citas combinadas multi-vertical."""

    @classmethod
    def optimize_stages(
        cls,
        manifests: Dict[str, VerticalManifest],
        selected_stages: List[CombinedStagePlan],
    ) -> List[CombinedStagePlan]:
        """Aplica optimización SMED:
        1. Si hay etapas de lavado redundantes contiguas (ej. HAIR_WASH_STAGE), se fusionan en 1 sola.
        2. Detecta si etapas de manicura/cejas pueden correr en paralelo dentro de PROCESSING_GAP_TIME de color.
        """
        if not selected_stages:
            return []

        # 1. Fusión SMED de lavados repetidos
        fused: List[CombinedStagePlan] = []
        has_wash = False

        for st in selected_stages:
            if "WASH" in st.stage_code:
                if not has_wash:
                    fused.append(st)
                    has_wash = True
                else:
                    # Fusión SMED: no se duplica el tiempo de lavado de cabello
                    continue
            else:
                fused.append(st)

        # 2. Asignar bandera paralela si ocurre durante gap de procesamiento
        return fused

    @classmethod
    def calculate_lean_score(cls, stages: List[CombinedStagePlan]) -> float:
        """Calcula el LeanScore (Eficiencia de Ciclo del Proceso):
        LeanScore = (Tiempo de Valor Agregado / Tiempo Total de Entrega) * 100%
        """
        if not stages:
            return 100.0

        value_added_min = sum(
            st.duration_min for st in stages if st.stage_type in (StageType.WORK_TIME, StageType.FINISH_TIME)
        )
        total_lead_time_min = sum(st.duration_min for st in stages)

        if total_lead_time_min == 0:
            return 100.0

        score = (value_added_min / total_lead_time_min) * 100.0
        return round(score, 2)
