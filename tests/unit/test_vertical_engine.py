"""Pruebas Unitarias para Vertical Engine (TASK-06..09 / test_vertical_manifests / test_extensibility_7th).
Valida: carga de las 6 iniciales, validación de esquemas, reglas DAG, activación por Olas y extensibilidad.
"""
from uuid import uuid4
import pytest

from src.verticals.domain.manifest import VerticalManifest
from src.verticals.domain.registry import VerticalRegistry, get_vertical_registry
from src.verticals.domain.solver import DAGSchedulingConflictError, ScheduledStageRequest, StageAllocationSolver
from src.verticals.services.activation_service import VerticalActivationError, VerticalActivationService


def test_registry_loads_six_official_verticals():
    registry = get_vertical_registry()
    codes = registry.list_codes()
    expected = ["BARBER_STUDIO", "BROW_STUDIO", "HAIR_STUDIO", "LASH_STUDIO", "NAIL_STUDIO", "SKIN_STUDIO"]
    assert codes == expected

    nail = registry.get_or_raise("NAIL_STUDIO")
    assert nail.display_name == "Nail Studio"
    assert nail.rollout_wave == "OLA_1_MVP"
    assert nail.min_cleanup_buffer_min >= 5


def test_dag_precedence_hair_wash_before_nail_prep():
    registry = get_vertical_registry()
    manifests = {m.vertical_code: m for m in registry.list_all()}

    # Caso 1: Orden correcto (Lavado antes de Uñas) -> Pasa
    valid_stages = [
        ScheduledStageRequest(stage_code="HAIR_WASH_STAGE", vertical_code="HAIR_STUDIO", sequence_order=1, duration_min=15),
        ScheduledStageRequest(stage_code="NAIL_PREP_AND_ART", vertical_code="NAIL_STUDIO", sequence_order=2, duration_min=45),
    ]
    StageAllocationSolver.validate_precedence(manifests, valid_stages)

    # Caso 2: Orden invertido (Uñas antes de Lavado) -> Debe fallar por riesgo químico
    invalid_stages = [
        ScheduledStageRequest(stage_code="NAIL_PREP_AND_ART", vertical_code="NAIL_STUDIO", sequence_order=1, duration_min=45),
        ScheduledStageRequest(stage_code="HAIR_WASH_STAGE", vertical_code="HAIR_STUDIO", sequence_order=2, duration_min=15),
    ]
    with pytest.raises(DAGSchedulingConflictError) as exc_info:
        StageAllocationSolver.validate_precedence(manifests, invalid_stages)
    assert "HAIR_WASH_STAGE" in exc_info.value.detail


def test_wave_activations_and_legal_requirements():
    registry = get_vertical_registry()
    # Sin Ola 2 ni Ola 3 habilitadas
    act_service = VerticalActivationService(registry, feature_ola_2=False, feature_ola_3=False)
    tid = uuid4()
    bid = uuid4()

    # 1. Ola 1 (Nail) se activa sin problemas
    nail_act = act_service.activate_vertical(tid, bid, "NAIL_STUDIO")
    assert nail_act.is_active is True

    # 2. Ola 2 (Hair) se bloquea porque el flag está apagado
    with pytest.raises(VerticalActivationError) as exc_hair:
        act_service.activate_vertical(tid, bid, "HAIR_STUDIO")
    assert "OLA_2_FLAG" in exc_hair.value.detail

    # 3. Habilitando Ola 3, Skin exige descargo no médico obligatorio
    act_service_ola3 = VerticalActivationService(registry, feature_ola_2=True, feature_ola_3=True)
    with pytest.raises(VerticalActivationError) as exc_skin:
        act_service_ola3.activate_vertical(tid, bid, "SKIN_STUDIO", accept_skin_disclaimer=False)
    assert "descargo legal" in exc_skin.value.detail

    # Con descargo aceptado, activa correctamente
    skin_act = act_service_ola3.activate_vertical(tid, bid, "SKIN_STUDIO", accept_skin_disclaimer=True)
    assert skin_act.is_active is True


def test_extensibility_seventh_vertical_without_touching_core():
    """Demuestra que el VerticalEngine acepta una 7ma vertical (ej. MASSAGE_STUDIO) sin alterar el núcleo."""
    registry = VerticalRegistry()
    registry.load_defaults_from_dir()
    initial_count = len(registry.list_codes())
    assert initial_count == 6

    # Clonar estructura de un manifiesto existente para simular la 7ma vertical
    nail_manifest = registry.get_or_raise("NAIL_STUDIO")
    raw_copy = dict(nail_manifest.raw_data)
    raw_copy["vertical_code"] = "MASSAGE_STUDIO"
    raw_copy["display_name"] = "Massage & Spa Studio"
    raw_copy["rollout_wave"] = "OLA_2_FLAG"

    seventh_manifest = VerticalManifest.from_dict(raw_copy)
    registry.register(seventh_manifest)

    assert len(registry.list_codes()) == 7
    retrieved = registry.get("MASSAGE_STUDIO")
    assert retrieved is not None
    assert retrieved.display_name == "Massage & Spa Studio"
