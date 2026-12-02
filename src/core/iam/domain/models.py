"""Modelos de Dominio de Identidad, Acceso y Estructura Organizacional (core_iam).
Fuente Única de Verdad: SPEC.md (REQ-01, TASK-01, TASK-03, SEC-MVP-01).
Invariante: Todas las entidades multi-tenant poseen tenant_id inmutable y validación PEP.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional, Set
from uuid import UUID, uuid4


@dataclass
class Tenant:
    id: UUID = field(default_factory=uuid4)
    slug: str = ""
    legal_name: str = ""
    commercial_name: str = ""
    subscription_plan: str = "BOUTIQUE_PRO"  # STARTER_SOLO, BOUTIQUE_PRO, ESTUDIO_CRECIMIENTO, MULTISEDE
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Branch:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    name: str = ""
    city: str = "Bogotá, D.C."
    address: str = ""
    phone: str = ""
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class User:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    email: str = ""
    full_name: str = ""
    role: str = "PROFESSIONAL"  # SUPERADMIN, OWNER, BRANCH_MANAGER, PROFESSIONAL, CLIENT
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Professional:
    id: UUID = field(default_factory=uuid4)
    tenant_id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    display_name: str = ""
    commission_scheme: str = "SALARY_PLUS_GOAL"  # SALARY_PLUS_GOAL, PCT_NET_SUPPLIES, CHAIR_RENTAL
    skills: Set[str] = field(default_factory=set)
    branch_ids: Set[UUID] = field(default_factory=set)
    is_active: bool = True
