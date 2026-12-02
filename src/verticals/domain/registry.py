"""Registro Central de Especialidades de Belleza (VerticalRegistry).
Fuente Única de Verdad: SPEC.md (REQ-03, TASK-07, ADR-06).
Invariante: Soporte desacoplado para las 6 iniciales y extensibilidad a la 7ma vertical sin tocar el núcleo.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from src.verticals.domain.manifest import ManifestLoader, VerticalManifest


class VerticalRegistry:
    """Catálogo en memoria de manifiestos validados.
    Permite consultar, registrar y filtrar especialidades por código u ola de lanzamiento.
    """

    def __init__(self) -> None:
        self._manifests: Dict[str, VerticalManifest] = {}
        self._loader = ManifestLoader()

    def register(self, manifest: VerticalManifest) -> None:
        code = manifest.vertical_code.upper()
        self._manifests[code] = manifest

    def get(self, vertical_code: str) -> Optional[VerticalManifest]:
        return self._manifests.get(vertical_code.upper())

    def get_or_raise(self, vertical_code: str) -> VerticalManifest:
        manifest = self.get(vertical_code)
        if manifest is None:
            raise KeyError(f"Vertical no registrada en el catálogo: '{vertical_code}'.")
        return manifest

    def list_all(self) -> List[VerticalManifest]:
        return list(self._manifests.values())

    def list_codes(self) -> List[str]:
        return sorted(list(self._manifests.keys()))

    def list_by_wave(self, wave: str) -> List[VerticalManifest]:
        return [m for m in self._manifests.values() if m.rollout_wave == wave]

    def load_defaults_from_dir(self, contracts_verticals_dir: Optional[Path] = None) -> int:
        """Carga automáticamente los 6 manifiestos base desde CONTRATOS/verticals/."""
        target_dir = contracts_verticals_dir or (
            Path(__file__).resolve().parents[3] / "CONTRATOS" / "verticals"
        )
        if not target_dir.exists():
            raise FileNotFoundError(f"Directorio de manifiestos no encontrado: {target_dir}")

        loaded_count = 0
        for json_file in target_dir.glob("*.v1.json"):
            manifest = self._loader.load_from_file(json_file)
            self.register(manifest)
            loaded_count += 1
        return loaded_count


# Instancia singleton predeterminada
_default_registry: Optional[VerticalRegistry] = None


def get_vertical_registry() -> VerticalRegistry:
    global _default_registry
    if _default_registry is None:
        _default_registry = VerticalRegistry()
        _default_registry.load_defaults_from_dir()
    return _default_registry
