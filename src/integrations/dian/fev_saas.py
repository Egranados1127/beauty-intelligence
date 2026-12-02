"""Generador de Facturación Electrónica de Venta (FEV SaaS UBL 2.1) — Flujo B SaaS.
Fuente Única de Verdad: SPEC.md (REQ-08, TASK-22, Anexo Técnico DIAN 1.9, Alanube/Matias).
Invariante: Emisión automática en Flujo B (suscripción SaaS + recargas IA) con CUFE SHA-384.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List
from uuid import UUID, uuid4

from src.shared_kernel.domain.calendar import COLOMBIA_TZ
from src.shared_kernel.domain.money import MoneyCOP


@dataclass
class InvoiceLine:
    item_code: str
    description: str
    quantity: int
    unit_price_cop: MoneyCOP
    iva_rate: Decimal = Decimal("0.19")  # 19% IVA estándar DIAN

    @property
    def subtotal_cop(self) -> MoneyCOP:
        return self.unit_price_cop * self.quantity

    @property
    def iva_cop(self) -> MoneyCOP:
        return (self.subtotal_cop * self.iva_rate).round_to_peso()

    @property
    def total_line_cop(self) -> MoneyCOP:
        return self.subtotal_cop + self.iva_cop


@dataclass
class FevSaasInvoice:
    invoice_number: str
    tenant_id: UUID
    customer_nit: str
    customer_legal_name: str
    customer_email: str
    lines: List[InvoiceLine]
    payment_method: str = "CREDIT_CARD"  # 10=Efectivo, 48=Tarjeta Crédito, 49=Tarjeta Débito, 30=Transferencia
    created_at: datetime = field(default_factory=lambda: datetime.now(COLOMBIA_TZ))

    @property
    def subtotal_cop(self) -> MoneyCOP:
        return sum([line.subtotal_cop for line in self.lines], MoneyCOP.zero())

    @property
    def total_iva_cop(self) -> MoneyCOP:
        return sum([line.iva_cop for line in self.lines], MoneyCOP.zero())

    @property
    def total_cop(self) -> MoneyCOP:
        return self.subtotal_cop + self.total_iva_cop

    def calculate_cufe(self, software_pin: str = "12345", technical_key: str = "clave_tecnica_dian") -> str:
        """Cálculo del CUFE según fórmula oficial DIAN UBL 2.1:
        SHA-384(NumFac + FecFac + HorFac + ValFac + CodImp1 + ValImp1 + ValTot + NitEmisor + NumAdq + ClaveTecnica + TipoAmb)
        """
        fec_fac = self.created_at.strftime("%Y-%m-%d")
        hor_fac = self.created_at.strftime("%H:%M:%S-05:00")
        val_fac = f"{self.subtotal_cop.amount:.2f}"
        val_imp = f"{self.total_iva_cop.amount:.2f}"
        val_tot = f"{self.total_cop.amount:.2f}"
        nit_emisor = "901999888"  # NIT BEAUTY INTELLIGENCE SAS
        tipo_amb = "1"            # 1=Producción, 2=Pruebas

        raw_cufe = (
            f"{self.invoice_number}{fec_fac}{hor_fac}{val_fac}"
            f"01{val_imp}{val_tot}{nit_emisor}{self.customer_nit}"
            f"{technical_key}{tipo_amb}"
        )
        return hashlib.sha384(raw_cufe.encode("utf-8")).hexdigest()

    def to_alanube_payload(self, cufe: str) -> Dict[str, Any]:
        """Estructura normalizada UBL 2.1 para proveedor tecnológico Alanube/Matias."""
        return {
            "document_type": "INVOICE",
            "invoice_number": self.invoice_number,
            "cufe": cufe,
            "issue_date": self.created_at.strftime("%Y-%m-%d"),
            "issue_time": self.created_at.strftime("%H:%M:%S-05:00"),
            "customer": {
                "identification": self.customer_nit,
                "legal_name": self.customer_legal_name,
                "email": self.customer_email,
            },
            "financial_summary": {
                "subtotal_cop": self.subtotal_cop.amount.to_eng_string(),
                "iva_cop": self.total_iva_cop.amount.to_eng_string(),
                "total_cop": self.total_cop.amount.to_eng_string(),
            },
            "lines": [
                {
                    "item_code": line.item_code,
                    "description": line.description,
                    "quantity": line.quantity,
                    "unit_price": line.unit_price_cop.amount.to_eng_string(),
                    "iva_amount": line.iva_cop.amount.to_eng_string(),
                    "total_amount": line.total_line_cop.amount.to_eng_string(),
                }
                for line in self.lines
            ],
        }
