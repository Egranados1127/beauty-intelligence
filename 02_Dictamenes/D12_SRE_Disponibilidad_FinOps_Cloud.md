# DICTAMEN D12 — OBSERVABILIDAD, RESILIENCIA SRE, TOPOLOGÍA CLOUD AZURE Y FINOPS OPERATIVO

| Campo | Detalle |
|---|---|
| **Código de Dictamen** | `D12_SRE_Disponibilidad_FinOps_Cloud` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Mercado Inicial / TRM Base** | Colombia (`COP`, `America/Bogota`) — `TRM = $3.498,46 COP/USD` (`2026-11-29`) |
| **Nivel de Rigor SDD** | **N3 — Producción Crítica** (picos de alta concurrencia viernes/sábado, pagos/anticipos, datos sensibles biométricos Ley 1581, multi-tenancy RLS) |
| **Emisor** | Director de Disponibilidad, Resiliencia y SRE (`Director_SRE_Disponibilidad`) |
| **Fecha de Emisión** | 2026-11-29 |
| **Fuentes Primarias Auditadas** | `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md`, `ESTADO_ACTUAL.md`, `D02_Beauty_AI_Engine.md`, `D03_Integraciones_WhatsApp_Pagos.md`, `D04_Seguridad_Cumplimiento.md`, `D05_Arquitectura_Ecosistema_Datos.md`, `D06_Motor_Reservas_Operaciones.md`, `D07_Experiencia_Usuario_UX.md`, `D08_CRM_Crecimiento_Analitica.md` |
| **Estado del Dictamen** | 🟡 **PROPUESTA SRE & FINOPS CLOUD PARA DEBATE DE COMITÉ — MODO SOLO LECTURA (FASE N0)** *(Cero archivos creados/modificados en disco; prohibida la auto-certificación; criterios `SRE-MVP-01..08` sujetos a aprobación del Gerente, formalización en `SPEC.md` y certificación mecánica por `Director_Calidad_QA_Testing` en `verificar.py`)* |

---

## Resumen Ejecutivo & Auditoría Red-Team (Cero Complacencia)

En Colombia, la operación de **BEAUTY INTELLIGENCE** concentra entre el **55% y el 70% de su tráfico transaccional** en ventanas pico de **viernes (14:00–20:00) y sábados (07:00–19:00 `America/Bogota`)**, sobre redes 4G variables y navegadores móviles de gama media (`D07`). En ese contexto, una caída silenciosa de webhooks de Wompi/Bre-B, un agotamiento del pool de conexiones PostgreSQL por un job nocturno de `dbt` o un *cold start* en inferencia serverless destruye simultáneamente la conversión del portal cliente (`LCP < 2.0 s`), la promesa de disponibilidad de agenda (`p95 < 150 ms`) y la confianza financiera de cientos de salones.

### Diagnóstico Red-Team del Estado Actual (Fase N0 y Dictámenes `D02`–`D08`)

1. **🔴 Lo que está ROTO o sin resiliencia hoy:**
   - **Cero artefactos ejecutables de operación y verificación:** `SPEC.md`, `TAREAS.md`, `CONTRATOS/`, `verificar.py` y el lanzador oficial (`.bat` / `Dockerfile` / manifests Terraform) son **`NO EXISTE`**. No existen endpoints separados `/health` (liveness) y `/ready` (readiness verificando PostgreSQL, PgBouncer, Redis y Service Bus), ni smoke check HTTP 200 automatizado, ni chequeo `node --check` / bundle sintáctico en frontend.
   - **Contradicción de topología compute entre `D02`/`D03` y `D05`:** Mientras `D05` (`ADR-12`) propone iniciar en **Azure Container Apps (ACA)** y migrar a **Azure AKS** al superar `~150` salones, `D02` (§1.2, §4.1, §7.3) y `D03` (§7.1) asumen despliegue en **Azure AKS desde el MVP** (`bge-reranker-v2-m3` en AKS CPU, LiteLLM en AKS, Langfuse en AKS). Si no se unifica la topología OCI desde el día 1, habrá deriva de manifests e infrautilización de nodos.
   - **Incompatibilidad silenciosa de PostgreSQL Burstable con PgBouncer integrado:** En Azure Database for PostgreSQL Flexible Server, el **PgBouncer integrado (`port 6432`) NO está soportado en el tier Burstable (`B1ms`/`B2s`)**; únicamente está disponible en **General Purpose (`D2ds_v5+`)** y Memory Optimized. Si el Piloto intenta ahorrar usando Burstable sin desplegar un contenedor PgBouncer redundante aparte, incumpliría `D04 VETO-02` / `D05 ADR-02` (Transaction Mode con `SET LOCAL`) o introduciría un punto único de fallo (SPOF) en el pooler.
   - **Brecha severa de RPO/RTO entre `D04` y operación N3 real:** `D04` (§7.4) fijó objetivos mínimos de **`RPO <= 15 min`** y **`RTO <= 2 horas`**. Para un SaaS transaccional que cobra anticipos y agenda citas en vivo un sábado a las 10:00 a. m., perder 15 minutos de transacciones pagadas o quedar fuera 2 horas es operacionalmente inaceptable. Este dictamen endurece la meta a **`RPO <= 5 min`** y **`RTO <= 30 min`**.
   - **Riesgo de *cold starts* rompiendo `LCP < 2.0 s` (`D07`) y timeouts IA (`D02`):** Configurar `minReplicas = 0` (*scale-to-zero*) en ACA para `experience-web` (Next.js SSR), `api-core` o `webhook-gateway` introduce arranques fríos de `2–8 s` que violan el `p95 < 50 ms` exigido por Meta/Wompi (`D03`) y el `LCP < 2.0 s` de `D07`. Paralelamente, un *cold start* en **Modal L4** (carga de pesos SAM 2 / ArcFace: `8–20 s`) supera el timeout duro de `15 s` definido en `D02` (§5.3 `LLM10`).
   - **Subestimación del piso fijo FinOps en `D02` y `D05`:** `D05` (§5.1) estimó `~$180–$350 USD/mes` para compute MVP y `D02` (§7.3) estimó `~$180–$280 USD/mes` para pods IA compartidos, omitiendo el costo real de Front Door/WAF, PostgreSQL General Purpose + PgBouncer, Redis HA, Log Analytics y Langfuse. El piso real N3 de Azure para Piloto (20 salones) es **`$385,68 USD/mes` (`$1.349.286 COP/mes`)**.

2. **🟡 Lo que está DUPLICADO o huérfano:**
   - **Triple plano de observabilidad sin consolidación:** `D05` menciona `OpenTelemetry → Azure Monitor / Grafana + Prometheus + Langfuse + Pino/Structlog`, y `D02` añade `Langfuse self-hosted`. Desplegar Prometheus autoadministrado + Grafana + Azure Log Analytics + Langfuse Postgres duplicaría costos de almacenamiento/ingesta y carga operativa en MVP.
   - **Dualidad de broker dev vs. prod (`Redis Streams` vs. `Azure Service Bus`):** Si el entorno local/CI corre sobre `Redis Streams` mientras producción usa `Azure Service Bus` (`D05` §5.4), las pruebas de `DLQ`, `LockDuration` y `MaxDeliveryCount` pueden comportarse distinto si `verificar.py` no valida contra el emulador oficial de Service Bus o pruebas contractuales equivalentes.

3. **🚀 Las MEJORAS DE VANGUARDIA que exige este Dictamen:**
   - **Propagación integral W3C `traceparent` + PII Scrubber en OTel Collector** desde Next.js / Webhooks hasta `outbox_events`, Service Bus, LangGraph y Modal L4.
   - **Gobierno por Error Budgets Multi-Window Multi-Burn-Rate (Google SRE)** con **degradación automática** de Renders HD a **Modo On-Device (`$0`)** ante alto *burn rate* de proveedores externos.
   - **Aislamiento físico de colas (*Noisy Neighbor Bulkheads*)** y *Circuit Breakers* con *exponential backoff + full jitter* por dependencia externa.
   - **GameDays mensuales automatizados de restauración PITR**, validando en entorno efímero `FORCE RLS`, integridad `hash chain` de `audit_events` y cumplimiento real de `RTO <= 30 min`.

