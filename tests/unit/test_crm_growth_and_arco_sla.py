"""Pruebas Unitarias para CRM Growth, Ciclo Biológico, Antifraude y ARCO Ley 1581 (TASK-44, TASK-45).
"""
from datetime import date
from uuid import uuid4
import pytest

from src.crm_growth.domain.arco import (
    ArcoRequest,
    ArcoRequestType,
    ArcoStatus,
    BeautyAnonymizer,
)
from src.crm_growth.domain.profile_360 import (
    AntiFraudReferralValidator,
    ClientProfile360,
    VerticalLifecycleDays,
)
from src.shared_kernel.domain.exceptions import SecurityAuditError, ValidationError
from src.shared_kernel.domain.money import MoneyCOP


def test_client_profile_veto_biometric_data():
    t_id = uuid4()
    c_id = uuid4()

    # Perfil válido sin biometría
    profile = ClientProfile360(
        client_id=c_id,
        tenant_id=t_id,
        full_name="Carolina Herrera",
        phone="3101234567",
        email="carolina@test.co",
        has_biometric_data=False,
    )
    assert profile.has_biometric_data is False

    # VETO-09: Intento de almacenar plantillas biométricas
    with pytest.raises(SecurityAuditError, match="VETO-09 VIOLATION"):
        ClientProfile360(
            client_id=c_id,
            tenant_id=t_id,
            full_name="Carolina Herrera",
            phone="3101234567",
            email="carolina@test.co",
            has_biometric_data=True,
        )


def test_vertical_lifecycle_return_date():
    t_id = uuid4()
    c_id = uuid4()

    profile = ClientProfile360(
        client_id=c_id,
        tenant_id=t_id,
        full_name="Valeria Gómez",
        phone="3009876543",
        email="valeria@test.co",
        last_visit_date=date(2026, 6, 1),
        last_vertical="NAIL_STUDIO",
    )

    next_visit = profile.calculate_next_recommended_visit()
    # NAIL_STUDIO: 18 días
    assert next_visit == date(2026, 6, 19)

    # Cambio a HAIR_STUDIO (35 días)
    profile.last_vertical = "HAIR_STUDIO"
    assert profile.calculate_next_recommended_visit() == date(2026, 7, 6)


def test_anti_fraud_referrals():
    t_id = uuid4()
    referrer = ClientProfile360(
        client_id=uuid4(),
        tenant_id=t_id,
        full_name="Natalia París",
        phone="3115551234",
        email="natalia@beauty.co",
    )

    # Auto-referido por teléfono
    with pytest.raises(ValidationError, match="mismo número telefónico"):
        AntiFraudReferralValidator.validate_referral(
            referrer=referrer,
            referee_phone="+57 311 555 1234",
            referee_email="otro_correo@gmail.com",
        )

    # Auto-referido por email
    with pytest.raises(ValidationError, match="mismo correo electrónico"):
        AntiFraudReferralValidator.validate_referral(
            referrer=referrer,
            referee_phone="3209998877",
            referee_email="natalia@beauty.co",
        )

    # Auto-referido por IP
    with pytest.raises(ValidationError, match="misma dirección IP"):
        AntiFraudReferralValidator.validate_referral(
            referrer=referrer,
            referee_phone="3209998877",
            referee_email="amiga@gmail.com",
            referrer_ip="190.25.10.4",
            referee_ip="190.25.10.4",
        )

    # Referido legítimo
    assert AntiFraudReferralValidator.validate_referral(
        referrer=referrer,
        referee_phone="3209998877",
        referee_email="amiga@gmail.com",
        referrer_ip="190.25.10.4",
        referee_ip="186.84.22.10",
    ) is True


def test_arco_sla_and_reclamo_en_tramite():
    t_id = uuid4()
    c_id = uuid4()
    filing = date(2026, 7, 1)  # Miércoles

    # 1. Consulta (Art. 14 Ley 1581) -> 10 días hábiles
    req_consulta = ArcoRequest.create(
        tenant_id=t_id,
        client_id=c_id,
        request_type=ArcoRequestType.ACCESO_CONSULTA,
        filing_date=filing,
    )
    # Entre el 1 de julio y el 16 de julio (considerando festivo 20 de julio y fines de semana)
    assert req_consulta.status == ArcoStatus.RECIBIDO
    assert req_consulta.due_date > filing

    # 2. Reclamo / Supresión (Art. 15 Ley 1581) -> 15 días hábiles + RECLAMO_EN_TRAMITE
    req_supresion = ArcoRequest.create(
        tenant_id=t_id,
        client_id=c_id,
        request_type=ArcoRequestType.SUPRESION,
        filing_date=filing,
    )
    assert req_supresion.status == ArcoStatus.RECLAMO_EN_TRAMITE
    assert req_supresion.due_date > req_consulta.due_date


def test_beauty_anonymizer_service():
    c_id = uuid4()
    raw_record = {
        "client_id": str(c_id),
        "full_name": "Daniela Ospina",
        "email": "daniela@ospina.com",
        "phone": "+57 312 345 6789",
        "identification_number": "1020304050",
        "total_spent_cop": 450000,
        "total_visits": 6,
    }

    anonymized = BeautyAnonymizer.anonymize_client_pii(c_id, raw_record)

    # PII destruida
    assert anonymized["full_name"].startswith("ANON-")
    assert "ospina.com" not in anonymized["email"]
    assert anonymized["phone"] is None
    assert anonymized["identification_number"] is None
    assert anonymized["is_anonymized"] is True

    # Integridad contable preservada
    assert anonymized["total_spent_cop"] == 450000
    assert anonymized["total_visits"] == 6
