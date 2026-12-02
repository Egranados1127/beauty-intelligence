"""Pruebas Unitarias para MoneyCOP (TASK-04 / test_money_cop).
Valida: precisión 4 decimales, redondeo bancario ROUND_HALF_EVEN, formato COP y reparto Hare-Niemeyer.
"""
from decimal import Decimal
import pytest

from src.shared_kernel.domain.exceptions import InvalidMoneyError
from src.shared_kernel.domain.money import MoneyCOP


def test_money_cop_precision_and_rounding():
    # 4 decimales estricto
    m1 = MoneyCOP.from_amount("100.12345")
    # Redondeo bancario Half-Even: 45 con 4 par -> 100.1234
    assert m1.amount == Decimal("100.1234")

    # Half-Even test
    m2 = MoneyCOP.from_amount("100.00025")
    # 2 es par -> redondea hacia 2
    assert m2.amount == Decimal("100.0002")

    m3 = MoneyCOP.from_amount("100.00035")
    # 3 es impar -> redondea hacia 4
    assert m3.amount == Decimal("100.0004")


def test_money_cop_arithmetic():
    m1 = MoneyCOP.from_amount("50000")
    m2 = MoneyCOP.from_amount("25000")
    assert (m1 + m2).amount == Decimal("75000.0000")
    assert (m1 - m2).amount == Decimal("25000.0000")
    assert (m1 * 2).amount == Decimal("100000.0000")
    assert (m1 / 2).amount == Decimal("25000.0000")


def test_money_cop_formatting():
    m = MoneyCOP.from_amount("120000")
    assert m.format_cop() == "$ 120.000"
    m_cents = MoneyCOP.from_amount("120000.50")
    assert m_cents.format_cop(include_decimals=True) == "$ 120.000,50"


def test_money_cop_hare_niemeyer_fair_split():
    # Reparto de $ 100.000 entre 3 profesionales iguales (pesos 1, 1, 1)
    total = MoneyCOP.from_amount("100000")
    parts = total.split_proportional([1, 1, 1])

    assert len(parts) == 3
    # La suma de las partes debe ser EXACTAMENTE el total original sin perder ni un centavo
    sum_parts = sum([p.amount for p in parts])
    assert sum_parts == total.amount

    # Reparto con pesos asimétricos y decimales
    total_odd = MoneyCOP.from_amount("125432.77")
    parts_odd = total_odd.split_proportional([Decimal("0.45"), Decimal("0.35"), Decimal("0.20")])
    assert sum([p.amount for p in parts_odd]) == total_odd.amount


def test_money_cop_invalid_currency():
    with pytest.raises(InvalidMoneyError):
        MoneyCOP(Decimal("100"), currency="USD")
