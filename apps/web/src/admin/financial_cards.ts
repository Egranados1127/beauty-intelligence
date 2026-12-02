/**
 * Tarjetas Financieras de Administración: Devengado vs. Caja y Comprobante Interno con desglose IVA 19%.
 * Fuente Única de Verdad: SPEC.md (REQ-09, TASK-41, DEC-FIN-01).
 * Invariante: Cero botones DIAN 'muertos' en modo no-FEV. Comprobante Interno con desglose claro de IVA 19% y exportación CSV.
 */

export interface FinancialSummaryCards {
  accrualRevenueCop: number; // Devengado: valor total de servicios completados
  cashCollectedCop: number;  // Caja: recaudos efectivamente liquidados
  gapCop: number;            // Diferencia (cuentas por cobrar / pendientes)
}

export interface InternalReceiptData {
  receiptNumber: string;
  clientName: string;
  salonName: string;
  dateIso: string;
  items: Array<{ serviceName: string; grossCop: number }>;
  subtotalCop: number;
  iva19Cop: number;
  tipCop: number;            // Propina exenta
  totalCop: number;
  isOfficialDianInvoice: boolean;
}

export function calculateFinancialCards(
  completedServicesTotal: number,
  cashAndGatewayReceiptsTotal: number
): FinancialSummaryCards {
  return {
    accrualRevenueCop: completedServicesTotal,
    cashCollectedCop: cashAndGatewayReceiptsTotal,
    gapCop: completedServicesTotal - cashAndGatewayReceiptsTotal,
  };
}

export function generateInternalReceipt(
  receiptNumber: string,
  clientName: string,
  salonName: string,
  items: Array<{ serviceName: string; priceWithTaxCop: number }>,
  tipCop: number = 0
): InternalReceiptData {
  let grossSum = 0;
  for (const item of items) {
    grossSum += item.priceWithTaxCop;
  }

  // Desglose matemático: base = grossSum / 1.19, IVA = grossSum - base
  const subtotal = Math.round((grossSum / 1.19) * 100) / 100;
  const iva = Math.round((grossSum - subtotal) * 100) / 100;
  const total = grossSum + tipCop;

  return {
    receiptNumber,
    clientName,
    salonName,
    dateIso: new Date().toISOString(),
    items: items.map((i) => ({ serviceName: i.serviceName, grossCop: i.priceWithTaxCop })),
    subtotalCop: subtotal,
    iva19Cop: iva,
    tipCop,
    totalCop: total,
    isOfficialDianInvoice: false, // Comprobante Interno operativo (no FEV)
  };
}

export function exportReceiptsToCsv(receipts: InternalReceiptData[]): string {
  const headers = "Numero,Fecha,Cliente,Subtotal,IVA_19,Propina,Total";
  const rows = receipts.map(
    (r) =>
      `"${r.receiptNumber}","${r.dateIso.split("T")[0]}","${r.clientName}",${r.subtotalCop},${r.iva19Cop},${r.tipCop},${r.totalCop}`
  );
  return [headers, ...rows].join("\n");
}
