"""Libro Mayor de Auditoría Inmutable WORM con Cadena de Hash Criptográfica SHA-256.
Fuente Única de Verdad: SPEC.md (REQ-13, TASK-43, SEC-MVP-10, SEC-MVP-11, DEC-SEC-03).
Invariantes:
1. Append-Only estricto: cero UPDATE o DELETE.
2. Cada registro enlaza el hash criptográfico SHA-256 del registro precedente (Hash-Chain).
3. Hash de génesis: 64 ceros hexadecimales ("0" * 64).
4. Verificación matemática de integridad de extremo a extremo (0 falsos negativos ante manipulación).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from src.shared_kernel.domain.exceptions import SecurityAuditError

GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class WormAuditEntry:
    """Registro inmutable de auditoría con sello criptográfico."""
    sequence_number: int
    prev_hash: str
    tenant_id: UUID
    actor_id: str
    actor_role: str
    action: str
    resource: str
    timestamp_utc: str
    details: Dict[str, Any]
    entry_hash: str

    @classmethod
    def calculate_hash(
        cls,
        sequence_number: int,
        prev_hash: str,
        tenant_id: UUID,
        actor_id: str,
        actor_role: str,
        action: str,
        resource: str,
        timestamp_utc: str,
        details: Dict[str, Any],
    ) -> str:
        """Calcula el hash canónico SHA-256 de forma determinística."""
        # Serialización canónica con claves ordenadas para evitar variaciones de whitespace
        canonical_details = json.dumps(details, sort_keys=True, separators=(",", ":"))
        payload = (
            f"{sequence_number}|{prev_hash}|{str(tenant_id)}|{actor_id}|"
            f"{actor_role}|{action}|{resource}|{timestamp_utc}|{canonical_details}"
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def verify_integrity(self, expected_prev_hash: str) -> bool:
        """Verifica que el hash coincida con el payload y que el prev_hash sea el esperado."""
        if self.prev_hash != expected_prev_hash:
            return False
        recalculated = self.calculate_hash(
            sequence_number=self.sequence_number,
            prev_hash=self.prev_hash,
            tenant_id=self.tenant_id,
            actor_id=self.actor_id,
            actor_role=self.actor_role,
            action=self.action,
            resource=self.resource,
            timestamp_utc=self.timestamp_utc,
            details=self.details,
        )
        return recalculated == self.entry_hash


class WormAuditLedger:
    """Almacén de auditoría WORM en memoria / adaptador de base de datos con verificación de cadena."""

    def __init__(self) -> None:
        self._chain: List[WormAuditEntry] = []
        self._current_sequence: int = 0
        self._last_hash: str = GENESIS_HASH

    @property
    def length(self) -> int:
        return len(self._chain)

    @property
    def latest_entry(self) -> Optional[WormAuditEntry]:
        return self._chain[-1] if self._chain else None

    def append(
        self,
        tenant_id: UUID,
        actor_id: str,
        actor_role: str,
        action: str,
        resource: str,
        details: Optional[Dict[str, Any]] = None,
        timestamp: Optional[datetime] = None,
    ) -> WormAuditEntry:
        """Agrega un nuevo registro sellado criptográficamente al final de la cadena."""
        self._current_sequence += 1
        seq = self._current_sequence
        prev_h = self._last_hash

        ts_str = (
            timestamp.astimezone(timezone.utc).isoformat()
            if timestamp
            else datetime.now(timezone.utc).isoformat()
        )
        clean_details = details or {}

        entry_hash = WormAuditEntry.calculate_hash(
            sequence_number=seq,
            prev_hash=prev_h,
            tenant_id=tenant_id,
            actor_id=actor_id,
            actor_role=actor_role,
            action=action,
            resource=resource,
            timestamp_utc=ts_str,
            details=clean_details,
        )

        entry = WormAuditEntry(
            sequence_number=seq,
            prev_hash=prev_h,
            tenant_id=tenant_id,
            actor_id=actor_id,
            actor_role=actor_role,
            action=action,
            resource=resource,
            timestamp_utc=ts_str,
            details=clean_details,
            entry_hash=entry_hash,
        )

        self._chain.append(entry)
        self._last_hash = entry_hash
        return entry

    def verify_chain(self) -> bool:
        """Audita toda la cadena desde el bloque génesis. Lanza SecurityAuditError ante cualquier alteración."""
        expected_prev = GENESIS_HASH
        for idx, entry in enumerate(self._chain, start=1):
            if entry.sequence_number != idx:
                raise SecurityAuditError(
                    detail=f"Discrepancia en secuencia: esperado {idx}, encontrado {entry.sequence_number}."
                )
            if not entry.verify_integrity(expected_prev):
                raise SecurityAuditError(
                    detail=f"Violación de integridad WORM detectada en secuencia #{entry.sequence_number}."
                )
            expected_prev = entry.entry_hash
        return True
