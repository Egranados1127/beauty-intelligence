"""Dominio de Gestión de Solicitudes ARCO (Habeas Data Colombia Ley 1581 de 2012 / SIC).
Fuente Única de Verdad: SPEC.md (REQ-13, TASK-45, SEC-MVP-09, DEC-SEC-03).
Invariantes:
1. Plazo legal máximo: 10 días hábiles para Consultas (Art. 14), 15 días hábiles para Reclamos/Supresión (Art. 15).
2. Marcación obligatoria en base de datos: 'RECLAMO EN TRAMITE' durante el ciclo de investigación.
3. Función 'beauty_anonymizer': anonimización irreversible de PII preservando registros contables/tributarios DIAN.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

from src.shared_kernel.domain.calendar import ColombiaCalendarService
from src.shared_kernel.domain.exceptions import ValidationError


class ArcoRequestType(str, Enum):
    """Tipos de derecho de Habeas Data bajo Ley 1581."""
    ACCESO_CONSULTA = "ACCESO_CONSULTA"          # Art. 14: 10 días hábiles
    RECTIFICACION = "RECTIFICACION"              # Art. 15: 15 días hábiles
    SUPRESION = "SUPRESION"                      # Art. 15: 15 días hábiles
    REVOCATORIA_CONSENTIMIENTO = "REVOCATORIA"  # Art. 15: 15 días hábiles


class ArcoStatus(str, Enum):
    RECIBIDO = "RECIBIDO"
    RECLAMO_EN_TRAMITE = "RECLAMO_EN_TRAMITE"    # Marca legal obligatoria
    RESUELTO_FAVORABLE = "RESUELTO_FAVORABLE"
    RESUELTO_DESFAVORABLE = "RESUELTO_DESFAVORABLE"
    PRORROGADO = "PRORROGADO"


@dataclass
class ArcoRequest:
    """Solicitud formal de Habeas Data ARCO."""
    request_id: UUID
    tenant_id: UUID
    client_id: UUID
    request_type: ArcoRequestType
    filing_date: date
    due_date: date
    status: ArcoStatus = ArcoStatus.RECIBIDO
    resolution_notes: Optional[str] = None
    resolved_at: Optional[datetime] = None

    @classmethod
    def create(
        cls,
        tenant_id: UUID,
        client_id: UUID,
        request_type: ArcoRequestType,
        filing_date: date,
        calendar_service: Optional[ColombiaCalendarService] = None,
    ) -> ArcoRequest:
        """Crea una solicitud calculando el SLA legal en días hábiles colombianos."""
        calendar = calendar_service or ColombiaCalendarService()

        # Art. 14: 10 días hábiles para consultas; Art. 15: 15 días hábiles para reclamos y supresión
        legal_days = 10 if request_type == ArcoRequestType.ACCESO_CONSULTA else 15
        due_date = calendar.add_business_days(filing_date, legal_days)

        status = (
            ArcoStatus.RECLAMO_EN_TRAMITE
            if request_type in (ArcoRequestType.RECTIFICACION, ArcoRequestType.SUPRESION)
            else ArcoStatus.RECIBIDO
        )

        return cls(
            request_id=uuid4(),
            tenant_id=tenant_id,
            client_id=client_id,
            request_type=request_type,
            filing_date=filing_date,
            due_date=due_date,
            status=status,
        )

    def is_overdue(self, current_date: date) -> bool:
        """Determina si la solicitud superó el SLA legal permitido sin respuesta."""
        if self.status in (ArcoStatus.RESUELTO_FAVORABLE, ArcoStatus.RESUELTO_DESFAVORABLE):
            return False
        return current_date > self.due_date


class BeautyAnonymizer:
    """Servicio de destrucción irreversible de PII (Directiva SIC / GDPR Right to be Forgotten)."""

    @staticmethod
    def anonymize_client_pii(
        client_id: UUID,
        raw_client_record: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Transforma un registro de cliente en su forma anónima contable.
        Preserva montos, fechas e identificadores foráneos para el balance DIAN,
        destruyendo nombre, cédula, teléfono, email y fotos.
        """
        short_id = str(client_id).split("-")[0]
        anonymized = dict(raw_client_record)

        anonymized["full_name"] = f"ANON-{short_id.upper()}"
        anonymized["email"] = f"anon-{short_id}@anonymized.beautyintelligence.co"
        anonymized["phone"] = None
        anonymized["identification_number"] = None
        anonymized["address"] = None
        anonymized["birthday"] = None
        anonymized["profile_photo_url"] = None
        anonymized["is_anonymized"] = True
        anonymized["anonymized_at_utc"] = datetime.now(timezone.utc).isoformat()

        return anonymized
