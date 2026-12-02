"""Esquemas de Comisiones Colombia y Liquidación Inmutable (finance_saas).
Fuente Única de Verdad: SPEC.md (REQ-07, TASK-19, OPS-MVP-08).
Invariante: 3 esquemas (SALARY_PLUS_GOAL, PCT_NET_SUPPLIES, CHAIR_RENTAL). Propinas 100% exentas de deducción.
Inmutabilidad estricta tras COMPLETED.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from src.shared_kernel.domain.exceptions import ProblemDetails
from src.shared_kernel.domain.money import MoneyCOP


class CommissionSchemeType(str, Enum):
    SALARY_PLUS_GOAL = "SALARY_PLUS_GOAL"
    PCT_NET_SUPPLIES = "PCT_NET_SUPPLIES"
    CHAIR_RENTAL = "CHAIR_RENTAL"


@dataclass
class CommissionLedgerEntry:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    appointment_item_id: UUID = field(default_factory=uuid4)
    professional_id: UUID = field(default_factory=uuid4)
    scheme_type: CommissionSchemeType = CommissionSchemeType.PCT_NET_SUPPLIES
    gross_service_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    supplies_deduction_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    commission_payable_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    tip_passthrough_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    is_finalized: bool = True

    @property
    def total_disbursed_to_pro_cop(self) -> MoneyCOP:
        """Total entregado al profesional: comisión liquidada + propina 100% íntegra."""
        return self.commission_payable_cop + self.tip_passthrough_cop


class CommissionEngine:
    """Calcula la liquidación de comisiones según la legislación y prácticas del sector en Colombia."""

    @classmethod
    def calculate_commission(
        cls,
        tenant_id: UUID,
        appointment_item_id: UUID,
        professional_id: UUID,
        scheme_type: CommissionSchemeType,
        gross_service_cop: MoneyCOP,
        tip_cop: MoneyCOP = MoneyCOP.zero(),
        supplies_deduction_cop: MoneyCOP = MoneyCOP.zero(),
        commission_percentage: Decimal = Decimal("0.40"),  # Ej. 40%
    ) -> CommissionLedgerEntry:
        """Liquida la comisión de un ítem de servicio individual."""

        if scheme_type == CommissionSchemeType.PCT_NET_SUPPLIES:
            # Base = Servicio Bruto - Insumos deducibles
            net_base = max(MoneyCOP.zero(), gross_service_cop - supplies_deduction_cop)
            payable = (net_base * commission_percentage).round_to_peso()

        elif scheme_type == CommissionSchemeType.SALARY_PLUS_GOAL:
            # Salario base más meta: comisión por servicio típicamente entre 5% y 15% como acelerador
            payable = (gross_service_cop * commission_percentage).round_to_peso()

        elif scheme_type == CommissionSchemeType.CHAIR_RENTAL:
            # Alquiler de silla: el profesional retiene el 100% del valor del servicio
            payable = gross_service_cop
        else:
            raise ValueError(f"Esquema de comisión no reconocido: {scheme_type}")

        # La propina es 100% passthrough (cero comisión de salón sobre propinas)
        entry = CommissionLedgerEntry(
            tenant_id=tenant_id,
            appointment_item_id=appointment_item_id,
            professional_id=professional_id,
            scheme_type=scheme_type,
            gross_service_cop=gross_service_cop,
            supplies_deduction_cop=supplies_deduction_cop,
            commission_payable_cop=payable,
            tip_passthrough_cop=tip_cop,
            is_finalized=True,
        )
        return entry
