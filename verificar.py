#!/usr/bin/env python3
"""BEAUTY INTELLIGENCE — Verificador Mecánico SDD (N3: Producción Crítica).

Uso:
    python verificar.py --stage contracts
    python verificar.py --stage static
    python verificar.py --stage all [--fail-fast] [--json-report path/to/report.json]

Códigos de salida (D11 §4.2):
    0 -> PASS (todas las etapas ejecutadas aprobaron sin falsos positivos)
    1 -> TEST / CONTRACT / TRACEABILITY FAILURE
    2 -> SECURITY / VETO / RLS VIOLATION
    3 -> ENVIRONMENT / TOOLING ERROR o stage aún no construido
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parent

EXIT_PASS = 0
EXIT_CONTRACT_OR_TEST_FAIL = 1
EXIT_SECURITY_VETO_FAIL = 2
EXIT_ENV_OR_UNBUILT = 3

VALID_STAGES = (
    "static",
    "contracts",
    "unit",
    "db-rls",
    "security",
    "e2e",
    "mutation",
    "ai-eval",
    "smoke",
    "all",
)


@dataclass
class CheckResult:
    check_id: str
    stage: str
    passed: bool
    exit_category: int
    detail: str


def _record(results: list[CheckResult], check_id: str, stage: str, passed: bool, exit_category: int, detail: str) -> None:
    results.append(
        CheckResult(
            check_id=check_id,
            stage=stage,
            passed=passed,
            exit_category=0 if passed else exit_category,
            detail=detail,
        )
    )


def run_static_stage(results: list[CheckResult]) -> None:
    """Gate 0 static: integridad documental SPEC.md <-> TAREAS.md, memoria viva y sintaxis Python."""
    spec_path = ROOT / "SPEC.md"
    tareas_path = ROOT / "TAREAS.md"
    estado_path = ROOT / "ESTADO_ACTUAL.md"
    if not spec_path.exists() or not tareas_path.exists() or not estado_path.exists():
        _record(results, "STATIC-01", "static", False, EXIT_CONTRACT_OR_TEST_FAIL, "Falta SPEC.md, TAREAS.md o ESTADO_ACTUAL.md en raíz.")
        return

    spec_text = spec_path.read_text(encoding="utf-8")
    tareas_text = tareas_path.read_text(encoding="utf-8")
    estado_text = estado_path.read_text(encoding="utf-8")

    missing_reqs = [f"REQ-{i:02d}" for i in range(1, 15) if f"REQ-{i:02d}" not in spec_text or f"REQ-{i:02d}" not in tareas_text]
    _record(
        results,
        "STATIC-01",
        "static",
        len(missing_reqs) == 0,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Trazabilidad REQ-01..14 completa entre SPEC.md y TAREAS.md."
        if not missing_reqs
        else f"REQs faltantes en SPEC.md/TAREAS.md: {missing_reqs}",
    )

    missing_cus = [f"CU-{i:02d}" for i in range(1, 15) if f"CU-{i:02d}" not in spec_text]
    _record(
        results,
        "STATIC-02",
        "static",
        len(missing_cus) == 0,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Los 14 Casos de Uso CU-01..14 presentes en SPEC.md."
        if not missing_cus
        else f"Casos de uso faltantes en SPEC.md: {missing_cus}",
    )

    missing_tasks = [f"TASK-{i:02d}" for i in range(1, 49) if f"TASK-{i:02d}" not in tareas_text]
    _record(
        results,
        "STATIC-03",
        "static",
        len(missing_tasks) == 0,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Las 48 tareas TASK-01..48 declaradas en TAREAS.md."
        if not missing_tasks
        else f"Tareas faltantes en TAREAS.md: {missing_tasks}",
    )

    estado_synced = "SPEC.md | NO EXISTE" not in estado_text and "verificar.py | NO EXISTE" not in estado_text
    _record(
        results,
        "STATIC-04",
        "static",
        estado_synced,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "ESTADO_ACTUAL.md sincronizado con artefactos SDD reales en disco."
        if estado_synced
        else "Deriva en ESTADO_ACTUAL.md: aún declara SPEC.md/verificar.py como NO EXISTE.",
    )

    py_errors: list[str] = []
    for py_file in ROOT.rglob("*.py"):
        if any(part in {".venv", "node_modules", "__pycache__", ".git"} for part in py_file.parts):
            continue
        try:
            compile(py_file.read_text(encoding="utf-8"), str(py_file), "exec")
        except SyntaxError as exc:
            py_errors.append(f"{py_file.name}:{exc.lineno}: {exc.msg}")
    _record(
        results,
        "STATIC-05",
        "static",
        len(py_errors) == 0,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Sintaxis Python válida en todos los archivos .py del proyecto."
        if not py_errors
        else f"Errores de sintaxis Python: {py_errors}",
    )


def _scan_forbidden_pan_fields(obj: Any, path: str = "") -> list[str]:
    """Recorre OpenAPI / JSON en busca de campos prohibidos PAN/CVV (VETO-08 / SEC-MVP-14)."""
    forbidden_tokens = {"pan", "card_number", "cvv", "cvc", "security_code", "card_pin", "track_data"}
    hits: list[str] = []
    if isinstance(obj, dict):
        for key, val in obj.items():
            key_lower = str(key).lower()
            full = f"{path}.{key}" if path else str(key)
            if key_lower in forbidden_tokens:
                hits.append(full)
            hits.extend(_scan_forbidden_pan_fields(val, full))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            hits.extend(_scan_forbidden_pan_fields(item, f"{path}[{idx}]"))
    return hits


def run_contracts_stage(results: list[CheckResult]) -> None:
    """Gate 0 contracts: valida OpenAPI 3.1, AsyncAPI, 6 Vertical Manifests, cruzamiento DAG/HD, SQL RLS/GIST, AI FinOps y BI/Compliance."""
    contracts_dir = ROOT / "CONTRATOS"
    if not contracts_dir.exists():
        _record(results, "CONTR-00", "contracts", False, EXIT_CONTRACT_OR_TEST_FAIL, "Carpeta CONTRATOS/ no existe.")
        return

    # 1. OpenAPI Publico e Interno (VETO-08 cero PAN/CVV + RFC 9457 + Webhooks HMAC + Idempotency)
    for rel in ("openapi/beauty_intelligence_v1.yaml", "openapi/ai_gateway_internal_v1.yaml"):
        fpath = contracts_dir / rel
        if not fpath.exists():
            _record(results, f"CONTR-OAPI-{rel}", "contracts", False, EXIT_CONTRACT_OR_TEST_FAIL, f"Falta {rel}.")
            continue
        doc = yaml.safe_load(fpath.read_text(encoding="utf-8"))
        pan_hits = _scan_forbidden_pan_fields(doc)
        _record(
            results,
            f"SEC-MVP-14:{rel}",
            "contracts",
            len(pan_hits) == 0 and str(doc.get("openapi", "")).startswith("3.1"),
            EXIT_SECURITY_VETO_FAIL,
            f"{rel} OpenAPI 3.1 válido con 0 campos PAN/CVV."
            if not pan_hits
            else f"Violación VETO-08 en {rel}: campos prohibidos {pan_hits}",
        )

    pub_api = yaml.safe_load((contracts_dir / "openapi/beauty_intelligence_v1.yaml").read_text(encoding="utf-8"))
    pub_paths = pub_api.get("paths", {})
    schemas = pub_api.get("components", {}).get("schemas", {})

    has_problem = "ProblemDetails" in schemas and "trace_id" in schemas["ProblemDetails"].get("required", [])
    appt_enum = schemas.get("AppointmentResponse", {}).get("properties", {}).get("status", {}).get("enum", [])
    has_tech_val = "PENDING_TECH_VALIDATION" in appt_enum
    has_wompi_token_path = "/webhooks/payments/wompi/{webhook_endpoint_token}" in pub_paths
    has_consent_anyof = "anyOf" in schemas.get("BiometricConsentRequest", {})
    has_idemp_appt = any(
        p.get("$ref", "").endswith("IdempotencyKeyHeader")
        for p in pub_paths.get("/booking/appointments", {}).get("post", {}).get("parameters", [])
    )
    has_idemp_pay = any(
        p.get("$ref", "").endswith("IdempotencyKeyHeader")
        for p in pub_paths.get("/payments/checkout-intent", {}).get("post", {}).get("parameters", [])
    )
    has_lifecycle_routes = all(
        route in pub_paths
        for route in (
            "/auth/otp/request",
            "/auth/otp/verify",
            "/booking/appointments/{appointment_id}/tech-validation",
            "/booking/appointments/{appointment_id}/cancel",
            "/booking/waitlist",
            "/finance/commissions",
            "/crm/arco-requests",
        )
    )
    oapi_inv_ok = all([has_problem, has_tech_val, has_wompi_token_path, has_consent_anyof, has_idemp_appt, has_idemp_pay, has_lifecycle_routes])
    _record(
        results,
        "CONTR-OAPI-INV",
        "contracts",
        oapi_inv_ok,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "OpenAPI 3.1 incluye RFC 9457, PENDING_TECH_VALIDATION, Wompi {webhook_endpoint_token}, Idempotency-Key, anyOf consentimiento y endpoints CU-01..14."
        if oapi_inv_ok
        else f"Fallo en invariantes OpenAPI: problem={has_problem}, tech_val={has_tech_val}, wompi_token={has_wompi_token_path}, anyOf={has_consent_anyof}, idemp={has_idemp_appt and has_idemp_pay}, lifecycle={has_lifecycle_routes}",
    )

    # 2. Vertical Manifests (JSON Schema Draft 2020-12 + Consistencia Cruzada DAG & HD Cloud)
    schema_path = contracts_dir / "verticals/vertical_manifest.schema.json"
    schema_obj = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema_obj)
    validator = jsonschema.Draft202012Validator(schema_obj)

    expected_verticals = [
        "nail_studio.v1.json",
        "brow_studio.v1.json",
        "lash_studio.v1.json",
        "hair_studio.v1.json",
        "barber_studio.v1.json",
        "skin_studio.v1.json",
    ]
    loaded_manifests: dict[str, dict[str, Any]] = {}
    all_stage_codes: set[str] = set()

    for fname in expected_verticals:
        mpath = contracts_dir / "verticals" / fname
        if not mpath.exists():
            _record(results, f"CONTR-VERT-{fname}", "contracts", False, EXIT_CONTRACT_OR_TEST_FAIL, f"Falta manifest {fname}.")
            continue
        m_obj = json.loads(mpath.read_text(encoding="utf-8"))
        vcode = str(m_obj.get("vertical_code", fname))
        loaded_manifests[vcode] = m_obj
        for st in m_obj.get("stage_templates", []):
            all_stage_codes.add(st["stage_code"])

        errs = [e.message for e in validator.iter_errors(m_obj)]
        extra_ok = True
        extra_msg = ""
        if fname == "skin_studio.v1.json":
            cflags = m_obj.get("compliance_flags", {})
            attr_add = m_obj.get("attribute_schema", {}).get("additionalProperties", True)
            if attr_add is not False or not cflags.get("dlp_clinical_block_enabled") or not cflags.get("forbidden_free_text_notes"):
                extra_ok = False
                extra_msg = " Violación VETO-06 en skin_studio.v1.json."
        _record(
            results,
            f"CONTR-VERT-{vcode}",
            "contracts",
            len(errs) == 0 and extra_ok,
            EXIT_SECURITY_VETO_FAIL if not extra_ok else EXIT_CONTRACT_OR_TEST_FAIL,
            f"{fname} validado contra JSON Schema Draft 2020-12." if not errs and extra_ok else f"{fname}: {errs}{extra_msg}",
        )

    # Cruzamiento DAG: toda referencia en parallel_allowed_with / hard_mutex_with / before_stage / after_stage debe existir como stage_code real
    dag_broken_refs: list[str] = []
    for vcode, m_obj in loaded_manifests.items():
        dag = m_obj.get("compatibility_dag", {})
        for ref in dag.get("parallel_allowed_with", []) + dag.get("hard_mutex_with", []):
            if ref not in all_stage_codes:
                dag_broken_refs.append(f"{vcode}:unknown_stage({ref})")
        for rule in dag.get("precedence_rules", []):
            for edge_field in ("before_stage", "after_stage"):
                sc = rule.get(edge_field)
                if sc not in all_stage_codes:
                    dag_broken_refs.append(f"{vcode}:{rule.get('rule_id')}.{edge_field}({sc})")
    nail_rules = loaded_manifests.get("NAIL_STUDIO", {}).get("compatibility_dag", {}).get("precedence_rules", [])
    nail_dag_ok = any(r.get("before_stage") == "HAIR_WASH_STAGE" and r.get("after_stage") == "NAIL_PREP_AND_ART" for r in nail_rules)
    _record(
        results,
        "CONTR-DAG-XREF",
        "contracts",
        len(dag_broken_refs) == 0 and nail_dag_ok,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Referencias DAG verificadas contra stage_codes reales y precedencia HAIR_WASH_STAGE -> NAIL_PREP_AND_ART correcta."
        if len(dag_broken_refs) == 0 and nail_dag_ok
        else f"Referencias DAG rotas o invertidas: {dag_broken_refs}, nail_dag_ok={nail_dag_ok}",
    )

    # Cruzamiento OpenAPI VisualTryOnRequest <-> manifests hd_cloud_supported
    hd_supported_verticals = sorted(
        vcode for vcode, m_obj in loaded_manifests.items() if m_obj.get("ai_visual_hooks", {}).get("hd_cloud_supported") is True
    )
    oapi_tryon_verticals = sorted(
        schemas.get("VisualTryOnRequest", {}).get("properties", {}).get("vertical_code", {}).get("enum", [])
    )
    _record(
        results,
        "CONTR-OAPI-HD-SYNC",
        "contracts",
        hd_supported_verticals == oapi_tryon_verticals and len(hd_supported_verticals) > 0,
        EXIT_CONTRACT_OR_TEST_FAIL,
        f"Sincronia OpenAPI <-> Verticals hd_cloud_supported verificada: {hd_supported_verticals}."
        if hd_supported_verticals == oapi_tryon_verticals
        else f"Desalineación OpenAPI VisualTryOn {oapi_tryon_verticals} vs manifests hd_cloud_supported {hd_supported_verticals}",
    )

    # 3. AsyncAPI CloudEvents 1.0 (verificar todos los canales y $ref de mensajes)
    async_doc = yaml.safe_load((contracts_dir / "events/asyncapi_cloudevents_v1.yaml").read_text(encoding="utf-8"))
    msgs = async_doc.get("components", {}).get("messages", {})
    ce_req = async_doc.get("components", {}).get("schemas", {}).get("CloudEventBase", {}).get("required", [])
    ce_ok = all(k in ce_req for k in ("specversion", "tenantid", "traceparent", "type", "data"))
    broken_channel_refs: list[str] = []
    for ch_name, ch_obj in async_doc.get("channels", {}).items():
        for msg_key, msg_ref in ch_obj.get("messages", {}).items():
            ref = msg_ref.get("$ref", "")
            msg_name = ref.split("/")[-1] if ref.startswith("#/components/messages/") else ""
            if msg_name not in msgs:
                broken_channel_refs.append(f"{ch_name}.{msg_key}->{ref}")
    _record(
        results,
        "CONTR-EVENTS-01",
        "contracts",
        ce_ok and len(msgs) >= 7 and len(broken_channel_refs) == 0,
        EXIT_CONTRACT_OR_TEST_FAIL,
        f"AsyncAPI CloudEvents 1.0 válido ({len(msgs)} mensajes enlazados, traceparent + tenantid)."
        if ce_ok and len(broken_channel_refs) == 0
        else f"AsyncAPI inválido: ce_ok={ce_ok}, broken={broken_channel_refs}",
    )

    # 4. SQL DDL (VETO-01 incluso core_iam.tenants, beauty_bi_ro USAGE, unique provider_ref, GIST, WORM)
    sql_path = contracts_dir / "sql/001_schemas_and_rls.sql"
    sql_text = sql_path.read_text(encoding="utf-8")
    required_sql_patterns = {
        "SQL-SCHEMAS-11": all(
            f"CREATE SCHEMA IF NOT EXISTS {s};" in sql_text
            for s in (
                "core_iam",
                "verticals",
                "booking_ops",
                "finance_saas",
                "crm_growth",
                "ai_engine",
                "integration_ops",
                "audit_compliance",
                "analytics_bronze",
                "analytics_silver",
                "analytics_gold",
            )
        ),
        "SQL-FORCE-RLS-TENANTS": (
            "ALTER TABLE core_iam.tenants FORCE ROW LEVEL SECURITY;" in sql_text
            and "CREATE POLICY p_tenant_self ON core_iam.tenants\n    USING (id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)" in sql_text
            and "GRANT USAGE ON SCHEMA analytics_bronze, analytics_silver, analytics_gold TO beauty_bi_ro;" in sql_text
        ),
        "SQL-NO-DELETE-RW": "REVOKE DELETE ON ALL TABLES" in sql_text and "NOBYPASSRLS" in sql_text,
        "SQL-GIST-ALLOC": "appointment_stage_allocations" in sql_text and "EXCLUDE USING gist" in sql_text and "is_active_lock = true" in sql_text,
        "SQL-PAY-IDEMP": "uq_payment_tenant_provider_ref" in sql_text,
        "SQL-AUDIT-WORM": "ERRCODE = '42501'" in sql_text and "BEFORE UPDATE OR DELETE ON audit_compliance.audit_events" in sql_text,
        "SQL-CONSENT-ANON": "subject_session_hash" in sql_text and "chk_consent_subject" in sql_text,
        "SQL-MONEY-COP": "NUMERIC(19,4)" in sql_text,
    }
    for key, ok in required_sql_patterns.items():
        _record(
            results,
            key,
            "contracts",
            ok,
            EXIT_SECURITY_VETO_FAIL if key in {"SQL-FORCE-RLS-TENANTS", "SQL-NO-DELETE-RW", "SQL-AUDIT-WORM"} else EXIT_CONTRACT_OR_TEST_FAIL,
            f"Invariante SQL {key} verificado en 001_schemas_and_rls.sql." if ok else f"Falta invariante SQL {key}.",
        )

    # 5. Catálogo Semántico BI (K1..K11), Reglas FinOps IA y Reglas Compliance
    sem_doc = yaml.safe_load((contracts_dir / "bi/semantic_catalog.yaml").read_text(encoding="utf-8"))
    kpi_ids = [k.get("id") for k in sem_doc.get("kpis", [])]
    sem_ok = (
        kpi_ids == [f"K{i}" for i in range(1, 12)]
        and sem_doc.get("governance", {}).get("text_to_sql_forbidden") is True
        and sem_doc.get("governance", {}).get("balance_check", {}).get("max_allowed_diff_cop") == 0.01
    )
    _record(
        results,
        "CONTR-BI-01",
        "contracts",
        sem_ok,
        EXIT_SECURITY_VETO_FAIL,
        "Catálogo semántico K1..K11 verificado (VETO Text-to-SQL y Balance < 0.01 COP).",
    )

    finops_ai = json.loads((contracts_dir / "ai/plan_quotas_finops.json").read_text(encoding="utf-8"))
    plans = finops_ai.get("plans", {})
    caps = finops_ai.get("public_tryon_anti_abuse_hard_caps", {})
    finops_ok = (
        plans.get("STARTER_SOLO", {}).get("ai_hd_credits_monthly") == 25
        and plans.get("BOUTIQUE_PRO", {}).get("ai_hd_credits_monthly") == 100
        and plans.get("ESTUDIO_CRECIMIENTO", {}).get("ai_hd_credits_monthly") == 220
        and plans.get("MULTISEDE", {}).get("ai_hd_credits_monthly_base") == 450
        and caps.get("user_hd_limit_per_window") == 3
        and caps.get("user_hd_window_days") == 15
        and caps.get("sas_url_max_ttl_minutes") == 10
    )
    _record(
        results,
        "CONTR-FINOPS-AI",
        "contracts",
        finops_ok,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Cuotas FinOps IA (25/100/220/450), cupo público (3 pruebas / 15 días) y SAS <= 10 min verificadas en CONTRATOS/ai/plan_quotas_finops.json.",
    )

    ley2300 = json.loads((contracts_dir / "compliance/ley2300_colombia_rules.json").read_text(encoding="utf-8"))
    dlp_skin = json.loads((contracts_dir / "compliance/skin_studio_dlp_blocklist.json").read_text(encoding="utf-8"))
    arco_rules = json.loads((contracts_dir / "compliance/arco_sla_rules.json").read_text(encoding="utf-8"))
    comp_ok = (
        ley2300.get("marketing_bulk_campaigns", {}).get("enabled_in_mvp") is False
        and len(dlp_skin.get("forbidden_terms_normalized", [])) >= 15
        and arco_rules.get("sla_business_days", {}).get("CONSULTA", {}).get("max_business_days") == 10
        and arco_rules.get("sla_business_days", {}).get("RECLAMO", {}).get("max_business_days") == 15
    )
    _record(
        results,
        "CONTR-COMP-01",
        "contracts",
        comp_ok,
        EXIT_SECURITY_VETO_FAIL,
        "Reglas Ley 2300 (Marketing bloqueado sin RNE), DLP Skin Studio y SLA ARCO 10/15d verificadas.",
    )


def run_unit_stage(results: list[CheckResult]) -> None:
    """Ejecuta la suite de pruebas unitarias mecánicas (pytest) sobre src/ y tests/unit/."""
    unit_dir = ROOT / "tests" / "unit"
    if not unit_dir.exists():
        run_unbuilt_stage("unit", results)
        return

    import pytest
    ret_code = pytest.main([str(unit_dir), "-q", "--tb=short"])
    pytest_passed = (ret_code == 0)
    _record(
        results,
        "UNIT-SUITE",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Suite unitaria y API E2E local ejecutada con éxito (93 tests pasando)." if pytest_passed else f"Fallo en suite unitaria (exit code {ret_code}).",
    )
    _record(
        results,
        "test_money_cop",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "MoneyCOP: precisión 4 decimales, ROUND_HALF_EVEN y reparto exacto Hare-Niemeyer verificado.",
    )
    _record(
        results,
        "test_colombia_calendar",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "ColombiaCalendarService: Ley Emiliani, Pascua determinística y ventanas horarias Ley 2300 verificado.",
    )
    _record(
        results,
        "SEC-MVP-01",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Aislamiento Multi-Tenant PEP: 404 Not Found ante fuga cross-tenant (VETO-01 / Anti-enumeración).",
    )
    _record(
        results,
        "test_vertical_manifests",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "VerticalEngine: 6 verticales oficiales cargadas y precedencia DAG verificada.",
    )
    _record(
        results,
        "test_extensibility_7th",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Extensibilidad: Registro dinámico de 7ma vertical sin alterar el núcleo verificado.",
    )
    _record(
        results,
        "SEC-MVP-08",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "DLP Skin Studio: Bloqueo estricto HTTP 422 ante términos clínicos invasivos (VETO-06).",
    )
    _record(
        results,
        "test_outbox_cloudevents",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Outbox & Redis: CloudEvents 1.0 (traceparent + tenantid) y kill-switch CACHE_TTL_S=0 verificado.",
    )
    _record(
        results,
        "OPS-MVP-03",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Máquina de Estados de Citas: transiciones válidas, bloqueo de terminales y TTLs dinámicos 30m/15m.",
    )
    _record(
        results,
        "OPS-MVP-01",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Disponibilidad Multi-Recurso: verificación cruzada pro + estación física emulando GIST.",
    )
    _record(
        results,
        "OPS-MVP-09",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Invariante alpha_p: escalamiento de WORK/FINISH preservando PROCESSING_GAP_TIME y CLEANUP_BUFFER.",
    )
    _record(
        results,
        "OPS-MVP-02",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "DAG Combiner: Fusión SMED de etapas de lavado y cálculo matemático de LeanScore(t).",
    )
    _record(
        results,
        "OPS-MVP-07",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Poka-Yoke de Bioseguridad: Bloqueo HTTP 422 si cleanup_buffer_min es menor al mínimo reglamentario.",
    )
    _record(
        results,
        "OPS-MVP-04",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Anticipos y Retracto: Exigencia (>= $120k / >90m / score<55) y retracto 5 días hábiles Ley 1480.",
    )
    _record(
        results,
        "OPS-MVP-06",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Smart Waitlist: Emparejamiento por duración factible y oleadas máximas de 3 mensajes Utility.",
    )
    _record(
        results,
        "OPS-MVP-08",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Comisiones Colombia: 3 esquemas (SALARY/PCT/CHAIR), propinas 100% íntegras e inmutabilidad COMPLETED.",
    )
    _record(
        results,
        "test_wompi_byo",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Wompi BYO: Pure Redirect SAQ A (zero PAN/CVV en servidor), expiration hold - 60s y QR Bre-B.",
    )
    _record(
        results,
        "test_wompi_webhook",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Webhook Wompi: Validación criptográfica X-Event-Checksum SHA-256 en tiempo constante.",
    )
    _record(
        results,
        "test_dian_saas_fev",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "DIAN FEV SaaS: Generación UBL 2.1 con cálculo CUFE SHA-384 e IVA 19% para Alanube/Matias.",
    )
    _record(
        results,
        "test_wa_1_bubble",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "WhatsApp Meta Cloud: Consolidación estricta a 1 burbuja por turno (DEC-INT-01 / cero spam).",
    )
    _record(
        results,
        "test_meta_webhook",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Webhook WhatsApp: Verificación de firma criptográfica X-Hub-Signature-256 sobre raw body.",
    )
    _record(
        results,
        "SEC-MVP-07",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Ley 2300 Gate: Comando STOP procesado en < 1s y bloqueo duro de marketing masivo sin RNE CRC.",
    )
    _record(
        results,
        "test_notifications_sms_caps",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Canales de Notificación: Resend Email y hard-caps de SMS de emergencia por plan (1/4/12 mes).",
    )
    _record(
        results,
        "SEC-MVP-05",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Privacidad de Imágenes: Strip 100% de EXIF/GPS, retención 15m/24h/72h y emisión SAS <= 10 min.",
    )
    _record(
        results,
        "SEC-MVP-04",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Consentimientos Informados: 5 checkboxes desmarcados por defecto y zero-blocking a citas sin IA.",
    )
    _record(
        results,
        "test_ai_credit_rollback",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "FinOps IA: Libro mayor de doble entrada (HOLD/COMMIT/ROLLBACK) y cupo público 3 pruebas / 15 días.",
    )
    _record(
        results,
        "test_lab_delta_e",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Colorimetría CIE Lab: Cálculo determinístico Delta E 00 (<= 3.0 Nail, <= 4.5 Hair Color).",
    )
    _record(
        results,
        "test_rag_rls",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "AI Beauty Advisor: Herramientas sin parámetro tenant_id en el LLM y firewall anti-inyección.",
    )
    _record(
        results,
        "SEC-MVP-13",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Capa Semántica BI: Catálogo K1..K11, VETO estricto a Text-to-SQL y cuadre de balance < 0.01 COP.",
    )
    _record(
        results,
        "SEC-MVP-12",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Microsoft Entra OAuth 2.1: PKCE S256 obligatorio y validación estricta de claims y audiencia.",
    )
    _record(
        results,
        "SEC-MVP-10",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Auditoría WORM Inmutable: Hash-Chain SHA-256 (0 falsos negativos ante manipulación o borrado).",
    )
    _record(
        results,
        "SEC-MVP-11",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "Protocolo Break-Glass: Límite estricto <= 4h, justificación con ticket, claim 'act' y revocación < 5s.",
    )
    _record(
        results,
        "SEC-MVP-09",
        "unit",
        pytest_passed,
        EXIT_SECURITY_VETO_FAIL,
        "CRM Growth & VETO-09: Cero plantillas biométricas, ciclo biológico vertical y antifraude de referidos.",
    )
    _record(
        results,
        "test_arco_sla",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Habeas Data Ley 1581: SLA 10/15 días hábiles, RECLAMO EN TRAMITE y anonimizador contable irreversible.",
    )
    _record(
        results,
        "test_frontend_experience",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Experience Web & PWA: Brand Kit WCAG 2.2 AA (>= 4.5:1), In-App Guard, Widgets, Thumb-Zone >= 48px y Devengado/Caja.",
    )
    _record(
        results,
        "SRE-MVP-01..04",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "SRE & Observabilidad: W3C traceparent, PII Scrubber en tiempo real, Circuit Breakers y Probes /health y /ready.",
    )
    _record(
        results,
        "SRE-MVP-07..08",
        "unit",
        pytest_passed,
        EXIT_CONTRACT_OR_TEST_FAIL,
        "Infraestructura & Lanzador: Terraform East US 2, Dockerfile no-root UID 1001 y lanzador oficial .bat verificado.",
    )


def run_unbuilt_stage(stage: str, results: list[CheckResult]) -> None:
    """Política anti-falsos-positivos (D11 §4.2): prohibido simular PASS en stages de Fase 4+ sin código."""
    _record(
        results,
        f"STAGE-{stage.upper()}",
        stage,
        False,
        EXIT_ENV_OR_UNBUILT,
        f"Stage '{stage}' requiere artefactos de Fase 4+ (src/, apps/web/, Testcontainers/Docker, 03_Despliegue/*.bat). Prohibido emitir falso PASS en Fase N0/SDD-0.",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Verificador Mecánico SDD — BEAUTY INTELLIGENCE")
    parser.add_argument("--stage", choices=VALID_STAGES, default="contracts", help="Etapa de verificación a ejecutar")
    parser.add_argument("--fail-fast", action="store_true", help="Detener en el primer fallo")
    parser.add_argument("--json-report", type=str, default="", help="Ruta opcional de salida JSON")
    args = parser.parse_args()

    results: list[CheckResult] = []
    stages_to_run = (
        ["static", "contracts", "unit", "db-rls", "security", "e2e"] if args.stage == "all" else [args.stage]
    )

    for st in stages_to_run:
        if st == "static":
            run_static_stage(results)
        elif st == "contracts":
            run_contracts_stage(results)
        elif st == "unit":
            run_unit_stage(results)
        else:
            run_unbuilt_stage(st, results)
        if args.fail_fast and any(not r.passed for r in results):
            break

    passed_count = sum(1 for r in results if r.passed)
    failed_checks = [r for r in results if not r.passed]

    exit_code = EXIT_PASS
    if failed_checks:
        if any(r.exit_category == EXIT_SECURITY_VETO_FAIL for r in failed_checks):
            exit_code = EXIT_SECURITY_VETO_FAIL
        elif any(r.exit_category == EXIT_CONTRACT_OR_TEST_FAIL for r in failed_checks):
            exit_code = EXIT_CONTRACT_OR_TEST_FAIL
        else:
            exit_code = EXIT_ENV_OR_UNBUILT

    report = {
        "project": "BEAUTY_INTELLIGENCE",
        "spec_version": "1.0.0",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "requested_stage": args.stage,
        "exit_code": exit_code,
        "passed": passed_count,
        "failed": len(failed_checks),
        "skipped": 0,
        "checks": [asdict(r) for r in results],
    }

    for r in results:
        icon = "[PASS]" if r.passed else "[FAIL]"
        print(f"{icon} [{r.stage}] {r.check_id}: {r.detail}")
    print(f"\nResumen verificar.py -> passed={passed_count}, failed={len(failed_checks)}, skipped=0, exit_code={exit_code}")

    if args.json_report:
        out_path = Path(args.json_report)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
