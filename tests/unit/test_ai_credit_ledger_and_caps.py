"""Pruebas Unitarias para Libro Mayor de Créditos IA y Hard-Caps Anti-Abuso (TASK-29).
"""
from uuid import uuid4
import pytest

from src.ai_engine.finops.credit_ledger import (
    AICreditExhaustedError,
    AICreditLedger,
    AntiAbuseLimitReachedError,
    PublicTryOnAntiAbuseGate,
)


def test_credit_ledger_hold_commit_and_rollback():
    tenant_id = uuid4()
    # Plan Boutique Pro inicia con 100 créditos
    ledger = AICreditLedger(tenant_id=tenant_id, plan_name="BOUTIQUE_PRO")
    assert ledger.available_balance == 100

    corr_id_1 = uuid4()
    # 1. HOLD: Reserva 1 crédito
    ledger.hold_credit(corr_id_1, credits=1)
    assert ledger.active_holds == 1
    assert ledger.available_balance == 99
    assert ledger.total_balance == 100

    # 2. COMMIT: Generación exitosa -> Consume definitivamente
    ledger.commit_credit(corr_id_1, credits=1)
    assert ledger.active_holds == 0
    assert ledger.available_balance == 99
    assert ledger.total_balance == 99

    corr_id_2 = uuid4()
    # 3. HOLD y posterior ROLLBACK (ej. fallo o timeout de GPU)
    ledger.hold_credit(corr_id_2, credits=1)
    assert ledger.available_balance == 98
    ledger.rollback_credit(corr_id_2, credits=1)
    # Debe restaurarse íntegro el crédito disponible
    assert ledger.active_holds == 0
    assert ledger.available_balance == 99
    assert ledger.total_balance == 99


def test_public_tryon_anti_abuse_caps():
    gate = PublicTryOnAntiAbuseGate()
    token = "turnstile_session_123"

    # Permite 2 pruebas anónimas
    assert gate.record_anonymous_trial(token) == 1
    assert gate.record_anonymous_trial(token) == 2

    # Tercer intento anónimo bloqueado (exige OTP)
    with pytest.raises(AntiAbuseLimitReachedError) as exc1:
        gate.record_anonymous_trial(token)
    assert exc1.value.status == 429

    # Con teléfono verificado por OTP, permite hasta 3 pruebas extra
    phone = "+573004445566"
    assert gate.record_otp_trial(phone) == 1
    assert gate.record_otp_trial(phone) == 2
    assert gate.record_otp_trial(phone) == 3

    # Cuarta prueba con OTP bloqueada
    with pytest.raises(AntiAbuseLimitReachedError) as exc2:
        gate.record_otp_trial(phone)
    assert exc2.value.status == 429
