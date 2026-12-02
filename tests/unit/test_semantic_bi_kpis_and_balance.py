"""Pruebas Unitarias para Capa Semántica BI, VETO Text-to-SQL y Balance Check (TASK-34, TASK-35).
"""
from decimal import Decimal
import pytest

from src.bi_analytics.semantic.kpi_engine import (
    FinancialBalanceValidator,
    FinancialImbalanceError,
    SemanticKPIRegistry,
    TextToSQLForbiddenError,
)
from src.shared_kernel.domain.money import MoneyCOP


def test_semantic_catalog_k1_to_k11_integrity():
    kpis = SemanticKPIRegistry.list_kpis()
    assert len(kpis) == 11
    kpi_ids = [k.id for k in kpis]
    assert kpi_ids == [f"K{i}" for i in range(1, 12)]

    k1 = SemanticKPIRegistry.get_kpi("K1")
    assert k1.code == "net_operating_revenue_cop"
    assert "COMPLETED" in k1.formula


def test_veto_text_to_sql_prohibition():
    """Invariante VETO-11 / SEC-MVP-13: La generación y ejecución directa de SQL por LLM está estrictamente prohibida."""
    with pytest.raises(TextToSQLForbiddenError) as exc:
        SemanticKPIRegistry.execute_raw_sql("SELECT * FROM core_iam.tenants WHERE 1=1")
    assert exc.value.status == 403
    assert "VETO-11" in exc.value.extensions.get("veto")


def test_financial_balance_validation_tolerance():
    # Caso balanceado exacto: Ingreso Reconocido = Items (100.000) - Descuentos (10.000) = 90.000
    rev = MoneyCOP.from_amount("90000")
    items = MoneyCOP.from_amount("100000")
    disc = MoneyCOP.from_amount("10000")
    assert FinancialBalanceValidator.verify_balance(rev, items, disc) is True

    # Descuadre de 0.005 COP (menor a la tolerancia máxima de 0.01) -> Pasa
    rev_micro = MoneyCOP.from_amount("90000.005")
    assert FinancialBalanceValidator.verify_balance(rev_micro, items, disc, max_allowed_diff=Decimal("0.01")) is True

    # Descuadre de 0.05 COP (supera los 0.01 COP permitidos) -> Lanza 422
    rev_imbalanced = MoneyCOP.from_amount("90000.05")
    with pytest.raises(FinancialImbalanceError) as exc:
        FinancialBalanceValidator.verify_balance(rev_imbalanced, items, disc, max_allowed_diff=Decimal("0.01"))
    assert exc.value.status == 422
