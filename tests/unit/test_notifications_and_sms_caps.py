"""Pruebas Unitarias para Notificaciones y Hard-Caps de SMS de Emergencia (TASK-26).
"""
from uuid import uuid4
import pytest

from src.integrations.notifications.channel_adapters import (
    EmergencySMSGateway,
    NotificationQuotaExceededError,
    ResendEmailAdapter,
)


def test_emergency_sms_hard_caps_by_plan():
    gateway = EmergencySMSGateway()
    tenant_starter = uuid4()
    tenant_pro = uuid4()

    # 1. STARTER_SOLO: límite estricto de 1 SMS/mes
    res1 = gateway.send_emergency_sms(tenant_starter, "STARTER_SOLO", "+573001112233", "Aviso emergencia")
    assert res1["status"] == "SENT"

    # Segundo intento debe fallar por cuota agotada (HTTP 429)
    with pytest.raises(NotificationQuotaExceededError) as exc1:
        gateway.send_emergency_sms(tenant_starter, "STARTER_SOLO", "+573001112233", "Segundo aviso")
    assert "límite estricto de 1 SMS" in exc1.value.detail

    # 2. BOUTIQUE_PRO: permite hasta 4 SMS/mes
    for i in range(4):
        gateway.send_emergency_sms(tenant_pro, "BOUTIQUE_PRO", "+573009998877", f"Aviso {i}")

    with pytest.raises(NotificationQuotaExceededError) as exc2:
        gateway.send_emergency_sms(tenant_pro, "BOUTIQUE_PRO", "+573009998877", "Quinto aviso excede")
    assert "límite estricto de 4 SMS" in exc2.value.detail


def test_resend_email_adapter():
    adapter = ResendEmailAdapter(api_key="re_test_key_123")
    res = adapter.send_transactional_email(
        to_email="cliente@correo.com",
        subject="Confirmación de Reserva",
        html_body="<p>Tu cita está confirmada</p>",
    )
    assert res["status"] == "QUEUED"
