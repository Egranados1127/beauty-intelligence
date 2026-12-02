# DICTAMEN D05 — ARQUITECTURA DEL ECOSISTEMA, ACTIVACIÓN MULTIVERTICAL, MULTI-TENANCY Y MODELO DE DATOS

| Campo | Detalle |
|---|---|
| **Código de Dictamen** | `D05_Arquitectura_Ecosistema_Datos` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Mercado Inicial / Zona** | Colombia (`COP`, `America/Bogota`) — arquitectura preparada para expansión internacional |
| **Nivel de Rigor SDD** | **N3 — Producción Crítica** (datos personales/biométricos Ley 1581, pagos/anticipos, multi-tenancy SaaS, IA generativa/RAG) |
| **Emisor** | Director de Arquitectura de Software y Backend (`Director_Backend_Architecture`) |
| **Fecha de Emisión** | 2026-11-29 |
| **Fuentes Primarias Auditadas** | `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md`, `ESTADO_ACTUAL.md`, `D01_Investigacion_Mercado.md`, `D02_Beauty_AI_Engine.md`, `D03_Integraciones_WhatsApp_Pagos.md`, `D04_Seguridad_Cumplimiento.md` |
| **Estado del Dictamen** | 🟡 **PROPUESTA ARQUITECTÓNICA PARA DEBATE DE COMITÉ — MODO SOLO LECTURA (FASE N0)** *(Cero código creado en disco; sin auto-certificación; sujeto a aprobación del Gerente, formalización en `SPEC.md`/`CONTRATOS/` y verificación mecánica en `verificar.py` por `Director_Calidad_QA_Testing`)* |

---

## Resumen Ejecutivo

La arquitectura de **BEAUTY INTELLIGENCE** debe resolver simultáneamente cuatro tensiones técnicas de alta complejidad sin caer en sobre-ingeniería prematura: (1) operar un núcleo SaaS multiempresa, multisucursal y multivertical bajo aislamiento estricto en base de datos, (2) activar y extender especialidades estéticas (**Nail, Brow, Hair, Lash, Skin, Barber** y futuras) sin modificar ni redesplegar el núcleo, (3) orquestar inferencia de IA multimodal y conversacional con latencias y costos compatibles con el ARPU colombiano, y (4) cumplir sin concesiones las **14 Condiciones de Bloqueo (Veto)** emitidas por Seguridad y Cumplimiento Legal (`D04`).

En estricto cumplimiento de la Sección 17 del Brief (*"No introducir microservicios innecesarios"*, *"No acoplar los verticales al núcleo"*, *"No duplicar bases de datos sin justificación"*) y del estándar **ISO/IEC 25010**, este dictamen establece un **Monolito Modular Hexagonal ("Extraction-Ready") para el Núcleo Transaccional + Servicio/Workers Desacoplados para `BEAUTY AI ENGINE` y Procesamiento Asíncrono**, respaldado por **PostgreSQL 17 con `FORCE ROW LEVEL SECURITY` + `pgvector` + PgBouncer (Transaction Mode)**, **Transactional Outbox (CNCF CloudEvents 1.0)** y contratos **OpenAPI 3.1 + RFC 9457 (`application/problem+json`)**.

**Diagnóstico Red-Team sobre el estado actual y Oleada 1:**
- **🔴 Riesgos estructurales detectados:** (1) El entorno actual está en N0 (`SPEC.md`, `CONTRATOS/`, `verificar.py` y lanzador `.bat` aún `NO EXISTE`), por lo que cualquier inicio de código hoy violaría la regla SDD; (2) el patrón clásico de usar doble stack backend (NestJS en Core + FastAPI en IA) duplicaría ORMs, validadores y middlewares RLS en un equipo temprano; (3) almacenar atributos de verticales en `JSONB` sin validación por `JSON Schema` rompería la integridad del motor de reservas y violaría **VETO-06** en `SKIN STUDIO`; (4) desplegar un clúster **Azure AKS** completo desde el día 1 introduce un piso de costo fijo y complejidad operacional innecesario frente a **Azure Container Apps** como rampa OCI compatible hacia AKS.
- **🚀 Propuesta arquitectónica integral:** Unificación del backend sobre **Python 3.12 + FastAPI** (Monolito Modular Hexagonal Core + AI Orchestrator/Workers en contenedores OCI independientes), frontend **Next.js 16 App Router (PWA mobile-first)** consumiendo clientes tipados desde `OpenAPI 3.1`, motor **Plugin / Metadata-Driven Vertical Manifest** en `CAPA 2`, y esquema relacional segregado en **8 schemas lógicos de PostgreSQL** con `EXCLUDE USING gist` para erradicar condiciones de carrera en reservas combinadas.

---

## Sección 5 — Arquitectura General del Ecosistema

### 5.1 Evaluación Arquitectónica: Monolito Modular Hexagonal + AI Desacoplado vs. Microservicios

En etapa MVP y Piloto (0 a 500 salones en Colombia), distribuir `BEAUTY CORE` en 8–12 microservicios independientes (Tenants, Agenda, Pagos, Comisiones, CRM, Notificaciones, Verticales) introduce latencia de red en transacciones críticas (ej. verificar disponibilidad + validar vertical + crear reserva + calcular anticipo), rompe la atomicidad ACID obligando a implementar Sagas distribuidas prematuras y multiplica el esfuerzo de CI/CD, observabilidad y pruebas de contrato.

| Criterio (ISO/IEC 25010) | Monolito Modular Hexagonal + AI/Workers Desacoplados `[DECISIÓN ADR]` | Microservicios Distribuidos desde Día 1 | Veredicto |
|---|---|---|---|
| **Consistencia Transaccional (Fiabilidad)** | **Transacciones ACID locales** en PostgreSQL (`AtomicUnitOfWork` + `outbox_events` en el mismo `COMMIT`). Imposible crear una reserva sin su retención de slot o su evento de pago. | Exige Sagas/2PC entre servicios de Reservas, Catálogo y Pagos; alta probabilidad de estados inconsistentes en cancelaciones/holds. | **Monolito Modular** |
| **Fronteras y Escalabilidad Orgánica (Mantenibilidad)** | Cada Bounded Context posee su propio schema lógico de PostgreSQL y carpeta hexagonal (`domain/application/infrastructure/presentation`). Comunicación inter-módulo únicamente por `Puentes` (interfaces) o `CloudEvents`. **Extraction-Ready.** | Fronteras físicas fuertes, pero alto costo de refactorización cuando los límites del dominio aún maduran durante el piloto comercial. | **Monolito Modular** |
| **Eficiencia de Desempeño (Latencia 4G)** | Cero saltos HTTP internos en el flujo crítico de disponibilidad y checkout (`p95 < 120 ms` en cálculo de agenda combinada). | Cascada de llamadas RPC/HTTP internas (`5–15 ms` + serialización por salto) degradando el portal móvil cliente. | **Monolito Modular** |
| **Aislamiento de Cargas Pesadas (Portabilidad / FinOps)** | El `BEAUTY AI ENGINE` (LangGraph, LLM Gateway, GPU serverless Modal/fal.ai, LightGBM) y los `Outbox/Webhook Workers` corren en **procesos/contenedores separados**, escalando independientemente del API transaccional. | Igual aislamiento, pero con sobrecarga operativa idéntica aplicada innecesariamente al CRUD de clientes o sucursales. | **Empate Técnico** |
| **Costo Operacional y Time-to-Market** | Un único artefacto Core + 1 servicio AI + Workers; menor consumo de RAM/CPU en Azure (`~$180–$350 USD/mes` total compute MVP `[ESTIMADO]`). | Exige service mesh, API Gateway interno, múltiples pipelines y mayor plantilla DevOps (`>3x` costo fijo). | **Monolito Modular** |

**Dictamen firme `[DECISIÓN ADR-01]`:** Se adopta **Monolito Modular Hexagonal** para `CAPA 1 (BEAUTY CORE)` y `CAPA 2 (VERTICAL ENGINE)` dentro del proceso `apps/api-core`, desacoplado físicamente en tiempo de ejecución de `apps/ai-engine` (`CAPA 3 BEAUTY AI ENGINE`) y `apps/workers` (Outbox Relay, Webhooks Meta/Wompi, Recordatorios y Reconciliación de Capa 5). Si en Fase 3 un módulo específico (ej. `booking_ops` o `whatsapp_gateway`) supera la escala de nodo, puede extraerse mecánicamente porque ya respeta fronteras hexagonales y comunicación por eventos.

---

### 5.2 Mapeo de las 5 Capas del Brief, Bounded Contexts y Módulos Críticos (🔴)

En cumplimiento estricto de la Sección 4 del Brief v2.0, toda la plataforma se estructura en 5 Capas lógicas con responsabilidades no solapadas:

1. **`CAPA 1 — BEAUTY CORE` (Núcleo Transaccional Agnóstico de Vertical):**
   - **Bounded Contexts:** `IAM & Tenancy` (🔴), `Catalog & Pricing Core`, `Intelligent Booking & Scheduling` (🔴), `Payments & Commissions Ledger` (🔴), `CRM & Loyalty`, `SaaS Billing & Subscriptions`.
   - **Regla de Oro:** `BEAUTY CORE` **nunca** contiene condicionales `if vertical == "NAIL"` ni `if vertical == "HAIR"`. Opera sobre abstracciones puras: `ServiceDefinition`, `ServiceStage`, `ResourceRequirement`, `CapabilityRequirement`, `CommissionRule`.
2. **`CAPA 2 — VERTICAL ENGINE` (Motor Plugin / Metadata-Driven de Especialidades):**
   - **Bounded Contexts:** `Vertical Registry & Manifest Loader` (🔴), `Dynamic Attribute Schema Validator`, `Vertical Guardrails Engine` (incluye DLP y bloqueo no-clínico de `SKIN STUDIO` — **VETO-06**), `Declarative UI Schema Provider`.
   - **Regla de Oro:** Activar `NAIL`, `BROW`, `HAIR`, `LASH`, `SKIN`, `BARBER` o una nueva vertical `LASER_DEPILATION` consiste en registrar/versionar un **Vertical Manifest** y habilitar su activación por `tenant_id` y `branch_id`, sin tocar código del Core.
