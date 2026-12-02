"""Cálculo de Tarjetas Financieras (Devengado vs Caja) y Comprobante Interno (TASK-41).
"""
from typing import Dict, Any, List


def calculate_financial_cards(
    completed_services_total: float,
    cash_and_gateway_receipts_total: float,
) -> Dict[str, float]:
    return {
        "accrual_revenue_cop": completed_services_total,
        "cash_collected_cop": cash_and_gateway_receipts_total,
        "gap_cop": completed_services_total - cash_and_gateway_receipts_total,
    }


def generate_internal_receipt(
    receipt_number: str,
    client_name: str,
    salon_name: str,
    items: List[Dict[str, Any]],
    tip_cop: float = 0.0,
) -> Dict[str, Any]:
    gross_sum = sum(i["price_with_tax_cop"] for i in items)
    subtotal = round(gross_sum / 1.19, 2)
    iva = round(gross_sum - subtotal, 2)
    total = gross_sum + tip_cop
    return {
        "receipt_number": receipt_number,
        "client_name": client_name,
        "salon_name": salon_name,
        "subtotal_cop": subtotal,
        "iva_19_cop": iva,
        "tip_cop": tip_cop,
        "total_cop": total,
        "is_official_dian_invoice": False,
    }


def export_receipts_to_csv(receipts: List[Dict[str, Any]]) -> str:
    headers = "Numero,Cliente,Subtotal,IVA_19,Propina,Total"
    rows = [
        f'"{r["receipt_number"]}","{r["client_name"]}",{r["subtotal_cop"]},{r["iva_19_cop"]},{r["tip_cop"]},{r["total_cop"]}'
        for r in receipts
    ]
    return "\n".join([headers] + rows)
