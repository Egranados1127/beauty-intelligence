/**
 * Lógica de Checkout Híbrido: QR Bre-B con SSE + Wompi BYO Pure Redirect (SAQ A).
 * Fuente Única de Verdad: SPEC.md (REQ-07, TASK-20, TASK-38, SEC-MVP-14, VETO-08).
 * Invariante: Cero inputs de tarjeta en el cliente frontend. Toda transacción con tarjeta se delega al checkout seguro de Wompi.
 */

export interface CheckoutPaymentState {
  method: "BRE_B_QR" | "WOMPI_REDIRECT";
  appointmentId: string;
  amountCop: number;
  idempotencyKey: string;
  wompiRedirectUrl?: string;
  breBQrPayload?: string;
  isConfirmed: boolean;
  error?: string;
}

export function createCheckoutSession(
  appointmentId: string,
  amountCop: number,
  method: "BRE_B_QR" | "WOMPI_REDIRECT"
): CheckoutPaymentState {
  // Generación de Idempotency-Key única por sesión de pago
  const idempotencyKey = typeof crypto !== "undefined" && crypto.randomUUID
    ? crypto.randomUUID()
    : `idemp-${Date.now()}-${Math.random().toString(36).substring(2, 9)}`;

  return {
    method,
    appointmentId,
    amountCop,
    idempotencyKey,
    isConfirmed: false,
  };
}

/**
 * Validador de seguridad en el cliente: verifica que el formulario NO contenga inputs de PAN/CVV.
 */
export function assertZeroPanCvvInputsInDom(formElement: { querySelectorAll: (selector: string) => any[] }): boolean {
  const cardInputSelectors = [
    'input[name*="pan"]',
    'input[name*="card"]',
    'input[name*="cvv"]',
    'input[name*="cvc"]',
    'input[autocomplete="cc-number"]',
    'input[autocomplete="cc-csc"]',
  ];

  for (const selector of cardInputSelectors) {
    const matches = formElement.querySelectorAll(selector);
    if (matches && matches.length > 0) {
      throw new Error(`VETO-08 VIOLATION: Se detectó campo prohibido de tarjeta de crédito en el DOM: '${selector}'`);
    }
  }
  return true;
}
