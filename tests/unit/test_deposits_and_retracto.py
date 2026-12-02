"""Pruebas Unitarias para Anticipos, Retracto Ley 1480 y Smart Waitlist (TASK-17, TASK-18 / OPS-MVP-04..06).
"""
from datetime import date
from uuid import uuid4
import pytest

from src.booking_ops.domain.waitlist import SmartWaitlistManager, WaitlistEntry
from src.finance_saas.domain.deposit import DepositCalculator
from src.shared_kernel.domain.money import MoneyCOP


def test_deposit_requirement_rules():
    # 1. Total >= $120.000 COP -> Exige anticipo
    assert DepositCalculator.is_deposit_required(
        total_cop=MoneyCOP.from_amount("150000"),
        duration_min=45,
        client_reliability_score=90,
    ) is True

    # 2. Duración > 90 min -> Exige anticipo (ej. $80.000 pero toma 120 min)
    assert DepositCalculator.is_deposit_required(
        total_cop=MoneyCOP.from_amount("80000"),
        duration_min=120,
        client_reliability_score=90,
    ) is True

    # 3. Score de confiabilidad < 55 (riesgo no-show) -> Exige anticipo
    assert DepositCalculator.is_deposit_required(
        total_cop=MoneyCOP.from_amount("45000"),
        duration_min=30,
        client_reliability_score=40,
    ) is True

    # 4. Caso estándar de bajo riesgo -> No exige anticipo
    assert DepositCalculator.is_deposit_required(
        total_cop=MoneyCOP.from_amount("50000"),
        duration_min=45,
        client_reliability_score=85,
    ) is False


def test_retracto_colombia_5_business_days():
    """Ley 1480 Art. 47: 5 días hábiles desde la fecha de pago para reembolso 100%."""
    # Pago realizado el viernes 10 de julio de 2026
    pay_date = date(2026, 7, 10)

    # Cancelación el viernes 17 de julio de 2026 (exactamente el 5to día hábil) -> Válido
    assert DepositCalculator.is_eligible_for_retracto(pay_date, date(2026, 7, 17)) is True

    # Cancelación el lunes 20 de julio (festivo) o martes 21 de julio (6to día hábil) -> Expirado
    assert DepositCalculator.is_eligible_for_retracto(pay_date, date(2026, 7, 21)) is False


def test_smart_waitlist_wave_size_and_duration_filter():
    branch_id = uuid4()
    entries = [
        WaitlistEntry(branch_id=branch_id, requested_duration_min=30, client_phone_e164="+573001111111"),
        WaitlistEntry(branch_id=branch_id, requested_duration_min=60, client_phone_e164="+573002222222"),
        WaitlistEntry(branch_id=branch_id, requested_duration_min=45, client_phone_e164="+573003333333"),
        WaitlistEntry(branch_id=branch_id, requested_duration_min=90, client_phone_e164="+573004444444"), # Demasiado largo
        WaitlistEntry(branch_id=branch_id, requested_duration_min=30, client_phone_e164="+573005555555"),
    ]

    # Hueco liberado de 50 minutos: candidatos con duración <= 50 min
    # Filtra: [30min, 45min, 30min] (ignora el de 60 y 90)
    candidates = SmartWaitlistManager.find_eligible_candidates(
        entries=entries,
        released_gap_min=50,
        branch_id=branch_id,
        vertical_code="NAIL_STUDIO",
        max_wave_size=3,
    )
    assert len(candidates) <= 3
    for c in candidates:
        assert c.requested_duration_min <= 50
