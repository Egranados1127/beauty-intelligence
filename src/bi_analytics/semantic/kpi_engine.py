"""Motor de Capa Semántica BI (K1..K11), Control de Balance Financiero y VETO a Text-to-SQL.
Fuente Única de Verdad: SPEC.md (REQ-11, TASK-34, TASK-35, VETO-11, CONTRATOS/bi/semantic_catalog.yaml).
Invariante: text_to_sql_forbidden = true. Balance Check < 0.01 COP. Cálculos numéricos con 0,00% error de alucinación.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import UUID

from src.shared_kernel.domain.exceptions import ProblemDetails
from src.shared_kernel.domain.money import MoneyCOP


class TextToSQLForbiddenError(ProblemDetails):
    """VETO-11 / SEC-MVP-13: Prohibición absoluta de generación y ejecución de SQL libre por LLMs."""
    def __init__(self, detail: str = "Generación de Text-to-SQL prohibida en BEAUTY INTELLIGENCE por riesgo de fuga RLS.") -> None:
        super().__init__(
            title="Text-to-SQL Prohibido por Gobernanza",
            status=403,
            detail=detail,
            type_uri="urn:problem:text-to-sql-forbidden",
            extensions={"veto": "VETO-11"},
        )


class FinancialImbalanceError(ProblemDetails):
    """Error cuando el cuadre de partida doble o balance de ingresos supera la tolerancia de $0.01 COP."""
    def __init__(self, diff_cop: Decimal) -> None:
        super().__init__(
            title="Descuadre Financiero en Capa Gold",
            status=422,
            detail=f"Diferencia detectada de ${diff_cop} COP excede la tolerancia máxima permitida de $0.01 COP.",
            type_uri="urn:problem:financial-imbalance",
        )


@dataclass(frozen=True)
class SemanticKPIDefinition:
    id: str  # K1..K11
    code: str
    name: str
    formula: str


class SemanticKPIRegistry:
    """Capa semántica gobernada que expone métricas de negocio auditadas al AI Business Director."""

    KPIS: Dict[str, SemanticKPIDefinition] = {
        "K1": SemanticKPIDefinition("K1", "net_operating_revenue_cop", "Ingreso Neto Operativo Devengado", "SUM(gross - discount - iva) COMPLETED"),
        "K2": SemanticKPIDefinition("K2", "gross_cash_collected_cop", "Flujo de Caja Recaudado", "SUM(amount_paid APPROVED) - refunds"),
        "K3": SemanticKPIDefinition("K3", "avg_ticket_visit_cop", "Ticket Promedio Real por Visita", "net_revenue / completed_visits"),
        "K4": SemanticKPIDefinition("K4", "effective_occupancy_rate", "Tasa de Ocupacion Efectiva", "productive_min / scheduled_min"),
        "K5": SemanticKPIDefinition("K5", "rebooking_rate_nd", "Tasa de Re-reserva a 30d/60d y Ciclo Vertical", "rebooked_clients / completed_clients"),
        "K6": SemanticKPIDefinition("K6", "no_show_rate_and_loss", "Tasa de No-Show y Perdida Evitable COP", "no_show / total_scheduled"),
        "K7": SemanticKPIDefinition("K7", "ai_v2b_conversion_rate", "Conversion Visual-to-Booking IA", "ai_converted_sessions / total_ai_sessions"),
        "K8": SemanticKPIDefinition("K8", "vertical_margin_cop", "Margen de Contribucion por Vertical", "net_revenue - supplies - commissions - fees"),
        "K9": SemanticKPIDefinition("K9", "client_net_ltv_cop", "LTV Neto del Cliente", "SUM(contribution_margin)"),
        "K10": SemanticKPIDefinition("K10", "cohort_retention_m0_m12", "Retencion de Cohortes M0..M12", "active_cohort_clients / m0_cohort_clients"),
        "K11": SemanticKPIDefinition("K11", "saas_control_plane_kpis", "KPIs SaaS Superadministrador", "MRR, ARR, NRR, Churn, ARPU"),
    }

    @classmethod
    def execute_raw_sql(cls, query: str) -> None:
        """Invariante Inviolable: Cualquier intento de ejecutar consultas SQL libres lanza excepción inmediata."""
        raise TextToSQLForbiddenError("Intento de ejecutar consulta SQL directa bloqueado por gobernanza VETO-11.")

    @classmethod
    def get_kpi(cls, kpi_id: str) -> SemanticKPIDefinition:
        kpi = cls.KPIS.get(kpi_id.upper())
        if not kpi:
            raise KeyError(f"KPI '{kpi_id}' no existe en el catálogo semántico oficial.")
        return kpi

    @classmethod
    def list_kpis(cls) -> List[SemanticKPIDefinition]:
        return list(cls.KPIS.values())


class FinancialBalanceValidator:
    """Valida la consistencia matemática de la capa analítica Gold (tolerancia < 0.01 COP)."""

    @staticmethod
    def verify_balance(
        total_recognized_revenue: MoneyCOP,
        items_sum: MoneyCOP,
        discounts: MoneyCOP,
        max_allowed_diff: Decimal = Decimal("0.01"),
    ) -> bool:
        """Verifica que el ingreso devengado coincida exactamente con la suma de ítems menos descuentos."""
        expected = items_sum - discounts
        diff = abs(total_recognized_revenue.amount - expected.amount)

        if diff > max_allowed_diff:
            raise FinancialImbalanceError(diff_cop=diff)
        return True