---

## 1. Observabilidad Unificada (CNCF OpenTelemetry + W3C Trace Context + Langfuse)

En cumplimiento estricto de los estándares **CNCF OpenTelemetry Semantic Conventions** y **W3C Trace Context**, ningún servicio de `BEAUTY INTELLIGENCE` opera con `print()` ni logs planos sin correlación. La arquitectura de telemetría unifica trazas, métricas y logs bajo un **OpenTelemetry Collector** centralizado (sidecar/deployment en ACA/AKS) que actúa como compuerta obligatoria de sanitización antes de exportar hacia **Azure Monitor (Log Analytics + Azure Managed Prometheus)**, **Azure Managed Grafana** y **Langfuse** (exclusivo para telemetría de costos y calidad LLM/IA).

### 1.1 Propagación Punta a Punta de W3C `traceparent`

Toda petición síncrona y evento asíncrono preserva el mismo `trace_id` (128 bits hex) y encadena `span_id` (64 bits hex) a través de 5 saltos críticos:

```mermaid
sequenceDiagram
    autonumber
    participant Edge as "Azure Front Door / Next.js 16"
    participant API as "FastAPI api-core (PEP)"
    participant DB as "PostgreSQL 17 (outbox_events)"
    participant SB as "Azure Service Bus (Broker)"
    participant AI as "Workers / LangGraph / Modal L4"
    participant OBS as "OTel Collector + PII Scrubber"

    Edge->>API: HTTP Request + header traceparent (00-traceid-span1-01)
    Note over Edge,API: Si es Webhook Meta/Wompi sin header, API crea Root Span webhook.ingest
    API->>DB: TX ACID: Negocio + INSERT outbox_events(traceparent='00-traceid-span2-01')
    API->>OBS: Exporta Span FastAPI + SQLAlchemy (trace_id)
    DB->>AI: OutboxRelay (SKIP LOCKED) lee traceparent
    AI->>SB: ServiceBusMessage(application_properties={'traceparent': ...})
    SB-->>AI: Consumer extrae traceparent (SpanLink + Child Span)
    AI->>AI: LangGraph -> LiteLLM (trace_id) -> Modal L4 (header traceparent)
    AI->>OBS: OTel Exporter + Langfuse OTel (sin PII cruda)
    OBS->>OBS: Redact phone, email, SAS sig, base64, tokens
```

**Contratos obligatorios de propagación por salto:**
1. **Portal Cliente / PWA (`Next.js 16` → `FastAPI`):** `Azure Front Door` preserva el header `traceparent` generado por el SDK OTel del servidor Next.js (o inicia uno en el borde si la petición entra directo a `/api/v1/*`). `tracestate` transporta `bi_tenant_hash=<hmac_8chars>` (jamás el nombre del salón ni datos del cliente).
2. **Webhooks Entrantes (`Meta WhatsApp` / `Wompi`):** Dado que Meta y Wompi no envían `traceparent` W3C, el receptor `POST /webhooks/*` de `integration_webhooks` abre el **Span raíz** (`webhook.meta.ingest` o `webhook.wompi.ingest`), inyecta `trace_id` en el `CloudEvent 1.0` y responde `HTTP 200 OK` en `< 50 ms`, retornando `X-Trace-Id` solo en respuestas internas/RFC 9457.
3. **Persistencia Transaccional (`PostgreSQL` → `outbox_events`):** Como define `D05` (§10.2), la tabla `integration_ops.outbox_events` incluye la columna `traceparent VARCHAR(128) NOT NULL`. Dentro del `AtomicUnitOfWork`, el `OutboxPublisher` serializa el contexto activo mediante `TraceContextTextMapPropagator().inject(carrier)` antes del `COMMIT`.
4. **Mensajería Asíncrona (`OutboxRelay` → `Azure Service Bus`):** El `OutboxRelay` copia `traceparent` y `tracestate` dentro de `ServiceBusMessage.application_properties`. El worker consumidor (`apps/workers` o `apps/ai-engine`) ejecuta `extract(msg.application_properties)` creando un `Span` hijo vinculado (`SpanKind.CONSUMER` + `Link` al productor) para trazabilidad continua aunque el mensaje reintente o pase por `DLQ`.
5. **Inferencia IA (`LangGraph` → `LiteLLM` → `Modal L4` / `Langfuse`):** `LiteLLM Proxy` recibe el `traceparent` por cabecera HTTP y propaga `trace_id` como `langfuse_trace_id` hacia **Langfuse** (`D02` §4.3), vinculando el consumo exacto en **USD y COP** de cada turno de agente o render GPU con la petición HTTP o webhook que lo originó. En llamadas HTTP salientes hacia **Modal L4**, `httpx` inyecta el header `traceparent` y `Modal` lo adjunta en sus spans de ejecución GPU.

### 1.2 Redacción Obligatoria de PII en Logs, Trazas y Langfuse (`Zero PII Leakage`)

En estricto cumplimiento de **Ley 1581 de 2012**, **Circular 002/2024 SIC** y **`D04` VETO-04 / VETO-05 / VETO-08 / VETO-12**, se prohíbe emitir PII o secretos en cualquier stream de observabilidad mediante **doble barrera (Aplicación + OTel Collector)**:

| Dato Sensible / Prohibido | Tratamiento Obligatorio en Logs JSON (`structlog`) | Regla en `OTel Collector` (`redaction`/`transform` processor) | Política en `Langfuse` (Observabilidad IA) |
|---|---|---|---|
| **Teléfono (`phone_e164` / `wa_id`)** | Enmascarado `+57300***1234` + `client_ref = hmac_sha256(salt, phone)[:12]` para depuración sin exponer el número. | Regex `\+57\d{10}` y atributos `enduser.phone` reemplazados por `[REDACTED_PHONE]`. | **Prohibido enviar teléfono.** Solo `tenant_id`, `branch_id`, `session_hash`. |
| **Email / Nombre / Cédula / NIT PN** | Excluidos de logs operativos; si se requieren en auditoría legal, van cifrados a `audit_compliance.audit_events`, nunca a `stdout`. | Bloqueo de claves `email`, `full_name`, `document_id`, `nit`. | **Redacción previa en `ai_privacy_gateway`** (`Presidio`/regex CO) antes de enviar al LLM y a Langfuse. |
| **URLs Presignadas Azure Blob (`SAS`)** | Loguear únicamente `blob_path` sin query string (`https://.../private-tryon/{tenant}/{uuid}.webp?[SAS_REDACTED]`). | Truncado automático `replace_pattern` sobre `?sv=.*&sig=.*`. | Almacena solo `render_hash` y `vertical_code`, nunca la URL SAS con firma activa. |
| **Payloads Biométricos / Imágenes** | **Prohibido** loguear bytes base64, buffers o coordenadas de *landmarks* faciales (`478 pts`) / embeddings ArcFace. | Límite de tamaño de atributo `<= 1024 B` + bloqueo de claves `image_b64`, `landmarks`, `embedding`. | **ZDR estricto (`ContentLogging: false`)** en payloads visuales; solo registra latencia GPU, proveedor, costo USD/COP y scores ($\Delta E_{00}$, ArcFace). |
| **Secretos, JWT, PAN/CVV (`VETO-08`)** | Cero logging de `Authorization`, `X-Hub-Signature-256`, `X-Event-Checksum`, `wompi_private_key`, PAN/CVV. | Drop automático de headers sensibles en `http.request.header.*`. | Virtual Keys internas de LiteLLM ofuscadas por prefijo (`sk-bi-****`). |

### 1.3 Las Cuatro Señales Doradas & Tableros SRE en Vivo (Picos Viernes/Sábado)

