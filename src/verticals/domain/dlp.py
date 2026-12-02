"""Filtro DLP (Data Loss Prevention) Clínico para SKIN STUDIO.
Fuente Única de Verdad: SPEC.md (REQ-04, TASK-10, VETO-06, SEC-MVP-08, Ley 711 de 2001, Res. 2263/2004).
Invariante: Bloqueo estricto con HTTP 422 ante cualquier intento de registrar términos médicos invasivos.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.shared_kernel.domain.exceptions import DLPViolationError


def normalize_text_dlp(text: str) -> str:
    """Normaliza texto para comparación DLP: minúsculas, sin tildes/diacríticos y espacios limpios."""
    if not text:
        return ""
    # Descomponer caracteres con acentos
    nfkd = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(c for c in nfkd if not unicodedata.combining(c))
    # Reemplazar signos de puntuación por espacios simples
    cleaned = re.sub(r"[^\w\s-]", " ", without_accents)
    # Colapsar múltiples espacios
    return " ".join(cleaned.split())


class SkinStudioDLPFilter:
    """Filtro de seguridad que previene la tipificación médica o invasiva en estética cosmética (CIIU 9602)."""

    def __init__(self, blocklist_path: Optional[Path] = None) -> None:
        self.blocklist_path = blocklist_path or (
            Path(__file__).resolve().parents[3] / "CONTRATOS" / "compliance" / "skin_studio_dlp_blocklist.json"
        )
        self._forbidden_terms: List[str] = []
        self._load_blocklist()

    def _load_blocklist(self) -> None:
        if not self.blocklist_path.exists():
            raise FileNotFoundError(f"Archivo de blocklist DLP no encontrado: {self.blocklist_path}")
        data = json.loads(self.blocklist_path.read_text(encoding="utf-8"))
        raw_terms = data.get("forbidden_terms_normalized", [])
        # Normalizar cada término de la lista
        self._forbidden_terms = [normalize_text_dlp(t) for t in raw_terms if t.strip()]

    @property
    def forbidden_terms(self) -> List[str]:
        return list(self._forbidden_terms)

    def scan(self, text: str) -> List[str]:
        """Escanea un texto y retorna la lista de términos clínicos prohibidos detectados."""
        if not text:
            return []
        normalized_input = normalize_text_dlp(text)
        detected: List[str] = []
        for term in self._forbidden_terms:
            # Búsqueda por subcadena de palabra completa o frase exacta
            pattern = r"(?:^|\b|\s)" + re.escape(term) + r"(?:\b|\s|$)"
            if re.search(pattern, normalized_input):
                detected.append(term)
        return detected

    def validate_or_raise(self, text: str, field_name: str = "text") -> None:
        """Verifica el texto y lanza DLPViolationError (HTTP 422 RFC 9457) si detecta términos invasivos."""
        detected = self.scan(text)
        if detected:
            raise DLPViolationError(detected_terms=detected, field_name=field_name)

    def scan_dict_recursive(self, data: Dict[str, Any], path_prefix: str = "") -> List[tuple[str, List[str]]]:
        """Escanea recursivamente un diccionario de atributos o notas."""
        violations: List[tuple[str, List[str]]] = []
        for key, value in data.items():
            curr_path = f"{path_prefix}.{key}" if path_prefix else str(key)
            if isinstance(value, str):
                found = self.scan(value)
                if found:
                    violations.append((curr_path, found))
            elif isinstance(value, dict):
                violations.extend(self.scan_dict_recursive(value, curr_path))
            elif isinstance(value, list):
                for idx, item in enumerate(value):
                    if isinstance(item, str):
                        found = self.scan(item)
                        if found:
                            violations.append((f"{curr_path}[{idx}]", found))
                    elif isinstance(item, dict):
                        violations.extend(self.scan_dict_recursive(item, f"{curr_path}[{idx}]"))
        return violations

    def enforce_service_payload(self, vertical_code: str, payload: Dict[str, Any]) -> None:
        """Valida que un servicio registrado en SKIN_STUDIO no contenga términos médicos en ningún campo."""
        if vertical_code.upper() != "SKIN_STUDIO":
            return  # Solo aplica obligatoriamente a Skin Studio
        violations = self.scan_dict_recursive(payload)
        if violations:
            first_field, terms = violations[0]
            raise DLPViolationError(detected_terms=terms, field_name=first_field)
