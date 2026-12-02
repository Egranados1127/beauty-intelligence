"""Pruebas Unitarias para Observabilidad OpenTelemetry, PII Scrubber, Probes y Lanzador .bat (TASK-46..48).
"""
import time
from pathlib import Path
import pytest

from src.shared_kernel.infrastructure.observability.telemetry import (
    CircuitBreaker,
    CircuitBreakerOpenError,
    CircuitBreakerState,
    PiiScrubber,
    SystemProbes,
    TraceContextHelper,
)


def test_pii_scrubber_masks_sensitive_data():
    raw_log = (
        "Error al procesar reserva de Camila Duque con cédula 1020304050, "
        "correo cduque@gmail.com, celular +57 310 456 7890 y tarjeta 4532 0150 1234 5678. "
        "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.token"
    )

    scrubbed = PiiScrubber.scrub_text(raw_log)

    assert "cduque@gmail.com" not in scrubbed
    assert "[EMAIL_MASKED]" in scrubbed
    assert "+57 310 456 7890" not in scrubbed
    assert "[PHONE_MASKED]" in scrubbed
    assert "4532 0150 1234 5678" not in scrubbed
    assert "[CARD_MASKED]" in scrubbed
    assert "[SECRET_MASKED]" in scrubbed


def test_pii_scrubber_attributes_recursion():
    attributes = {
        "user_email": "valentina@spa.com",
        "client_phone": "3001234567",
        "db_password": "SuperSecretPassword123!",
        "nested": {
            "card_number": "5420000011112222",
            "safe_counter": 42,
        },
    }

    clean = PiiScrubber.scrub_attributes(attributes)

    assert clean["user_email"] == "[EMAIL_MASKED]"
    assert clean["client_phone"] == "[PHONE_MASKED]"
    assert clean["db_password"] == "[REDACTED]"
    assert clean["nested"]["card_number"] == "[CARD_MASKED]"
    assert clean["nested"]["safe_counter"] == 42


def test_w3c_traceparent_generation_and_parsing():
    tp = TraceContextHelper.generate_traceparent()
    assert tp.startswith("00-")
    assert tp.endswith("-01")
    assert len(tp) == 55

    trace_id, parent_id, flags = TraceContextHelper.parse_traceparent(tp)
    assert len(trace_id) == 32
    assert len(parent_id) == 16
    assert flags == "01"

    with pytest.raises(ValueError, match="Formato traceparent inválido"):
        TraceContextHelper.parse_traceparent("invalid-traceparent")


def test_circuit_breaker_lifecycle():
    cb = CircuitBreaker(
        name="wompi_payment_gateway",
        failure_threshold=3,
        recovery_timeout_seconds=0.1,  # Rápido para test
    )

    assert cb.state == CircuitBreakerState.CLOSED
    assert cb.can_execute() is True

    # 3 fallos consecutivos disparan el circuito a OPEN
    cb.record_failure()
    cb.record_failure()
    assert cb.state == CircuitBreakerState.CLOSED

    cb.record_failure()
    assert cb.state == CircuitBreakerState.OPEN
    assert cb.can_execute() is False

    # Esperar el tiempo de recuperación para transición a HALF_OPEN
    time.sleep(0.12)
    assert cb.can_execute() is True
    assert cb.state == CircuitBreakerState.HALF_OPEN

    # Éxito en HALF_OPEN cierra el circuito de nuevo
    cb.record_success()
    assert cb.state == CircuitBreakerState.CLOSED
    assert cb.failure_count == 0


def test_system_probes_liveness_and_readiness():
    # Caso 1: Todas las dependencias operativas
    probes_ok = SystemProbes(
        db_check_fn=lambda: True,
        redis_check_fn=lambda: True,
    )
    live = probes_ok.liveness()
    assert live["status"] == "UP"
    assert live["uptime_seconds"] >= 0

    code, ready = probes_ok.readiness()
    assert code == 200
    assert ready["status"] == "READY"
    assert ready["checks"]["postgresql_pool"] == "UP"

    # Caso 2: Fallo en base de datos
    probes_db_down = SystemProbes(
        db_check_fn=lambda: False,
        redis_check_fn=lambda: True,
    )
    code_err, ready_err = probes_db_down.readiness()
    assert code_err == 503
    assert ready_err["status"] == "NOT_READY"
    assert ready_err["checks"]["postgresql_pool"] == "DOWN"


def test_launcher_bat_script_exists_and_valid():
    bat_path = Path("03_Despliegue/iniciar_beauty_intelligence.bat")
    assert bat_path.exists(), "El lanzador oficial bat no existe en 03_Despliegue/"

    content = bat_path.read_text(encoding="utf-8")
    assert "chcp 65001" in content
    assert "verificar.py --stage contracts" in content
    assert "verificar.py --stage unit" in content
    assert "uvicorn" in content