Todo servicio instrumenta las **4 Señales Doradas (Google SRE)** usando atributos estándar **OpenTelemetry (`http.request.method`, `http.route`, `http.response.status_code`, `db.system`, `messaging.system`, `service.name`, `error.type`)**, descartando promedios aritméticos en favor de histogramas de percentiles (**`p50`, `p95`, `p99`**):

| Señal Dorada | Métricas Clave Instrumentadas (`Azure Managed Prometheus`) | Umbrales de Salud en Picos (Vie 14h–20h / Sáb 7h–19h) | Dashboard SRE Dedicado |
|---|---|---|---|
| **1. Latencia (`p50/p95/p99`)** | `http.server.request.duration` por ruta (`/availability`, `/bookings`, `/webhooks/*`); `db.client.operation.duration`; `ai.inference.duration` (Modal/BFL/Vertex). | Agenda `/availability` **`p95 < 150 ms` (`p99 < 300 ms`)**; Webhooks **`p95 < 50 ms`**; Portal SSR TTFB **`p95 < 350 ms`**; Render HD **`p95 < 12 s`**. | **Tablero 1: Piso de Salón & Reservas en Vivo** |
| **2. Tráfico** | RPS por `route` y `tenant_tier`; citas creadas/min; mensajes WA salientes/seg por `phone_number_id`; transacciones Wompi/Bre-B/min; renders `U1` vs `U2`. | Detección de ráfagas `> 20 MPS` en números Meta **Coexistence** (`D03`); ratio sano `U1 On-Device : U2 Render HD >= 3:1`. | **Tablero 2: WhatsApp Coexistence & Pagos Bre-B/Wompi** |
| **3. Errores** | Tasa `5xx` por servicio; tasa `409 Conflict` GIST (contención de slots); fallos HMAC `401/403` en webhooks; `DLQ depth > 0`; errores Meta `131049`; fallback triggers en LiteLLM. | Tasa `5xx < 0.1%`; **`q.payments.critical.dlq == 0` invariante**; discrepancias de conciliación Wompi = `0`. | **Tablero 3: Integridad Transaccional & DLQs** |
| **4. Saturación** | CPU/RAM % por pod/réplica; **`pgbouncer.cl_waiting`** (clientes en cola esperando conexión); `% pool_used`; PostgreSQL `numbackends / max_connections` + CPU/IOPS; Redis `used_memory %`; `ServiceBus ActiveMessageCount`. | **`pgbouncer.cl_waiting == 0`** (`p95 wait < 5 ms`); PostgreSQL conexiones `< 70%`; CPU pods `< 75%` antes de HPA; Redis memoria `< 75%`. | **Tablero 4: Saturación BD, PgBouncer & FinOps IA** |

---

## 2. SLIs, SLOs y Error Budgets (Multi-Window Multi-Burn-Rate)

Los acuerdos internos de confiabilidad (**SLOs**) se calculan sobre ventanas móviles de **30 días (`43.200 minutos`)** aplicando el estándar **Google SRE Multi-Window Multi-Burn-Rate**:

$$\text{Burn Rate } (B) = \frac{\text{Tasa de Error Observada en Ventana } w}{1 - \text{SLO}}$$

### 2.1 Matriz de SLIs, SLOs y Reglas de Alertamiento por Burn-Rate

| Dominio Crítico | Definición Exacta del SLI (Medición Mecánica) | SLO Mensual (30 días) | Error Budget Mensual | Alerta Crítica **Page P1** (`B > 14.4`: quema `2%` en `1h`, ventanas `1h` Y `5m`) | Alerta Preventiva **Ticket P2** (`B > 6.0`: quema `5%` en `6h`, ventanas `6h` Y `30m`) |
|---|---|---|---|---|---|
| **(A) Motor de Reservas & Checkout (`api-core`)** | **Disponibilidad:** % de peticiones válidas (excl. `4xx` cliente legítimos) que retornan != `5xx`.<br>**Latencia:** % de consultas `/availability` con duración `< 150 ms` y `POST /bookings` `< 250 ms`. | **Disp.: `99.9%`**<br>**Lat.: `95% < 150 ms`** | **`43,2 min/mes`** (`0,1%` fallos)<br>`5%` peticiones lentas | Tasa de error `> 1,44%` sostenida `1h` **Y** `5m` (o `p95 > 350 ms` por `15m` en pico vie/sáb). | Tasa de error `> 0,60%` sostenida `6h` **Y** `30m` (o `p95 > 180 ms` por `1h`). |
| **(B) Webhooks Pagos (Wompi/Bre-B) & WhatsApp (Meta)** | **Disponibilidad Ingesta + Proceso:** % de webhooks con firma HMAC válida respondidos `200 OK` en `< 50 ms` **Y** procesados en cola sin caer en `DLQ` (dentro de `<= 60 s`). | **`99.95%`** | **`21,6 min/mes`** (`0,05%` fallos) | Tasa de error `> 0,72%` sostenida `1h` **Y** `5m`, **O** **`q.payments.critical.dlq > 0`** (page inmediato independiente de ventana). | Tasa de error `> 0,30%` sostenida `6h` **Y** `30m`, **O** lag Outbox `> 30 s`. |
| **(C) Renders HD IA Visual (`ai-engine` + BFL/Vertex/Modal)** | **Disponibilidad Efectiva:** % de jobs `U2` completados con QA válido (`ArcFace`/`ΔE00`) dentro de `<= 15 s` sin `ROLLBACK` por fallo de proveedor/timeout. | **`99.0%`**<br>*(Lat. `p95 <= 12 s`)* | **`432 min/mes`** (`7,2 h/mes` / `1,0%` fallos) | Tasa de error/timeout `> 14,4%` sostenida `1h` **Y** `5m` $\rightarrow$ **Dispara Degradación Automática a On-Device**. | Tasa de error `> 6,0%` sostenida `6h` **Y** `30m` $\rightarrow$ Revisión de proveedor/cuota LiteLLM. |
| **(D) Portal Cliente 4G Colombia (`experience_web`)** | **Disponibilidad Edge/SSR:** % respuestas != `5xx` en Front Door.<br>**Experiencia Real (RUM/Sintético 4G):** `LCP p75 < 2.0 s`, `INP p75 < 150 ms`, `CLS < 0.05`. | **Disp.: `99.9%`**<br>**LCP p75 `< 2.0 s`** | **`43,2 min/mes`** | Error SSR/Edge `> 1,44%` en `1h` **Y** `5m`, o fallo sintético `LCP > 3.5 s` desde nodo Bogotá 4G. | Error SSR `> 0,60%` en `6h` **Y** `30m`, o `LCP p75 > 2.0 s` en ventana `6h`. |

### 2.2 Degradación Automática de Renders HD a On-Device por Burn Rate

Para proteger la experiencia de reserva (la clienta **siempre** debe poder agendar sin depender de un proveedor GPU externo — `D04 VETO-03`), el `ai-engine` opera un interruptor automático gobernado por telemetría:
- **Disparador automático:** Si en `ai-engine` el *burn rate* de Renders HD supera **`B > 14.4` en ventana de 5–15 min** (o si simultáneamente están en estado `OPEN` los circuit breakers de **BFL `FLUX.1 Kontext`** y **Vertex AI `Gemini Flash Image`**, o si Modal L4 presenta cola `> 18 s`), el controlador SRE escribe en Redis la bandera `bi:global:feature:ai_hd_degraded = true` (TTL auto-recuperable `5 min` con probe *half-open*).
- **Efecto en cascada limpia:**
  1. `experience_web` oculta temporalmente el botón de Render HD servidor y mantiene 100% operativo el **Modo On-Device (`MediaPipe + ONNX Web INT8`, `$0` cloud)** con aviso transparente: *"Vista previa rápida instantánea activa; el estudio HD está en mantenimiento temporal, puedes agendar tu cita normalmente."*
  2. Cualquier job `U2` ya encolado que no pueda procesarse ejecuta **`ROLLBACK` atómico** en `ai_credit_ledger` (`D02` §4.2) para no debitar créditos al salón.

