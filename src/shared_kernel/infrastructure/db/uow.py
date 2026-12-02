"""Unidad de Trabajo Atómica (AtomicUnitOfWork) con Inyección de Contexto Multi-Tenant.
Fuente Única de Verdad: SPEC.md (REQ-01, TASK-02, SEC-MVP-03, VETO-01).
Invariante: Inyecta set_config('app.tenant_id', :tenant_id, true) para activar RLS en PostgreSQL.
"""
from __future__ import annotations

from typing import Optional, Union
from uuid import UUID
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.shared_kernel.domain.exceptions import CrossTenantAccessError
from src.shared_kernel.infrastructure.db.session import get_session_factory


class AtomicUnitOfWork:
    """Manejador de contexto asíncrono que encapsula una transacción atómica.
    Inyecta app.tenant_id en la sesión mediante set_config con parámetro local=true,
    lo que garantiza aislamiento estricto por RLS en PostgreSQL sin contaminar el pool de PgBouncer.
    """

    def __init__(
        self,
        tenant_id: Optional[Union[UUID, str]] = None,
        session_factory: Optional[async_sessionmaker[AsyncSession]] = None,
        auto_commit: bool = False,
    ) -> None:
        self.tenant_id = str(tenant_id) if tenant_id is not None else None
        self._session_factory = session_factory or get_session_factory()
        self.session: Optional[AsyncSession] = None
        self._auto_commit = auto_commit
        self._is_committed = False

    async def __aenter__(self) -> "AtomicUnitOfWork":
        self.session = self._session_factory()
        # Iniciar transacción
        await self.session.begin()

        # Inyectar tenant_id en PostgreSQL si está configurado
        if self.tenant_id is not None:
            # Detectar si el backend es PostgreSQL o SQLite para pruebas
            bind = self.session.bind
            dialect_name = bind.dialect.name if bind else ""
            if "postgresql" in dialect_name:
                await self.session.execute(
                    text("SELECT set_config('app.tenant_id', :tid, true)"),
                    {"tid": self.tenant_id},
                )

        return self

    async def commit(self) -> None:
        if self.session is not None and not self._is_committed:
            await self.session.commit()
            self._is_committed = True

    async def rollback(self) -> None:
        if self.session is not None and not self._is_committed:
            await self.session.rollback()

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.session is not None:
            try:
                if exc_type is not None:
                    await self.rollback()
                elif self._auto_commit and not self._is_committed:
                    await self.commit()
            finally:
                await self.session.close()

    def verify_tenant_boundary(self, resource_tenant_id: Union[UUID, str]) -> None:
        """Verificación PEP en memoria de frontera multi-tenant.
        Lanza CrossTenantAccessError (404 Not Found) si hay discrepancia.
        """
        if self.tenant_id is None:
            return  # Modo superadmin / sin contexto tenant
        if str(resource_tenant_id) != self.tenant_id:
            raise CrossTenantAccessError(resource_type="TenantResource")
