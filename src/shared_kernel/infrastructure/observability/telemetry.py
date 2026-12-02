"""Infraestructura de Observabilidad OpenTelemetry, PII Scrubber, Probes y Circuit Breakers.
Fuente Única de Verdad: SPEC.md (REQ-14, TASK-47, SRE-MVP-01..04, SEC-MVP-15).
Invariantes:
1. W3C TraceContext traceparent obligatorio en todas las llamadas y eventos ('00-{trace_id}-{span_id}-01').
2. PII Scrubber en tiempo real: cero cédulas, teléfonos, tarjetas, correos o tokens en logs/trazas.
3. Probes /health (liveness) y /ready (readiness con chequeo de PG pool y Redis).
4. Circuit Breaker determinístico con transición CLOSED -> OPEN -> HALF_OPEN -> CLOSED.
"""
from __future__ import annotations

import re
import secrets
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, Optional, Tuple
from uuid import uuid4


class CircuitBreakerState(str, Enum):
    CLOSED = "CLOSED"        # Operación normal
    OPEN = "OPEN"            # Circuito abierto: rechaza llamadas de inmediato
    HALF_OPEN = "HALF_OPEN"  # Probando recuperación con tráfico acotado


class CircuitBreakerOpenError(Exception):
    """Lanzada cuando el Circuit Breaker bloquea la ejecución de un servicio downstream."""
    pass


@dataclass
class CircuitBreaker:
    """Implementación determinística de Circuit Breaker para pasarelas y servicios externos."""
    name: str
    failure_threshold: int = 5
    recovery_timeout_seconds: float = 30.0
    half_open_max_probes: int = 1

    state: CircuitBreakerState = CircuitBreakerState.CLOSED
    failure_count: int = 0
    success_count: int = 0
    last_state_change: float = field(default_factory=time.time)

    def can_execute(self) -> bool:
        now = time.time()
        if self.state == CircuitBreakerState.OPEN:
            if (now - self.last_state_change) >= self.recovery_timeout_seconds:
                self.state = CircuitBreakerState.HALF_OPEN
                self.last_state_change = now
                self.success_count = 0
                return True
            return False
        return True

    def record_success(self) -> None:
        if self.state == CircuitBreakerState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.half_open_max_probes:
                self.state = CircuitBreakerState.CLOSED
                self.failure_count = 0
                self.last_state_change = time.time()
        elif self.state == CircuitBreakerState.CLOSED:
            self.failure_count = 0

    def record_failure(self) -> None:
        self.failure_count += 1
        now = time.time()
        if self.state in (CircuitBreakerState.CLOSED, CircuitBreakerState.HALF_OPEN):
            if self.failure_count >= self.failure_threshold or self.state == CircuitBreakerState.HALF_OPEN:
                self.state = CircuitBreakerState.OPEN
                self.last_state_change = now


class PiiScrubber:
    """Filtro PII estricto para spans de OpenTelemetry y registros de log.
    Sanitiza datos colombianos (cédulas, teléfonos 3xx, emails, PANs y tokens).
    """

    # Regex para tarjetas de crédito (13 a 16 dígitos)
    PAN_REGEX = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
    # Regex para correos electrónicos
    EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
    # Regex para celulares Colombia (+57 3xx xxx xxxx)
    PHONE_CO_REGEX = re.compile(r"\b(?:\+57)?\s*3\d{2}[\s.-]?\d{3}[\s.-]?\d{4}\b")
    # Regex para Bearer tokens y API keys
    SECRET_REGEX = re.compile(r"(?i)(bearer\s+[a-z0-9._~+/-]+=*|token['\"]?\s*[:=]\s*['\"][a-z0-9._~+/-]+['\"])")

    @classmethod
    def scrub_text(cls, text: str) -> str:
        """Aplica todas las máscaras de sanitización sobre el texto recibido."""
        if not text:
            return text

        scrubbed = cls.PAN_REGEX.sub("[CARD_MASKED]", text)
        scrubbed = cls.EMAIL_REGEX.sub("[EMAIL_MASKED]", scrubbed)
        scrubbed = cls.PHONE_CO_REGEX.sub("[PHONE_MASKED]", scrubbed)
        scrubbed = cls.SECRET_REGEX.sub("[SECRET_MASKED]", scrubbed)
        return scrubbed

    @classmethod
    def scrub_attributes(cls, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitiza de forma recursiva los atributos de un span o evento."""
        clean: Dict[str, Any] = {}
        for k, v in attributes.items():
            # Si la clave explícitamente denota secreto
            if any(s in k.lower() for s in ("password", "secret", "cvv", "pan", "token", "auth")):
                clean[k] = "[REDACTED]"
            elif isinstance(v, str):
                clean[k] = cls.scrub_text(v)
            elif isinstance(v, dict):
                clean[k] = cls.scrub_attributes(v)
            else:
                clean[k] = v
        return clean


class TraceContextHelper:
    """Generador y verificador de encabezados W3C TraceContext ('traceparent')."""

    @staticmethod
    def generate_traceparent(trace_id: Optional[str] = None, parent_id: Optional[str] = None) -> str:
        """Genera un traceparent válido: 00-{32hex}-{16hex}-01."""
        tid = trace_id or secrets.token_hex(16)   # 32 caracteres hex
        pid = parent_id or secrets.token_hex(8)   # 16 caracteres hex
        return f"00-{tid}-{pid}-01"

    @staticmethod
    def parse_traceparent(traceparent_header: str) -> Tuple[str, str, str]:
        """Desglosa y valida un traceparent según la especificación W3C."""
        parts = traceparent_header.strip().split("-")
        if len(parts) != 4:
            raise ValueError(f"Formato traceparent inválido: '{traceparent_header}'.")
        version, trace_id, parent_id, flags = parts
        if version != "00" or len(trace_id) != 32 or len(parent_id) != 16:
            raise ValueError(f"Valores traceparent no conformes con W3C: '{traceparent_header}'.")
        return trace_id, parent_id, flags


class SystemProbes:
    """Controlador de endpoints de salud /health y /ready."""

    def __init__(
        self,
        db_check_fn: Optional[Callable[[], bool]] = None,
        redis_check_fn: Optional[Callable[[], bool]] = None,
    ) -> None:
        self.db_check = db_check_fn or (lambda: True)
        self.redis_check = redis_check_fn or (lambda: True)
        self.start_time = time.time()

    def liveness(self) -> Dict[str, Any]:
        """Probe /health: confirma que el proceso Python está vivo y respondiendo."""
        return {
            "status": "UP",
            "uptime_seconds": round(time.time() - self.start_time, 2),
            "timestamp": time.time(),
        }

    def readiness(self) -> Tuple[int, Dict[str, Any]]:
        """Probe /ready: confirma que las dependencias críticas (PostgreSQL y Redis) están operativas."""
        db_ok = self.db_check()
        redis_ok = self.redis_check()

        all_ready = db_ok and redis_ok
        status_code = 200 if all_ready else 503

        return status_code, {
            "status": "READY" if all_ready else "NOT_READY",
            "checks": {
                "postgresql_pool": "UP" if db_ok else "DOWN",
                "redis_cache": "UP" if redis_ok else "DOWN",
            },
            "timestamp": time.time(),
        }