### 2.3 Política de Gobierno por Error Budget (*Error Budget Freeze Policy*) & Benchmarks DORA

El Error Budget gobierna la velocidad de entrega (**DORA Elite Benchmarks**: Deploy on-demand, Lead Time `< 24 h`, Change Failure Rate `<= 5%`, MTTR `< 1 h`):

| Saldo de Error Budget (Ventana 30 días) | Estado Operativo | Regla Obligatoria sobre Despliegues y Cambios |
|---|---|---|
| **`> 50%` restante** | 🟢 **Verde (Nominal)** | Despliegues continuos DORA Elite (múltiples/día tras pasar `verificar.py` y canary 10%). |
| **`20% – 50%` restante** | 🟡 **Ámbar (Precaución)** | Se exige revisión reforzada de pares y pruebas de carga/caos previas; 25% de la capacidad del sprint se asigna a resiliencia. |
| **`0% – 20%` restante** | 🟠 **Naranja (Restringido)** | Bloqueo de nuevas verticales o integraciones experimentales; solo despliegues de estabilización y fixes críticos. |
| **`<= 0%` (Agotado)** | 🔴 **Freeze Total** | **Congelamiento absoluto de features.** 100% de ingeniería se dedica a estabilización, ejecución de *blameless postmortem* (en `< 48 h`) e incorporación de pruebas de regresión en `verificar.py`. Excepciones únicas: parches de seguridad P0 (`D04`) y hotfixes de confiabilidad aprobados por Gerencia + SRE. |

---

## 3. Topología Cloud Azure, Evaluación Regional y Bill of Materials (BOM)

### 3.1 Auditoría de Topología `D05` (Rampa Azure Container Apps → Azure AKS)

El dictamen `D05` (`ADR-12`) propone iniciar sobre **Azure Container Apps (ACA)** en MVP/Piloto y migrar a **Azure AKS** al superar `~150` salones. Desde la perspectiva SRE y FinOps, esta estrategia se **aprueba con 3 correcciones obligatorias**:

1. **Prohibición de `scale-to-zero` en servicios síncronos sobre ACA:** En el plan Consumption de ACA (`~$0.000024/vCPU-s` activo; `~$0.000003/vCPU-s` idle; primeros `180k vCPU-s` y `360k GiB-s` gratis/mes), dejar `minReplicas = 0` en `api-core`, `experience-web` o `webhook-gateway` provoca *cold starts* que violan `LCP < 2.0 s` y el SLA `< 50 ms` de webhooks Meta/Wompi. Por tanto, **solo** los workers batch/nocturnos (`dbt`, scoring `U8`, exportación WORM) usan `minReplicas = 0` con KEDA; el plano síncrono mantiene **`minReplicas = 1`** (2 réplicas en ventanas pico vie/sáb por reglas programadas KEDA).
2. **Estandarización de contenedores OCI desde el Día 1:** Todos los servicios (`api-core`, `ai-engine`, `workers`, `experience-web`) se construyen como contenedores OCI rootless (`UID 1001`, imagen slim pinneada por digest, `.dockerignore` estricto, `HEALTHCHECK` y probes `/health` + `/ready`) alojados en **Azure Container Registry (ACR)** dentro de una **VNet privada**. Así, pasar de ACA a AKS en el umbral de crecimiento es un cambio exclusivo de módulo Terraform (`infra/aks/`), sin reescribir una línea de aplicación.
3. **Umbral matemático real de migración ACA → AKS (`120–150` salones):** A partir de `~150` salones, el volumen sostenido 24/7 de `api-core`, `ai-engine` (`bge-reranker-v2-m3` en RAM), `workers` y `Langfuse` hace que el costo por segundo de ACA supere el costo de **3 nodos `Standard_D4s_v5` con Savings Plan** más el plano de control **AKS Standard Tier (`$73 USD/mes` con SLA 99.95% Multi-AZ)**. Además, AKS habilita **NetworkPolicies Calico/Cilium** (para bloquear egresos SSRF hacia `169.254.169.254` — `D04 TH-13`) y **Node Pools GPU Spot (`NC4as_T4_v3`)** para `Qwen-Image-Edit` + `SAM 2` al cruzar los `12.000–15.000` renders/mes (`D02` §7.3).

### 3.2 Selección de Región Primaria (`East US 2` vs. `South Central US`)

| Criterio de Ingeniería & Cumplimiento | **`East US 2` (Virginia) `[RECOMENDADA]`** | **`South Central US` (Texas)** | Veredicto SRE |
|---|---|---|---|
| **Latencia RTT a Bogotá / Medellín** | **`~45 – 65 ms`** (enrutamiento submarino directo Caribe–Florida–Costa Este). | `~65 – 85+ ms` (mayor salto terrestre hacia Texas). | **`East US 2`** (`-20 a -30 ms` por RTT, clave para `LCP < 2.0 s` en 4G). |
| **Availability Zones (3 AZs)** | Completas para AKS, PostgreSQL HA Zone-Redundant, Redis Standard/Enterprise. | Completas. | Empate técnico. |
| **Azure OpenAI & MAM (ZDR)** | Región Tier-1 prioritaria con disponibilidad temprana (`gpt-4.1-mini/nano`, `gpt-5-mini`, `text-embedding-3-small`) y soporte **Modified Abuse Monitoring (MAM)**. | Región Tier-1 con disponibilidad amplia. | **`East US 2`** (co-ubicar app + Azure OpenAI elimina latencia inter-región). |
| **Microsoft Entra External ID** | Servicio distribuido globalmente bajo geografía `United States`, con nodos edge cercanos a Colombia. | Idéntico (plano global `United States`). | Empate técnico. |
| **Región Secundaria DR / Geo-Backup** | Pair/DR recomendado: **`South Central US`** (o `Central US`) para geo-backups PostgreSQL PITR y Blob GRS WORM. | — | **Dualidad `East US 2` (Primaria) + `South Central US` (DR).** |

### 3.3 Bill of Materials (BOM) Real en USD y COP (`TRM = $3.498,46 COP/USD`)

> **Metodología FinOps:** Precios base Azure On-Demand / Savings Plan 1 año en `East US 2` (mes de `730 h`). Conversión exacta a **`TRM = $3.498,46 COP/USD`**. Este BOM refleja exclusivamente **infraestructura fija y escalonada de plataforma en Azure**; los costos variables por API de IA (`U2–U9`), WhatsApp Meta y pasarela Wompi se contabilizan aparte en `D02` y `D03` (y los asume en gran parte el tenant o los créditos del plan SaaS).

#### Tabla Comparativa de Costos Mensuales por Escenario

