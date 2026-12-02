"""Dominio de Autenticación y Autorización OAuth 2.1 con Microsoft Entra ID.
Fuente Única de Verdad: SPEC.md (REQ-13, TASK-42, SEC-MVP-12, DEC-SEC-01).
Invariantes: PKCE obligatorio con método S256 (RFC 7636 / OAuth 2.1), cero secretos en clientes públicos.
"""
from __future__ import annotations

import base64
import hashlib
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID

from src.shared_kernel.domain.exceptions import AuthenticationError


def generate_code_challenge_s256(code_verifier: str) -> str:
    """Calcula el code_challenge para PKCE usando SHA-256 (Base64-URL-encoded sin padding)."""
    if len(code_verifier) < 43 or len(code_verifier) > 128:
        raise ValueError("El code_verifier debe tener entre 43 y 128 caracteres (RFC 7636 §4.1).")
    digest = hashlib.sha256(code_verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def verify_code_challenge_s256(code_verifier: str, code_challenge: str) -> bool:
    """Verifica que el code_verifier corresponda al code_challenge enviado en la autorización."""
    expected = generate_code_challenge_s256(code_verifier)
    return expected == code_challenge


@dataclass(frozen=True)
class EntraUserClaims:
    """Claims extraídos y verificados de un token JWT emitido por Microsoft Entra ID."""
    sub: str
    email: str
    tenant_id: UUID
    roles: List[str] = field(default_factory=list)
    iss: str = ""
    aud: str = ""
    exp: int = 0
    act_claim: Optional[Dict[str, Any]] = None  # RFC 8693 token exchange actor (Break-Glass)

    @property
    def is_expired(self) -> bool:
        return time.time() >= self.exp

    @property
    def is_break_glass_actor(self) -> bool:
        """Determina si la sesión opera bajo protocolo Break-Glass."""
        return self.act_claim is not None and "break_glass_session_id" in self.act_claim


class EntraTokenValidator:
    """Validador estricto de tokens JWT Microsoft Entra ID (External ID y Workforce)."""

    def __init__(
        self,
        expected_issuer_prefix: str = "https://login.microsoftonline.com/",
        expected_audience: str = "api://beauty-intelligence-backend",
        clock_skew_seconds: int = 60,
    ) -> None:
        self.expected_issuer_prefix = expected_issuer_prefix
        self.expected_audience = expected_audience
        self.clock_skew_seconds = clock_skew_seconds

    def validate_claims(self, raw_claims: Dict[str, Any]) -> EntraUserClaims:
        """Valida claims sin dependencias externas inseguras."""
        # 1. Verificación de Expiración
        exp = raw_claims.get("exp")
        if not exp or not isinstance(exp, (int, float)):
            raise AuthenticationError(detail="Token sin timestamp de expiración válido ('exp').")
        
        now = time.time()
        if now > (exp + self.clock_skew_seconds):
            raise AuthenticationError(detail="El token JWT ha expirado.")

        # 2. Verificación de Audiencia
        aud = raw_claims.get("aud")
        if aud != self.expected_audience:
            raise AuthenticationError(
                detail=f"Audiencia no autorizada: esperado '{self.expected_audience}', recibido '{aud}'."
            )

        # 3. Verificación de Emisor
        iss = raw_claims.get("iss", "")
        if not iss.startswith(self.expected_issuer_prefix):
            raise AuthenticationError(
                detail=f"Emisor (iss) no confiable o no emitido por Microsoft Entra ID: '{iss}'."
            )

        # 4. Verificación de Sujeto y Tenant
        sub = raw_claims.get("sub")
        if not sub:
            raise AuthenticationError(detail="Token sin sujeto ('sub').")

        tenant_claim = raw_claims.get("tenant_id") or raw_claims.get("tid")
        if not tenant_claim:
            raise AuthenticationError(detail="Token sin reclamo de tenant_id/tid asociado.")

        try:
            tenant_uuid = UUID(str(tenant_claim))
        except ValueError:
            raise AuthenticationError(detail=f"Formato de tenant_id inválido en token: '{tenant_claim}'.")

        roles = raw_claims.get("roles", [])
        if isinstance(roles, str):
            roles = [roles]

        act_claim = raw_claims.get("act")

        return EntraUserClaims(
            sub=str(sub),
            email=str(raw_claims.get("email", raw_claims.get("preferred_username", ""))),
            tenant_id=tenant_uuid,
            roles=list(roles),
            iss=str(iss),
            aud=str(aud),
            exp=int(exp),
            act_claim=act_claim if isinstance(act_claim, dict) else None,
        )
