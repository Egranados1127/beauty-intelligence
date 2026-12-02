"""Candado Poka-Yoke de Bioseguridad y Desinfección (Resolución 2827 de 2006).
Fuente Única de Verdad: SPEC.md (REQ-06, TASK-16, OPS-MVP-07).
Invariante: Bloqueo estricto con HTTP 422 si cleanup_buffer_min es menor al mínimo reglamentario en Nail/Lash/Skin/Barber.
"""
from __future__ import annotations

from src.shared_kernel.domain.exceptions import BiosecurityValidationError
from src.verticals.domain.manifest import VerticalManifest


class BiosafetyGate:
    """Valida el cumplimiento mecánico de buffers de bioseguridad y desinfección entre citas."""

    @staticmethod
    def enforce_cleanup_buffer(manifest: VerticalManifest, configured_buffer_min: int) -> None:
        """Verifica que el tiempo de limpieza no sea inferior al mínimo exigido por bioseguridad."""
        if not manifest.compliance_flags.enforce_cleanup_biosafety:
            return

        min_required = manifest.min_cleanup_buffer_min
        if configured_buffer_min < min_required:
            raise BiosecurityValidationError(
                vertical_code=manifest.vertical_code,
                required_min=min_required,
                actual_min=configured_buffer_min,
            )