| Componente Azure (SKU / Configuración Exacta) | **Escenario 1: Piloto (`20` salones)** *(ACA + GP DB)* | **Escenario 2: Crecimiento (`200` salones)** *(AKS + PG HA + Replica)* | **Escenario 3: Escala (`1.000` salones)** *(AKS + GPU Spot + Silos + Lakehouse)* |
|---|---|---|---|
| **1. Borde, CDN y WAF (`Azure Front Door`)** | **Standard + WAF Custom** (`150 GB` egress): **`$47,00`** (`$164.428 COP`) | **Premium** (WAF OWASP + Bot Protection + Private Link + `1 TB` egress): **`$410,00`** (`$1.434.369 COP`) | **Premium** (WAF OWASP + Bot + Private Link + `5 TB` egress): **`$730,00`** (`$2.553.876 COP`) |
| **2. Orquestación / Control Plane** | **ACA Environment** (Consumption Plan, `$0` gestión): **`$0,00`** (`$0 COP`) | **AKS Standard Tier** (SLA 99.95% Multi-AZ, `$0.10/h`): **`$73,00`** (`$255.388 COP`) | **AKS Standard Tier** (SLA 99.95% Multi-AZ): **`$73,00`** (`$255.388 COP`) |
| **3. Compute CPU (`API Core`, `AI Engine`, `Web`, `Workers`)** | **ACA Consumption** (`api-core`, `web`, `webhook` `min=1`; `ai-engine`/`workers` elásticos): **`$95,00`** (`$332.354 COP`) | **3× `Standard_D4s_v5`** (`12 vCPU / 48 GB` total, 1-Yr Savings Plan ~`-32%`): **`$286,00`** (`$1.000.560 COP`) | **8× `Standard_D4s_v5`** (`32 vCPU / 128 GB`, 1-Yr Savings Plan): **`$762,00`** (`$2.665.827 COP`) |
| **4. Compute GPU Inferencia Visual (`D02` Ola 3)** | `$0` fijo (corre PAYG en **Modal L4** `$0.000222/s` + BFL/Vertex) | `$0` fijo (corre PAYG en **Modal L4** + BFL/Vertex; aún `< 15k` renders/mes) | **AKS GPU Spot Pool (`NC4as_T4_v3` Spot KEDA `~400 h/mes`)** para `Qwen-Image-Edit`/`SAM 2`: **`$68,00`** (`$237.895 COP`) |
| **5. Base de Datos Primaria (`PostgreSQL 17 + pgvector + PgBouncer`)** | **Flexible GP `D2ds_v5`** (`2 vC / 8 GB`, PgBouncer nativo `6432`, `64 GB`, sin HA zonal): **`$137,30`** (`$480.339 COP`) | **Flexible GP `D4ds_v5` Zone-Redundant HA** (`4 vC / 16 GB` ×2 AZs, PgBouncer, `256 GB`): **`$549,20`** (`$1.921.354 COP`) | **Flexible GP `D8ds_v5` Zone-Redundant HA** (`8 vC / 32 GB` ×2 AZs, PgBouncer, `1 TB`): **`$1.154,52`** (`$4.039.042 COP`) |
| **6. Read Replica (`dbt` / `BI` / `AI Business Director`) + Silos** | `$0` (aislado por rol `beauty_bi_ro` con `statement_timeout=10s`) | **1× Read Replica GP `D2ds_v5`** (`2 vC / 8 GB`): **`$137,30`** (`$480.339 COP`) | **Read Replica `D4ds_v5`** (`$289,30`) + **2× Silos Enterprise `D2ds_v5`** (`$274,60`): **`$563,90`** (`$1.972.781 COP`) |
| **7. Caché & Rate Limit (`Azure Cache for Redis`)** | **Standard C0** (`250 MB` HA replicado 2 nodos): **`$40,88`** (`$143.017 COP`) | **Standard C2** (`2.5 GB` HA replicado): **`$131,40`** (`$459.698 COP`) | **Standard C3** (`6 GB` HA replicado): **`$262,80`** (`$919.395 COP`) |
| **8. Broker de Eventos & Colas (`Azure Service Bus`)** | **Standard** (`13M ops` incluidas): **`$10,00`** (`$34.985 COP`) | **Standard** (`~45M ops/mes`): **`$35,60`** (`$124.545 COP`) | **Premium 1 MU** (Private Endpoint VNet + aislamiento estricto): **`$668,00`** (`$2.336.971 COP`)* |
| **9. Storage (`Blob LRS/GRS` + `WORM` + `ADLS Lakehouse`)** | **Blob LRS** (`Public + Private CMK TTL + WORM`, `50 GB`): **`$4,50`** (`$15.743 COP`) | **Blob LRS/GRS WORM** (`500 GB` + egress): **`$28,00`** (`$97.957 COP`) | **Blob GRS WORM + ADLS Gen2 Delta/Iceberg** (`2 TB`): **`$95,00`** (`$332.354 COP`) |
| **10. Registro & Secretos (`ACR` + `Key Vault`)** | **ACR Basic** (`$5,00`) + **Key Vault Std** (`$3,00`): **`$8,00`** (`$27.988 COP`) | **ACR Standard** (`$20,00`) + **Key Vault Std** (`$8,00`): **`$28,00`** (`$97.957 COP`) | **ACR Standard+geo** (`$35,00`) + **Key Vault CMK/HSM** (`$20,00`): **`$55,00`** (`$192.415 COP`) |
| **11. Observabilidad (`Azure Monitor` + `Grafana` + `Langfuse`)** | **Log Analytics** (`~15 GB` con *sampling*, `$25,00`) + **Langfuse en ACA** (`$18,00`): **`$43,00`** (`$150.434 COP`) | **Log Analytics** (`~60 GB`) + **Managed Grafana** (3 usuarios): **`$195,00`** (`$682.200 COP`) | **Log Analytics** (`~180 GB`) + **Managed Grafana** (5 usuarios): **`$480,00`** (`$1.679.261 COP`) |
| **TOTAL MENSUAL INFRAESTRUCTURA (USD)** | **`$385,68 USD/mes`** | **`$1.873,50 USD/mes`** | **`$4.912,22 USD/mes`** |
| **TOTAL MENSUAL INFRAESTRUCTURA (COP @ `$3.498,46`)** | **`$1.349.286 COP/mes`** | **`$6.554.365 COP/mes`** | **`$17.185.205 COP/mes`** |
| **Costo Fijo Cloud por Salón Activo (Unit Economics)** | **`$19,28 USD` (`$67.464 COP`)** | **`$9,37 USD` (`$32.772 COP`)** | **`$4,91 USD` (`$17.185 COP`)** |
| **Escenario Estrés Cambiario (`+10% TRM = $3.848,31`)** | `$1.484.215 COP/mes` | `$7.209.802 COP/mes` | `$18.903.725 COP/mes` |

> **Notas FinOps Críticas sobre el BOM:**
> 1. **Palanca opcional en Piloto (`-$87,66 USD`):** Si en Piloto cerrado (`<= 20` salones) se sustituye PostgreSQL GP `D2ds_v5` (`$137,30`) por Burstable `B2s` (`$49,64`) + un contenedor PgBouncer en ACA, el total Piloto baja a **`$298,02 USD/mes` (`$1.042.611 COP/mes`)**, dentro de la banda estimada por `D05` (`$180–$350`), pero **sacrificando PgBouncer gestionado por Azure y SLA de disco/CPU** (no recomendado si los salones piloto ya operan producción comercial los sábados).
> 2. **Palanca opcional en Escala (`-$543,00 USD`):** En Escala (`1.000` salones), `Service Bus Premium 1 MU` (`$668/mes`) solo es obligatorio si clientes Enterprise exigen aislamiento VNet Private Endpoint para colas o latencias determinísticas sub-10ms. Con `Service Bus Standard` (`~$125/mes` a `180M ops`), el Escenario Escala baja a **`$4.369,22 USD/mes` (`$4,37 USD/salón`)**.
> 3. **Economía de Escala:** El costo fijo cloud por salón cae **74,5%** al pasar de 20 a 1.000 salones (`$67.464 COP` $\rightarrow$ `$17.185 COP/salón`), validando la viabilidad del margen bruto SaaS frente a competidores locales.

---

## 4. Resiliencia, Backups, Alta Concurrencia y Recuperación ante Desastres

### 4.1 Aritmética de Conexiones: PgBouncer (Transaction Mode) vs. PostgreSQL `max_connections`

Toda petición en `PostgreSQL 17` consume ~`10 MB` de RAM por proceso backend. En `Azure Database for PostgreSQL Flexible Server`, habilitar **PgBouncer integrado en puerto `6432`** (`pgbouncer.pool_mode = TRANSACTION`) exige dimensionar estrictamente la fórmula de saturación para evitar el error `FATAL: sorry, too many clients already` y bloqueos entre `OutboxRelay`, `api-core` y `dbt`:

$$\sum \text{pool\_size}(\text{db}, \text{user}) + \text{Conexiones Directas (Migrator/Admin)} + 15_{\text{reserva Azure}} \le 0,70 \times \text{max\_connections}_{\text{PG}}$$

