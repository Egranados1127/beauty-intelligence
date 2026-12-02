"""Servicio de Gestión Multi-Tenant con Política de Aislamiento Inviolable (PEP).
Fuente Única de Verdad: SPEC.md (REQ-01, TASK-03, SEC-MVP-01, VETO-01).
Invariante: Retorna 404 Not Found (CrossTenantAccessError) ante cualquier intento de acceso cross-tenant.
"""
from __future__ import annotations

from typing import Dict, List, Optional
from uuid import UUID

from src.core.iam.domain.models import Branch, Professional, Tenant, User
from src.shared_kernel.domain.exceptions import CrossTenantAccessError


class TenantService:
    """Gestiona el ciclo de vida de Tenants, Sucursales y Profesionales con enforcement de frontera."""

    def __init__(self) -> None:
        self._tenants: Dict[UUID, Tenant] = {}
        self._branches: Dict[UUID, Branch] = {}
        self._professionals: Dict[UUID, Professional] = {}

    def create_tenant(self, tenant: Tenant) -> Tenant:
        self._tenants[tenant.id] = tenant
        return tenant

    def create_branch(self, branch: Branch, caller_tenant_id: UUID) -> Branch:
        if branch.tenant_id != caller_tenant_id:
            raise CrossTenantAccessError("Tenant", str(branch.tenant_id))
        self._branches[branch.id] = branch
        return branch

    def get_tenant_by_id(self, tenant_id: UUID, caller_tenant_id: Optional[UUID] = None) -> Tenant:
        tenant = self._tenants.get(tenant_id)
        if tenant is None:
            raise CrossTenantAccessError("Tenant", str(tenant_id))
        # Si no es superadmin (caller_tenant_id provisto) y difiere -> 404
        if caller_tenant_id is not None and tenant.id != caller_tenant_id:
            raise CrossTenantAccessError("Tenant", str(tenant_id))
        return tenant

    def get_branch_by_id(self, branch_id: UUID, caller_tenant_id: UUID) -> Branch:
        branch = self._branches.get(branch_id)
        if branch is None:
            raise CrossTenantAccessError("Branch", str(branch_id))
        if branch.tenant_id != caller_tenant_id:
            # VETO-01 / SEC-MVP-01: Prohibido retornar 403; retornar 404 Not Found
            raise CrossTenantAccessError("Branch", str(branch_id))
        return branch

    def register_professional(self, pro: Professional, caller_tenant_id: UUID) -> Professional:
        if pro.tenant_id != caller_tenant_id:
            raise CrossTenantAccessError("Tenant", str(pro.tenant_id))
        self._professionals[pro.id] = pro
        return pro

    def get_professional_by_id(self, pro_id: UUID, caller_tenant_id: UUID) -> Professional:
        pro = self._professionals.get(pro_id)
        if pro is None:
            raise CrossTenantAccessError("Professional", str(pro_id))
        if pro.tenant_id != caller_tenant_id:
            raise CrossTenantAccessError("Professional", str(pro_id))
        return pro
