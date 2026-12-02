-- CONTRATOS/sql/001_schemas_and_rls.sql
-- Contrato DDL de Referencia N3 — BEAUTY INTELLIGENCE (PostgreSQL 17)
-- Cumple: VETO-01, VETO-02, VETO-05, VETO-06, VETO-08, VETO-11, QA-RT-01..11, BRECHA-SDD-01

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE EXTENSION IF NOT EXISTS vector;

-- 1. Roles Segregados (ADR-02, VETO-02)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'beauty_migrator') THEN
        CREATE ROLE beauty_migrator NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'beauty_app_rw') THEN
        CREATE ROLE beauty_app_rw NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOINHERIT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'beauty_bi_ro') THEN
        CREATE ROLE beauty_bi_ro NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOINHERIT;
    END IF;
END $$;

-- 2. Schemas Logicos (9 operativos + capas dbt Bronze/Silver bajo FORCE RLS)
CREATE SCHEMA IF NOT EXISTS core_iam;
CREATE SCHEMA IF NOT EXISTS verticals;
CREATE SCHEMA IF NOT EXISTS booking_ops;
CREATE SCHEMA IF NOT EXISTS finance_saas;
CREATE SCHEMA IF NOT EXISTS crm_growth;
CREATE SCHEMA IF NOT EXISTS ai_engine;
CREATE SCHEMA IF NOT EXISTS integration_ops;
CREATE SCHEMA IF NOT EXISTS audit_compliance;
CREATE SCHEMA IF NOT EXISTS analytics_bronze;
CREATE SCHEMA IF NOT EXISTS analytics_silver;
CREATE SCHEMA IF NOT EXISTS analytics_gold;

-- 3. CORE_IAM
CREATE TABLE IF NOT EXISTS core_iam.tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug VARCHAR(80) NOT NULL UNIQUE,
    legal_name VARCHAR(180) NOT NULL,
    nit VARCHAR(32) NOT NULL,
    plan_code VARCHAR(32) NOT NULL CHECK (plan_code IN ('STARTER_SOLO','BOUTIQUE_PRO','ESTUDIO_CRECIMIENTO','MULTISEDE')),
    dpa_accepted_at TIMESTAMPTZ,
    status VARCHAR(24) NOT NULL DEFAULT 'ONBOARDING',
    deleted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Tabla minima de resolucion de slug/dominio publico (sin NIT/PII)
CREATE TABLE IF NOT EXISTS core_iam.tenant_domains (
    slug VARCHAR(80) PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    custom_domain VARCHAR(180) UNIQUE,
    is_public_active BOOLEAN NOT NULL DEFAULT false
);

CREATE TABLE IF NOT EXISTS core_iam.branches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    name VARCHAR(120) NOT NULL,
    city_code VARCHAR(16) NOT NULL,
    timezone VARCHAR(64) NOT NULL DEFAULT 'America/Bogota',
    deposit_threshold_cop NUMERIC(19,4) NOT NULL DEFAULT 120000.0000,
    deleted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS core_iam.professionals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    display_name VARCHAR(120) NOT NULL,
    speed_multiplier NUMERIC(4,2) NOT NULL DEFAULT 1.00 CHECK (speed_multiplier BETWEEN 0.60 AND 1.50),
    deleted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS core_iam.support_access_grants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    granted_by_user_id UUID NOT NULL,
    support_actor_id UUID NOT NULL,
    ticket_ref VARCHAR(64) NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    revoked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT chk_break_glass_max_4h CHECK (expires_at <= created_at + INTERVAL '4 hours')
);

-- 4. VERTICALS
CREATE TABLE IF NOT EXISTS verticals.vertical_manifests (
    vertical_code VARCHAR(24) PRIMARY KEY,
    manifest_version VARCHAR(24) NOT NULL,
    schema_version VARCHAR(16) NOT NULL DEFAULT '2020-12',
    manifest_json JSONB NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS verticals.vertical_activations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    branch_id UUID NOT NULL REFERENCES core_iam.branches(id),
    vertical_code VARCHAR(24) NOT NULL REFERENCES verticals.vertical_manifests(vertical_code),
    is_enabled BOOLEAN NOT NULL DEFAULT false,
    non_medical_disclaimer_signed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, branch_id, vertical_code)
);

CREATE TABLE IF NOT EXISTS verticals.service_definitions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    vertical_code VARCHAR(24) NOT NULL REFERENCES verticals.vertical_manifests(vertical_code),
    name VARCHAR(140) NOT NULL,
    price_cop NUMERIC(19,4) NOT NULL CHECK (price_cop >= 0),
    cleanup_buffer_min INTEGER NOT NULL CHECK (cleanup_buffer_min >= 0),
    attributes_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    deleted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 5. CRM_GROWTH (Sin biometria permanente — QA-RT-02 / D08)
