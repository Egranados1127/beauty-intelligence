"""Pruebas Unitarias para Outbox CloudEvents 1.0 y TenantRedisClient (TASK-05).
"""
from uuid import uuid4
import pytest

from src.shared_kernel.infrastructure.cache.redis_client import TenantRedisClient
from src.shared_kernel.infrastructure.outbox.relay import CloudEventEnvelope, OutboxRecord


def test_cloudevent_envelope_structure():
    tid = uuid4()
    trace = "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
    evt = CloudEventEnvelope(
        type="co.beautyintelligence.booking.appointment_created.v1",
        data={"appointment_id": str(uuid4()), "service_name": "Manicura Rusa"},
        tenantid=str(tid),
        traceparent=trace,
    )

    doc = evt.to_dict()
    assert doc["specversion"] == "1.0"
    assert doc["datacontenttype"] == "application/json"
    assert doc["tenantid"] == str(tid)
    assert doc["traceparent"] == trace
    assert "data" in doc


def test_tenant_redis_client_isolation_and_kill_switch():
    import asyncio

    async def _test():
        t1 = uuid4()
        t2 = uuid4()

        client = TenantRedisClient(default_ttl_s=300)
        await client.set(t1, "user:1", {"name": "Camila"})
        await client.set(t2, "user:1", {"name": "Valentina"})

        val_t1 = await client.get(t1, "user:1")
        val_t2 = await client.get(t2, "user:1")

        # Aislamiento multi-tenant
        assert val_t1["name"] == "Camila"
        assert val_t2["name"] == "Valentina"

        # Kill-Switch: CACHE_TTL_S = 0
        kill_switch_client = TenantRedisClient(default_ttl_s=0)
        assert kill_switch_client.is_cache_disabled is True
        await kill_switch_client.set(t1, "user:1", {"name": "Ignored"})
        assert await kill_switch_client.get(t1, "user:1") is None

    asyncio.run(_test())
