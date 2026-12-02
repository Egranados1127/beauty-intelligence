"""Pruebas Unitarias para Filtro DLP en SKIN STUDIO (TASK-10 / SEC-MVP-08 / VETO-06).
Valida: normalización determinística, detección de términos médicos/invasivos y emisión de HTTP 422 RFC 9457.
"""
import pytest

from src.shared_kernel.domain.exceptions import DLPViolationError
from src.verticals.domain.dlp import SkinStudioDLPFilter, normalize_text_dlp


def test_dlp_text_normalization():
    raw = "  ¡¡BÓTOX y Ácido Hialurónico Inyectable!!  "
    norm = normalize_text_dlp(raw)
    assert norm == "botox y acido hialuronico inyectable"


def test_dlp_blocks_forbidden_terms_with_422():
    dlp = SkinStudioDLPFilter()

    # Caso 1: Bótox con tildes y mayúsculas
    with pytest.raises(DLPViolationError) as exc1:
        dlp.validate_or_raise("Aplicación de Bótox para líneas de expresión", field_name="service_name")
    err1 = exc1.value
    assert err1.status == 422
    assert "botox" in err1.detail.lower()

    # Caso 2: Ácido hialurónico inyectable
    with pytest.raises(DLPViolationError) as exc2:
        dlp.validate_or_raise("Relleno facial con ácido hialurónico inyectable", field_name="description")
    err2 = exc2.value
    assert err2.status == 422
    assert "acido hialuronico inyectable" in err2.extensions.get("detected_terms", [])


def test_dlp_allows_legitimate_cosmetic_services():
    dlp = SkinStudioDLPFilter()
    legit_services = [
        "Limpieza facial profunda con vapor de ozono",
        "Hidratación con mascarilla de colágeno no invasiva",
        "Exfoliación superficial y masaje drenante",
        "Mascarilla relajante con suero hidratante cosmético",
    ]
    for s in legit_services:
        detected = dlp.scan(s)
        assert len(detected) == 0, f"Falso positivo en '{s}': {detected}"
        # No debe lanzar excepción
        dlp.validate_or_raise(s)


def test_dlp_enforce_service_payload_recursive():
    dlp = SkinStudioDLPFilter()
    malicious_payload = {
        "service_name": "Facial Rejuvenecedor",
        "category": "SKIN_CARE",
        "metadata": {
            "technique": "Infiltración de plasma rico en plaquetas para rejuvenecimiento",
            "supplies": ["Vitamina C", "Agua destilada"],
        },
    }

    with pytest.raises(DLPViolationError) as exc:
        dlp.enforce_service_payload("SKIN_STUDIO", malicious_payload)

    err = exc.value
    assert err.status == 422
    assert "plasma rico en plaquetas" in err.extensions.get("detected_terms", [])