3. **`CAPA 3 — BEAUTY AI ENGINE` (Motor Desacoplado Multi-Proveedor de IA):**
   - **Bounded Contexts:** `AI Privacy Gateway & ZDR Router` (🔴 — **VETO-04/05**), `Visual Try-On Orchestrator` (Nail, Hair Color, Brow, Lash + calibración CIE $L^*a^*b^*$ + GPU Serverless), `Agentic Conversational Advisor` (LangGraph + Hybrid RAG `pgvector` bajo RLS — **VETO-14**), `Deterministic Business Director` (Capa Semántica sin SQL libre), `Commercial Content Studio` (Copy + Overlay SVG determinístico), `ML Churn & Rebooking Scorer` (`LightGBM`), `AI Credit Ledger` (Doble entrada — pre-hold/commit/rollback).
   - **Regla de Oro:** El LLM **jamás** calcula precios, saldos ni disponibilidad ni escribe directo en tablas financieras/agenda; invoca puertos determinísticos del Core y se somete a validación backend + HITL.
4. **`CAPA 4 — EXPERIENCE ENGINE` (Aplicaciones y Canales por Perfil):**
   - **Superficies:** `Client Brand-First Web Portal` (SSR/mobile-first sin app, inferencia On-Device MediaPipe/ONNX Web en cliente), `Professional PWA` (agenda, portafolio, comisiones, Web Push), `Admin/Owner Studio Console` (configuración multivertical, BI, costos IA, facturación, compliance), `Superadmin Control Plane` (planes SaaS, telemetría global, flujo *Break-Glass* — **VETO-10**).
   - **Regla de Oro:** La UI interpreta los descriptores declarativos del `Vertical Engine` y los permisos **RBAC + ABAC** del backend, pero **nunca** es la frontera de seguridad (**VETO-01**, **D04 Secc. 4.4**).
5. **`CAPA 5 — DATA & INTEGRATION ENGINE` (Persistencia, Eventos, Integraciones y Observabilidad):**
   - **Bounded Contexts:** `PostgreSQL RLS Persistence & Unit of Work` (🔴), `Transactional Outbox & Async Broker` (🔴), `WhatsApp Cloud API Adapter` (Tech Provider + Embedded Signup + Coexistence + `smb_message_echoes` — **VETO-09**), `Compliance Gate Ley 2300 / RNE` (🔴 — **VETO-07**), `Payment Gateway Adapter` (Wompi BYO + QR Bre-B + SaaS Recurring — **VETO-08/09**), `DIAN Electronic Invoicing Adapter` (Alanube/Matias), `Calendar Sync Adapter` (Google Calendar Sensitive scopes), `Immutable Audit & Consent Store` (🔴 — **VETO-03/10/14**), `Telemetry & Semantic BI Layer`.

---

### 5.3 Diagrama de Arquitectura del Ecosistema

```mermaid
flowchart TD
    subgraph EXP["CAPA 4: EXPERIENCE ENGINE (Next.js 16 / PWA / WhatsApp)"]
        CLI["Portal Cliente Web Mobile-First (Sin App + MediaPipe/ONNX Edge)"]
        PRO["PWA Profesional (Agenda / Comisiones / Web Push)"]
        ADM["Consola Administrador (Multisucursal / Verticales / BI)"]
        SUP["Plano Control Superadmin (Planes SaaS / Break-Glass JIT)"]
    end

    subgraph EDGE["Borde y Seguridad (Azure Front Door + WAF)"]
        WAF["WAF OWASP CRS + TLS 1.3 + Rate Limit + Turnstile"]
        IDP["IdP OIDC: Entra Workforce (Superadmin) + Entra External / Keycloak (Tenants)"]
    end

    subgraph CORE["CAPA 1 y 2: MONOLITO MODULAR HEXAGONAL (FastAPI Core en OCI)"]
        PEP["Policy Enforcement Point (OAuth 2.1 JWT + RBAC + ABAC + Idempotency-Key)"]
        subgraph C1["CAPA 1: BEAUTY CORE"]
            IAM["IAM & Tenancy + Break-Glass"]
            BKG["Motor Inteligente Reservas (Combos + Stages + GIST)"]
            FIN["Pagos BYO + Comisiones + Ledger SaaS"]
            CRM["CRM Unificado + Membresias + ARCO"]
        end
        subgraph C2["CAPA 2: VERTICAL ENGINE"]
            VREG["Vertical Manifest Registry & Activator"]
            VSCH["Validador JSON Schema + Guardrail Skin Studio DLP"]
        end
        PUENTES["Modulo Puentes (Contratos Tipados + RFC 9457 + UnitOfWork)"]
    end

    subgraph AI["CAPA 3: BEAUTY AI ENGINE (Servicio Desacoplado + Workers)"]
        AIGW["AI Privacy Gateway + LiteLLM (ZDR / No-Training / Virtual Keys)"]
        ORCH["LangGraph DCG (Beauty Advisor + Business Director + WA Bot)"]
        VIS["Visual Pipeline (EXIF Strip + Modal L4 SAM2 + Calibracion Lab)"]
        EXTAI["Proveedores Externos ZDR (Azure OpenAI MAM / BFL / Vertex / Qwen)"]
    end

    subgraph C5["CAPA 5: DATA & INTEGRATION ENGINE"]
        PGB["PgBouncer (Transaction Mode) + TenantConnectionRouter"]
        PG[("PostgreSQL 17 + pgvector + FORCE RLS (8 Schemas)")]
        REDIS[("Redis 7 (Cache Tenant / Token Bucket / Credit Holds)")]
        OUTBOX["Outbox Relay (FOR UPDATE SKIP LOCKED -> CloudEvents 1.0)"]
        BUS["Broker Colas + DLQ (Azure Service Bus / Redis Streams)"]
        CGATE["Compliance Gate Ley 2300 + RNE CRC + Meta Cloud API"]
        PAYGW["Webhook Gateway HMAC + Wompi BYO / Bre-B + DIAN API"]
        BLOB["Azure Blob Storage (Public CDN / Private Try-On CMK TTL / WORM)"]
        OBS["Observabilidad (OpenTelemetry + Langfuse + Prometheus + Audit Append-Only)"]
    end

    CLI --> WAF
    PRO --> WAF
    ADM --> WAF
    SUP --> WAF
    WAF --> PEP
    IDP -.-> PEP
    PEP --> IAM
    PEP --> BKG
    PEP --> FIN
    PEP --> CRM
    PEP --> VREG
    BKG <--> PUENTES
    FIN <--> PUENTES
    CRM <--> PUENTES
    VREG <--> VSCH
    VSCH <--> PUENTES
    PUENTES --> PGB
    PGB --> PG
    PUENTES --> REDIS
    PUENTES --> OUTBOX
    OUTBOX --> BUS
    BUS --> CGATE
    BUS --> PAYGW
    BUS --> ORCH
    BUS --> VIS
    PEP --> ORCH
    ORCH --> AIGW
    VIS --> AIGW
    VIS --> BLOB
    AIGW --> EXTAI
    ORCH --> PGB
    CGATE --> OBS
    PAYGW --> OBS
    CORE --> OBS
    AI --> OBS
```

---

### 5.4 Stack Tecnológico Evaluado y Justificado

| Capa / Componente | Tecnología Seleccionada | Alternativa Evaluada | Justificación Técnica y FinOps (Colombia / Azure) |
|---|---|---|---|
| **Backend Core (`CAPA 1 + 2 + 5`)** | **Python 3.12 + FastAPI + Pydantic v2 + SQLAlchemy 2.0 (async) + Alembic** `[DECISIÓN ADR-01]` | NestJS (TypeScript) + Prisma | Unifica el backend Core y AI en un solo lenguaje/ecosistema, evita duplicar validadores (Pydantic v2 = OpenAPI 3.1 = JSON Schema 2020-12), facilita el uso nativo de `OR-Tools`/`scipy` para programación combinada y comparte el mismo middleware RLS/Outbox/RFC 9457. |
| **Motor IA (`CAPA 3`)** | **FastAPI + LangGraph + LiteLLM Proxy (MIT) + `pgvector` + ONNX (`bge-reranker-v2-m3`) + LightGBM + Modal L4 Serverless** `[VERIFICADO: D02]` | SDKs cerrados (Perfect Corp / Banuba) o GPU dedicada 24/7 | Cero lock-in de proveedor, ZDR verificable, costo GPU puramente variable en MVP (`$0.000222/s` en Modal L4 vs. `$384 USD/mes` VM T4 ociosa), e inferencia on-device (`@mediapipe/tasks-vision` + `onnxruntime-web`) en cliente. |
| **Frontend Web / PWA (`CAPA 4`)** | **Next.js 16 (App Router) + TypeScript + Tailwind v4 + Radix/shadcn + `@serwist/next` + `openapi-typescript`** | SPA pura (Vite/React) | SSR en Portal Público mejora SEO local (Google/Instagram links) y tiempos de carga en 4G Colombia; `@serwist/next` habilita PWA selectiva para profesionales; `openapi-typescript` rompe en compilación si backend y frontend se desalinean. |
| **Base de Datos Relacional & Vectorial** | **Azure Database for PostgreSQL 17 Flexible Server + `pgvector` + `btree_gist` + PgBouncer (Transaction Mode)** | PostgreSQL + Qdrant separado | **VETO-14** exige RLS sobre vectores. Usar `pgvector` dentro del mismo PostgreSQL aplica exactamente las mismas políticas `FORCE ROW LEVEL SECURITY` a datos operativos y embeddings, eliminando sincronización dual y costo fijo de Qdrant en MVP. |
| **Caché & Control de Concurrencia** | **Azure Cache for Redis (Redis 7)** con prefijo obligatorio `t:{tenant_id}:` y Kill-Switch `CACHE_TTL_S=0` | Memcached / caché en memoria del pod | Soporta TTLs de render cache, Token Bucket distribuido (20 MPS Meta Coexistence), holds atómicos de créditos IA (`Lua` scripts) y revocación inmediata de JWT (`jti` blacklist). |
| **Broker de Eventos & Tareas** | **Azure Service Bus (Standard)** en producción (`Redis Streams` en local/dev detrás de puerto `EventBrokerPort`) | RabbitMQ autoadministrado o n8n | DLQ nativa por cola, detección de duplicados por `MessageId`, sesiones FIFO por `tenant_id` o `conversation_id`, cero mantenimiento de clúster RabbitMQ. (**Prohibido n8n en flujo transaccional** — `D03`). |
| **Almacenamiento de Objetos** | **Azure Blob Storage** en 3 contenedores segregados (`public-portfolio`, `private-tryon` CMK + TTL 24h, `consent-evidence` WORM) | MinIO en AKS | Evita operar almacenamiento distribuido stateful; cumple nativamente cifrado CMK (Key Vault), Lifecycle Auto-Delete ≤ 24h (**VETO-05**) e inmutabilidad WORM de 5 años para evidencias SIC. |
| **Orquestación & Compute Cloud** | **Contenedores OCI (Docker rootless UID 1001) sobre Azure Container Apps (MVP/Piloto) → Azure AKS (Escala >150 tenants / GPU Spot)** `[DECISIÓN ADR-12]` | Azure AKS desde el día 1 | Mismos Dockerfiles, Azure Container Registry (ACR), Key Vault Workload Identity y Terraform VNet; ahorra `~$300–$450 USD/mes` en plano de control/nodos y carga operativa DevOps durante el piloto comercial sin sacrificar portabilidad a AKS. |
| **CI/CD & Calidad SDD** | **GitHub Actions / Azure Pipelines + `gitleaks` + Semgrep + Trivy + `pip-audit` + CycloneDX SBOM + Cosign + Testcontainers + `verificar.py`** | Pipeline básico de build | Cumple **VETO-13**, NIST SSDF y SLSA Nivel 2+; ejecuta `test_tenant_isolation.py` contra PostgreSQL + PgBouncer reales en cada PR. |
| **Observabilidad & FinOps IA** | **OpenTelemetry (`W3C traceparent`) → Azure Monitor / Grafana + Prometheus + Langfuse (self-hosted) + Pino/Structlog con redacción PII** | Logs de texto plano | Trazabilidad punta a punta Webhook → Outbox → Worker → IA Gateway; calcula costo exacto en USD y COP por `tenant_id` (TRM diaria Superfinanciera) y dispara alertas de calidad WABA o DLQ `> 0`. |

