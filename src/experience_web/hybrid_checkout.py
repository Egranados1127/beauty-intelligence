"""Checkout Híbrido y Verificador Anti PAN/CVV en Frontend (TASK-38, VETO-08).
"""
import uuid
from typing import Dict, Any, List


def create_checkout_session(
    appointment_id: str,
    amount_cop: int,
    method: str,
) -> Dict[str, Any]:
    return {
        "method": method,
        "appointment_id": appointment_id,
        "amount_cop": amount_cop,
        "idempotency_key": f"idemp-{uuid.uuid4()}",
        "is_confirmed": False,
    }


def assert_zero_pan_cvv_inputs_in_dom(form_element: Any) -> bool:
    card_selectors = [
        'input[name*="pan"]',
        'input[name*="card"]',
        'input[name*="cvv"]',
        'input[name*="cvc"]',
        'input[autocomplete="cc-number"]',
    ]
    for sel in card_selectors:
        matches = form_element.query_selector_all(sel)
        if matches and len(matches) > 0:
            raise ValueError(f"VETO-08 VIOLATION: Se detectó campo prohibido de tarjeta en el DOM: '{sel}'")
    return True
