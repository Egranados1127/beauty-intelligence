"""Reglas de Anticipos (Deposits) y Derecho de Retracto (Ley 1480 de 2011 Art. 47).
Fuente Única de Verdad: SPEC.md (REQ-06, TASK-17, OPS-MVP-04, OPS-MVP-05, Ley 1480).
Invariante: Anticipo obligatorio si >= $120k COP, > 90 min o score < 55. Retracto 100% en <= 5 días hábiles.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from src.shared_kernel.domain.calendar import ColombiaCalendarService
from src.shared_kernel.domain.money import MoneyCOP

# Umbrales obligatorios para exigir anticipo
THRESHOLD_AMOUNT_COP = MoneyCOP.from_amount("120000")
THRESHOLD_DURATION_MIN = 90
THRESHOLD_RELIABILITY_SCORE = 55


class DepositCalculator:
    """Calcula la exigencia de anticipo y el derecho de reembolso por retracto legal."""

    @classmethod
    def is_deposit_required(
        cls,
        total_cop: MoneyCOP,
        duration_min: int,
        client_reliability_score: int,
    ) -> bool:
        """Determina si una cita exige pago de anticipo para ser confirmada."""
        if total_cop >= THRESHOLD_AMOUNT_COP:
            return True
        if duration_min > THRESHOLD_DURATION_MIN:
            return True
        if client_reliability_score < THRESHOLD_RELIABILITY_SCORE:
            return True
        return False

    @classmethod
    def calculate_deposit_amount(
        cls,
        total_cop: MoneyCOP,
        duration_min: int,
        client_reliability_score: int,
        deposit_pct: Decimal = Decimal("0.30"),
    ) -> MoneyCOP:
        """Calcula el monto del anticipo requerido (por defecto 30% del total)."""
        if not cls.is_deposit_required(total_cop, duration_min, client_reliability_score):
            return MoneyCOP.zero()

        deposit = total_cop * deposit_pct
        return deposit.round_to_peso()

    @classmethod
    def is_eligible_for_retracto(
        cls,
        payment_date: date,
        cancellation_date: date,
    ) -> bool:
        """Ley 1480 Art. 47: El consumidor cuenta con 5 días hábiles tras el pago para ejercer retracto total."""
        if cancellation_date < payment_date:
            return False

        # Calcular fecha límite sumando 5 días hábiles a la fecha de pago
        deadline = ColombiaCalendarService.add_business_days(payment_date, 5)
        return cancellation_date <= deadline
