"""Relay de Transactional Outbox y Envoltorio CloudEvents 1.0.
Fuente Única de Verdad: SPEC.md (REQ-02, TASK-05, CONTRATOS/events/asyncapi_cloudevents_v1.yaml).
Invariante: CloudEvents 1.0 con atributos obligatorios tenantid y traceparent W3C.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import UUID, uuid4


@dataclass
class CloudEventEnvelope:
    """Envoltorio estricto CNCF CloudEvents 1.0 según asyncapi_cloudevents_v1.yaml."""
    type: str
    data: Dict[str, Any]
    tenantid: str
    traceparent: str
    source: str = "/beauty-intelligence/backend"
    id: str = field(default_factory=lambda: str(uuid4()))
    specversion: str = "1.0"
    datacontenttype: str = "application/json"
    time: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "specversion": self.specversion,
            "id": self.id,
            "source": self.source,
            "type": self.type,
            "time": self.time,
            "datacontenttype": self.datacontenttype,
            "tenantid": self.tenantid,
            "traceparent": self.traceparent,
            "data": self.data,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False)


@dataclass
class OutboxRecord:
    """Representación de un registro en la tabla core_iam.outbox_events."""
    id: UUID
    tenant_id: UUID
    event_type: str
    aggregate_type: str
    aggregate_id: UUID
    payload: Dict[str, Any]
    traceparent: str
    status: str = "PENDING"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    published_at: Optional[datetime] = None
    retry_count: int = 0
    error_detail: Optional[str] = None

    def to_cloudevent(self) -> CloudEventEnvelope:
        return CloudEventEnvelope(
            id=str(self.id),
            type=self.event_type,
            data=self.payload,
            tenantid=str(self.tenant_id),
            traceparent=self.traceparent,
            time=self.created_at.isoformat(),
        )