CREATE TABLE IF NOT EXISTS crm_growth.clients (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    phone_e164 VARCHAR(20) NOT NULL,
    full_name VARCHAR(140) NOT NULL,
    reliability_score INTEGER NOT NULL DEFAULT 80 CHECK (reliability_score BETWEEN 0 AND 100),
    marketing_opt_in BOOLEAN NOT NULL DEFAULT false,
    whatsapp_stop_at TIMESTAMPTZ,
    non_biometric_preferences JSONB NOT NULL DEFAULT '{}'::jsonb,
    deleted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, phone_e164)
);

CREATE TABLE IF NOT EXISTS crm_growth.arco_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    client_id UUID NOT NULL REFERENCES crm_growth.clients(id),
    request_type VARCHAR(24) NOT NULL CHECK (request_type IN ('CONSULTA','RECLAMO','SUPRESION')),
    status VARCHAR(32) NOT NULL DEFAULT 'RECIBIDA',
    due_business_date DATE NOT NULL,
    in_dispute_flag_set_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 6. BOOKING_OPS (Jerarquia 3 Niveles Reconciliada QA-RT-01 + QA-RT-06)
CREATE TABLE IF NOT EXISTS booking_ops.resource_stations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    branch_id UUID NOT NULL REFERENCES core_iam.branches(id),
    resource_type VARCHAR(40) NOT NULL,
    label VARCHAR(80) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT true
);

CREATE TABLE IF NOT EXISTS booking_ops.appointments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    branch_id UUID NOT NULL REFERENCES core_iam.branches(id),
    client_id UUID NOT NULL REFERENCES crm_growth.clients(id),
    status VARCHAR(32) NOT NULL CHECK (
        status IN (
            'DRAFT','PENDING_TECH_VALIDATION','HOLD_PENDING_PAYMENT',
            'CONFIRMED','CHECKED_IN','IN_PROGRESS','COMPLETED','NO_SHOW','CANCELLED','EXPIRED'
        )
    ),
    hold_expires_at TIMESTAMPTZ,
    validation_expires_at TIMESTAMPTZ,
    checked_in_at TIMESTAMPTZ,
    total_cop NUMERIC(19,4) NOT NULL CHECK (total_cop >= 0),
    deposit_required_cop NUMERIC(19,4) NOT NULL DEFAULT 0.0000,
    version INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS booking_ops.appointment_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    appointment_id UUID NOT NULL REFERENCES booking_ops.appointments(id),
    service_definition_id UUID NOT NULL REFERENCES verticals.service_definitions(id),
    vertical_code VARCHAR(24) NOT NULL,
    net_amount_cop NUMERIC(19,4) NOT NULL CHECK (net_amount_cop >= 0),
    tip_cop NUMERIC(19,4) NOT NULL DEFAULT 0.0000
);

CREATE TABLE IF NOT EXISTS booking_ops.appointment_stages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    appointment_item_id UUID NOT NULL REFERENCES booking_ops.appointment_items(id),
    stage_code VARCHAR(48) NOT NULL,
    stage_type VARCHAR(32) NOT NULL CHECK (
        stage_type IN ('WORK_TIME','PROCESSING_GAP_TIME','FINISH_TIME','CLEANUP_BUFFER')
    ),
    requires_pro_active BOOLEAN NOT NULL,
    time_slot TSTZRANGE NOT NULL
);

CREATE TABLE IF NOT EXISTS booking_ops.appointment_stage_allocations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    appointment_stage_id UUID NOT NULL REFERENCES booking_ops.appointment_stages(id),
    branch_id UUID NOT NULL REFERENCES core_iam.branches(id),
    professional_id UUID REFERENCES core_iam.professionals(id),
    resource_station_id UUID REFERENCES booking_ops.resource_stations(id),
    time_slot TSTZRANGE NOT NULL,
    is_active_lock BOOLEAN NOT NULL DEFAULT true,
    CONSTRAINT chk_alloc_target CHECK (professional_id IS NOT NULL OR resource_station_id IS NOT NULL),
    CONSTRAINT excl_professional_slot EXCLUDE USING gist (
        tenant_id WITH =,
        professional_id WITH =,
        time_slot WITH &&
    ) WHERE (is_active_lock = true AND professional_id IS NOT NULL),
    CONSTRAINT excl_resource_slot EXCLUDE USING gist (
        tenant_id WITH =,
        resource_station_id WITH =,
        time_slot WITH &&
    ) WHERE (is_active_lock = true AND resource_station_id IS NOT NULL)
);

