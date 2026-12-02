"""Value Object MoneyCOP para modelado financiero exacto en Pesos Colombianos.
Fuente Única de Verdad: SPEC.md (REQ-02, TASK-04, SQL-MONEY-COP).
Estándar: NUMERIC(19,4), redondeo ROUND_HALF_EVEN y reparto por Resto Mayor (Hare-Niemeyer).
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_EVEN, InvalidOperation
from typing import List, Sequence, Union

from src.shared_kernel.domain.exceptions import InvalidMoneyError

# Precisión financiera estricta: 4 decimales según dominio SQL MoneyCOP
COP_PRECISION = Decimal("0.0001")
COP_INTEGER_PRECISION = Decimal("1")


@dataclass(frozen=True)
class MoneyCOP:
    """Value Object inmutable que representa una cuantía en Pesos Colombianos (COP).
    Garantiza precisión fija a 4 decimales y redondeo bancario ROUND_HALF_EVEN.
    """
    amount: Decimal
    currency: str = "COP"

    def __post_init__(self) -> None:
        if not isinstance(self.amount, Decimal):
            try:
                quantized = Decimal(str(self.amount))
            except (InvalidOperation, ValueError, TypeError) as exc:
                raise InvalidMoneyError(f"Valor monetario no convertible a Decimal: {self.amount}") from exc
        else:
            quantized = self.amount

        # Forzar redondeo bancario a 4 decimales
        quantized = quantized.quantize(COP_PRECISION, rounding=ROUND_HALF_EVEN)
        object.__setattr__(self, "amount", quantized)
        if self.currency != "COP":
            raise InvalidMoneyError(f"Moneda no soportada en este Value Object: {self.currency}. Solo 'COP'.")

    @classmethod
    def zero(cls) -> MoneyCOP:
        return cls(Decimal("0.0000"))

    @classmethod
    def from_amount(cls, value: Union[int, float, str, Decimal]) -> MoneyCOP:
        if isinstance(value, Decimal):
            return cls(value)
        try:
            return cls(Decimal(str(value)))
        except (InvalidOperation, ValueError) as exc:
            raise InvalidMoneyError(f"No se pudo crear MoneyCOP desde {value}: {exc}") from exc

    def to_decimal(self) -> Decimal:
        return self.amount

    def to_float(self) -> float:
        return float(self.amount)

    def to_integer_cents(self) -> int:
        """Retorna el monto multiplicado por 10,000 para persistencia en enteros si aplica."""
        return int(self.amount * Decimal("10000"))

    def round_to_peso(self) -> MoneyCOP:
        """Redondea al peso entero más cercano usando ROUND_HALF_EVEN (estándar transaccional CO)."""
        rounded = self.amount.quantize(COP_INTEGER_PRECISION, rounding=ROUND_HALF_EVEN)
        return MoneyCOP(rounded.quantize(COP_PRECISION))

    def __add__(self, other: Union[MoneyCOP, Decimal, int]) -> MoneyCOP:
        if isinstance(other, MoneyCOP):
            return MoneyCOP(self.amount + other.amount)
        if isinstance(other, (Decimal, int)):
            return MoneyCOP(self.amount + Decimal(str(other)))
        return NotImplemented

    def __radd__(self, other: Union[MoneyCOP, Decimal, int]) -> MoneyCOP:
        return self.__add__(other)

    def __sub__(self, other: Union[MoneyCOP, Decimal, int]) -> MoneyCOP:
        if isinstance(other, MoneyCOP):
            return MoneyCOP(self.amount - other.amount)
        if isinstance(other, (Decimal, int)):
            return MoneyCOP(self.amount - Decimal(str(other)))
        return NotImplemented

    def __mul__(self, factor: Union[Decimal, int, float]) -> MoneyCOP:
        if isinstance(factor, (Decimal, int, float)):
            dec_factor = Decimal(str(factor))
            return MoneyCOP(self.amount * dec_factor)
        return NotImplemented

    def __rmul__(self, factor: Union[Decimal, int, float]) -> MoneyCOP:
        return self.__mul__(factor)

    def __truediv__(self, divisor: Union[Decimal, int, float]) -> MoneyCOP:
        if isinstance(divisor, (Decimal, int, float)):
            dec_div = Decimal(str(divisor))
            if dec_div == 0:
                raise ZeroDivisionError("División monetaria por cero.")
            return MoneyCOP(self.amount / dec_div)
        return NotImplemented

    def __neg__(self) -> MoneyCOP:
        return MoneyCOP(-self.amount)

    def __abs__(self) -> MoneyCOP:
        return MoneyCOP(abs(self.amount))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, MoneyCOP):
            return self.amount == other.amount and self.currency == other.currency
        if isinstance(other, (Decimal, int)):
            return self.amount == Decimal(str(other)).quantize(COP_PRECISION, rounding=ROUND_HALF_EVEN)
        return False

    def __lt__(self, other: Union[MoneyCOP, Decimal, int]) -> bool:
        if isinstance(other, MoneyCOP):
            return self.amount < other.amount
        if isinstance(other, (Decimal, int)):
            return self.amount < Decimal(str(other))
        return NotImplemented

    def __le__(self, other: Union[MoneyCOP, Decimal, int]) -> bool:
        if isinstance(other, MoneyCOP):
            return self.amount <= other.amount
        if isinstance(other, (Decimal, int)):
            return self.amount <= Decimal(str(other))
        return NotImplemented

    def __gt__(self, other: Union[MoneyCOP, Decimal, int]) -> bool:
        if isinstance(other, MoneyCOP):
            return self.amount > other.amount
        if isinstance(other, (Decimal, int)):
            return self.amount > Decimal(str(other))
        return NotImplemented

    def __ge__(self, other: Union[MoneyCOP, Decimal, int]) -> bool:
        if isinstance(other, MoneyCOP):
            return self.amount >= other.amount
        if isinstance(other, (Decimal, int)):
            return self.amount >= Decimal(str(other))
        return NotImplemented

    def format_cop(self, include_decimals: bool = False) -> str:
        """Formatea en notación colombiana: '$ 120.000' o '$ 120.000,50'."""
        if not include_decimals:
            val_int = int(self.amount.quantize(COP_INTEGER_PRECISION, rounding=ROUND_HALF_EVEN))
            return f"$ {val_int:,.0f}".replace(",", ".")
        # Con decimales
        formatted = f"{self.amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"$ {formatted}"

    def split_proportional(self, weights: Sequence[Union[Decimal, int, float]]) -> List[MoneyCOP]:
        """Reparto proporcional exacto usando el Método del Resto Mayor (Hare-Niemeyer).
        Garantiza que la suma de las partes resultantes sea EXACTAMENTE igual al total original.
        Elimina pérdidas o ganancias espurias de centavos ($0,0001 COP).
        """
        if not weights:
            return []

        dec_weights = [Decimal(str(w)) for w in weights]
        total_weight = sum(dec_weights)
        if total_weight <= Decimal("0"):
            raise InvalidMoneyError("La suma de pesos para reparto proporcional debe ser mayor a cero.")

        total_amount = self.amount
        # Repartimos en unidades mínimas de COP_PRECISION (4 decimales = 1 unidad = 0.0001)
        # Convertimos a entero de 4 decimales
        total_units = int(total_amount * Decimal("10000"))
        
        # 1. Asignación entera y cálculo de restos
        allocations: List[int] = []
        remainders: List[tuple[int, Decimal]] = []  # (index, remainder)

        for i, w in enumerate(dec_weights):
            exact_share = (Decimal(total_units) * w) / total_weight
            int_share = int(exact_share)
            rem = exact_share - Decimal(int_share)
            allocations.append(int_share)
            remainders.append((i, rem))

        # 2. Unidades sobrantes a distribuir
        distributed_units = sum(allocations)
        missing_units = total_units - distributed_units

        # 3. Ordenar por resto descendente
        remainders.sort(key=lambda x: x[1], reverse=True)

        # 4. Asignar 1 unidad a los mayores restos hasta cubrir missing_units
        for k in range(missing_units):
            idx = remainders[k][0]
            allocations[idx] += 1

        # 5. Convertir de nuevo a MoneyCOP
        results = [MoneyCOP(Decimal(units) / Decimal("10000")) for units in allocations]
        
        # Verificación invariante inviolable
        assert sum([r.amount for r in results]) == total_amount, "Error matemático en Hare-Niemeyer: la suma no cuadra."
        return results

    def __repr__(self) -> str:
        return f"MoneyCOP('{self.amount}')"