| Escenario | SKU Primario PostgreSQL | `max_connections` Recomendado en PG | `pgbouncer.max_client_conn` | Asignación Estricto de Pools Server-Side (`default_pool_size` hacia PG Primario) | Regla Anti-Saturación `dbt` / `AI Business Director` |
|---|---|---|---|---|---|
| **Piloto (`20` salones)** | `D2ds_v5` (`2 vC / 8 GB`) | **`200`** (conservador por 8 GB RAM) | `1.500` | `api-core` (`beauty_app_rw`): `45` · `workers/outbox`: `20` · `ai-engine`: `15` · `beauty_bi_ro`: `5` · **Total: `85` (`42,5%`)** | `beauty_bi_ro` limitado a `5` conexiones, `statement_timeout = 10s`, `lock_timeout = 1s`. |
| **Crecimiento (`200` salones)** | `D4ds_v5 HA` (`4 vC / 16 GB`) | **`400`** | `5.000` | `api-core`: `120` · `workers/outbox`: `45` · `ai-engine`: `35` · **Total Primario: `200` (`50%`)** | **`0` conexiones de `dbt` o `AI Director` al primario.** Enrutadas 100% a la **Read Replica (`D2ds_v5`)**. |
| **Escala (`1.000` salones)** | `D8ds_v5 HA` (`8 vC / 32 GB`) | **`800`** | `10.000` | `api-core`: `280` · `workers/outbox`: `90` · `ai-engine`: `70` · **Total Primario: `440` (`55%`)** | **`0` conexiones BI al primario.** Read Replica `D4ds_v5` dedicada + exportación ADLS Gen2 / DuckDB. |

**Reglas técnicas inviolables en conexión:**
- `api-core` y `workers` conectan **exclusivamente** al puerto **`6432` (PgBouncer)** usando `SQLAlchemy` con `pool_pre_ping=True`, `statement_cache_size=0` (obligatorio en `asyncpg` sobre Transaction Mode para no romper *prepared statements*) y `set_config('app.tenant_id', ..., true)` dentro de cada transacción (`D04 VETO-02`).
- `beauty_migrator` (Alembic en CI/CD) conecta brevemente al puerto `5432` directo únicamente durante ventanas de despliegue.

### 4.2 Aislamiento de Colas (*Noisy Neighbor Protection*) en Azure Service Bus

Si la Cadena C dispara una campaña de `5.000` mensajes WhatsApp Marketing un viernes a las 16:00, **jamás** puede retrasar la confirmación de un pago Wompi/Bre-B ni el envío de un OTP del Salón A. Se implementan **5 colas físicamente aisladas** con *worker pools* y cuotas independientes:

| Cola Service Bus | Prioridad | Productores / Eventos | `MaxDeliveryCount` | Concurrencia / Aislamiento (*Bulkhead*) | Regla DLQ (`/$DeadLetterQueue`) |
|---|---|---|---|---|---|
| **`q.payments.critical`** | **P0** | Webhooks Wompi/Bre-B (`payment.approved/declined`), expirador seguro de *holds*. | `5` (backoff `5s..10m`) | Worker pool dedicado (mín. 2 instancias), sin *rate cap*. | **`DLQ > 0` dispara PagerDuty/Alerta P1 inmediata**; reconciliador activo cada `5 min` repara estado consultando API Wompi. |
| **`q.wa.tx`** | **P1** | OTPs, confirmaciones reserva, recordatorios `24h/2h`, `smb_message_echoes`. | `5` (backoff `10s..15m`) | Token Bucket Redis por `phone_number_id` (**`20 MPS`** Coexistence / `80 MPS` puro). | Fallos `4xx` Meta permanentes (ej. número inválido) pasan directo a DLQ sin reintentos. |
| **`q.wa.ai_inbound`** | **P2** | Mensajes entrantes de clientas al bot WhatsApp (`whatsapp.inbound`). | `3` (rápido) | **Sesiones FIFO habilitadas por `tenant_id:conversation_id`** (evita respuestas fuera de orden y habilita debounce de `2–3 s`). | Si falla tras 3 intentos, envía fallback determinístico (*"Un asesor te atenderá en breve"*) y escala a humano. |
| **`q.ai.visual`** | **P2** | Jobs asíncronos `U2` (SAM 2 + Kontext Pro/Vertex + $L^*a^*b^*$ + ArcFace). | `2` | Semáforo por `tenant_id` (máx. 3 renders concurrentes/salón). | Ante fallo o timeout `> 15 s`, **`ROLLBACK` automático en `ai_credit_ledger`** y notificación por SSE al cliente. |
| **`q.wa.marketing`** | **P3** | Campañas autorizadas Ley 2300/RNE (`U7`, recuperación, horas valle). | `3` | **Pool aislado de baja prioridad** (`prefetch=5`, cap global MPS). | Error Meta **`131049`** va **directo a estado terminal `SUPPRESSED_48H`** (jamás reintenta ni bloquea la cola). |

### 4.3 Timeouts, Backoff con Jitter, Circuit Breakers y Bulkheads Externos

Ninguna llamada de red saliente usa timeouts por defecto (`None`). Todas emplean `httpx.AsyncClient` con límites explícitos, reintentos con *exponential backoff + full jitter* únicamente en errores transitorios (`429`, `502`, `503`, `504`, `TimeoutException`), y **Circuit Breaker** por proveedor (`5` fallos consecutivos o `> 50%` tasa de error en ventana de `30 s` $\rightarrow$ estado `OPEN` por `30 s` $\rightarrow$ `HALF-OPEN` de prueba):

| Dependencia Externa | `connect` / `read` Timeout | Política de Reintentos | Fallback / Degradación Elegante (`Bulkhead`) |
|---|---|---|---|
| **Wompi / Bre-B API** | `connect=3.0 s` / `read=10.0 s` | `GET` verificación: máx. 3 con *full jitter*. **`POST` creación tx: `0` reintentos sin `Idempotency-Key` verificada**. | Si Wompi cae al verificar un `HOLD`: el hold se extiende `+10 min` hasta confirmar estado real; en checkout, ofrece modo puente llave Bre-B manual si el tenant lo habilitó (`D03`). |
| **Meta WhatsApp Cloud API** | `connect=3.0 s` / `read=10.0 s` | Máx. 3 con jitter en `429/5xx` (respetando `Retry-After`). `0` reintentos en `131049` o `400`. | Si Meta sufre caída regional: `Outbox` retiene alertas no críticas; OTPs críticos escalan a **Email (Resend)** o **SMS Fallback (con tope/plan)** (`D03`). |
| **BFL (`FLUX.1 Kontext`)** | `connect=3.0 s` / `read=15.0 s` | Máx. 1 reintento en `503/504` (nunca exceder SLA total). | `Circuit OPEN` $\rightarrow$ **LiteLLM** conmuta en `< 100 ms` a **Vertex AI `Gemini Flash Image`** $\rightarrow$ `fal.ai Qwen-Image-Edit` $\rightarrow$ **Modo On-Device** (`D02`). |
| **Modal Serverless (`L4`)** | `connect=3.0 s` / `read=18.0 s` | Máx. 1 reintento si es error de arranque de contenedor. | Mantener `keep_warm=1` en picos vie/sáb (costo acotado) o fallback a `fal.ai/sam2` si Modal excede `18 s`. |
| **Azure OpenAI (`MAM`)** | `connect=3.0 s` / `read=12.0 s` | Máx. 2 con jitter en `429/503`. | `Circuit OPEN` $\rightarrow$ **LiteLLM** enruta a **Anthropic (`Claude Haiku/Sonnet 5.5`)** o **Vertex AI (`gemini-2.5-flash-lite`)**; último recurso: **WhatsApp Flows / botones determinísticos `$0`**. |
| **Alanube / Matias (DIAN)** | `connect=3.0 s` / `read=15.0 s` | Máx. 5 reintentos asíncronos en cola dedicada `q.dian.fev`. | La emisión DIAN es **asíncrona post-pago**: una caída de DIAN o del PT **jamás** bloquea el cobro ni la confirmación de cita (`estado = PENDING_DIAN_RETRY`). |

### 4.4 Backups, PITR (`RPO <= 5 min`, `RTO <= 30 min`) y Simulacros *GameDay*