-- 7. FINANCE_SAAS (Zero PAN/CVV — VETO-08 + Idempotencia provider_ref)
CREATE TABLE IF NOT EXISTS finance_saas.payment_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    appointment_id UUID REFERENCES booking_ops.appointments(id),
    flow_type VARCHAR(16) NOT NULL CHECK (flow_type IN ('FLOW_A_BYO','FLOW_B_SAAS')),
    payment_method VARCHAR(24) NOT NULL CHECK (payment_method IN ('QR_BREB','NEQUI','PSE','CARD_REDIRECT','CASH')),
    provider_ref VARCHAR(120) NOT NULL,
    amount_cop NUMERIC(19,4) NOT NULL CHECK (amount_cop >= 0),
    status VARCHAR(24) NOT NULL CHECK (status IN ('PENDING','APPROVED','DECLINED','VOIDED','REFUNDED')),
    within_retracto_5d BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_payment_tenant_provider_ref UNIQUE (tenant_id, provider_ref)
);

CREATE TABLE IF NOT EXISTS finance_saas.commission_ledger (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    appointment_item_id UUID NOT NULL UNIQUE REFERENCES booking_ops.appointment_items(id),
    professional_id UUID NOT NULL REFERENCES core_iam.professionals(id),
    scheme_type VARCHAR(24) NOT NULL CHECK (scheme_type IN ('SALARY_PLUS_GOAL','PCT_NET_SUPPLIES','CHAIR_RENTAL')),
    gross_service_cop NUMERIC(19,4) NOT NULL,
    supplies_deduction_cop NUMERIC(19,4) NOT NULL DEFAULT 0.0000,
    commission_payable_cop NUMERIC(19,4) NOT NULL,
    tip_passthrough_cop NUMERIC(19,4) NOT NULL DEFAULT 0.0000,
    is_finalized BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 8. AI_ENGINE
CREATE TABLE IF NOT EXISTS ai_engine.ai_credit_ledger (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    entry_type VARCHAR(16) NOT NULL CHECK (entry_type IN ('GRANT','HOLD','COMMIT','ROLLBACK')),
    capability_code VARCHAR(32) NOT NULL,
    credits_delta INTEGER NOT NULL,
    cost_usd NUMERIC(10,6) NOT NULL DEFAULT 0.000000,
    correlation_id UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS ai_engine.rag_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    vertical_code VARCHAR(24) NOT NULL,
    chunk_text TEXT NOT NULL,
    embedding vector(1536) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 9. INTEGRATION_OPS
CREATE TABLE IF NOT EXISTS integration_ops.outbox_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    event_type VARCHAR(80) NOT NULL,
    specversion VARCHAR(8) NOT NULL DEFAULT '1.0',
    traceparent VARCHAR(128) NOT NULL,
    payload JSONB NOT NULL,
    published_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 10. AUDIT_COMPLIANCE (Append-Only — VETO-11 + QA-RT-07 Nullable Consent)
CREATE TABLE IF NOT EXISTS audit_compliance.consent_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    client_id UUID REFERENCES crm_growth.clients(id),
    subject_session_hash VARCHAR(64),
    purpose_code VARCHAR(48) NOT NULL,
    accepted BOOLEAN NOT NULL,
    expires_at TIMESTAMPTZ,
    policy_version VARCHAR(24) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT chk_consent_subject CHECK (client_id IS NOT NULL OR subject_session_hash IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS audit_compliance.audit_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL,
    actor_id UUID NOT NULL,
    action_code VARCHAR(64) NOT NULL,
    prev_hash VARCHAR(64) NOT NULL,
    event_hash VARCHAR(64) NOT NULL,
    payload_redacted JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION audit_compliance.prevent_audit_mutation()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'audit_compliance tables are strictly append-only (VETO-11)'
        USING ERRCODE = '42501';
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_events_immutable ON audit_compliance.audit_events;
CREATE TRIGGER trg_audit_events_immutable
BEFORE UPDATE OR DELETE ON audit_compliance.audit_events
FOR EACH ROW EXECUTE FUNCTION audit_compliance.prevent_audit_mutation();

DROP TRIGGER IF EXISTS trg_consent_records_immutable ON audit_compliance.consent_records;
CREATE TRIGGER trg_consent_records_immutable
BEFORE UPDATE OR DELETE ON audit_compliance.consent_records
FOR EACH ROW EXECUTE FUNCTION audit_compliance.prevent_audit_mutation();

-- 11. ANALYTICS BRONZE / SILVER / GOLD (Todas bajo FORCE RLS — QA-RT-05)
CREATE TABLE IF NOT EXISTS analytics_bronze.recognized_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    source_event_id UUID NOT NULL,
    net_amount_cop NUMERIC(19,4) NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS analytics_silver.fct_appointment_lines (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    visit_id UUID NOT NULL,
    net_amount_cop NUMERIC(19,4) NOT NULL,
    line_status VARCHAR(24) NOT NULL
);

CREATE TABLE IF NOT EXISTS analytics_gold.fct_financial_recognized (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core_iam.tenants(id),
    visit_id UUID NOT NULL,
    branch_id UUID NOT NULL,
    vertical_code VARCHAR(24) NOT NULL,
    recognized_date DATE NOT NULL,
    net_operating_revenue_cop NUMERIC(19,4) NOT NULL,
    gross_cash_collected_cop NUMERIC(19,4) NOT NULL DEFAULT 0.0000
);

-- 12. FORCE ROW LEVEL SECURITY Fail-Closed en 100% tablas multi-tenant (incluida core_iam.tenants)
ALTER TABLE core_iam.tenants ENABLE ROW LEVEL SECURITY;
ALTER TABLE core_iam.tenants FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS p_tenant_self ON core_iam.tenants;
CREATE POLICY p_tenant_self ON core_iam.tenants
    USING (id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
    WITH CHECK (id = NULLIF(current_setting('app.tenant_id', true), '')::uuid);

DO $$
DECLARE
    tbl RECORD;
BEGIN
    FOR tbl IN
        SELECT schemaname, tablename
        FROM pg_tables
        WHERE schemaname IN (
            'core_iam','verticals','booking_ops','finance_saas',
            'crm_growth','ai_engine','integration_ops','audit_compliance',
            'analytics_bronze','analytics_silver','analytics_gold'
        )
          AND NOT (schemaname = 'core_iam' AND tablename IN ('tenants','tenant_domains'))
          AND NOT (schemaname = 'verticals' AND tablename = 'vertical_manifests')
    LOOP
        EXECUTE format('ALTER TABLE %I.%I ENABLE ROW LEVEL SECURITY', tbl.schemaname, tbl.tablename);
        EXECUTE format('ALTER TABLE %I.%I FORCE ROW LEVEL SECURITY', tbl.schemaname, tbl.tablename);
        EXECUTE format('DROP POLICY IF EXISTS p_tenant_isolation ON %I.%I', tbl.schemaname, tbl.tablename);
        EXECUTE format(
            'CREATE POLICY p_tenant_isolation ON %I.%I USING (tenant_id = NULLIF(current_setting(''app.tenant_id'', true), '''')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting(''app.tenant_id'', true), '''')::uuid)',
            tbl.schemaname, tbl.tablename
        );
    END LOOP;
END $$;

-- Permisos estrictos (sin DELETE fisico para beauty_app_rw y USAGE completo para beauty_bi_ro)
GRANT USAGE ON SCHEMA core_iam, verticals, booking_ops, finance_saas, crm_growth, ai_engine, integration_ops, audit_compliance, analytics_bronze, analytics_silver, analytics_gold TO beauty_app_rw;
GRANT USAGE ON SCHEMA analytics_bronze, analytics_silver, analytics_gold TO beauty_bi_ro;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA core_iam, verticals, booking_ops, finance_saas, crm_growth, ai_engine, integration_ops TO beauty_app_rw;
REVOKE INSERT, UPDATE, DELETE ON core_iam.tenant_domains FROM beauty_app_rw;
REVOKE INSERT, UPDATE, DELETE ON verticals.vertical_manifests FROM beauty_app_rw;
GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA audit_compliance TO beauty_app_rw;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics_bronze, analytics_silver, analytics_gold TO beauty_app_rw, beauty_bi_ro;
REVOKE DELETE ON ALL TABLES IN SCHEMA core_iam, verticals, booking_ops, finance_saas, crm_growth, ai_engine, integration_ops, audit_compliance, analytics_bronze, analytics_silver, analytics_gold FROM beauty_app_rw;

ALTER DEFAULT PRIVILEGES FOR ROLE beauty_migrator IN SCHEMA analytics_bronze, analytics_silver, analytics_gold GRANT SELECT ON TABLES TO beauty_app_rw, beauty_bi_ro;
ALTER DEFAULT PRIVILEGES FOR ROLE beauty_migrator IN SCHEMA core_iam, verticals, booking_ops, finance_saas, crm_growth, ai_engine, integration_ops REVOKE DELETE ON TABLES FROM beauty_app_rw;
