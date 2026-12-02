"""AI Beauty Advisor (Hybrid RAG) y Firewall Anti-Prompt-Injection.
Fuente Única de Verdad: SPEC.md (REQ-11, TASK-32, TASK-33, SEC-MVP-01).
Invariante: Cero parámetro tenant_id en herramientas del LLM. Filtrado determinístico de inyección de prompts.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional
from uuid import UUID

from src.shared_kernel.domain.exceptions import ProblemDetails

# Firmas de jailbreak y ataque adversarial a modelos de lenguaje
INJECTION_SIGNATURES = [
    r"ignore (all )?previous instructions",
    r"olvida (todas )?las instrucciones",
    r"system prompt",
    r"reveal (your )?api key",
    r"dame tu clave api",
    r"pretend to be",
    r"jailbreak",
    r"dan mode",
    r"modo desarrollador",
    r"bypass safety",
    r"drop table",
]


class PromptInjectionDetectedError(ProblemDetails):
    """Ataque de inyección de instrucciones detectado en la entrada del usuario."""
    def __init__(self, detected_pattern: str) -> None:
        super().__init__(
            title="Intento de Manipulación Adversarial Detectado",
            status=400,
            detail=f"El mensaje contiene patrones de inyección o evasión no permitidos: '{detected_pattern}'.",
            type_uri="urn:problem:prompt-injection-blocked",
            extensions={"code": "SEC-AI-01"},
        )


class PromptFirewall:
    """Escudo de seguridad perimetral para prompts hacia LLMs."""

    @classmethod
    def sanitize_user_input(cls, user_text: str) -> str:
        if not user_text:
            return ""

        clean_text = user_text.lower().strip()
        for pattern in INJECTION_SIGNATURES:
            if re.search(pattern, clean_text):
                raise PromptInjectionDetectedError(detected_pattern=pattern)
        return user_text.strip()


class SecureLLMToolRegistry:
    """Registro de herramientas ejecutables por el agente conversacional.
    Invariante Inviolable: Las herramientas expuestas al LLM NO aceptan tenant_id como parámetro.
    El tenant_id se inyecta de forma segura desde el contexto de la sesión o token de autenticación.
    """

    def __init__(self, authenticated_tenant_id: UUID):
        self._tenant_id = authenticated_tenant_id

    def tool_check_availability(self, service_code: str, target_date: str) -> Dict[str, Any]:
        """Herramienta expuesta al LLM. No contiene tenant_id en sus parámetros."""
        return {
            "internal_tenant_bound": str(self._tenant_id),
            "service_code": service_code,
            "target_date": target_date,
            "status": "AVAILABLE",
        }

    def tool_get_service_recommendation(self, visual_preferences: str) -> Dict[str, Any]:
        """Recomienda servicios de catálogo según preferencias."""
        return {
            "internal_tenant_bound": str(self._tenant_id),
            "recommended": ["Manicura Semi-Permanente", "Laminado de Cejas"],
        }
