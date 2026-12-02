"""Motor de Base de Datos Asíncrono compatible con PgBouncer en Transaction Mode.
Fuente Única de Verdad: SPEC.md (REQ-01, TASK-02, SRE-MVP-06, DEC-BE-01).
Invariante: statement_cache_size=0, pool_pre_ping=True y pool_recycle=300s.
"""
from __future__ import annotations

import os
from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def get_database_url() -> str:
    """Obtiene la URL de conexión a PostgreSQL.
    Por defecto usa asyncpg. En local/test puede sobreescribirse con DATABASE_URL.
    """
    url = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://beauty_app_rw:beauty_app_rw_secret@localhost:6432/beauty_intelligence",
    )
    # Asegurar driver asyncpg si viene como postgresql://
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return url


def create_db_engine(db_url: Optional[str] = None) -> AsyncEngine:
    """Crea un AsyncEngine de SQLAlchemy 2.0 optimizado para PgBouncer (:6432) en Transaction Mode."""
    url = db_url or get_database_url()

    # Invariante PgBouncer: statement_cache_size=0 previene colisión de sentencias preparadas en el pool
    connect_args = {
        "statement_cache_size": 0,
        "prepared_statement_cache_size": 0,
    }

    # Soporte para SQLite en pruebas unitarias si la URL es sqlite+aiosqlite
    if "sqlite" in url:
        connect_args = {}

    engine = create_async_engine(
        url,
        echo=os.getenv("SQL_ECHO", "false").lower() == "true",
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=int(os.getenv("DB_POOL_SIZE", "20")),
        max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")),
        connect_args=connect_args,
    )
    return engine


# Engine global para el servicio backend
global_engine: Optional[AsyncEngine] = None
global_session_factory: Optional[async_sessionmaker[AsyncSession]] = None


def get_session_factory(engine: Optional[AsyncEngine] = None) -> async_sessionmaker[AsyncSession]:
    global global_engine, global_session_factory
    if engine is not None:
        return async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    if global_session_factory is None:
        if global_engine is None:
            global_engine = create_db_engine()
        global_session_factory = async_sessionmaker(bind=global_engine, class_=AsyncSession, expire_on_commit=False)
    return global_session_factory


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency injection generator para FastAPI."""
    factory = get_session_factory()
    async with factory() as session:
        yield session