1. **Arquitectura de Continuidad:**
   - **PostgreSQL 17 Flexible Server:** *Point-in-Time Recovery (PITR)* continuo con retención de **35 días** (WAL archiving continuo garantizando **`RPO <= 5 min`**) + **Geo-Redundant Backup** habilitado en **`South Central US`**.
   - **RTO ante fallo de nodo/zona (`< 2 min`):** En Crecimiento y Escala, **Zone-Redundant HA** mantiene réplica síncrona en segunda AZ con failover automático en `60–120 s`.
   - **RTO ante corrupción lógica o desastre regional (`<= 30 min`):** Pipeline IaC automatizado (`scripts/dr_restore_pitr.sh` vía Terraform/Azure CLI) que restaura PITR al último minuto sano antes del incidente, actualiza el endpoint en **Azure Key Vault** (consumido dinámicamente por `TenantConnectionRouter`) y ejecuta smoke checks automáticos.
   - **Inmutabilidad Legal (`audit_compliance`):** Exportación nocturna verificada por hash hacia **Azure Immutable Blob Storage (WORM — retención 5 años)** con redundancia **GRS** para pruebas de consentimiento SIC (`D04 TH-14`).
2. **Protocolo de *GameDays* y Pruebas de Restauración:**
   - **Simulacro Mensual Automatizado de Restauración PITR:** Un pipeline programado restaura un snapshot PITR en una instancia efímera aislada en VNet de pruebas y ejecuta automáticamente: (a) verificación de `FORCE RLS` en 100% de tablas (`SEC-MVP-01`), (b) verificación de integridad de la cadena `SHA-256` en `audit_events` (`SEC-MVP-10`), y (c) cronometraje oficial de **`RTO <= 30 min`**.
   - **GameDay Trimestral de Caos en Staging:** Inyección controlada de fallos reales (caída simulada de BFL + Vertex, latencia artificial `5 s` en Wompi, purga forzada de Redis, corte de un pod `api-core` durante prueba de concurrencia GIST de 50 hilos) para validar recuperación sin pérdida de datos ni dobles reservas.

---

## 5. Debate Crítico SRE, Decisiones Pendientes (`DEC-SRE-01..05`) y Gates `SPEC.md`

En estricto cumplimiento de la **Sección 16 del Brief (Protocolo de Debate)**, este Director cuestiona **5 riesgos operacionales latentes** en los dictámenes previos:

1. **Cuestionamiento #1 — Cold Starts de Modal L4 y ACA vs. Promesa de `LCP < 2.0 s` (`D07`) y Timeouts de `15 s` (`D02`):**
   - *Riesgo:* `D02` (§5.3) fija un timeout duro de `15 s` para inferencia IA, pero un contenedor GPU serverless en Modal L4 con pesos de `SAM 2` + `ArcFace` sufre *cold starts* de `8–20 s` cuando pasa minutos sin tráfico, causando fallos en cascada en los primeros renders de la mañana. Igualmente, `scale-to-zero` en ACA rompe el `LCP < 2.0 s` de `D07`.
   - *Posición SRE:* Prohibir `minReplicas = 0` en ACA para servicios síncronos (`api-core`, `experience-web`, `webhook-gateway`), habilitar *scheduled scaling* (2 réplicas pre-calentadas viernes 13:30–20:30 y sábados 06:30–19:30 COT) y usar `keep_warm = 1` en Modal L4 **únicamente durante ventanas pico** (o pre-calentamiento disparado cuando el cliente abre la pantalla On-Device de prueba IA).
2. **Cuestionamiento #2 — Contradicción RPO/RTO (`D04` vs. Operación Piso de Salón):**
   - *Riesgo:* `D04` (§7.4) tolera `RPO <= 15 min` y `RTO <= 2 horas`. Perder 15 minutos de reservas/pagos un sábado de quincena en 200 salones rompe la caja de fin de semana y exige reconciliación manual masiva.
   - *Posición SRE:* Exigir **`RPO <= 5 min` y `RTO <= 30 min`** desde Piloto comercial (sin esperar a Escala), habilitando PITR continuo + Read Replica desde Crecimiento + script IaC automatizado de failover/restauración.
3. **Cuestionamiento #3 — Saturación de `max_connections` por `OutboxRelay` + `dbt` + `Langfuse`:**
   - *Riesgo:* En Piloto, `OutboxRelay` haciendo *polling* agresivo (`SELECT ... FOR UPDATE SKIP LOCKED` cada `200 ms`) + `dbt` corriendo consultas analíticas + `Langfuse` compartiendo la misma instancia PostgreSQL pueden agotar conexiones y IOPS del nodo transaccional `booking_ops`.
   - *Posición SRE:* Usar *backoff adaptativo* en `OutboxRelay` (notificación por `LISTEN/NOTIFY` o `1 s` cuando hay cola vacía, `50 ms` solo bajo carga), asignar `pool_size` máximo estricto por rol en PgBouncer, y mover `dbt` + `AI Business Director` a **Read Replica** dedicada desde el umbral de `~50–100` salones.
4. **Cuestionamiento #4 — Riesgo de mensajes huérfanos en la frontera `outbox_events` ↔ `Azure Service Bus`:**
   - *Riesgo:* Si `OutboxRelay` publica un lote a Service Bus y cae justo antes de ejecutar `UPDATE outbox_events SET processed_at = now()`, al reiniciar re-publicará el mismo evento.
   - *Posición SRE:* Activar **Duplicate Detection** nativo en Azure Service Bus (`RequiresDuplicateDetection = true`, ventana `10 min`) usando `outbox_events.id` como `MessageId`, combinado con la tabla `inbound_webhook_events` e `idempotency_keys` en consumidores para garantizar idempotencia *exactly-once* efectiva.
5. **Cuestionamiento #5 — Doble gasto y complejidad en Observabilidad (`Prometheus` + `Azure Monitor` + `Langfuse`):**
   - *Riesgo:* Ingestar logs HTTP `200 OK` sin muestreo ni filtrado en Log Analytics (`$2,30 USD/GB`) puede disparar la factura de observabilidad por encima del costo de cómputo en Escala.
   - *Posición SRE:* Aplicar *tail-based sampling* en el **OTel Collector**: guardar **100%** de trazas con error (`5xx`, `409` anomalías, latencia `> p95` o transacciones financieras `payment.*`), pero muestrear al **`10%`** las trazas `200 OK` exitosas de lectura de catálogo/portafolio.

---

### Decisiones Pendientes para Aprobación del Gerente (`DEC-SRE-01..05`)

