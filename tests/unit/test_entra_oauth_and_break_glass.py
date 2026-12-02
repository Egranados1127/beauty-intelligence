"""Pruebas Unitarias para OAuth 2.1 con Microsoft Entra ID y Protocolo Break-Glass (TASK-42, TASK-43).
"""
import time
from uuid import UUID, uuid4
import pytest

from src.core.iam.domain.break_glass import (
    BreakGlassRegistry,
    BreakGlassSession,
    MAX_BREAK_GLASS_DURATION_SECONDS,
)
from src.core.iam.domain.oauth import (
    EntraTokenValidator,
    EntraUserClaims,
    generate_code_challenge_s256,
    verify_code_challenge_s256,
)
from src.shared_kernel.domain.exceptions import AuthenticationError, SecurityAuditError


def test_pkce_s256_generation_and_verification():
    # Verifier RFC 7636 (entre 43 y 128 chars)
    verifier = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"
    challenge = generate_code_challenge_s256(verifier)

    assert len(challenge) > 20
    assert verify_code_challenge_s256(verifier, challenge) is True
    assert verify_code_challenge_s256("wrong_verifier_12345678901234567890123456789012345", challenge) is False

    with pytest.raises(ValueError, match="RFC 7636"):
        generate_code_challenge_s256("too_short")


def test_entra_token_claims_validation():
    validator = EntraTokenValidator()
    t_id = uuid4()
    now = time.time()

    valid_payload = {
        "sub": "user-entra-123",
        "email": "carlos@spa.com",
        "tenant_id": str(t_id),
        "roles": ["SALON_ADMIN"],
        "iss": "https://login.microsoftonline.com/tenant-guid/v2.0",
        "aud": "api://beauty-intelligence-backend",
        "exp": now + 3600,
    }

    claims = validator.validate_claims(valid_payload)
    assert claims.sub == "user-entra-123"
    assert claims.tenant_id == t_id
    assert claims.roles == ["SALON_ADMIN"]
    assert claims.is_expired is False
    assert claims.is_break_glass_actor is False


def test_entra_token_validation_failures():
    validator = EntraTokenValidator()
    now = time.time()

    # Expirado
    with pytest.raises(AuthenticationError, match="expirado"):
        validator.validate_claims({
            "sub": "u1", "tenant_id": str(uuid4()),
            "iss": "https://login.microsoftonline.com/",
            "aud": "api://beauty-intelligence-backend",
            "exp": now - 100,
        })

    # Audiencia no autorizada
    with pytest.raises(AuthenticationError, match="Audiencia no autorizada"):
        validator.validate_claims({
            "sub": "u1", "tenant_id": str(uuid4()),
            "iss": "https://login.microsoftonline.com/",
            "aud": "api://other-system",
            "exp": now + 100,
        })

    # Emisor no confiable
    with pytest.raises(AuthenticationError, match="Emisor .* no confiable"):
        validator.validate_claims({
            "sub": "u1", "tenant_id": str(uuid4()),
            "iss": "https://malicious-issuer.com/",
            "aud": "api://beauty-intelligence-backend",
            "exp": now + 100,
        })


def test_break_glass_session_lifecycle_and_max_duration():
    registry = BreakGlassRegistry()
    operator_id = uuid4()
    target_tenant = uuid4()

    # Validación de duración máxima de 4 horas
    with pytest.raises(ValueError, match="excede el máximo permitido de 4 horas"):
        registry.start_session(
            operator_id=operator_id,
            operator_email="secops@beauty.co",
            target_tenant_id=target_tenant,
            reason="Investigación de incidente urgente en base de datos",
            ticket_reference="INC-9999",
            duration_seconds=MAX_BREAK_GLASS_DURATION_SECONDS + 1,
        )

    # Inicio de sesión válida
    session = registry.start_session(
        operator_id=operator_id,
        operator_email="secops@beauty.co",
        target_tenant_id=target_tenant,
        reason="Investigación de incidente urgente en base de datos",
        ticket_reference="INC-12345",
        duration_seconds=7200,  # 2 horas
    )

    assert session.is_active is True
    act_claim = session.to_act_claim()
    assert act_claim["sub"] == str(operator_id)
    assert act_claim["ticket"] == "INC-12345"
    assert act_claim["target_tenant"] == str(target_tenant)

    # Verificación en registro
    assert registry.is_session_valid(session.session_id) is True
    verified_session = registry.enforce_session(session.session_id)
    assert verified_session.session_id == session.session_id

    # Revocación inmediata en caliente
    registry.revoke_session(session.session_id, reason="Incidente controlado por cliente")
    assert registry.is_session_valid(session.session_id) is False

    with pytest.raises(SecurityAuditError, match="inactiva, revocada o expirada"):
        registry.enforce_session(session.session_id)
