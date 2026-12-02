"""Pruebas Unitarias para Libro Mayor de Créditos IA y Hard-Caps Anti-Abuso (TASK-29).
"""
from datetime import datetime, timedelta, timezone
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
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc).timestamp()
    user_key = "user:+573004445566"

    # Permite exactamente 3 pruebas IA en ventana móvil de 15 días
    assert gate.record_user_trial(user_key, now_ts=t0) == 1
    assert gate.record_user_trial(user_key, now_ts=t0 + 60) == 2
    assert gate.record_user_trial(user_key, now_ts=t0 + 120) == 3

    q_full = gate.get_quota_status(user_key, now_ts=t0 + 180)
    assert q_full["limit"] == 3
    assert q_full["used"] == 3
    assert q_full["remaining"] == 0
    assert q_full["window_days"] == 15

    # Cuarta prueba dentro de 15 días bloqueada (HTTP 429)
    with pytest.raises(AntiAbuseLimitReachedError) as exc:
        gate.record_user_trial(user_key, now_ts=t0 + 3600)
    assert exc.value.status == 429

    # Al día 16 la ventana de 15 días se renueva automáticamente
    t_after_16d = t0 + (16 * 86400)
    q_renewed = gate.get_quota_status(user_key, now_ts=t_after_16d)
    assert q_renewed["remaining"] == 3
    assert gate.record_user_trial(user_key, now_ts=t_after_16d) == 1
