"""Pruebas Unitarias para Aislamiento Multi-Tenant y PEP (TASK-03 / SEC-MVP-01).
Invariante VETO-01: Prohibido retornar 403 Forbidden; retornar 404 Not Found para evitar enumeración.
"""
from uuid import uuid4
import pytest

from src.core.iam.domain.models import Branch, Tenant
from src.core.iam.services.tenant_service import TenantService
from src.shared_kernel.domain.exceptions import CrossTenantAccessError


def test_cross_tenant_access_returns_404_not_found():
    service = TenantService()
    tenant_a_id = uuid4()
    tenant_b_id = uuid4()

    t_a = Tenant(id=tenant_a_id, slug="salon-a", commercial_name="Salón A")
    t_b = Tenant(id=tenant_b_id, slug="salon-b", commercial_name="Salón B")
    service.create_tenant(t_a)
    service.create_tenant(t_b)

    branch_a = Branch(id=uuid4(), tenant_id=tenant_a_id, name="Sede Norte A")
    service.create_branch(branch_a, caller_tenant_id=tenant_a_id)

    # El Tenant B intenta consultar la sede del Tenant A
    with pytest.raises(CrossTenantAccessError) as exc_info:
        service.get_branch_by_id(branch_a.id, caller_tenant_id=tenant_b_id)

    err = exc_info.value
    # Comprobar código de estado 404 estricto (anti-enumeración)
    assert err.status == 404
    assert err.title == "Recurso No Encontrado"
    assert "no fue encontrado" in err.detail


def test_tenant_creation_and_authorized_lookup():
    service = TenantService()
    tenant_id = uuid4()
    t = Tenant(id=tenant_id, slug="boutique-spa", commercial_name="Boutique Spa")
    service.create_tenant(t)

    retrieved = service.get_tenant_by_id(tenant_id, caller_tenant_id=tenant_id)
    assert retrieved.slug == "boutique-spa"
