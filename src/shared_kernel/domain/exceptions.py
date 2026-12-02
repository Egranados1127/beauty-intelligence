"""Excepciones de Dominio y Estructuras RFC 9457 Problem Details.
Fuente Única de Verdad: SPEC.md (SEC-MVP-01, SEC-MVP-08, OPS-MVP-03).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ProblemDetails(Exception):
    """Representación RFC 9457 Problem Details para errores de API y Dominio."""
    title: str
    status: int
    detail: str
    type_uri: str = "urn:problem:general-error"
    instance: Optional[str] = None
    invalid_params: List[Dict[str, Any]] = field(default_factory=list)
    extensions: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        doc: Dict[str, Any] = {
            "type": self.type_uri,
            "title": self.title,
            "status": self.status,
            "detail": self.detail,
        }
        if self.instance:
            doc["instance"] = self.instance
        if self.invalid_params:
            doc["invalid_params"] = self.invalid_params
        for k, v in self.extensions.items():
            doc[k] = v
        return doc

    def __str__(self) -> str:
        return f"[{self.status}] {self.title}: {self.detail}"


class CrossTenantAccessError(ProblemDetails):
    """VETO-01 / SEC-MVP-01: Ante intento de acceso o fuga cross-tenant, retornar 404 Not Found.
    Previene enumeración de recursos entre empresas competidoras.
    """
    def __init__(self, resource_type: str = "Resource", resource_id: Optional[str] = None) -> None:
        detail = f"El recurso solicitado '{resource_type}' no fue encontrado."
        if resource_id:
            detail = f"{resource_type} con id '{resource_id}' no fue encontrado."
        super().__init__(
            title="Recurso No Encontrado",
            status=404,
            detail=detail,
            type_uri="urn:problem:not-found",
        )


class DLPViolationError(ProblemDetails):
    """VETO-06 / SEC-MVP-08: Violación del filtro DLP cosmético en Skin Studio.
    Retorna 422 Unprocessable Entity ante menciones de términos médicos/invasivos no permitidos.
    """
    def __init__(self, detected_terms: List[str], field_name: str = "description") -> None:
        super().__init__(
            title="Término Clínico Prohibido Detectado (DLP Skin Studio)",
            status=422,
            detail=f"Se detectaron términos médicos/invasivos no autorizados para estética cosmética (CIIU 9602 / Res. 2827): {', '.join(detected_terms)}.",
            type_uri="urn:problem:dlp-violation",
            invalid_params=[{"field": field_name, "reason": f"Términos no permitidos: {detected_terms}"}],
            extensions={"code": "SEC-MVP-08", "detected_terms": detected_terms},
        )


class ConcurrencyConflictError(ProblemDetails):
    """OPS-MVP-03: Conflicto de concurrencia en asignación de recursos o profesionales (GIST exclusion)."""
    def __init__(self, detail: str, resource_station_id: Optional[str] = None) -> None:
        super().__init__(
            title="Conflicto de Disponibilidad en Agenda",
            status=409,
            detail=detail,
            type_uri="urn:problem:concurrency-conflict",
            extensions={"code": "OPS-MVP-03", "resource_station_id": resource_station_id},
        )


class BiosecurityValidationError(ProblemDetails):
    """OPS-MVP-07: Violación de tiempo mínimo de desinfección/limpieza entre citas (Res. 2827/2006)."""
    def __init__(self, vertical_code: str, required_min: int, actual_min: int) -> None:
        super().__init__(
            title="Incumplimiento de Buffer de Bioseguridad",
            status=422,
            detail=f"La vertical '{vertical_code}' exige un tiempo de limpieza/desinfección mínimo de {required_min} minutos. Recibido: {actual_min} min.",
            type_uri="urn:problem:biosecurity-violation",
            extensions={"code": "OPS-MVP-07", "vertical_code": vertical_code, "required_min": required_min},
        )


class Ley2300ComplianceError(ProblemDetails):
    """SEC-MVP-07: Intento de contacto o cobranza en horario no hábil según Ley 2300 de 2023."""
    def __init__(self, detail: str, attempt_timestamp: str) -> None:
        super().__init__(
            title="Horario de Contacto No Hábil (Ley 2300 de 2023)",
            status=403,
            detail=detail,
            type_uri="urn:problem:ley2300-violation",
            extensions={"code": "SEC-MVP-07", "attempt_timestamp": attempt_timestamp},
        )


class InvalidMoneyError(ProblemDetails):
    """Error al procesar montos o monedas no válidas."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Monto Monetario Inválido",
            status=400,
            detail=detail,
            type_uri="urn:problem:invalid-money",
        )


class AuthenticationError(ProblemDetails):
    """Error de autenticación o token JWT inválido (OAuth 2.1 RFC 6749 / 9457)."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Error de Autenticación",
            status=401,
            detail=detail,
            type_uri="urn:problem:unauthorized",
        )


class SecurityAuditError(ProblemDetails):
    """Error de seguridad, veto de arquitectura o violación de auditoría inmutable WORM."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Violación de Seguridad o Auditoría",
            status=403,
            detail=detail,
            type_uri="urn:problem:security-audit-violation",
        )


class ValidationError(ProblemDetails):
    """Error de validación de reglas de negocio o Poka-Yoke antifraude."""
    def __init__(self, detail: str) -> None:
        super().__init__(
            title="Error de Validación de Regla de Negocio",
            status=422,
            detail=detail,
            type_uri="urn:problem:validation-error",
        )