---

## Sección 6 — Mapa de Módulos y Fronteras Hexagonales

### 6.1 Tabla Maestra de Módulos por Capa

| Capa | Módulo (Bounded Context) | Responsabilidad Única | Qué NO Hace (Frontera Estricta) | Puerto / Contrato de Comunicación | Clasificación |
|---|---|---|---|---|---|
| **Capa 1** | `core_iam` | Tenants, sucursales, usuarios, validación OIDC/OAuth 2.1, PEP (RBAC+ABAC), protocolo *Break-Glass* (VETO-10). | **NO** emite facturas, **NO** procesa lógica de agenda ni almacena reglas de verticales. | `TenantAccessPort`, `BreakGlassPort` (síncrono interno) + `tenant.activated.v1` | **MVP** (Silo Enterprise en **F3**) |
| **Capa 1** | `catalog_core` | Precios base COP (Ley 1480), impuestos, combos base, inventario de insumos/retail descontable y catálogo de productos físicos con referencia HEX/$L^*a^*b^*$. | **NO** define esquemas de atributos por especialidad ni valida reglas clínicas. | `CatalogQueryPort` (consulta inmutable de precios/duraciones) | **MVP** (Control avanzado inventario retail en **F2**) |
| **Capa 1** | `booking_ops` (🔴) | Estaciones/recursos, disponibilidad real, cálculo de etapas (*processing time*), servicios combinados paralelos/secuenciales, holds ACID (`EXCLUDE USING gist`), reprogramaciones, listas de espera y *check-in*. | **NO** conoce detalles específicos de uñas/cejas/cabello; consume requerimientos abstractos del `Vertical Engine`; **NO** llama directo a WhatsApp/Wompi. | `BookingCommandPort`, `AvailabilityQueryPort` + CloudEvents `booking.created.v1`, `booking.confirmed.v1`, `booking.cancelled.v1` | **MVP** (Listas de espera automáticas con scoring en **F2**) |
| **Capa 1** | `finance_saas` (🔴) | Libro auxiliar de anticipos (flujo A), reglas de cálculo de comisiones (fijo / % neto de insumos / arriendo silla), suscripciones SaaS, planes, add-ons y consumo de créditos IA (flujo B). | **NO** captura ni guarda PAN/CVV (VETO-08); **NO** recauda fondos de clientes finales (BYO Gateway). | `PaymentIntentPort`, `CommissionLedgerPort`, `CreditLedgerPort` + `payment.approved.v1` | **MVP** (Facturación DIAN POS salones en **F2**) |
| **Capa 1** | `crm_growth` | Perfil unificado de cliente por empresa, historial cross-sucursal/cross-vertical, preferencias, favoritos, fidelización, membresías, referidos y solicitudes ARCO (10/15 días hábiles). | **NO** despacha mensajes WhatsApp directamente; **NO** almacena historias clínicas ni diagnósticos médicos. | `ClientProfilePort`, `ArcoWorkflowPort` + `crm.client_inactive.v1` | **MVP** (Membresías cross-sede y referidos en **F2**) |
| **Capa 2** | `vertical_engine` (🔴) | Registro y activación de *Vertical Manifests* (`Nail`, `Brow`, `Hair`, `Lash`, `Skin`, `Barber`...), validación JSON Schema de atributos, *guardrails* normativos (**VETO-06 Skin Studio**) y descriptores de UI. | **NO** gestiona pagos, **NO** agenda citas en calendario ni acopla código por vertical dentro de `Capa 1`. | `VerticalManifestPort`, `AttributeValidationPort`, `UiDescriptorPort` | **MVP** (`Nail/Brow/Lash/Hair Color` activos; `Hair Cut` en **F2**; `Skin` en **F3**) |
| **Capa 3** | `ai_privacy_gateway` (🔴) | Verificación de consentimiento sensible (**VETO-03**), *strip* EXIF/GPS (**VETO-05**), desacoplamiento de PII, proxy ZDR (`ContentLogging: false`, **VETO-04**) y enrutamiento LiteLLM + fallbacks. | **NO** persiste selfies sin TTL ni entrena modelos con datos del cliente. | `SanitizedMediaPort`, `LlmGatewayPort` | **MVP** |
| **Capa 3** | `ai_visual_studio` | Orquestación de pipelines Nail, Hair Color, Brow, Lash (On-device manifest + servidor SAM 2 / Kontext Pro + post-calibración $\Delta E_{00}$ $L^*a^*b^*$ + QA ArcFace). | **NO** toma decisiones de reserva ni debita dinero directamente; solo reserva/confirma créditos vía `CreditLedgerPort`. | `VisualTryOnPort` + `ai_design.generated.v1` | **MVP** (`Nail/HairColor/Brow`, `Lash` cond. PoC4; `Hair Cut` en **F2**) |
| **Capa 3** | `ai_conversational` | `AI Beauty Advisor` (Hybrid RAG `pgvector` + RRF + BGE Reranker), `WhatsApp AI Agent` (LangGraph DCG 1 burbuja/turno) y `AI Business Director` (Capa Semántica Determinista). | **NO** genera SQL libre (**VETO-14**), **NO** inventa precios/descuentos, **NO** ejecuta pagos ni cancelaciones sin HITL y validación determinística. | Consume `CatalogQueryPort`, `AvailabilityQueryPort`, `SemanticBiPort` vía Tool Adapters restringidos | **MVP** (Voz avanzada / WhatsApp Flows endpoint-backed en **F2**) |
| **Capa 3** | `ai_content_ml` | Generación de copies + imagen promo + overlay SVG determinístico; motor ML tabular (Bayesiano MVP → LightGBM supervivencia en F2) para re-reserva y upsell. | **NO** envía campañas directamente (delega en `compliance_gate`). | `ContentGeneratorPort`, `RebookingScoringPort` | **MVP** (LightGBM churn en **F2**) |
| **Capa 4** | `experience_web` | 4 portales Next.js 16 segregados por rutas `(public-portal)`, `(pro-pwa)`, `(admin)`, `(superadmin)` + motor de renderizado declarativo por vertical + Edge AI WebGPU/WASM. | **NO** contiene secretos ni lógica autoritativa de negocio/precios/aislamiento. | Cliente isomórfico generado desde `OpenAPI 3.1` + WebSockets/SSE para estado de renders | **MVP** |
| **Capa 5** | `integration_webhooks` (🔴) | Recepción `POST` raw-body con validación HMAC/SHA-256 (`compare_digest`) de Meta WhatsApp y Wompi, idempotencia entrante, Outbox Relay y dispatch con DLQ/backoff. | **NO** ejecuta reglas de negocio en la capa HTTP; responde `<50 ms` tras validar y encolar. | `OutboxPublisherPort`, `WebhookVerifierPort` | **MVP** (Webhooks salientes + API Pública B2B en **F2**) |
| **Capa 5** | `messaging_compliance` (🔴) | Adaptador Meta Cloud API (Tech Provider, Embedded Signup, Coexistence, `smb_message_echoes`), Resend/SES Email, Web Push Pro y **Compliance Gate Ley 2300 / RNE CRC** (**VETO-07**). | **NO** envía mensajes promocionales fuera de horario Colombia, sin opt-in o a números en RNE; **NO** permite texto libre promo en plantillas *Utility*. | `MessagingDispatchPort`, `Ley2300ComplianceGatePort` | **MVP** (Campañas masivas Marketing bloqueadas hasta integrar RNE — `D04 DEC-SEG-06`) |
| **Capa 5** | `payment_dian_adapters` | Adaptador `PaymentGatewayPort` (Wompi BYO + QR Bre-B + SaaS recurrente) + reconciliación nocturna + adaptador DIAN propio SaaS (Alanube/Matias). | **NO** almacena tarjetas ni actúa como cuenta recaudadora intermedia de salones. | `PaymentGatewayPort`, `DianInvoicingPort` | **MVP** (Mercado Pago/Bold y DIAN POS Salones en **F2**) |
| **Capa 5** | `audit_compliance` (🔴) | Log *append-only* (`INSERT/SELECT` únicamente) con *hash chain* SHA-256, registro inmutable de consentimientos y exportador WORM Azure Blob (5 años). | **NO** admite `UPDATE` ni `DELETE` por ningún rol aplicativo ni trigger bypass. | `AuditTrailPort`, `ConsentStorePort` | **MVP** (Exportador RNBD automático en **F2**) |

---

### 6.2 Reglas de Fronteras Hexagonales y Módulo `Puentes`

Para evitar que el monolito modular degrade en un "monolito espagueti" (*Big Ball of Mud*), el proyecto impone **5 invariantes estructurales verificadas mecánicamente en CI (`tests/architecture/test_boundaries.py` dentro de `verificar.py`)**:

