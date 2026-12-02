"""Servicio de Activación de Verticales por Sucursal y Gestión de Olas Comerciales.
Fuente Única de Verdad: SPEC.md (REQ-03, TASK-07, Sección 2 y 18 del Documento Maestro).
Invariante: OLA_1_MVP activa por defecto; OLA_2 y OLA_3 condicionadas a flags y requisitos legales.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from uuid import UUID

from src.shared_kernel.domain.exceptions import ProblemDetails
from src.verticals.domain.registry import VerticalRegistry, get_vertical_registry


class VerticalActivationError(ProblemDetails):
    """Error al intentar activar una vertical no permitida o no disponible."""
    def __init__(self, detail: str, vertical_code: str) -> None:
        super().__init__(
            title="Activación de Vertical No Permitida",
            status=400,
            detail=detail,
            type_uri="urn:problem:vertical-activation-error",
            extensions={"vertical_code": vertical_code},
        )


@dataclass
class BranchVerticalActivation:
    tenant_id: UUID
    branch_id: UUID
    vertical_code: str
    is_active: bool = True
    non_medical_disclaimer_accepted: bool = False
    custom_cleanup_buffer_min: Optional[int] = None


class VerticalActivationService:
    """Gestiona la activación de especialidades por sucursal con validación de Olas y requisitos legales."""

    def __init__(
        self,
        registry: Optional[VerticalRegistry] = None,
        feature_ola_2: bool = False,
        feature_ola_3: bool = False,
    ) -> None:
        self.registry = registry or get_vertical_registry()
        self.feature_ola_2 = feature_ola_2
        self.feature_ola_3 = feature_ola_3
        # Repositorio en memoria para activaciones
        self._activations: Dict[tuple[str, str, str], BranchVerticalActivation] = {}

    def is_vertical_available(self, vertical_code: str) -> bool:
        manifest = self.registry.get(vertical_code)
        if manifest is None:
            return False
        if manifest.rollout_wave == "OLA_1_MVP":
            return True
        if manifest.rollout_wave == "OLA_2_FLAG":
            return self.feature_ola_2
        if manifest.rollout_wave == "OLA_3_FLAG":
            return self.feature_ola_3
        return False

    def activate_vertical(
        self,
        tenant_id: UUID,
        branch_id: UUID,
        vertical_code: str,
        accept_skin_disclaimer: bool = False,
        cleanup_buffer_min: Optional[int] = None,
    ) -> BranchVerticalActivation:
        code = vertical_code.upper()
        manifest = self.registry.get_or_raise(code)

        # 1. Validar disponibilidad por Ola Comercial
        if not self.is_vertical_available(code):
            raise VerticalActivationError(
                detail=f"La especialidad '{manifest.display_name}' ({code}) pertenece a la ola '{manifest.rollout_wave}' y aún no está habilitada comercialmente.",
                vertical_code=code,
            )

        # 2. Requisito de Bioseguridad: cleanup_buffer_min >= min_cleanup_buffer_min
        buffer_val = cleanup_buffer_min if cleanup_buffer_min is not None else manifest.min_cleanup_buffer_min
        if manifest.compliance_flags.enforce_cleanup_biosafety and buffer_val < manifest.min_cleanup_buffer_min:
            raise VerticalActivationError(
                detail=f"La vertical '{code}' exige un tiempo de limpieza de al menos {manifest.min_cleanup_buffer_min} min (Res. 2827/2006). Especificado: {buffer_val} min.",
                vertical_code=code,
            )

        # 3. Requisito legal para SKIN_STUDIO: aceptación de descargo no médico (Ley 711 / Res. 2263)
        if manifest.compliance_flags.require_non_medical_disclaimer and not accept_skin_disclaimer:
            raise VerticalActivationError(
                detail=f"Para activar '{code}' es obligatorio aceptar el descargo legal de servicios de estética cosmética no invasiva ni médica (Ley 711 de 2001).",
                vertical_code=code,
            )

        key = (str(tenant_id), str(branch_id), code)
        activation = BranchVerticalActivation(
            tenant_id=tenant_id,
            branch_id=branch_id,
            vertical_code=code,
            is_active=True,
            non_medical_disclaimer_accepted=accept_skin_disclaimer,
            custom_cleanup_buffer_min=buffer_val,
        )
        self._activations[key] = activation
        return activation

    def list_active_verticals_for_branch(self, tenant_id: UUID, branch_id: UUID) -> List[str]:
        prefix = (str(tenant_id), str(branch_id))
        return [
            act.vertical_code
            for key, act in self._activations.items()
            if key[0] == prefix[0] and key[1] == prefix[1] and act.is_active
        ]
