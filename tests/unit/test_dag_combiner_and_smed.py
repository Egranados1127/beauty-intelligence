"""Pruebas Unitarias para DAG Combiner y Fusión SMED (TASK-13 / OPS-MVP-02).
"""
from src.booking_ops.domain.dag_combiner import CombinedStagePlan, DAGCombiner
from src.booking_ops.domain.models import StageType


def test_smed_washing_stage_fusion():
    """Fusión SMED: si hay múltiples etapas de lavado contiguas, se unifican en 1 sola."""
    stages = [
        CombinedStagePlan("HAIR_WASH_STAGE", "HAIR_STUDIO", StageType.WORK_TIME, 15),
        CombinedStagePlan("HAIR_COLOR_APPLY", "HAIR_STUDIO", StageType.WORK_TIME, 40),
        CombinedStagePlan("HAIR_WASH_STAGE", "HAIR_STUDIO", StageType.WORK_TIME, 15),  # Repetido
        CombinedStagePlan("HAIR_DRYING", "HAIR_STUDIO", StageType.WORK_TIME, 20),
    ]

    optimized = DAGCombiner.optimize_stages({}, stages)
    # Debe haber eliminado el segundo lavado redundante contiguo
    wash_stages = [s for s in optimized if "WASH" in s.stage_code]
    assert len(wash_stages) == 1


def test_lean_score_calculation():
    stages = [
        CombinedStagePlan("HAIR_CUT", "HAIR_STUDIO", StageType.WORK_TIME, 30),        # Valor agregado: 30
        CombinedStagePlan("HAIR_DRY", "HAIR_STUDIO", StageType.FINISH_TIME, 15),      # Valor agregado: 15
        CombinedStagePlan("HAIR_CLEANUP", "HAIR_STUDIO", StageType.CLEANUP_BUFFER, 15), # Buffer no agrega valor: 15
    ]
    # Total = 60 min, Valor Agregado = 45 min -> LeanScore = 75.0%
    score = DAGCombiner.calculate_lean_score(stages)
    assert score == 75.0