1. **Regla de Dependencia Unidireccional:** Dentro de cada módulo `<modulo>/`, las capas son `domain/` → `application/` → `infrastructure/` → `presentation/`. Un archivo en `domain/` tiene **prohibido** importar `fastapi`, `sqlalchemy`, `pydantic_settings`, `httpx`, `redis` o cualquier módulo externo.
2. **Aislamiento Inter-Módulo vía `Puentes`:** Ningún módulo puede importar archivos de `infrastructure/` o `domain/` interno de otro módulo. Toda interacción síncrona entre módulos ocurre exclusivamente mediante interfaces abstractas (*Protocols/Ports*) y DTOs públicos exportados en `<modulo>/contract/` y cableados en `shared_kernel/puentes.py`.
3. **Prohibición de `JOIN` SQL Cruzados entre Schemas de Módulos:** Ningún repositorio de un Bounded Context hace `JOIN` contra tablas pertenecientes al schema de otro Bounded Context. Las vistas agregadas para `AI Business Director` o BI viven en vistas materializadas de lectura explícitas en `Capa 5` (CQRS Read Model), nunca en el path transaccional de escritura.
4. **Contrato de Errores IETF RFC 9457:** Todo fallo de validación, regla de negocio o seguridad (`4xx`/`5xx`) retorna `Content-Type: application/problem+json` con `type`, `title`, `status`, `detail`, `instance` y `trace_id`. Ante intentos cross-tenant o IDs de otro negocio, el Policy Enforcement Point retorna **`404 Not Found`** (nunca `403` revelando existencia del UUID — `D04 Secc. 3.2`).
5. **Consistencia Transaccional con `AtomicUnitOfWork` + `Outbox`:** Ningún caso de uso publica eventos directamente a Azure Service Bus/Redis ni ejecuta llamadas HTTP a Meta/Wompi dentro de una transacción abierta de PostgreSQL. Toda mutación escribe el evento **CNCF CloudEvents 1.0** en `integration_ops.outbox_events` dentro del mismo `COMMIT` ACID, y el `OutboxRelay` lo drena concurrentemente con `SELECT ... FOR UPDATE SKIP LOCKED`.

---

## Sección 7 — Modelo de Activación de Verticales (`CAPA 2 — VERTICAL ENGINE`)

### 7.1 Patrón Arquitectónico: *Plugin / Metadata-Driven Vertical Manifest*

Para cumplir la Decisión Estratégica 10 (*"incorporar especialidades sin reconstruir la plataforma"*) y la regla de no acoplar verticales al núcleo (Brief Secc. 17), `CAPA 2` implementa un motor declarativo gobernado por **Vertical Manifests versionados (`semver`)**.

```
Vertical Manifest (JSON/YAML firmado y validado contra Meta-Schema Draft 2020-12)
   ├── 1. Identidad, CIIU y Reglas Normativas (guardrails DLP, disclaimers, prohibiciones)
   ├── 2. Taxonomía de Atributos Dinámicos (servicio, cliente y cita) tipados por JSON Schema
   ├── 3. Plantillas de Catálogo, Variantes y Reglas de Duración / Etapas (Processing Time)
   ├── 4. Grafo de Capacidades Profesionales (skills) y Estaciones/Recursos Requeridos
   ├── 5. Matriz de Compatibilidad de Ejecución (Paralelo vs. Secuencial entre servicios)
   ├── 6. Reglas de Precios, Descuento de Insumos en Comisiones y Políticas de Anticipo
   ├── 7. Ciclo de Recurrencia CRM (priors en días para re-reserva / upsell)
   └── 8. Descriptores Declarativos de UI y Capacidades de Beauty AI Engine vinculadas
```

**Por qué esto permite crear una especialidad (ej. `LASH_EXTENDED` o `MASSAGE_WELLNESS`) sin redesplegar el Core:**
1. El **Núcleo (`BEAUTY CORE`)** lee dinámicamente la definición activa desde `verticals.vertical_manifests` (cacheada en Redis con invalidación por versión).
2. El **Validador de Atributos** compila el `JSON Schema` del manifest en tiempo de carga y valida cualquier creación/edición de servicio, ficha de cliente o ítem de cita antes de persistirlo en `JSONB`.
3. El **Motor de Reservas (`booking_ops`)** no "sabe" qué es una lámpara UV o un lava-cabezas; lee `resource_requirements` (ej. `station_type: "PEDI_CHAIR"`) y `execution_stages` (ej. `active_hands_on: true/false`, `parallelizable_with: ["BROW", "LASH"]`) directamente del manifest/servicio.
4. El **Frontend (`EXPERIENCE ENGINE`)** lee el bloque `ui_descriptors` del manifest para renderizar selectores especializados (selector de forma/largo de uña y paleta HEX en Nail; mapa de curvaturas C/CC/D y longitudes 8–14mm en Lash; ficha cosmética controlada en Skin) sin escribir pantallas monolíticas hardcodeadas para cada vertical.

---

### 7.2 Contrato y Esquema Formal de un `Vertical Manifest`

A continuación se define el contrato estructural (ejemplo resumido para `NAIL_STUDIO` y contraste normativo con `SKIN_STUDIO`):

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "manifest_id": "vertical.nail_studio",
  "vertical_code": "NAIL",
  "version": "1.2.0",
  "status": "ACTIVE",
  "regulatory_profile": {
    "ciiu_allowed": ["9602"],
    "requires_blocking_disclaimer": false,
    "clinical_fields_forbidden": true,
    "dlp_policy_pack": "standard_cosmetic_no_health",
    "ai_consent_level": "SENSITIVE_HAND_MEDIA"
  },
  "capabilities_catalog": [
    "NAIL_BASIC_MANICURE",
    "NAIL_SEMIPERMANENT",
    "NAIL_SCULPTED_ACRYLIC_POLYGEL",
    "NAIL_ART_ADVANCED",
    "NAIL_SPA_PEDICURE"
  ],
  "resource_types_required": [
    { "code": "MANI_TABLE", "label_es": "Mesa de Manicure", "exclusive_per_client": true },
    { "code": "PEDI_SPA_CHAIR", "label_es": "Silla Spa Pedicure", "exclusive_per_client": true },
    { "code": "UV_LED_LAMP", "label_es": "Lámpara UV/LED", "exclusive_per_client": false, "max_concurrent_uses": 1 }
  ],
  "execution_rules": {
    "supports_stages": true,
    "default_parallel_compatibility": {
      "can_run_during_gap_of": ["HAIR_PROCESSING_COLOR"],
      "can_parallelize_with_different_pro": ["BROW", "LASH"],
      "self_parallel_pairs": [["NAIL_BASIC_MANICURE", "NAIL_SPA_PEDICURE"]]
    },
    "buffer_minutes_default": 10
  },
  "service_attribute_schema": {
    "type": "object",
    "additionalProperties": false,
    "properties": {
      "technique": { "type": "string", "enum": ["tradicional", "semipermanente", "soft_gel", "acrilico", "polygel", "dipping"] },
      "nail_shape": { "type": "string", "enum": ["cuadrada", "almendra", "coffin", "stiletto", "oval", "natural"] },
      "length_level": { "type": "integer", "minimum": 0, "maximum": 5 },
      "art_tier": { "type": "string", "enum": ["liso", "frances_minimal", "medio", "3d_complejo"] },
      "color_catalog_required": { "type": "boolean" },
      "removal_addon_minutes": { "type": "integer", "minimum": 0, "maximum": 60 }
    },
    "required": ["technique", "art_tier", "color_catalog_required"]
  },
  "pricing_and_deposit_rules": {
    "currency": "COP",
    "supports_length_surcharge": true,
    "supports_consumable_deduction_on_commission": true,
    "recommended_deposit_trigger": { "min_price_cop": 100000, "min_duration_min": 90, "default_pct": 30 }
  },
  "crm_lifecycle_priors": {
    "default_rebook_days": 18,
    "min_rebook_days": 14,
    "max_rebook_days": 25,
    "top_cross_sell_verticals": ["BROW", "LASH"]
  },
  "ai_capabilities_linked": ["AI_NAIL_DESIGNER", "AI_BEAUTY_ADVISOR"],
  "ui_descriptors": {
    "booking_flow_widgets": [
      { "widget": "NailShapeLengthPicker", "bind_field": "service_attributes.nail_shape", "step": 1 },
      { "widget": "ColorSwatchLabPicker", "bind_field": "selected_swatch_id", "step": 2 },
      { "widget": "AiTryOnLauncher", "capability": "AI_NAIL_DESIGNER", "optional_non_blocking": true }
    ],
    "pro_session_card_fields": ["technique", "nail_shape", "length_level", "selected_swatch_hex", "ai_reference_sas_url"]
  }
}
```

**Guardrail Obligatorio en Manifest de `SKIN_STUDIO` (Cumplimiento VETO-06):**
El manifest `vertical.skin_studio` incluye configuración coercitiva no sobreescribible por el Tenant:
- `regulatory_profile.requires_blocking_disclaimer = true` (exige aceptación legal expresa en el flujo de activación declarando que no es Historia Clínica Electrónica bajo Res. 1995/1999 ni habilitación REPS Res. 3100/2019).
- `service_attribute_schema.additionalProperties = false` con taxonomía cerrada de técnicas no invasivas (`limpieza_superficial`, `hidratacion`, `mascarilla_cosmetica`, `exfoliacion_suave`, `masaje_relajante`).
- `client_vertical_profile_schema` prohíbe campos de texto libre ilimitado; restringe a enums cosméticos (`skin_type_perceived`, `cosmetic_sensitivity`, `home_routine_preference`) y un campo `cosmetic_preference_note` (`maxLength: 300`) sometido obligatoriamente al **filtro DLP clínico** (`botox`, `toxina`, `hialuronico`, `inyectable`, `diagnostico`, `receta`, `cie-10`, `mesoterapia`, `hilos`, `laser ablativo` → bloqueo `HTTP 422` RFC 9457).

---

### 7.3 Ciclo de Vida de Activación y Versionado

1. **Publicación Global (`verticals.vertical_manifests`):** Solo el Superadministrador (o despliegue controlado) registra una nueva versión `semver` del manifest. Las versiones activas son **inmutables** (`status: ACTIVE | DEPRECATED`); cualquier cambio estructural crea una nueva versión `1.3.0`.
2. **Activación por Empresa / Sucursal (`verticals.vertical_activations`):** Un Tenant activa una vertical (validado contra su plan SaaS en `finance_saas` y superando el *onboarding compliance gate* si `requires_blocking_disclaimer = true`). Puede habilitarse a nivel empresa o restringirse por `branch_id` (ej. Sede Norte tiene `NAIL + BROW`; Sede Centro tiene `NAIL + BROW + HAIR`).
3. **Desactivación Segura:** Desactivar una vertical impide nuevas reservas y oculta sus rutas en el portal público (`HTTP 403` si se intenta invocar), pero **preserva intactos** los historiales de citas, comisiones y pagos previos.

---

### 7.4 Operación Simultánea Multiempresa y Multivertical (Mismo Código y BD)

| Empresa | Verticales Activas (`vertical_activations`) | Experiencia Renderizada (`EXPERIENCE ENGINE`) | Comportamiento del Núcleo (`BEAUTY CORE`) sobre el Mismo Código y BD |
|---|---|---|---|
| **Empresa A** *(Studio Uñas Chicó)* | `NAIL` (1 sede, 4 estaciones `MANI_TABLE`, 2 `PEDI_SPA_CHAIR`) | Portal muestra solo Uñas + `NailShapeLengthPicker` + `AI Nail Designer`. Endpoints de Hair/Skin devuelven `403`. | Agenda asigna mesa/silla y profesional con skill `NAIL_SCULPTED_*`; anticipos Bre-B Wompi en sets largos; ciclo recordatorio día 18. |
| **Empresa B** *(Atelier Cabello & Cejas Poblado)* | `HAIR` + `BROW` (2 sedes) | Portal muestra Cabello y Cejas + `HairColorLabPicker` + `BrowArchMapper` + `AI Hair Color` + `AI Brow Designer`. | Reserva combinada *Balayage + Diseño de Cejas*: el motor detecta que durante la etapa `PROCESSING_GAP` de 45 min del tinte (sin mano de obra activa), el cliente puede pasar con una *brow artist* en paralelo si tiene `BROW_CHAIR` libre, ahorrando 45 min de estadía. |
| **Empresa C** *(Beauty House Integral)* | `NAIL` + `LASH` + `BROW` + `HAIR` (3 sedes, profesionales multi-habilidad) | Portal completo con filtros por sede y especialidad; perfil unificado de clienta mostrando historial cruzado de 4 verticales. | Misma instancia de código y PostgreSQL RLS: una clienta agenda **Corte + Color + Cejas + Semipermanente**; el motor arma un DAG de etapas secuenciales y paralelas respetando descansos, sucursal elegida, habilidades de cada profesional (ej. Sofía tiene `NAIL` + `BROW`, Mateo solo `HAIR`), genera un único checkout Wompi/Bre-B consolidado y liquida comisiones independientes por ítem descontando insumos de tinte/acrílico. |

---

## Sección 8 — Arquitectura Multiempresa, Multisucursal y Multivertical

### 8.1 Jerarquía Canónica de Entidades

```
Platform (BEAUTY INTELLIGENCE — Control Plane SaaS)
 └── Tenant / Company (Empresa cliente: NIT, DPA firmado, Plan SaaS, Llaves Wompi/Meta cifradas)
      ├── VerticalActivations (NAIL, BROW, HAIR, LASH, SKIN, BARBER por empresa/sucursal)
      ├── Client (Perfil UNIFICADO por empresa; historial multi-sucursal y multi-vertical)
      └── Branch (Sucursal física: dirección, geocodificación cacheada, horario, festivos CO)
           ├── Station / Resource (Recurso físico tipado: Silla Corte, Mesa Mani, Cabina Facial, Equipo)
           └── Professional (Multi-sucursal vía BranchAssignment + Multi-habilidad vía ProfessionalSkill)
