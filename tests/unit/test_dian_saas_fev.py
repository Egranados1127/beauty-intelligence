"""Pruebas Unitarias para Facturación Electrónica DIAN FEV SaaS UBL 2.1 (TASK-22).
"""
from decimal import Decimal
from uuid import uuid4
import pytest

from src.integrations.dian.fev_saas import FevSaasInvoice, InvoiceLine
from src.shared_kernel.domain.money import MoneyCOP


def test_dian_fev_saas_cufe_and_iva_calculation():
    invoice = FevSaasInvoice(
        invoice_number="SETP-990000001",
        tenant_id=uuid4(),
        customer_nit="900123456",
        customer_legal_name="ESTUDIO DE BELLEZA SAS",
        customer_email="facturas@estudiobelleza.com",
        lines=[
            InvoiceLine(
                item_code="PLAN_BOUTIQUE_PRO",
                description="Suscripción Mensual Beauty Intelligence - Plan Boutique Pro",
                quantity=1,
                unit_price_cop=MoneyCOP.from_amount("149900"),
                iva_rate=Decimal("0.19"),
            ),
            InvoiceLine(
                item_code="AI_PACK_100",
                description="Recarga de 100 Créditos IA HD",
                quantity=1,
                unit_price_cop=MoneyCOP.from_amount("29900"),
                iva_rate=Decimal("0.19"),
            ),
        ],
    )

    # Subtotal = 149.900 + 29.900 = 179.800
    assert invoice.subtotal_cop.amount == Decimal("179800.0000")
    # IVA 19% = 179.800 * 0.19 = 34.162
    assert invoice.total_iva_cop.amount == Decimal("34162.0000")
    # Total Factura = 179.800 + 34.162 = 213.962
    assert invoice.total_cop.amount == Decimal("213962.0000")

    # Cálculo CUFE SHA-384
    cufe = invoice.calculate_cufe(software_pin="99881", technical_key="clave_tecnica_test")
    assert len(cufe) == 96  # Longitud hexadecimal SHA-384

    # Payload para proveedor Alanube
    payload = invoice.to_alanube_payload(cufe)
    assert payload["invoice_number"] == "SETP-990000001"
    assert payload["cufe"] == cufe
    assert len(payload["lines"]) == 2
