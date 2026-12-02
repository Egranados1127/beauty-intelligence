"""Pruebas Unitarias para Candado Poka-Yoke de Bioseguridad (TASK-16 / OPS-MVP-07 / Res. 2827/2006).
"""
import pytest

from src.booking_ops.domain.biosafety import BiosafetyGate
from src.shared_kernel.domain.exceptions import BiosecurityValidationError
from src.verticals.domain.registry import get_vertical_registry


def test_biosafety_poka_yoke_blocks_insufficient_cleanup_buffer():
    registry = get_vertical_registry()
    nail_manifest = registry.get_or_raise("NAIL_STUDIO")

    # Mínimo exigido en Nail Studio es >= 5 o 10 minutos
    min_required = nail_manifest.min_cleanup_buffer_min
    assert min_required > 0

    # Intento de configurar buffer 0 (desinfección nula) -> Lanza 422
    with pytest.raises(BiosecurityValidationError) as exc:
        BiosafetyGate.enforce_cleanup_buffer(nail_manifest, configured_buffer_min=0)
    err = exc.value
    assert err.status == 422
    assert "tiempo de limpieza/desinfección mínimo" in err.detail

    # Configuración válida igual o superior al mínimo -> Pasa sin excepción
    BiosafetyGate.enforce_cleanup_buffer(nail_manifest, configured_buffer_min=min_required)
    BiosafetyGate.enforce_cleanup_buffer(nail_manifest, configured_buffer_min=min_required + 5)
