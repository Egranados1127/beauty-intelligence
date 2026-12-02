"""Pruebas Unitarias para Compuerta de Cumplimiento Ley 2300 de 2023 (TASK-25 / SEC-MVP-07).
"""
from datetime import datetime, timezone
import pytest

from src.integrations.compliance.ley2300_gate import Ley2300ComplianceGate
from src.shared_kernel.domain.calendar import COLOMBIA_TZ
from src.shared_kernel.domain.exceptions import Ley2300ComplianceError


def test_stop_command_detection_and_immediate_opt_out():
    gate = Ley2300ComplianceGate()
    phone = "+573001234567"

    # Reconoce variantes de STOP
    assert gate.is_stop_command("STOP") is True
    assert gate.is_stop_command("  parar  ") is True
    assert gate.is_stop_command("No Mas") is True
    assert gate.is_stop_command("Hola quiero una cita") is False

    # Registra revocatoria inmediata
    gate.record_opt_out(phone)
    assert gate.is_opted_out(phone) is True

    # Mensaje de marketing hacia un teléfono con STOP debe ser bloqueado con HTTP 403
    business_dt = datetime(2026, 7, 14, 10, 0, tzinfo=COLOMBIA_TZ)
    with pytest.raises(Ley2300ComplianceError) as exc:
        gate.validate_outbound_message(phone, intent="MARKETING", attempt_dt=business_dt)
    assert "ejerció su derecho de revocatoria (STOP)" in exc.value.detail


def test_bulk_marketing_hard_blocked_in_mvp_without_rne():
    """Invariante SEC-MVP-07: Campañas masivas de marketing bloqueadas en MVP sin RNE CRC."""
    gate = Ley2300ComplianceGate()
    phone = "+573109876543"

    # En horario laboral hábil (Martes 10:00 AM)
    business_dt = datetime(2026, 7, 14, 10, 0, tzinfo=COLOMBIA_TZ)
    with pytest.raises(Ley2300ComplianceError) as exc:
        gate.validate_outbound_message(phone, intent="MARKETING_BROADCAST", attempt_dt=business_dt)
    assert "bloqueadas en MVP por VETO-07" in exc.value.detail


def test_out_of_hours_contact_blocked():
    gate = Ley2300ComplianceGate()
    phone = "+573155554433"

    # Martes 21:00 (9:00 PM) -> Fuera de horario legal de contacto (Ley 2300)
    night_dt = datetime(2026, 7, 14, 21, 0, tzinfo=COLOMBIA_TZ)
    with pytest.raises(Ley2300ComplianceError) as exc:
        gate.validate_outbound_message(phone, intent="MARKETING", attempt_dt=night_dt)
    assert "horario no hábil" in exc.value.detail
