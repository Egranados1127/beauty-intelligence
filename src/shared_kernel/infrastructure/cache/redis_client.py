"""Cliente de Caché Redis Aislado por Tenant con Interruptor de Emergencia (Kill-Switch).
Fuente Única de Verdad: SPEC.md (REQ-02, TASK-05, SRE-MVP-02, DEC-BE-03).
Invariante: Prefijo obligatorio 'tenant:{tenant_id}:{key}' y CACHE_TTL_S=0 como kill switch inmediato.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional, Union
from uuid import UUID


class TenantRedisClient:
    """Cliente de caché multi-tenant.
    Garantiza que ninguna clave se guarde o consulte sin prefijo de tenant_id.
    Soporta fallback en memoria para pruebas y modo seguro de desactivación (CACHE_TTL_S=0).
    """

    def __init__(self, default_ttl_s: Optional[int] = None) -> None:
        env_ttl = int(os.getenv("CACHE_TTL_S", "300"))
        self.ttl_s = default_ttl_s if default_ttl_s is not None else env_ttl
        # Almacenamiento en memoria para pruebas o fallback
        self._memory_store: Dict[str, Any] = {}

    @property
    def is_cache_disabled(self) -> bool:
        """Si CACHE_TTL_S == 0, el caché está completamente deshabilitado (Kill-Switch activo)."""
        return self.ttl_s <= 0

    def build_key(self, tenant_id: Union[UUID, str], key: str) -> str:
        tid_str = str(tenant_id).strip()
        if not tid_str:
            raise ValueError("tenant_id no puede ser vacío para operaciones de caché.")
        return f"tenant:{tid_str}:{key.strip()}"

    async def get(self, tenant_id: Union[UUID, str], key: str) -> Optional[Any]:
        if self.is_cache_disabled:
            return None
        full_key = self.build_key(tenant_id, key)
        return self._memory_store.get(full_key)

    async def set(
        self,
        tenant_id: Union[UUID, str],
        key: str,
        value: Any,
        ttl_s: Optional[int] = None,
    ) -> bool:
        effective_ttl = ttl_s if ttl_s is not None else self.ttl_s
        if effective_ttl <= 0:
            return False  # Bypass total de escritura
        full_key = self.build_key(tenant_id, key)
        self._memory_store[full_key] = value
        return True

    async def delete(self, tenant_id: Union[UUID, str], key: str) -> bool:
        full_key = self.build_key(tenant_id, key)
        return self._memory_store.pop(full_key, None) is not None

    async def flush_tenant(self, tenant_id: Union[UUID, str]) -> int:
        """Purga todas las claves de un tenant específico."""
        prefix = f"tenant:{str(tenant_id).strip()}:"
        keys_to_delete = [k for k in self._memory_store if k.startswith(prefix)]
        for k in keys_to_delete:
            del self._memory_store[k]
        return len(keys_to_delete)
