"""Pruebas Unitarias para Auditoría Inmutable WORM con Hash-Chain SHA-256 (TASK-43, SEC-MVP-10, SEC-MVP-11).
"""
from uuid import uuid4
import pytest

from src.core.iam.infrastructure.worm_audit import (
    GENESIS_HASH,
    WormAuditEntry,
    WormAuditLedger,
)
from src.shared_kernel.domain.exceptions import SecurityAuditError


def test_worm_audit_ledger_genesis_and_chaining():
    ledger = WormAuditLedger()
    t_id = uuid4()

    entry1 = ledger.append(
        tenant_id=t_id,
        actor_id="user-1",
        actor_role="SALON_ADMIN",
        action="UPDATE_PRICE",
        resource="service:manicura-rusa",
        details={"old_price": 50000, "new_price": 55000},
    )

    assert entry1.sequence_number == 1
    assert entry1.prev_hash == GENESIS_HASH
    assert len(entry1.entry_hash) == 64

    entry2 = ledger.append(
        tenant_id=t_id,
        actor_id="user-1",
        actor_role="SALON_ADMIN",
        action="CREATE_APPOINTMENT",
        resource="appointment:apt-101",
        details={"client": "Camila", "amount": 120000},
    )

    assert entry2.sequence_number == 2
    assert entry2.prev_hash == entry1.entry_hash
    assert ledger.length == 2

    # Verificación de cadena íntegra
    assert ledger.verify_chain() is True


def test_worm_tamper_detection_in_payload():
    ledger = WormAuditLedger()
    t_id = uuid4()

    ledger.append(tenant_id=t_id, actor_id="u1", actor_role="ADMIN", action="A1", resource="r1")
    ledger.append(tenant_id=t_id, actor_id="u2", actor_role="ADMIN", action="A2", resource="r2")
    ledger.append(tenant_id=t_id, actor_id="u3", actor_role="ADMIN", action="A3", resource="r3")

    assert ledger.verify_chain() is True

    # Intento malicioso de alterar un detalle en el registro #2
    corrupted_entry = WormAuditEntry(
        sequence_number=2,
        prev_hash=ledger._chain[1].prev_hash,
        tenant_id=t_id,
        actor_id="u2",
        actor_role="ADMIN",
        action="A2_ALTERED",
        resource="r2",
        timestamp_utc=ledger._chain[1].timestamp_utc,
        details={"malicious": True},
        entry_hash=ledger._chain[1].entry_hash,  # Mantiene el hash viejo
    )
    ledger._chain[1] = corrupted_entry

    # El verificador debe detectar la alteración inmediatamente
    with pytest.raises(SecurityAuditError, match="Violación de integridad WORM"):
        ledger.verify_chain()


def test_worm_tamper_detection_on_deletion():
    ledger = WormAuditLedger()
    t_id = uuid4()

    ledger.append(tenant_id=t_id, actor_id="u1", actor_role="ADMIN", action="A1", resource="r1")
    ledger.append(tenant_id=t_id, actor_id="u2", actor_role="ADMIN", action="A2", resource="r2")
    ledger.append(tenant_id=t_id, actor_id="u3", actor_role="ADMIN", action="A3", resource="r3")

    # Intento de borrar el registro del medio (#2)
    del ledger._chain[1]

    # Discrepancia en secuencia y hash roto
    with pytest.raises(SecurityAuditError):
        ledger.verify_chain()