```

**Decisiones clave de modelado jerárquico:**
- **Cliente único por Tenant (`crm_growth.clients`):** Si Laura se atiende uñas en Sede Chapinero y luego cabello en Sede Usaquén de la **Empresa C**, es un **único `client_id`** bajo el `tenant_id` de Empresa C, preservando historial unificado, saldo a favor, puntos de fidelidad y consentimientos granulares. **Inversamente (Aislamiento estricto):** si la misma persona natural agenda en Empresa A y Empresa C, existen dos registros `client_id` completamente aislados en distintos `tenant_id` (una sesión OTP de Empresa A jamás es válida en Empresa C — `D04 TH-12`).
- **Profesional multi-sucursal y multi-habilidad:** Un profesional pertenece a un `tenant_id`, se vincula a una o varias sucursales (`professional_branch_assignments` con horarios propios por sede para evitar teletransportación imposible entre sedes el mismo día) y posee múltiples habilidades certificadas (`professional_skills` con nivel, multiplicador de velocidad opcional y regla de comisión específica).

---

### 8.2 Aislamiento Estricto en PostgreSQL (`FORCE RLS` + PgBouncer + Silo-Ready)

En cumplimiento taxativo de **VETO-01** y **VETO-02**:

1. **Roles Segregados de Base de Datos:**
   - `beauty_migrator`: propietario DDL, usado **exclusivamente** en el paso de migración Alembic del pipeline CI/CD (jamás en runtime de la aplicación).
   - `beauty_app_rw`: usuario exclusivo de API y Workers (`NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOINHERIT`). Posee `SELECT, INSERT, UPDATE` en tablas operativas y **solo `INSERT, SELECT` en `audit_compliance`** (**cero `GRANT DELETE` físico** en tablas de negocio — borrado lógico vía `deleted_at` y anonimización ARCO delegada exclusivamente a función `SECURITY DEFINER` `beauty_anonymizer` auditada).
2. **Políticas Fail-Closed en 100% de Tablas Multi-Tenant:**
   Toda tabla operativa incluye `tenant_id UUID NOT NULL` con `ENABLE ROW LEVEL SECURITY` y **`FORCE ROW LEVEL SECURITY`**:
   ```sql
   USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
   WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
   ```
   Si el contexto no se inyectó en la transacción, `NULLIF` devuelve `NULL` y PostgreSQL retorna `0` filas y rechaza cualquier escritura (*fail-closed*).
3. **Compatibilidad Obligatoria con PgBouncer (Transaction Mode):**
   **Prohibido** ejecutar `SET app.tenant_id = ...` (sesión). Toda unidad de trabajo (`AtomicUnitOfWork`) abre transacción explícita y ejecuta como primera sentencia:
   ```sql
   SELECT set_config('app.tenant_id', :tenant_id, true);
   SELECT set_config('app.actor_id', :actor_id, true);
   ```
   El tercer parámetro `true` equivale a `SET LOCAL`, garantizando la limpieza automática de la variable al `COMMIT` o `ROLLBACK` antes de devolver la conexión al pool de PgBouncer.
4. **Origen Criptográfico del `tenant_id`:**
   - En rutas autenticadas: extraído **exclusivamente** del JWT OIDC verificado (nunca de headers manipulables, body o query params).
   - En rutas del portal público anónimo: resuelto en tabla global de enrutamiento (`core_iam.tenant_domains` por `slug` o dominio verificado) usando una conexión de lectura acotada únicamente a esa vista pública de resolución.
   - En webhooks externos: resuelto por `phone_number_id` (Meta) o `webhook_endpoint_token` opaco (Wompi) **después** de verificar firma HMAC/SHA-256 sobre *raw body* (**VETO-09**).
5. **Router Preparado para Silo Enterprise Futuro (`TenantConnectionRouter`):**
   Aunque el 95%+ de tenants en MVP y Escala opera en el clúster compartido (`Pool RLS`), la fábrica de sesiones (`TenantConnectionRouter`) consulta un mapa en memoria/Redis `(tenant_id -> pool_dsn_key)` (`default_pool` vs. `silo_enterprise_{x}`), permitiendo migrar cadenas corporativas de >30 sedes a un servidor PostgreSQL Flexible dedicado sin cambiar una sola línea de casos de uso ni repositorios.

---

### 8.3 Aislamiento en Caché, Storage, Colas y Vectores

| Recurso Compartido | Mecanismo Obligatorio de Partición por `tenant_id` | Control Anti-Fuga / Veto |
|---|---|---|
| **Redis 7 (Caché / Rate Limit / Credit Holds)** | Namespace rígido encapsulado en `TenantRedisClient`: toda clave se construye internamente como `bi:{env}:t:{tenant_id}:{domain}:{key}`. Prohibido pasar claves crudas desde servicios de negocio. | Kill-switch `CACHE_TTL_S=0` (**ADR-13**) desactiva caché de lectura en incidentes sin redeploy. |
| **PostgreSQL `pgvector` (Hybrid RAG / Semantic Cache)** | Columna `tenant_id UUID NOT NULL` + **índice parcial / compuesto + `FORCE ROW LEVEL SECURITY`**. **VETO-14:** las herramientas RAG no aceptan `tenant_id` como argumento del LLM; lo toman de la sesión transaccional RLS. | Test adversarial en `verificar.py` verifica 0 chunks devueltos de Tenant B bajo consulta de Tenant A. |
| **Azure Blob Storage** | Contenedor `beauty-private-tryon` privado (`PublicAccess: None`), cifrado SSE-CMK, rutas `{tenant_id}/{session_id}/{uuid}.webp`, acceso únicamente por SAS Token efímero (`<= 10 min`) generado tras validación ABAC, Lifecycle Auto-Delete `<= 24 h` (**VETO-05**). | Ningún endpoint retorna URLs permanentes de `private-tryon` ni lista prefijos entre tenants. |
| **Outbox & Azure Service Bus** | Todo `CloudEvent 1.0` porta atributo de extensión `tenantid` y `correlationid`; el worker consumidor abre su propia `AtomicUnitOfWork` inyectando `set_config('app.tenant_id', event.tenantid, true)` antes de tocar BD. | Colas dedicadas separan tráfico crítico transaccional (`q.payments.critical`, `q.wa.tx`) de masivo (`q.wa.marketing`) para evitar *Noisy Neighbor*. |

---

### 8.4 Zero Trust, IAM y Protocolo *Break-Glass* de Superadministrador

En cumplimiento de **VETO-10, VETO-11, VETO-12**:
- **Planos de Identidad Separados:** `Superadmin` autentica vía **Microsoft Entra ID (Workforce)** con MFA FIDO2/Passkey; `Owner / Manager / Professional / Client` autentican vía **OAuth 2.1 + Authorization Code + PKCE (`S256`)** (algoritmo asimétrico `EdDSA`/`RS256` vía JWKS; prohibidos Implicit, ROPC y tokens en URL; MFA obligatorio para Superadmin y Propietario).
- **Protocolo *Break-Glass*:** Por defecto, el `tenant_id` de un Superadministrador es el `PLATFORM_SYSTEM_UUID` y **carece de acceso** a tablas con RLS de clientes/citas/ventas. Para soporte técnico:
  1. El Propietario genera en su consola un `support_access_grant` temporal (`<= 4 horas`, alcance `read_only` por defecto).
  2. El agente de soporte presenta ticket + código de autorización + **MFA step-up**, obteniendo un JWT de corta duración con claim `act` (RFC 8693) e `impersonation_grant_id`.
  3. Toda consulta queda registrada en `audit_compliance.audit_events` visible al Propietario en tiempo real, quien dispone de botón **"Revocar acceso ahora"** que invalida el grant en Redis en `< 5 s`.

---

## Sección 10 — Modelo de Datos Preliminar

### 10.1 Segregación por Schemas Lógicos de PostgreSQL

Se divide la base de datos en **8 schemas lógicos** (un cliente/contexto lógico de repositorio por schema, prohibiendo `JOIN` cruzados no autorizados):

1. `core_iam`: Empresas (`tenants`), sucursales (`branches`), usuarios/membresías, profesionales (`professionals`), asignaciones de sede, dominios públicos y grants *break-glass*.
2. `verticals`: Catálogo global de manifiestos (`vertical_manifests` — única tabla catálogo sin RLS de lectura, editable solo por plataforma), activaciones (`vertical_activations`), habilidades (`professional_skills`), definiciones de servicios (`service_definitions`) y etapas (`service_stages`).
3. `booking_ops`: Estaciones/recursos (`resource_stations`), bloqueos/horarios, citas (`appointments`), ítems por etapa/servicio (`appointment_items`), reservas de recursos y lista de espera.
4. `finance_saas`: Transacciones de pago flujo A y flujo B (`payment_transactions`), libro mayor de comisiones (`commission_ledger`), planes SaaS, suscripciones (`saas_subscriptions`) y facturas electrónicas SaaS.
5. `crm_growth`: Clientes unificados por empresa (`clients`), perfiles cosméticos estructurados por vertical, membresías/bonos de clientes y casos ARCO (`arco_requests`).
6. `ai_engine`: Ledger de créditos IA (`ai_credit_ledger`), sesiones efímeras de prueba virtual (sin embeddings biométricos persistidos), documentos RAG (`rag_documents` con `vector(1536)` + `tsvector` bajo RLS).
7. `integration_ops`: Bandeja transaccional `outbox_events` (actualizable por Relay Worker), `idempotency_keys`, `inbound_webhook_events`, configuraciones cifradas por tenant (envelope encryption AES-256-GCM con KEK en Key Vault) y estado de cumplimiento Ley 2300/RNE.
8. `audit_compliance`: Tablas estrictamente **inmutables (`INSERT/SELECT` únicamente, trigger anti-UPDATE/DELETE `42501`)**: `consent_records` (Ley 1581 / Ley 2300 / DPA) y `audit_events` (particionada mensualmente con *hash chain* SHA-256).

---

### 10.2 Diagrama Entidad-Relación Preliminar (`erDiagram`)

```mermaid
erDiagram
    TENANT ||--o{ BRANCH : "opera"
    TENANT ||--o{ VERTICAL_ACTIVATION : "habilita"
    TENANT ||--o{ PROFESSIONAL : "vincula"
    TENANT ||--o{ CLIENT : "registra"
    TENANT ||--o{ SERVICE_DEFINITION : "define"
    TENANT ||--o{ AI_CREDIT_LEDGER : "contabiliza"
    TENANT ||--o{ CONSENT_RECORD : "custodia"
    TENANT ||--o{ AUDIT_EVENT : "traza"
    TENANT ||--o{ OUTBOX_EVENT : "emite"

    BRANCH ||--o{ RESOURCE_STATION : "contiene"
    BRANCH ||--o{ APPOINTMENT : "atiende"
    BRANCH ||--o{ VERTICAL_ACTIVATION : "activa_opcional"

    PROFESSIONAL ||--o{ PROFESSIONAL_SKILL : "posee"
    PROFESSIONAL ||--o{ APPOINTMENT_ITEM : "ejecuta"
    PROFESSIONAL ||--o{ COMMISSION_LEDGER : "devenga"

    SERVICE_DEFINITION ||--o{ SERVICE_STAGE : "se_divide_en"
    SERVICE_DEFINITION ||--o{ APPOINTMENT_ITEM : "instancia"

    CLIENT ||--o{ APPOINTMENT : "reserva"
    CLIENT ||--o{ CONSENT_RECORD : "otorga"
    CLIENT ||--o{ PAYMENT_TRANSACTION : "paga"

    APPOINTMENT ||--|{ APPOINTMENT_ITEM : "compuesta_por"
    APPOINTMENT ||--o{ PAYMENT_TRANSACTION : "respaldada_por"
    APPOINTMENT_ITEM ||--o| COMMISSION_LEDGER : "genera"
    APPOINTMENT_ITEM }o--o| RESOURCE_STATION : "ocupa"

    TENANT {
        uuid id PK
        varchar slug UK
        varchar legal_name
        varchar nit
        varchar plan_code
        varchar status
        timestamptz dpa_signed_at
        timestamptz created_at
        timestamptz deleted_at
    }

    BRANCH {
        uuid id PK
        uuid tenant_id FK
        varchar name
        varchar city_code
        varchar address
        varchar timezone
        boolean is_active
        timestamptz deleted_at
    }

    VERTICAL_ACTIVATION {
        uuid id PK
        uuid tenant_id FK
        uuid branch_id FK
        varchar vertical_code
        varchar manifest_version
        boolean disclaimer_accepted
        varchar status
        timestamptz activated_at
    }

    RESOURCE_STATION {
        uuid id PK
        uuid tenant_id FK
        uuid branch_id FK
        varchar resource_type_code
        varchar name
        integer capacity
        boolean is_active
        timestamptz deleted_at
    }

    PROFESSIONAL {
        uuid id PK
        uuid tenant_id FK
        uuid user_id FK
        varchar display_name
        varchar compensation_model
        boolean is_active
        integer version
        timestamptz deleted_at
    }

    PROFESSIONAL_SKILL {
        uuid id PK
        uuid tenant_id FK
        uuid professional_id FK
        varchar vertical_code
        varchar capability_code
        smallint proficiency_level
        numeric_5_2 duration_factor
    }

    SERVICE_DEFINITION {
        uuid id PK
        uuid tenant_id FK
        varchar vertical_code
        varchar manifest_version
        varchar name
        numeric_19_4 base_price_cop
        integer total_duration_min
        jsonb attributes_validated
        boolean requires_deposit
        integer version
        timestamptz deleted_at
    }

    SERVICE_STAGE {
        uuid id PK
        uuid tenant_id FK
        uuid service_id FK
        smallint stage_order
        varchar stage_type
        integer duration_min
        boolean requires_pro_active
        varchar required_resource_type
        boolean parallelizable_in_gap
    }

    CLIENT {
        uuid id PK
        uuid tenant_id FK
        varchar full_name
        varchar phone_e164
        varchar email
        integer no_show_count
        boolean marketing_opt_in
        boolean arco_claim_pending
        timestamptz deleted_at
        timestamptz anonymized_at
    }

    APPOINTMENT {
        uuid id PK
        uuid tenant_id FK
        uuid branch_id FK
        uuid client_id FK
        varchar status
        timestamptz starts_at
        timestamptz ends_at
        numeric_19_4 total_cop
        numeric_19_4 deposit_required_cop
        timestamptz hold_expires_at
        integer version
        timestamptz deleted_at
    }

    APPOINTMENT_ITEM {
        uuid id PK
        uuid tenant_id FK
        uuid appointment_id FK
        uuid service_id FK
        uuid professional_id FK
        uuid resource_station_id FK
        smallint stage_order
        tstzrange slot_range
        numeric_19_4 price_cop
        varchar status
    }

    PAYMENT_TRANSACTION {
        uuid id PK
        uuid tenant_id FK
        uuid appointment_id FK
        uuid client_id FK
        varchar flow_type
        varchar provider
        varchar external_tx_id UK
        numeric_19_4 gross_amount_cop
        numeric_19_4 gateway_fee_cop
        numeric_19_4 net_expected_cop
        varchar status
        integer version
    }

    COMMISSION_LEDGER {
        uuid id PK
        uuid tenant_id FK
        uuid professional_id FK
        uuid appointment_item_id FK
        numeric_19_4 base_cop
        numeric_19_4 consumable_deduction_cop
        numeric_19_4 commission_cop
        varchar settlement_status
        timestamptz settled_at
    }

    CONSENT_RECORD {
        uuid id PK
        uuid tenant_id FK
        uuid client_id FK
        varchar purpose_code
        varchar policy_version
        char_64 policy_text_hash
        boolean granted
        varchar channel
        timestamptz granted_at
        timestamptz revoked_at
    }

    AI_CREDIT_LEDGER {
        uuid id PK
        uuid tenant_id FK
        varchar entry_type
        numeric_10_2 credits_delta
        numeric_12_6 cost_usd
        numeric_19_4 cost_cop
        varchar capability_code
        varchar correlation_id
        timestamptz created_at
    }

    OUTBOX_EVENT {
        uuid id PK
        uuid tenant_id FK
        varchar aggregate_type
        uuid aggregate_id
        varchar event_type
        jsonb cloudevent_payload
        varchar traceparent
        timestamptz created_at
        timestamptz processed_at
        integer retry_count
    }

    AUDIT_EVENT {
        uuid id PK
        uuid tenant_id FK
        timestamptz occurred_at
        varchar actor_type
        uuid actor_id
        varchar action
        varchar resource_type
        uuid resource_id
        varchar outcome
        char_64 prev_hash
        char_64 event_hash
    }
```

---

### 10.3 Diccionario de Tablas Núcleo y Convenciones Técnicas Obligatorias

**Convenciones transversales no negociables en PostgreSQL 17:**
1. **Identificadores Primarios (`UUIDv7`):** Todas las PKs usan **UUIDv7** (ordenables cronológicamente para evitar fragmentación de índices B-Tree, sin ser enumerables secuencialmente).
2. **Precisión Monetaria (`NUMERIC(19,4)`):** Cero `FLOAT`/`DOUBLE` para dinero. Todo monto en pesos colombianos (`COP`) o dólares (`USD`) usa `NUMERIC(19,4)` (en `ai_credit_ledger.cost_usd`, `NUMERIC(12,6)` para micro-costos por token/inferencia).
3. **Tiempo y Zona Horaria (`TIMESTAMPTZ`):** Todas las fechas se almacenan en UTC (`TIMESTAMPTZ`) y se proyectan/validan contra `America/Bogota` (para reglas de negocio y ventanas de Ley 2300/festivos colombianos).
4. **Borrado Lógico y Retención (`deleted_at`):** Ninguna tabla operativa permite `DELETE` desde `beauty_app_rw`. Todas las entidades mutables usan `deleted_at TIMESTAMPTZ NULL`, `is_active BOOLEAN` y `status`.
5. **Bloqueo Optimista (`version INT NOT NULL DEFAULT 1`):** En `appointments`, `professionals`, `service_definitions`, `payment_transactions`. Todo `UPDATE` exige `WHERE id = :id AND version = :expected_version`; `rowcount == 0` dispara `HTTP 409 Conflict` (RFC 9457).
6. **Constraint Anti-Doble-Reserva (`EXCLUDE USING gist`):** En `booking_ops.appointment_items` (con extensión `btree_gist`), se garantiza físicamente en base de datos que dos ítems activos (`status NOT IN ('CANCELLED', 'EXPIRED')`) no puedan traslapar el mismo `professional_id` ni el mismo `resource_station_id` dentro del mismo `tenant_id` (`TH-09` de `D04`):
   ```sql
   -- Prevención física de race conditions en PostgreSQL (requiere EXTENSION btree_gist)
   ALTER TABLE booking_ops.appointment_items
     ADD CONSTRAINT ex_no_overlap_pro
     EXCLUDE USING gist (
       tenant_id WITH =,
       professional_id WITH =,
       slot_range WITH &&
     ) WHERE (status IN ('HOLD_PENDING_PAYMENT', 'CONFIRMED', 'IN_PROGRESS') AND deleted_at IS NULL);

   ALTER TABLE booking_ops.appointment_items
     ADD CONSTRAINT ex_no_overlap_station
     EXCLUDE USING gist (
       tenant_id WITH =,
       resource_station_id WITH =,
       slot_range WITH &&
     ) WHERE (resource_station_id IS NOT NULL AND status IN ('HOLD_PENDING_PAYMENT', 'CONFIRMED', 'IN_PROGRESS') AND deleted_at IS NULL);
   ```

| Schema.Tabla | Clave / Índices Críticos | Propósito y Notas de Cumplimiento |
|---|---|---|
| `core_iam.tenants` | PK `id`; UK `slug`; idx `status` | Raíz del multi-tenancy; registra aceptación de DPA (`dpa_signed_at`, hash documento). |
| `core_iam.branches` | PK `id`; idx `(tenant_id, is_active)` | Sucursales físicas; almacena coordenadas geocodificadas cacheadas (regla anti-sobrecosto Maps `D03`). |
| `verticals.vertical_activations` | PK `id`; UK `(tenant_id, COALESCE(branch_id, '000...'), vertical_code)` | Habilita verticales por empresa/sede apuntando a `manifest_version` específica; guarda aceptación bloqueante de disclaimer (`SKIN`). |
| `booking_ops.resource_stations` | PK `id`; idx `(tenant_id, branch_id, resource_type_code)` | Mesas, sillas, cabinas y equipos compartidos con capacidad configurable. |
| `core_iam.professionals` | PK `id`; idx `(tenant_id, user_id)` | Perfil profesional; `compensation_model` (`FIXED`, `COMMISSION_NET`, `CHAIR_RENT`, `HYBRID`). |
| `verticals.professional_skills` | PK `id`; UK `(tenant_id, professional_id, capability_code)` | Matriz multi-habilidad que vincula al profesional con capacidades de múltiples verticales. |
| `verticals.service_definitions` | PK `id`; idx `(tenant_id, vertical_code)`; GIN `attributes_validated` | Definición del servicio en COP (`Ley 1480 Art. 26`); `attributes_validated` validado por JSON Schema del manifest. |
| `verticals.service_stages` | PK `id`; UK `(tenant_id, service_id, stage_order)` | Descompone un servicio en etapas (ej. Aplicación tinte → *Processing gap* sin profesional → Lavado/Secado). |
| `crm_growth.clients` | PK `id`; UK `(tenant_id, phone_e164)` parcial `WHERE deleted_at IS NULL` | Cliente unificado por empresa; incluye `arco_claim_pending` (*"RECLAMO EN TRÁMITE"* Ley 1581 Art. 18f) y `anonymized_at`. |
| `booking_ops.appointments` | PK `id`; idx `(tenant_id, branch_id, starts_at)`; idx `hold_expires_at` | Cabecera de reserva (simple o combinada); gestiona expiración de holds sin pago de anticipo. |
| `booking_ops.appointment_items` | PK `id`; `EXCLUDE USING gist` por profesional y estación | Granularidad de ejecución por etapa/servicio; soporta servicios paralelos y secuenciales sin colisión física. |
| `finance_saas.payment_transactions` | PK `id`; UK `(tenant_id, provider, external_tx_id)` | Soporta Flujo A (BYO salón) y Flujo B (SaaS); desglosa bruto, comisión pasarela y neto esperado; cero PAN/CVV (**VETO-08**). |
| `finance_saas.commission_ledger` | PK `id`; idx `(tenant_id, professional_id, settlement_status)` | Liquidación transparente por ítem: descuenta `consumable_deduction_cop` antes de aplicar porcentaje/arriendo. |
| `audit_compliance.consent_records` | PK `id`; idx `(tenant_id, client_id, purpose_code)` | Inmutable (*append-only*); prueba legal de consentimiento granular (base, biometría IA facultativa, portafolio, marketing WA, tx int.). |
| `ai_engine.ai_credit_ledger` | PK `id`; idx `(tenant_id, created_at)` | Doble entrada (`HOLD`, `COMMIT`, `ROLLBACK`, `TOPUP`, `PLAN_GRANT`) con costo real USD/COP por operación. |
| `integration_ops.outbox_events` | PK `id`; idx parcial `(created_at) WHERE processed_at IS NULL` | Transactional Outbox en formato CloudEvents 1.0 + `traceparent` W3C; drenado con `FOR UPDATE SKIP LOCKED`. |
| `audit_compliance.audit_events` | PK `(id, occurred_at)` particionada mensual; trigger anti-UDP/DEL | Log inmutable con encadenamiento `SHA-256` (`prev_hash` → `event_hash`), redactado de PII y replicado a Azure WORM. |

---

## ADRs Irrevocables (ADR-01 a ADR-14) y Alineación con Vetos D04

| ADR | Decisión Irrevocable | Alternativa Descartada | Criterio de Verificación Mecánica (`verificar.py`) | Vetos D04 Cubiertos |
|---|---|---|---|---|
| **ADR-01** | **Monolito Modular Hexagonal en Python 3.12 + FastAPI** (Core + Vertical Engine) + Servicio/Workers AI desacoplados | Microservicios desde día 1 o doble runtime NestJS + FastAPI | `test_boundaries.py`: 0 imports de infraestructura en `domain/` y 0 imports cruzados fuera de `contract/`. | — |
| **ADR-02** | **PostgreSQL 17 `FORCE ROW LEVEL SECURITY` + `SET LOCAL` (`set_config(..., true)`)** compatible con PgBouncer Transaction Mode | Schema por tenant, BD por tenant o filtros solo en ORM | `SEC-MVP-01/02/03`: 100% tablas multi-tenant con `relforcerowsecurity=true`, `beauty_app_rw` sin `BYPASSRLS`/`DELETE`, 50 TX concurrentes sin fuga. | **VETO-01, VETO-02, VETO-13** |
| **ADR-03** | **Transactional Outbox (CloudEvents 1.0) + Azure Service Bus / DLQ** | Publicación dual directa al broker o uso de n8n como backend | `AtomicUnitOfWork` unit/integration tests: rollback de negocio revierte también el `outbox_event`; 0 dual-writes. | **VETO-09** |
| **ADR-04** | **Borrado Lógico (`deleted_at`) y Anonimización ARCO** (`SECURITY DEFINER` auditada) | `GRANT DELETE` físico para la app | `SEC-MVP-02`: `0` permisos `DELETE` en `role_table_grants` para `beauty_app_rw`. | **VETO-02** |
| **ADR-05** | **Módulos Críticos Determinísticos sin LLM** (Precios, Agenda GIST, Comisiones, Capa Semántica BI, DLP Skin Studio, Ley 2300) | Text-to-SQL libre o LLM calculando totales/disponibilidad | `SEC-MVP-08/13`: 0% desviación numérica en Business Director; bloqueo `422` en términos clínicos Skin Studio. | **VETO-06, VETO-07, VETO-14** |
| **ADR-06** | **Vertical Manifest Plugin Engine** con validación `JSON Schema Draft 2020-12` antes de persistir en `JSONB` | Columnas hardcodeadas por vertical o `JSONB` sin esquema | Tests contractuales activando Nail, Brow, Lash, Hair y Skin sobre el mismo código y BD; rechazo de payloads inválidos. | **VETO-06** |
| **ADR-07** | **Consistencia Fuerte ACID + `EXCLUDE USING gist`** para holds de reserva (`30 min`) + bloqueo optimista `version` | Consistencia eventual por eventos para asignación de slots | Test de concurrencia paralela: 20 reservas simultáneas al mismo slot/profesional/estación producen exactamente 1 éxito y 19 `409 Conflict`. | — |
| **ADR-08** | **Zero PAN/CVV (PCI DSS v4.0.1 SAQ A Pure Redirect)** + **BYO Gateway (Wompi/Bre-B)** para flujo A | Agregador recaudando fondos de salones o formularios de tarjeta propios | `SEC-MVP-14`: 0 campos PAN/CVV en esquemas Pydantic/SQL; validación HMAC webhook `compare_digest` sobre raw body. | **VETO-08, VETO-09** |
| **ADR-09** | **Meta Cloud API Directa (Tech Provider + Embedded Signup + Coexistence)** con `Compliance Gate` Ley 2300/RNE | Número único compartido o BSP con markup (`Twilio`) | `SEC-MVP-07`: bloqueo mecánico de envíos promo fuera de ventana Colombia, festivos, sin opt-in o en lista RNE. | **VETO-07, VETO-09** |
| **ADR-10** | **AI Privacy Gateway (ZDR `ContentLogging: false`, EXIF Strip, On-Device First, TTL `<= 24h`)** + `pgvector` bajo RLS | APIs free-tier sin ZDR, persistencia de landmarks o Qdrant sin RLS | `SEC-MVP-04/05/06/13`: reserva sin IA permitida (`201`); JPEG almacenado con 0 tags EXIF; `pgvector` bloquea consulta cross-tenant. | **VETO-03, VETO-04, VETO-05, VETO-14** |
| **ADR-11** | **OAuth 2.1 + PKCE (`S256`) + Break-Glass JIT (`<= 4h`) + Auditoría WORM Hash-Chain** | Implicit/ROPC, HS256 compartido o acceso silencioso Superadmin | `SEC-MVP-10/11/12`: rechazo sin PKCE/MFA, trigger `42501` en `UPDATE/DELETE audit_events`, revocación break-glass `< 5s`. | **VETO-10, VETO-11, VETO-12** |
| **ADR-12** | **Contenedores OCI Rootless (`UID 1001`) + Azure Key Vault Workload Identity + Rampa Container Apps → AKS** | Clúster AKS sobredimensionado con GPU fija 24/7 en MVP | Checkov/Trivy sobre Terraform/Dockerfiles, `gitleaks` verde, `readOnlyRootFilesystem`, puertos internos en red privada. | **VETO-12, VETO-13** |
| **ADR-13** | **Cache Redis Partitionada por Tenant + Kill-Switch (`CACHE_TTL_S=0`)** | Claves globales sin prefijo `tenant_id` o caché sin bypass | Tests verificando degradación limpia a BD al setear `CACHE_TTL_S=0` y cero colisiones entre `tenant_id`. | **VETO-01** |
| **ADR-14** | **Contract-First (`OpenAPI 3.1` + `Pydantic v2` + `openapi-typescript`) + BD Real en CI (`Testcontainers`)** | Mocks de base de datos en integración o contratos manuales | `verificar.py` falla el build si el esquema OpenAPI exportado difiere del cliente generado o si `test_tenant_isolation.py` falla. | **VETO-13** |

---

## Debate Crítico (Protocolo Secc. 16) — Cuestionamientos Arquitectónicos

En estricto ejercicio del Protocolo de Debate sin complacencia, este Director cuestiona y resuelve **5 tensiones críticas** detectadas entre el Brief v2.0, las plantillas de referencia y los dictámenes de Oleada 1:

### 1. Cuestionamiento al Stack Dual (`NestJS + FastAPI`) vs. `FastAPI Unificado` en el Backend
- **Riesgo detectado:** El stack genérico de referencia en `crear-proyecto` propone `NestJS (TS) + Prisma` para el backend Core y `FastAPI (Python)` para IA. En **BEAUTY INTELLIGENCE**, tanto `CAPA 3` (LangGraph, Pydantic, LiteLLM, LightGBM) como la optimización de agenda combinada paralela/secuencial (`OR-Tools`/`scipy` en `CAPA 1`) requieren cómputo científico y modelado tipado en Python. Mantener dos runtimes backend distintos en un equipo inicial obliga a duplicar esquemas DTO, middlewares de `SET LOCAL app.tenant_id`, lógica de `Outbox` y librerías de RFC 9457, elevando el riesgo de desalineación y bugs de RLS.
- **Propuesta superior (`ADR-01`):** Consolidar todo el backend (Core Modular + AI Service + Workers) en **Python 3.12 + FastAPI + SQLAlchemy 2.0 + Pydantic v2**, dejando **TypeScript exclusivamente en Next.js 16 (`apps/web`)** sincronizado mecánicamente vía `openapi-typescript`. *(Si el Gerente dispone de un equipo senior 100% TypeScript, puede mantenerse NestJS en Core, asumiendo explícitamente el costo de mantener un `Shared Contract Package` OpenAPI/JSON Schema entre NestJS y el servicio Python de IA).*

### 2. Cuestionamiento al Despliegue en `Azure AKS` desde el Día 1 vs. `Azure Container Apps (ACA)` como Rampa
- **Riesgo detectado:** Levantar Azure AKS completo en etapa de validación y piloto (0–50 salones) genera costos fijos estimados de `$450–$750 USD/mes` (`~$1.57M–$2.62M COP/mes`) en nodos, plano de control SLA, observabilidad y carga DevOps antes de validar PMF, contradiciendo la disciplina FinOps requerida para competir con WeiBook (`US$39/mes`) en Colombia.
- **Propuesta superior (`ADR-12`):** Empaquetar desde el Día 1 con estándares de producción AKS (imágenes OCI *distroless/non-root* UID 1001, `Workload Identity`, `OpenTelemetry`, puertos aislados en VNet), pero desplegar el MVP/Piloto sobre **Azure Container Apps** (mismo plano Envoy/KEDA administrado, scale-to-zero en workers no críticos, ahorro estimado de `~$300–$450 USD/mes` `[ESTIMADO]`). Al superar `~150–200` salones o requerir `Node Pool GPU Spot` propio para `Qwen-Image-Edit` (`D02`), el Terraform promociona los mismos contenedores a **Azure AKS** sin refactorizar código.

### 3. Cuestionamiento al uso de `JSONB` sin Esquema para Atributos Multiverticales
- **Riesgo detectado:** La flexibilidad de `CAPA 2` suele malinterpretarse como *"pon todo lo variable en una columna `metadata JSONB`"*. Sin gobierno estricto, eso degrada en datos corruptos en cálculos de duración/comisión, consultas lentas sin índices y permite la filtración de textos clínicos prohibidos en `SKIN STUDIO` (**VETO-06**).
- **Propuesta superior (`ADR-06`):** Modelo **Híbrido Relacional + JSONB Validado por Manifest**: precios COP, duraciones, etapas, recursos, habilidades y reglas de anticipo son **columnas relacionales tipadas** con constraints SQL; únicamente los atributos específicos de especialidad (`nail_shape`, `hair_porosity`, `lash_curl`) viven en `JSONB`, validados estrictamente contra el `JSON Schema` de su `manifest_version` en backend y con `additionalProperties: false` en `SKIN STUDIO`.

### 4. Cuestionamiento a la Consistencia Eventual del Outbox frente a Concurrencia de Reservas
- **Riesgo detectado:** Algunos diseños de arquitectura orientada a eventos procesan la asignación de agenda de forma asíncrona tras el checkout o un webhook. En un salón con 2 clientas reservando el sábado a las 10:00 a. m. vía portal web y WhatsApp simultáneamente, la consistencia eventual produce dobles reservas y pérdida de confianza inmediata.
- **Propuesta superior (`ADR-07`):** **Doble plano temporal**: la reserva del slot (`HOLD_PENDING_PAYMENT` con `hold_expires_at = now() + 30 min`) es **síncrona, ACID y protegida por constraint físico `EXCLUDE USING gist`** en PostgreSQL. El `Transactional Outbox` se usa **únicamente** para efectos secundarios post-commit (crear link Wompi, enviar mensaje WhatsApp, programar recordatorios 24h/2h, actualizar analítica).

### 5. Cuestionamiento al Desfase entre Alcance del Brief (6 Verticales + Marketing WA) y Restricciones Reales de Oleada 1 (`D01`/`D02`/`D03`/`D04`)
- **Tensión detectada:** El Brief pide MVP integral con 6 verticales y automatización comercial completa por WhatsApp, pero:
  - `D01` demuestra que lanzar comercialmente 6 verticales a la vez diluye el GTM y propone **Ola 1: Nail + Brow + Lash**;
  - `D02` recomienda diferir **AI Hair Cut** a Fase 2 por riesgo de valle inquietante y costo 2x;
  - `D04` (`DEC-SEG-06`) advierte que si el cruce contra el **RNE de la CRC** (Ley 2300) no está integrado en el MVP, las campañas promocionales masivas quedan **vetadas** (**VETO-07**).
- **Posición arquitectónica:** La arquitectura técnica de `CAPA 1` y `CAPA 2` se construye **100% multivertical desde el MVP** (con las 6 plantillas de manifest diseñadas y validadas en tests automatizados de `verificar.py` para garantizar cero acoplamiento), pero la **activación comercial en producción** habilita inicialmente las verticales aprobadas en Ola 1, mantiene el *feature flag* de `AI_HAIR_CUT` apagado hasta superar PoC 2, y bloquea por código (`Compliance Gate`) el envío de campañas `Marketing` por WhatsApp hasta que el conector/sincronizador del **RNE (CRC)** esté operativo y verificado mecánicamente.

---

## Decisiones Pendientes para Aprobación del Gerente (Previas a `SPEC.md`)

| ID | Decisión Arquitectónica Pendiente | Opciones y Recomendación de Arquitectura | Impacto |
|---|---|---|---|
| **DEC-ARQ-01** | **Unificación de Runtime Backend** | **(A) Python 3.12 + FastAPI unificado (Core + AI)** *(Recomendado)* vs. (B) NestJS (Core TS) + FastAPI (AI PY). | Velocidad de entrega, cero duplicación RLS/Outbox y unificación de `Pydantic v2` + `OpenAPI 3.1`. |
| **DEC-ARQ-02** | **Topología Cloud Inicial en Azure** | **(A) Azure Container Apps (VNet + OCI) en MVP → AKS en Escala** *(Recomendado FinOps)* vs. (B) AKS desde Día 1. | Ahorro fijo estimado `~$300–$450 USD/mes` en piloto manteniendo 100% portabilidad OCI/Terraform. |
| **DEC-ARQ-03** | **IdP para Tenants y Clientes Finales** *(con `D04 DEC-SEG-03`)* | **(A) Microsoft Entra External ID (50k MAU gratis)** *(Recomendado tras PoC de Custom Auth Extension para OTP WhatsApp)* vs. (B) Keycloak gestionado. | Cero costo IdP hasta 50k MAUs; desacoplado por estándar OIDC. |
| **DEC-ARQ-04** | **Broker de Colas en MVP** *(con `D03 DEC-INT-04`)* | **(A) Azure Service Bus Standard** *(Recomendado en prod)* vs. (B) Redis Streams/BullMQ. | DLQ y deduplicación nativa sin operar clúster adicional. |
| **DEC-ARQ-05** | **Activación de Campañas Marketing WA en MVP** *(con `D04 DEC-SEG-06`)* | **(A) MVP solo mensajes transaccionales + atención reactiva (`Service/Utility`) y bloquear Marketing hasta integrar RNE CRC** *(Recomendado)* vs. (B) Integrar RNE en el mismo MVP. | Evita bloqueo de salida del MVP por dependencia externa CRC cumpliendo **VETO-07**. |
| **DEC-ARQ-06** | **Modo de Checkout de Pagos** *(con `D04 DEC-SEG-05`)* | **(A) Pure Redirect Wompi / QR Bre-B (SAQ A puro)** *(Recomendado MVP)* vs. (B) Widget embebido (+ controles PCI 6.4.3 y 11.6.1). | Minimiza alcance y costo de auditoría PCI DSS v4.0.1 en lanzamiento. |

---
*Dictamen emitido por `Director_Backend_Architecture` en modo Solo Lectura (Fase N0). Cero archivos modificados en disco. Listo para consolidación con `D06` (Reservas), `D07` (UX/UI) y `D08` (CRM/BI), debate en Comité y formalización posterior en `SPEC.md` y `CONTRATOS/` tras aprobación del Gerente.*
