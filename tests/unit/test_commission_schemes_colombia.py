"""Pruebas Unitarias para Esquemas de Comisiones en Colombia (TASK-19 / OPS-MVP-08).
"""
from decimal import Decimal
from uuid import uuid4
import pytest

from src.finance_saas.domain.commissions import CommissionEngine, CommissionSchemeType
from src.shared_kernel.domain.money import MoneyCOP


def test_commission_pct_net_supplies():
    """Porcentaje sobre neto de insumos: Servicio $100.000, Insumos $20.000, 40% comisión -> $32.000."""
    entry = CommissionEngine.calculate_commission(
        tenant_id=uuid4(),
        appointment_item_id=uuid4(),
        professional_id=uuid4(),
        scheme_type=CommissionSchemeType.PCT_NET_SUPPLIES,
        gross_service_cop=MoneyCOP.from_amount("100000"),
        supplies_deduction_cop=MoneyCOP.from_amount("20000"),
        commission_percentage=Decimal("0.40"),
        tip_cop=MoneyCOP.from_amount("10000"),
    )

    # Base neta = 80.000, Comisión 40% = 32.000
    assert entry.commission_payable_cop.amount == Decimal("32000.0000")
    # Propina 100% íntegra = 10.000
    assert entry.tip_passthrough_cop.amount == Decimal("10000.0000")
    # Total al profesional = 32.000 + 10.000 = 42.000
    assert entry.total_disbursed_to_pro_cop.amount == Decimal("42000.0000")
    assert entry.is_finalized is True


def test_commission_chair_rental():
    """Alquiler de silla: el profesional retiene el 100% del valor del servicio."""
    entry = CommissionEngine.calculate_commission(
        tenant_id=uuid4(),
        appointment_item_id=uuid4(),
        professional_id=uuid4(),
        scheme_type=CommissionSchemeType.CHAIR_RENTAL,
        gross_service_cop=MoneyCOP.from_amount("75000"),
        tip_cop=MoneyCOP.from_amount("5000"),
    )
    assert entry.commission_payable_cop.amount == Decimal("75000.0000")
    assert entry.total_disbursed_to_pro_cop.amount == Decimal("80000.0000")


def test_commission_salary_plus_goal():
    """Salario base + acelerador por meta: ej. 10% por servicio."""
    entry = CommissionEngine.calculate_commission(
        tenant_id=uuid4(),
        appointment_item_id=uuid4(),
        professional_id=uuid4(),
        scheme_type=CommissionSchemeType.SALARY_PLUS_GOAL,
        gross_service_cop=MoneyCOP.from_amount("120000"),
        commission_percentage=Decimal("0.10"),
    )
    assert entry.commission_payable_cop.amount == Decimal("12000.0000")