| ID | Decisión SRE / FinOps Pendiente | Opciones Evaluadas | Recomendación del Director de SRE | Actores / Impacto |
|---|---|---|---|---|
| **DEC-SRE-01** | **Estrategia PostgreSQL en Piloto (`20` salones)** | *(A)* **General Purpose `D2ds_v5` con PgBouncer nativo integrado (`$137,30/mes`)** vs. *(B)* Burstable `B2s` (`$49,64/mes`) + contenedor PgBouncer propio en ACA. | **Opción (A)** para Piloto comercial real (elimina SPOF del pooler y soporta crecimiento directo sin migrar de SKU); Opción (B) aceptable solo en sandbox interno previo a ventas. | Gerente + Arquitectura + Finanzas (`+$87,66 USD/mes` por fiabilidad N3). |
| **DEC-SRE-02** | **Región Primaria Azure y Región DR** | *(A)* **`East US 2` (Primaria) + `South Central US` (Geo-backup/DR)** vs. *(B)* `South Central US` como primaria. | **Opción (A):** Menor RTT a Bogotá/Medellín (`45–65 ms`), 3 AZs completas y prioridad en modelos Azure OpenAI / MAM. | Gerente + Seguridad + Arquitectura. |
| **DEC-SRE-03** | **Umbral de Promoción ACA → AKS** | *(A)* Migrar a AKS al superar **`120–150` salones** o requerir GPU Spot/NetworkPolicies avanzadas vs. *(B)* AKS desde el Día 1 (`+$300–$450/mes` adicionales). | **Opción (A):** Ratifica `D05 ADR-12` manteniendo contenedores OCI idénticos y prohibiendo `minReplicas=0` en el plano síncrono de ACA. | Gerente + Arquitectura + Finanzas. |
| **DEC-SRE-04** | **Endurecimiento de Objetivos RPO / RTO sobre `D04`** | *(A)* Mantener `RPO <= 15m / RTO <= 2h` (`D04`) vs. *(B)* **Endurecer a `RPO <= 5 min / RTO <= 30 min`** con PITR continuo, failover automatizado y HA Zone-Redundant desde Crecimiento. | **Opción (B):** Protege operación crítica de sábados y conciliación financiera de anticipos sin pérdidas de ventana de pago. | Gerente + Seguridad + Operaciones. |
| **DEC-SRE-05** | **Política de *Keep-Warm* en Modal L4 y Muestreo OTel** | *(A)* Modal 100% frío + logs 100% sin muestreo vs. *(B)* **Pre-calentamiento programado en picos vie/sáb (o trigger al abrir On-Device) + *Tail-based sampling* OTel (`100%` errores/pagos, `10%` lecturas `OK`)**. | **Opción (B):** Evita timeouts por cold start de `15 s` y contiene costos de Log Analytics (`$2,30/GB`) en Crecimiento/Escala. | Gerente + IA + Finanzas. |

---

### Criterios SRE Verificables Mecánicamente (`SPEC.md` → `verificar.py`)

> En cumplimiento de la **Constitución Global del Súper Equipo**, este Director **no se auto-certifica**. Los siguientes 8 criterios deben incorporarse en `SPEC.md` y ser certificados mecánicamente en verde por `Director_Calidad_QA_Testing` dentro de `verificar.py` antes de pasar a Piloto:

| ID Gate | Control SRE Verificado | Prueba Automatizada Obligatoria en `verificar.py` | Criterio `PASS` |
|---|---|---|---|
| **SRE-MVP-01** | **Probes reales `/health` y `/ready`** | Smoke test contra contenedor real: consultar `GET /health` y `GET /ready` con dependencias arriba y luego deteniendo Redis/PostgreSQL en Testcontainers. | `/health` retorna `200` sin tocar BD; `/ready` retorna `200` sano y **`503 Service Unavailable`** con detalle RFC 9457 cuando BD o Redis caen. |
| **SRE-MVP-02** | **Propagación W3C `traceparent` E2E** | Enviar request con `traceparent` conocido (y webhook sin header) $\rightarrow$ crear reserva + Outbox $\rightarrow$ consumir en worker mock/Service Bus. | El mismo `trace_id` (32 hex) aparece en logs JSON de `api-core`, fila `outbox_events.traceparent`, propiedades del mensaje en cola y log del worker. |
| **SRE-MVP-03** | **Cero PII en logs y trazas (`OTel`)** | Ejecutar flujo completo con teléfono real `+573001234567`, email, SAS URL `?sv=...&sig=secret`, y selfie mock; inspeccionar buffer de logs y spans OTel exportados. | **`0` ocurrencias** en texto plano de teléfonos completos, emails, firmas `?sig=`, tokens JWT, secretos o strings base64 en `stdout`/OTel. |
| **SRE-MVP-04** | **Resiliencia de dependencias (Timeouts + Circuit Breaker)** | Simular timeout `> 15 s` y `HTTP 503` x5 consecutivos hacia mock BFL y mock Meta con `httpx`/`respx`. | Circuit breaker transiciona a `OPEN` en el fallo 5; fallback LiteLLM responde o `ai_hd_degraded` activa On-Device sin colgar workers; `ROLLBACK` de créditos verificado. |
| **SRE-MVP-05** | **Aislamiento de colas & DLQ + Deduplicación** | Inyectar 1.000 mensajes en `q.wa.marketing` y 10 en `q.payments.critical`, más 5 envíos duplicados con mismo `MessageId` y 1 fallo permanente `400`. | `q.payments.critical` se procesa `< 2 s` sin inanición; duplicados ignorados idempotentemente; error `400` enrutado a DLQ al primer fallo sin agotar reintentos. |
| **SRE-MVP-06** | **Paridad PgBouncer Transaction Mode & Pool Limits** | Correr `50` peticiones concurrentes + job `dbt` simulado contra PostgreSQL + PgBouncer (`6432`) en Testcontainers. | `0` errores `too many clients` o `prepared statement already exists`; `statement_timeout` corta consultas BI lentas sin bloquear `booking_ops`. |
| **SRE-MVP-07** | **Validación de Lanzador, Contenedores OCI y Frontend** | Inspeccionar `Dockerfile` (usuario no-root `UID != 0`, `HEALTHCHECK`, `.dockerignore`), verificar arranque desde lanzador oficial con HTTP `200` en `/health` y `/ready`, y validar bundles JS (`node --check` / build check). | `0` contenedores como `root`; puerto ocupado detectado limpiamente; HTTP `200` verificado en arranque real. |
| **SRE-MVP-08** | **Simulacro Automatizado de Restauración PITR** | En staging/CI nocturno: ejecutar restauración de backup PostgreSQL en instancia efímera y correr `SEC-MVP-01` (`FORCE RLS`) + `SEC-MVP-10` (*hash chain*). | Restauración completada en **`<= 30 min`** con `0` tablas sin RLS y `100%` integridad SHA-256 en `audit_events`. |

---

## Fuentes Verificadas

1. **Microsoft Azure — Azure Container Apps Pricing (Consumption vs. Dedicated Workload Profiles):** `https://learn.microsoft.com/en-us/azure/container-apps/billing`
2. **Microsoft Azure — Azure Database for PostgreSQL Flexible Server Pricing, `max_connections` & Built-in PgBouncer (`port 6432`):** `https://learn.microsoft.com/en-us/azure/postgresql/flexible-server/concepts-pgbouncer` y `https://azure.microsoft.com/en-us/pricing/details/postgresql/flexible-server/`
3. **Microsoft Azure — Azure AKS Standard Tier Control Plane (`$0.10/h`) & VM `Standard_D4s_v5` Pricing:** `https://azure.microsoft.com/en-us/pricing/details/kubernetes-service/`
4. **Microsoft Azure — Azure Front Door, Service Bus Standard/Premium, Cache for Redis, ACR, Blob WORM, Key Vault, Monitor & Managed Grafana Pricing:** `https://azure.microsoft.com/en-us/pricing/calculator/`
5. **Microsoft Azure — Azure OpenAI Service Availability, Modified Abuse Monitoring (ZDR) & Entra External ID Global Architecture:** `https://learn.microsoft.com/en-us/azure/ai-services/openai/` y `https://learn.microsoft.com/en-us/entra/external-id/`
6. **CNCF OpenTelemetry & W3C Trace Context Specification:** `https://www.w3.org/TR/trace-context/` y `https://opentelemetry.io/docs/specs/semconv/`
7. **Google SRE Workbook — Alerting on SLOs (Multi-Window Multi-Burn-Rate) & Error Budget Policies:** `https://sre.google/workbook/alerting-on-slos/`
8. **DORA (DevOps Research and Assessment) — Elite Software Delivery Performance Benchmarks:** `https://dora.dev/`
9. **Superintendencia Financiera de Colombia — TRM Vigente (`$3.498,46 COP/USD`, 2026-11-29):** `https://www.superfinanciera.gov.co/` (referenciada y consistente con `D02`, `D03`, `D08`).

---
*Dictamen emitido por `Director_SRE_Disponibilidad` en modo Solo Lectura (Fase N0). Cero archivos creados o modificados en disco. Remitido al Coordinador para archivo en `02_Dictamenes/D12_SRE_Disponibilidad_FinOps_Cloud.md`, consolidación en el Documento Maestro y futura verificación mecánica en `verificar.py` por `Director_Calidad_QA_Testing`.*
