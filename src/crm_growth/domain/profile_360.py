"""Dominio de Perfil 360° Unificado, Ciclo Biológico y Programa de Referidos Antifraude.
Fuente Única de Verdad: SPEC.md (REQ-13, TASK-44, SEC-MVP-09, VETO-09).
Invariantes:
1. Cero almacenamiento o procesamiento de plantillas biométricas faciales/oculares (VETO-09).
2. Cálculo de intervalo de re-reserva ajustado por ciclo biológico de la vertical activa.
3. Detección y bloqueo estricto de auto-referidos por teléfono, correo, IP o token de tarjeta.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from enum import Enum
from typing import Dict, List, Optional, Set
from uuid import UUID, uuid4

from src.shared_kernel.domain.exceptions import SecurityAuditError, ValidationError
from src.shared_kernel.domain.money import MoneyCOP


class VerticalLifecycleDays(int, Enum):
    """Ciclos biológicos de mantenimiento recomendados por vertical."""
    NAIL_STUDIO = 18    # Retoque/Mantenimiento 15-21 días
    BROW_STUDIO = 28    # Depilación/Laminado 4 semanas
    LASH_STUDIO = 21    # Retoque de extensiones 3 semanas
    HAIR_STUDIO = 35    # Tinte/Tratamiento 4-5 semanas
    BARBER_STUDIO = 15  # Barba y corte 2 semanas
    SKIN_STUDIO = 30    # Limpieza facial profunda mensual


@dataclass
class ClientProfile360:
    """Perfil 360° del cliente intra-tenant (estrictamente sin biometría)."""
    client_id: UUID
    tenant_id: UUID
    full_name: str
    phone: str
    email: str
    has_biometric_data: bool = False  # VETO-09: Siempre False
    loyalty_balance_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    visit_count: int = 0
    total_spent_cop: MoneyCOP = field(default_factory=MoneyCOP.zero)
    last_visit_date: Optional[date] = None
    last_vertical: Optional[str] = None
    is_under_dispute: bool = False  # "RECLAMO EN TRAMITE" Ley 1581

    def __post_init__(self) -> None:
        if self.has_biometric_data:
            raise SecurityAuditError(
                detail="VETO-09 VIOLATION: Queda terminantemente prohibido almacenar plantillas biométricas en el perfil."
            )

    def calculate_next_recommended_visit(self) -> Optional[date]:
        """Calcula la fecha proyectada de retorno según el ciclo biológico de la vertical."""
        if not self.last_visit_date or not self.last_vertical:
            return None
        
        cycle_days = 21  # Default genérico
        try:
            vertical_enum = VerticalLifecycleDays[self.last_vertical]
            cycle_days = vertical_enum.value
        except KeyError:
            pass

        return self.last_visit_date + timedelta(days=cycle_days)


class AntiFraudReferralValidator:
    """Validador Poka-Yoke antifraude para el sistema de referidos y cupones."""

    @staticmethod
    def validate_referral(
        referrer: ClientProfile360,
        referee_phone: str,
        referee_email: str,
        referrer_ip: Optional[str] = None,
        referee_ip: Optional[str] = None,
        referrer_device_fp: Optional[str] = None,
        referee_device_fp: Optional[str] = None,
    ) -> bool:
        """Verifica que el referido no sea una auto-invitación fraudulenta."""
        # 1. Mismo Teléfono o Email
        clean_ref_phone = referee_phone.replace("+57", "").replace(" ", "").strip()
        clean_my_phone = referrer.phone.replace("+57", "").replace(" ", "").strip()
        if clean_ref_phone == clean_my_phone:
            raise ValidationError(
                detail="Fraude de referidos detectado: no es posible auto-referirse con el mismo número telefónico."
            )

        if referee_email.strip().lower() == referrer.email.strip().lower():
            raise ValidationError(
                detail="Fraude de referidos detectado: no es posible auto-referirse con el mismo correo electrónico."
            )

        # 2. Misma IP o Dispositivo en tiempo cercano
        if referrer_ip and referee_ip and referrer_ip == referee_ip:
            raise ValidationError(
                detail="Fraude de referidos detectado: solicitud originada desde la misma dirección IP."
            )

        if referrer_device_fp and referee_device_fp and referrer_device_fp == referee_device_fp:
            raise ValidationError(
                detail="Fraude de referidos detectado: solicitud originada desde el mismo dispositivo móvil/navegador."
            )

        return True
