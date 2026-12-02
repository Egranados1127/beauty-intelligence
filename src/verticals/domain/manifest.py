"""Modelo de Dominio y Validador de Manifiestos de Verticales (VerticalManifest).
Fuente Única de Verdad: SPEC.md (REQ-03, TASK-06, ADR-06, CONTRATOS/verticals/).
Invariante: Validación estricta JSON Schema Draft 2020-12 y consistencia DAG.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional
import jsonschema


@dataclass(frozen=True)
class StageTemplate:
    stage_code: str
    stage_type: str  # WORK_TIME, PROCESSING_GAP_TIME, FINISH_TIME, CLEANUP_BUFFER
    requires_pro_active: bool
    default_duration_min: int
    station_policy: str  # EXCLUSIVE, MOVE_TO_PARALLEL, SHARED_QUEUE, SANITIZE_LOCK
    max_processing_extension_min: Optional[int] = None


@dataclass(frozen=True)
class PrecedenceRule:
    rule_id: str
    before_stage: str
    after_stage: str
    condition_flag: str


@dataclass(frozen=True)
class CompatibilityDAG:
    parallel_allowed_with: List[str]
    hard_mutex_with: List[str]
    precedence_rules: List[PrecedenceRule]


@dataclass(frozen=True)
class AIVisualHooks:
    on_device_supported: bool
    hd_cloud_supported: bool
    max_delta_e00: Optional[float]
    arcface_min_score: Optional[float]
    requires_tech_validation_for_complex: bool


@dataclass(frozen=True)
class UIDescriptors:
    client_widget_type: str
    accent_token: str
    supports_express_flow: bool


@dataclass(frozen=True)
class ComplianceFlags:
    enforce_cleanup_biosafety: bool
    require_non_medical_disclaimer: bool
    dlp_clinical_block_enabled: bool
    forbidden_free_text_notes: bool


@dataclass(frozen=True)
class VerticalManifest:
    schema_version: str
    vertical_code: str
    display_name: str
    manifest_version: str
    rollout_wave: str  # OLA_1_MVP, OLA_2_FLAG, OLA_3_FLAG
    ciiu_scope: str
    biological_cycle_days: int
    min_cleanup_buffer_min: int
    required_capabilities: List[str]
    required_resources: List[str]
    stage_templates: List[StageTemplate]
    compatibility_dag: CompatibilityDAG
    attribute_schema: Dict[str, Any]
    ai_visual_hooks: AIVisualHooks
    ui_descriptors: UIDescriptors
    compliance_flags: ComplianceFlags
    raw_data: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> VerticalManifest:
        stages = [
            StageTemplate(
                stage_code=st["stage_code"],
                stage_type=st["stage_type"],
                requires_pro_active=st["requires_pro_active"],
                default_duration_min=st["default_duration_min"],
                station_policy=st["station_policy"],
                max_processing_extension_min=st.get("max_processing_extension_min"),
            )
            for st in data["stage_templates"]
        ]

        dag_data = data["compatibility_dag"]
        rules = [
            PrecedenceRule(
                rule_id=r["rule_id"],
                before_stage=r["before_stage"],
                after_stage=r["after_stage"],
                condition_flag=r["condition_flag"],
            )
            for r in dag_data.get("precedence_rules", [])
        ]
        dag = CompatibilityDAG(
            parallel_allowed_with=dag_data.get("parallel_allowed_with", []),
            hard_mutex_with=dag_data.get("hard_mutex_with", []),
            precedence_rules=rules,
        )

        hooks_data = data["ai_visual_hooks"]
        hooks = AIVisualHooks(
            on_device_supported=hooks_data["on_device_supported"],
            hd_cloud_supported=hooks_data["hd_cloud_supported"],
            max_delta_e00=hooks_data.get("max_delta_e00"),
            arcface_min_score=hooks_data.get("arcface_min_score"),
            requires_tech_validation_for_complex=hooks_data["requires_tech_validation_for_complex"],
        )

        ui_data = data["ui_descriptors"]
        ui = UIDescriptors(
            client_widget_type=ui_data["client_widget_type"],
            accent_token=ui_data["accent_token"],
            supports_express_flow=ui_data["supports_express_flow"],
        )

        comp_data = data["compliance_flags"]
        compliance = ComplianceFlags(
            enforce_cleanup_biosafety=comp_data["enforce_cleanup_biosafety"],
            require_non_medical_disclaimer=comp_data["require_non_medical_disclaimer"],
            dlp_clinical_block_enabled=comp_data["dlp_clinical_block_enabled"],
            forbidden_free_text_notes=comp_data["forbidden_free_text_notes"],
        )

        return cls(
            schema_version=data["schema_version"],
            vertical_code=data["vertical_code"],
            display_name=data["display_name"],
            manifest_version=data["manifest_version"],
            rollout_wave=data["rollout_wave"],
            ciiu_scope=data["ciiu_scope"],
            biological_cycle_days=data["biological_cycle_days"],
            min_cleanup_buffer_min=data["min_cleanup_buffer_min"],
            required_capabilities=data["required_capabilities"],
            required_resources=data["required_resources"],
            stage_templates=stages,
            compatibility_dag=dag,
            attribute_schema=data["attribute_schema"],
            ai_visual_hooks=hooks,
            ui_descriptors=ui,
            compliance_flags=compliance,
            raw_data=data,
        )

    def validate_service_attributes(self, attributes: Dict[str, Any]) -> List[str]:
        """Valida dinámicamente un payload de atributos contra el attribute_schema de este manifiesto."""
        validator = jsonschema.Draft202012Validator(self.attribute_schema)
        errors = [err.message for err in validator.iter_errors(attributes)]
        return errors


class ManifestLoader:
    """Cargador y validador de manifiestos declarativos de vertical."""

    def __init__(self, schema_path: Optional[Path] = None) -> None:
        self.schema_path = schema_path or (
            Path(__file__).resolve().parents[3] / "CONTRATOS" / "verticals" / "vertical_manifest.schema.json"
        )
        self._schema_cache: Optional[Dict[str, Any]] = None

    @property
    def schema(self) -> Dict[str, Any]:
        if self._schema_cache is None:
            if not self.schema_path.exists():
                raise FileNotFoundError(f"Esquema de manifiestos no encontrado en {self.schema_path}")
            self._schema_cache = json.loads(self.schema_path.read_text(encoding="utf-8"))
        return self._schema_cache

    def validate_json_dict(self, data: Dict[str, Any]) -> List[str]:
        validator = jsonschema.Draft202012Validator(self.schema)
        return [f"{err.json_path}: {err.message}" for err in validator.iter_errors(data)]

    def load_from_file(self, file_path: Path) -> VerticalManifest:
        if not file_path.exists():
            raise FileNotFoundError(f"Archivo de manifiesto no encontrado: {file_path}")
        raw = json.loads(file_path.read_text(encoding="utf-8"))
        errors = self.validate_json_dict(raw)
        if errors:
            raise ValueError(f"Manifiesto {file_path.name} inválido: {errors}")
        return VerticalManifest.from_dict(raw)
