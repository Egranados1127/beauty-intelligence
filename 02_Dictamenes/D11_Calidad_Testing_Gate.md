# D11 — DICTAMEN DE ASEGURAMIENTO DE CALIDAD, AUDITORÍA RED-TEAM Y ESTRATEGIA DE TESTING (`Director_Calidad_QA_Testing`)

| Campo | Valor |
|---|---|
| **Código de Dictamen** | `D11_Calidad_Testing_Gate` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Mercado Inicial** | Colombia (`COP`, `America/Bogota`, Ley 1581, Ley 2300, Ley 1480, Ley 711, DIAN) |
| **Emisor** | Director de Aseguramiento de Calidad y Testing (`Director_Calidad_QA_Testing`) |
| **Nivel de Rigor SDD** | **N3 — Producción Crítica** |
| **Fecha de Corte** | 2026-11-29 |
| **Modo de Ejecución** | Solo Lectura (cero archivos creados o modificados en disco; sin código de producción) |
| **Estado del Gate Actual** | **`🔴 BLOQUEADO PARA CONSTRUCCIÓN (FASE N0)`** — `SPEC.md`, `CONTRATOS/`, `verificar.py` y lanzador `.bat` aún **`NO EXISTE`**; además, existen **12 contradicciones/brechas inter-dictamen** que deben resolverse en el Acta de Debate antes de congelar `SPEC.md`. |

---

## 1. Veredicto QA y Resumen Ejecutivo

Desde la óptica estricta de **ISO/IEC/IEEE 29119**, la arquitectura documental construida en `D01`–`D08` demuestra un nivel de ingeniería muy superior al promedio de mercado, pero **hoy NO es certificable ni apta para iniciar código**. Si el equipo comenzara a programar mañana sin cerrar las tensiones detectadas entre dictámenes, heredaría defectos estructurales silenciosos en cuatro zonas críticas: **(1)** colisiones de concurrencia y pérdida de paralelismo en el esquema de agenda (`D05` vs. `D06`/`D07`), **(2)** exposición de datos biométricos y contradicción de TTL/CSP entre seguridad, IA y frontend (`D02` vs. `D04` vs. `D03` vs. `D07`), **(3)** tablas analíticas `dbt` fuera del perímetro `FORCE RLS` (`D08` vs. `D05`) y **(4)** riesgo de "vibe testing" en presupuestos de bundle móvil, pagos PCI DSS y evaluación de modelos de IA.

En estricto cumplimiento de la doctrina de **cero complacencia** y la regla de **no auto-certificación** de `AGENTS.md`:
1. Ninguna etapa de construcción podrá abrirse hasta que el **Acta de Debate** resuelva las contradicciones de la Sección 2 y se formalicen `SPEC.md`, `CONTRATOS/` y la línea base ejecutable de `verificar.py`.
2. Ningún hito futuro (Piloto o Producción N3) será marcado como `🟢 Aprobada` sin la salida literal en verde en consola de `verificar.py` (código de retorno `0`), ejecutado contra base de datos real (`PostgreSQL 17 + PgBouncer + Redis`), sin mocks de persistencia ni métricas de cobertura cosmética (*vanity coverage*).

---

## 2. Auditoría Red-Team Cruzada sobre `D01`–`D08` (Cero Complacencia)

A continuación se documentan **12 hallazgos verificados** al cruzar textualmente `D01`–`D08` contra `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md`. Todos deben ser dirimidos en el **Acta de Debate** antes de redactar `SPEC.md`.

### 2.1 Matriz de Contradicciones Inter-Director (`🔴 Bloqueantes para SPEC.md`)

| ID | Dictámenes en Conflicto | Contradicción Exacta Detectada | Impacto si No se Resuelve | Resolución Exigida para Acta de Debate |
|---|---|---|---|---|
| **QA-RT-01** | `D05` (§10.2–10.3) vs. `D06` (§4.2) + `D05` (§7.2) | **Esquema incompatible en `booking_ops` (`appointment_items` vs. `appointment_stage_allocations`):** `D05` crea una sola tabla `appointment_items` con un único `professional_id`, un único `resource_station_id` y `EXCLUDE USING gist` filtrando por `status` de cita (`HOLD_PENDING_PAYMENT`, `CONFIRMED`, `IN_PROGRESS`), **sin columna `requires_pro_active` ni tabla separada de asignaciones**. Esto produce 2 bugs graves: (a) bloquea al estilista durante el `PROCESSING_GAP_TIME`, rompiendo todo el paralelismo de `D06`; (b) impide bloquear **2 recursos simultáneos** en una etapa (ej. `MANI_TABLE` + `UV_LED_LAMP` del Manifest de `D05` §7.2). `D06` en cambio separa `appointments` → `appointment_stages` → `appointment_stage_allocations` con `is_active_lock = true`. | **Falla total de `OPS-MVP-02` y `OPS-MVP-03`:** o se rompe la prevención de dobles reservas en equipos compartidos, o se vuelve imposible intercalar citas durante exposición química. | Adoptar en `SPEC.md` el modelo desacoplado de `D06`: `appointment_items` (unidad comercial/comisión) + `appointment_stages` + `appointment_stage_allocations` (donde viven los `EXCLUDE USING gist` con `is_active_lock = true`). Corregir `D05` §10. |
| **QA-RT-02** | `D02` (§5.1, `D-IA-04`) vs. `D03` (§2 #6) vs. `D04` (`SEC-MVP-06`, `DEC-SEG-07`) vs. `D05` (`ADR-10`) vs. `D07` (§2.2, §3.4) vs. `D08` (§5.2) | **Anarquía en TTL Biométrico y SAS URLs:** `D02` propone **15 min** (Nivel 1) y **90 días** (Nivel 2) + diagrama "15min a 24h"; `D04` exige `<= 24 h` (máx. `72 h` si hay cita confirmada) y **`SAS URL <= 10 min`** (`SEC-MVP-06`); `D05` adopta `24 h` sin `72 h`; `D07` mezcla **15 min** en Brow y **90 días** en Mi Espacio; `D03` (§2 #6) envía por WhatsApp una **"URL firmada Azure Blob con expiración 24 h"** (violando `SEC-MVP-06` de `10 min`!). | **Contradicción directa de tests:** si `SEC-MVP-06` exige SAS `<= 10 min`, los links de diseño enviados por WhatsApp caducarán antes de que la clienta los abra; si se sube a `24 h`, falla el gate de seguridad. | Fijar regla única: (1) `15 min` para sesión anónima sin cita; (2) `24 h` defecto / `<= 72 h` únicamente si hay cita pendiente de validación; (3) **0 días** de foto biométrica en historial permanente (solo metadata no biométrica según `D08` `DEC-CRM-03`); (4) en WhatsApp enviar imagen vía **Meta Media Upload API** (efímera en ventana Service) o enlace web autenticado que emite SAS de `<= 10 min` al abrirse. |
| **QA-RT-03** | `D04` (§7.3) vs. `D02` (§1.2, §3.2) + `D07` (§7.1) | **Colisión CSP vs. WebAssembly (`wasm-unsafe-eval`) en Edge AI:** `D04` (§7.3) impone `Content-Security-Policy` estricta basada en `nonce` **sin `'unsafe-eval'`**, pero no contempla `'wasm-unsafe-eval'`. Tanto `@mediapipe/tasks-vision` como `onnxruntime-web` (`WASM-SIMD`) requieren compilación WebAssembly en el navegador. | **Bloqueo en runtime de Plano 1 On-Device:** en producción con cabeceras de `D04`, Chrome Android lanzará `CompileError: WebAssembly.instantiate(): Refused to compile or instantiate WebAssembly module` y degradará siempre al servidor, disparando el COGS de IA. | Incorporar en `D04`/`SPEC.md` la directiva explícita `'wasm-unsafe-eval'` únicamente en la ruta `/{slug}/probar-ia` (o en el CSP del Web Worker dedicado de inferencia), validada en `SEC-MVP-14` + prueba E2E real con cabeceras de producción. |
| **QA-RT-04** | `D03` (§3.3) vs. `D05` (`ADR-07`) vs. `D06` (`DEC-OPS-01`) vs. `D07` (§3.3) | **Desfase de TTL de `HOLD_PENDING_PAYMENT`:** `D03` y `D05` fijan **30 minutos** para links Wompi; `D06` propone **30 min normal / 15 min pico** (vie/sáb); `D07` escribe **`10–15 min`** en el checkout web. | **Condición de carrera financiera:** si el link de Wompi vence a los 30 min pero el hold de agenda en `D07`/`D06` expira a los 10–15 min, la clienta paga en PSE/Nequi a los 18 min sobre un cupo ya reasignado. | Establecer **una sola función determinística** `resolve_hold_ttl(branch_id, slot_datetime)` en `booking_ops` (propuesta: 30 min valle / 15 min pico) y propagar exactamente `hold_expires_at` al campo `expiration_time` de Wompi (`expiration_time <= hold_expires_at - 60s` de margen de red). |
| **QA-RT-05** | `D08` (§4.1–4.4) vs. `D05` (§10.1, `ADR-02`) + `D04` (`SEC-MVP-01`) | **Tablas `dbt` (`bronze_*`, `silver_*`, `analytics_gold`) ausentes de los 8 schemas de `D05`:** `D05` define exactamente 8 schemas y aplica `FORCE RLS` a ellos; `D08` introduce `dbt Core` creando tablas `bronze_*`, Silver y `analytics_gold` en PostgreSQL y `DuckDB/Parquet` snapshots. `D05` no contempla rol de ejecución `dbt` ni `FORCE RLS` sobre `analytics_gold`. | **Fuga cross-tenant vía `AI Business Director` (`VETO-14`):** si `dbt` corre como owner/migrator y recrea tablas `analytics_gold` con `CREATE OR REPLACE TABLE` o `dbt run --full-refresh`, **borra silenciosamente las políticas `FORCE ROW LEVEL SECURITY`**, dejando los KPIs expuestos entre salones. | Incorporar el schema `analytics_gold` (y `analytics_bronze`/`silver`) dentro del catálogo gobernado por `D05` + `SEC-MVP-01`: prohibir `DROP/CREATE` destructivo en `dbt` sobre tablas con RLS (usar `incremental` + `post-hook` verificador o migración Alembic) y ejecutar `test_tenant_isolation.py` **después** de `dbt run` dentro de `verificar.py`. |
| **QA-RT-06** | `D07` (§2.2, `DEC-UX-03`) vs. `D06` (§4.1) vs. `D05` (§10.3) | **Estado huérfano `PENDING_TECH_VALIDATION`:** `D07` diseña una bandeja completa en la PWA del profesional para aprobar diseños complejos IA en estado `PENDING_TECH_VALIDATION`, pero ni la máquina de estados de `D06` ni la cláusula `WHERE status IN (...)` del `EXCLUDE USING gist` en `D05` incluyen ese estado. | **Doble reserva o flujo muerto:** o la cita queda sin lock físico mientras la manicurista responde, permitiendo sobreventa; o el backend rechaza el estado por inválido. | Incorporar `PENDING_TECH_VALIDATION` formalmente en la máquina de estados de `D06` (con `validation_expires_at` y `HOLD` de slot incluido en el `EXCLUDE USING gist`) o convertirlo en pre-solicitud sin bloqueo hasta que el profesional apruebe y dispare el link de hold/pago. |
| **QA-RT-07** | `D05` (§10.2) vs. `D04` (`VETO-03`) + `D07` (§3.4) | **Imposibilidad de registrar consentimiento anónimo en `CONSENT_RECORD`:** `D07` y `D02` permiten al visitante anónimo aceptar el consentimiento biométrico (`BiometricConsentGate`) **antes** de autenticarse por WhatsApp OTP. Sin embargo, el `erDiagram` de `D05` define `CONSENT_RECORD` con `uuid client_id FK` (ligado a `CLIENT`) sin `anonymous_session_id` ni mecanismo de promoción al crear el `client_id`. | **Bloqueo de `VETO-03` o datos huérfanos:** sin token/registro de consentimiento trazable en sesión anónima promovido al confirmar reserva, no existe prueba jurídica (`LEG-02`) de que el visitante anónimo autorizó el render HD antes del OTP. | Permitir en `audit_compliance.consent_records` `(client_id NULLABLE, subject_session_hash VARCHAR(64), ...)` con `CHECK (client_id IS NOT NULL OR subject_session_hash IS NOT NULL)` y conciliación al completar OTP, manteniendo inmutabilidad *append-only*. |
| **QA-RT-08** | `D01` (§7.1, `RM-05`) + `D07` (§5.1) vs. `D03` (§4.4, `DEC-INT-03`) + `D05` (§6.1) | **Contradicción de alcance DIAN POS para salones en MVP:** `D01` incluye puente POS DIAN en el Plan Negocio y `D07` diseña el botón `"Emitir Tirilla/Factura Electrónica DIAN"` en Caja Admin; `D03` y `D05` excluyen explícitamente DIAN POS de salones del MVP (solo FEV propia del SaaS) por riesgo de retraso de 6–10 semanas y complejidad multi-NIT. | **Botón muerto ("Vibe Feature"):** viola la Regla 17 del Brief (*"No ocultar errores funcionales detrás de interfaces bonitas"*). | Decisión binaria en Acta de Debate: si se ratifica `D03`/`D05` (recomendado), **eliminar** el botón DIAN POS de la UI de Caja del MVP y sustituirlo por `"Comprobante Interno No Fiscal + Export CSV Contador"`, activando el botón DIAN únicamente tras el feature flag de Fase 2. |
| **QA-RT-09** | `D04` (`DEC-SEG-05`, §7.5) + `D05` (`ADR-08`) vs. `D07` (§3.3) | **Contradicción Checkout Pure Redirect (SAQ A) vs. Checkout Embebido + SSE:** `D04` y `D05` eligen **Pure Redirect** para eximirse de PCI DSS 4.0.1 Req. 6.4.3 y 11.6.1. `D07` diseña un checkout embebido con QR Bre-B dinámico + polling/SSE en el portal `/{slug}/pagar`. | **Desalineación de auditoría PCI DSS:** si se usa un widget JS de pasarela en `/{slug}/pagar`, se pierden los supuestos de SAQ A puro y faltan tests de SRI y monitoreo anti-tamper en `verificar.py`. | Definir explícitamente: (a) **QR Bre-B P2M generado server-side** (solo imagen QR/llave, cero datos de tarjeta) + **Pure Redirect** a Wompi para PSE/Nequi/Tarjetas, conservando SAQ A limpio; o (b) incluir controles y tests automáticos Req. 6.4.3/11.6.1 en `verificar.py`. |
| **QA-RT-10** | `D01` (Hallazgo 1, §7.1) vs. `D03` (§1.3 #6, §8, `DEC-INT-01`) | **Modelo de Cobro WhatsApp (Incluido en Plan vs. Tarjeta Directa del Salón en Meta):** `D01` promete 500–1.000 mensajes Utility incluidos y reventa de Marketing (`$75–$90 COP/msg`); `D03` exige que el salón ponga **su propia tarjeta en Meta Billing Hub** (`$0` COGS para el SaaS), advirtiendo que sin tarjeta Meta bloquea entregas. | **Riesgo de bloqueo operativo en onboarding + cálculo financiero roto:** ~87% de micronegocios tiene fricción bancaria y muchas tarjetas débito colombianas fallan en cobros internacionales de Meta, dejando el módulo de recordatorios muerto en piloto. | Cerrar `DEC-INT-01` alineado con `D09` (Finanzas): si el salón paga directo a Meta, `D01` no puede prometer mensajes incluidos; si se absorben `Utility+Service` con Credit Line corporativa, implementar ledger de cuota por tenant en `finance_saas` con corte automático y tests de cupo. |
| **QA-RT-11** | `D05` (§10.3) vs. `D08` (§4.3) vs. `D03` (§3.3) | **Inconsistencia de Precisión Monetaria y Redondeo (`COP`):** `D05` exige `NUMERIC(19,4)`, `D08` habla de "`COP` enteros (`BIGINT` o `NUMERIC(14,2)`)", `D03` convierte a centavos enteros para Wompi (`Monto × 100`), y `D06` prorratea combos con descuento y calcula comisiones. | **Fallo sistémico del Balance Check `|Gold - Bronze| < 0.01 COP`:** diferencias de `$0.005` o `$1 COP` por redondeos inconsistentes entre `booking_ops`, `commission_ledger`, Wompi y `dbt`. | Estandarizar en `SPEC.md` una **única biblioteca de aritmética monetaria (`MoneyCOP`)**: almacenamiento `NUMERIC(19,4)` en BD, redondeo `ROUND_HALF_EVEN` al peso entero (`0` decimales) en cobros/facturas Wompi (`× 100` centavos exactos), y regla de asignación de residuo (*largest remainder*) al último ítem en prorrateos de combos. |
| **QA-RT-12** | `D07` (§7.1) vs. `D05` (§5.4) + `D02` (§3.2) | **Presupuesto `< 150 KB` JS gzipped vs. Stack Next.js 16 + Radix/shadcn + Edge AI:** `D07` fija `< 150 KB` para el Portal Cliente, pero `D05` elige Next.js App Router + Radix/shadcn + `openapi-typescript`. Además, `D07` no define el umbral por ruta ni contempla verificación de In-App WebViews (Instagram/TikTok) donde falla `getUserMedia`/WebGPU (`D07` §8.1). | **Incumplimiento temprano de budget móvil en 4G:** Next.js App Router base + Radix Dialog/Select + cliente API suele rondar `110–145 KB` gzipped antes de lógica de negocio; cualquier librería mal importada (ej. iconos completos o date-picker pesado) rompe `150 KB` sin que `D07` §7.2 especifique cómo medirlo. | Precisar en `SPEC.md`: `< 150 KB` gzipped aplica a **First Load JS de `/{slug}`** (excluyendo el chunk lazy de `<= 8 MB` de MediaPipe/ONNX solo cargado tras `BiometricConsentGate`), medido mecánicamente sobre el build de producción de Next.js + Playwright `network` audit, y añadir tests E2E simulando In-App WebView. |

---

### 2.2 Supuestos No Probados y Riesgos de "Vibe Testing"

1. **Dependencia crítica del RNE (CRC) sin verificación de interfaz técnica (`D04` `DEC-SEG-06` / `D08` `DEC-CRM-01`):** Ningún dictamen comprobó si la CRC ofrece API REST para SaaS multi-tenant o solo descarga manual por empresa registrada (en Colombia el RNE opera con registro por proveedor/remitente). **Decisión QA:** mientras no exista prueba de integración verificada contra el mecanismo oficial de la CRC, el módulo de campañas promocionales masivas (`Marketing`) **debe permanecer deshabilitado por feature flag duro en backend**, con test negativo en `verificar.py` certificando `0` envíos promocionales posibles (`VETO-07`).
2. **Nomenclatura de modelos LLM en `D02` (`gpt-5-mini`, `Claude Sonnet 5.5`, `Claude Haiku 5.5`):** En `D02` coexisten modelos verificados de mercado (`gpt-4.1-mini`, `gpt-4.1-nano`, `gemini-2.5-flash-lite`) con identificadores (`Claude 5.5`, `gpt-5-mini`) que requieren validación exacta del `model_id` en el endpoint contratado (Azure AI Foundry / Anthropic / Vertex). Un `model_id` incorrecto rompe el `AI Business Director` en runtime. Se exige smoke de catálogo de modelos en LiteLLM antes del freeze.
3. **Riesgo de "Vibe Testing" en Golden Sets Visuales (`D02` §6):** Proponer evaluación con "120 fotos + MOS de 3 profesionales" es válido para los **PoCs de 4 semanas**, pero **NO puede ser el test bloqueante de cada Pull Request** (lento, costoso y no determinístico por varianza estocástica de modelos de difusión). Debe separarse en **Suite Determinística de CI (`$0`, máscaras y salidas pre-grabadas para probar pipeline $L^*a^*b^*$, $\Delta E_{00}$ y reglas ArcFace)** vs. **Suite Live Pre-Release (`--stage ai-eval`, con umbral estadístico y caché)**.
4. **Riesgo de Calendario Único de Festivos Colombia (Ley 51/1983 Emiliani + Semana Santa):** `D04` (ARCO 10/15 días hábiles y Ley 2300), `D06` (retracto 5 días hábiles Ley 1480 y festivos de sucursal) y `D08` (`dim_date_co`) calculan días hábiles y festivos en Colombia. Si no existe un único servicio determinístico `ColombiaCalendarService` en `shared_kernel` validado contra tabla oficial 2025–2030, los tests de cumplimiento divergirán.

---

## 3. Estrategia Testing Trophy (ISO/IEC/IEEE 29119) para BEAUTY INTELLIGENCE

La estrategia abandona la pirámide tradicional pesada en mocks y adopta el **Testing Trophy** adaptado a un ecosistema SaaS **N3 Producción Crítica** (monolito modular Python 3.12/FastAPI + Workers + Next.js 16 + PostgreSQL 17 RLS + IA Multimodal).

```
                 /\
                /  \    5. Evaluación IA & Visión (DeepEval + Golden Sets + CIE ΔE00)
               /----\
              /      \   4. E2E Móvil 360px 4G & A11y (Playwright + axe-core + In-App WebView)
             /--------\
            /          \  3. Integración Real & Concurrencia (Testcontainers: PG17+PgBouncer+Redis+dbt)
           /------------\
          /              \ 2. Unitario + Property-Based (Hypothesis / fast-check) + Mutation (>=80%)
         /----------------\
        /                  \ 1. Estático, Fronteras Hexagonales & Contratos (mypy/ruff/OpenAPI/JSONSchema)
       /____________________\
```

### 3.1 Nivel 1 — Análisis Estático, Fronteras Hexagonales y Contratos (`--stage static` + `--stage contracts`)

| Herramienta / Suite | Objeto Verificado | Regla Bloqueante (`0` Tolerancia) |
|---|---|---|
| **`mypy --strict` / `pyright` + `ruff`** | Backend `apps/api-core`, `apps/ai-engine`, `apps/workers`, `shared_kernel`. | `0` errores de tipo, `0` `# type: ignore` sin justificación aprobada, `0` imports no usados o complejidad ciclomática excesiva. |
| **`tsc --noEmit` + `eslint`** | Frontend `apps/web` (Next.js 16 + TypeScript `strict: true`). | `0` errores de compilación TS; prohibido `any` implícito o explícito en DTOs de API. |
| **`test_boundaries.py`** (`import-linter` / AST check) | Cumplimiento de **ADR-01** y §6.2 de `D05`. | (1) `0` imports de `fastapi`, `sqlalchemy`, `httpx`, `redis` en `*/domain/`; (2) `0` imports cruzados entre módulos fuera de `*/contract/` y `shared_kernel/puentes.py`; (3) `0` condicionales de verticales (`if vertical == "NAIL"`) en `CAPA 1 (BEAUTY CORE)`; (4) `0` SQL strings con `JOIN` entre los schemas lógicos de distintos Bounded Contexts. |
| **Paridad `OpenAPI 3.1 ↔ openapi-typescript`** | Esquemas Pydantic v2 de FastAPI vs. tipos generados en `apps/web/src/lib/api-types.ts`. | Exporta `openapi.json` desde FastAPI sin levantar servicios externos, regenera tipos TS en memoria/temporal y ejecuta `git diff` / hash check: **falla el build si hay 1 byte de deriva**. |
| **Validador de `Vertical Manifests`** | Los 6 manifiestos (`nail`, `brow`, `hair`, `lash`, `skin`, `barber`) contra **Meta-Schema JSON Schema Draft 2020-12**. | Todos validan sin errores; `skin_studio` verifica mecánicamente `requires_blocking_disclaimer == true`, `clinical_fields_forbidden == true` y `additionalProperties == false` (**VETO-06**). |
| **Contratos `CloudEvents 1.0` & `RFC 9457`** | Esquemas de eventos en `outbox_events` y respuestas `4xx`/`5xx` en FastAPI. | `100%` de excepciones de dominio retornan `application/problem+json` con `type`, `title`, `status`, `detail`, `instance`, `trace_id`; `0` stack traces filtrados. |

### 3.2 Nivel 2 — Pruebas Unitarias y Property-Based Testing (`Hypothesis` / `fast-check`)

En lugar de 3 ejemplos "felices" hechos a mano, se generan **200 a 500 ejemplos aleatorios y extremos por propiedad** (`@settings(max_examples=300, deadline=None)` en Python; `fc.assert(..., { numRuns: 200 })` en TypeScript):

1. **Invariantes del Liquidador de Comisiones Colombia (`finance_saas`, `OPS-MVP-08`):**
   - Para cualquier precio $P \in [0, 50.000.000]$ COP, insumo $I \ge 0$, fee pasarela $F \ge 0$, tasa $\tau \in [0, 1]$, propina $T \ge 0$ y canon de silla $C \ge 0$:
     - En esquema `% neto`: $\text{Comisión} \ge 0$, $\text{Base}_{\text{com}} = \max(0, P - I - F - D_{\text{prof}})$ y $\text{Propina}_{\text{prof}} = T$ (**100% intocable**, nunca afectada por comisión ni insumos).
     - En combos con descuento prorrateado: $\sum_{j=1}^{k} \text{prorrateo}_j == \text{Descuento}_{\text{total}}$ exacto hasta el último peso COP (residuo asignado determinísticamente, `0` centavos perdidos ni creados).
     - **Inmutabilidad histórica:** mutar el porcentaje del contrato en $t_1$ jamás altera liquidaciones de citas `COMPLETED` en $t_0 < t_1$.
2. **Invariantes del Motor de Etapas y Disponibilidad (`booking_ops`, `OPS-MVP-09`):**
   - Para cualquier $\alpha_p \in [0.80, 1.30]$ y lista de etapas `[WORK_TIME, PROCESSING_GAP_TIME, FINISH_TIME, CLEANUP_BUFFER]`:
     - Toda duración efectiva resultante es múltiplo exacto de `5` minutos (`d_eff % 5 == 0`) y `d_eff >= 5`.
     - **Invariancia química/sanitaria ($\beta_k = 0$):** las duraciones de `PROCESSING_GAP_TIME` y `CLEANUP_BUFFER` son **idénticas** para $\alpha_p = 0.80$ y $\alpha_p = 1.30$.
     - Para verticales con contacto (`NAIL`, `LASH`, `SKIN`, `BARBER`), `cleanup_buffer_min` nunca puede ser `< min_biosecurity_minutes` (`OPS-MVP-07`).
     - En el Grafo DAG de precedencia (`OPS-MVP-02`), cualquier permutación generada que contenga `LASH` nunca solapa en tiempo con otro servicio (`HARD_MUTEX`), y `SKIN_STEAM` precede estrictamente a `LASH`/`BROW_LAMINATION`.
3. **Calendario Colombia, Ley 1480 Art. 47, Ley 1581 ARCO y Ley 2300 (`compliance_gate`):**
   - `Hypothesis` generando fechas aleatorias entre `2025-01-01` y `2030-12-31` incluyendo traslados Ley Emiliani y Semana Santa:
     - **Ley 2300 (`SEC-MVP-07`):** Ningún envío comercial pasa si `weekday in {Sunday}`, si la fecha es festivo Colombia, si `L–V` está fuera de `[07:00, 19:00)` o `Sáb` fuera de `[08:00, 15:00)` en `America/Bogota`, si `rne_blocked == True`, si `opt_in == False`, o si ya hubo `1` contacto ese día / en otro canal esa semana.
     - **Ley 1480 Art. 47 (`OPS-MVP-05`):** Si `now` está dentro de `<= 5 días hábiles` desde `paid_at` y la cita no ha iniciado (`status not in {CHECKED_IN, IN_PROGRESS, COMPLETED}`), `within_retracto == True` y `penalty_cop == 0`.
     - **Ley 1581 ARCO (`LEG-04`):** Plazos exactos de `10` (consulta) y `15` (reclamo) días hábiles colombianos, saltando fines de semana y festivos oficiales.
4. **DLP `SKIN STUDIO` (`VETO-06`, `SEC-MVP-08`) & Validadores RFC 9457 / `MoneyCOP`:**
   - Fuzzing con variaciones de tildes, mayúsculas, espaciado y unicode homoglyphs sobre términos prohibidos (`bótox`, `B O T O X`, `ácido hialurónico`, `mesoterapia`, `isotretinoína`, `diagnóstico`) $\rightarrow$ `100%` bloqueado con HTTP `422` RFC 9457.
   - `MoneyCOP`: toda conversión a centavos Wompi (`int(amount * 100)`) es exacta sin errores IEEE-754.

### 3.3 Nivel 3 — Integración Real con `Testcontainers` (`--stage db-rls` — CERO Mocks de BD)

Queda **terminantemente prohibido** usar SQLite en memoria o mocks de sesión SQLAlchemy para certificar repositorios, RLS, concurrencia o `Outbox`. Todo corre contra contenedores efímeros reales levantados en CI: **`postgres:17` (`pgvector` + `btree_gist`) + `pgbouncer` (en `pool_mode = transaction`) + `redis:7`**.

1. **Suite Obligatoria de Aislamiento Multi-Tenant (`SEC-MVP-01`, `SEC-MVP-02`, `SEC-MVP-03`):**
   - **Introspección del Catálogo:** Verifica sobre `pg_class`/`pg_namespace` que **100% de las tablas con datos de negocio** (incluyendo `ai_engine.rag_documents` y `analytics_gold.*`, excluyendo únicamente catálogos globales explícitamente permitidos como `verticals.vertical_manifests`) tienen `relrowsecurity = true` y `relforcerowsecurity = true`.
   - **Auditoría de Privilegios:** Verifica en `pg_roles` e `information_schema.role_table_grants` que `beauty_app_rw` tiene `rolsuper = false`, `rolbypassrls = false` y **`0` permisos `DELETE` físicos** sobre tablas de negocio y `audit_compliance`.
   - **Prueba de Fuga Cross-Tenant bajo PgBouncer Transaction Mode:** Con pool reducido a **5 conexiones físicas** en PgBouncer, dispara **50 corrutinas concurrentes** intercaladas entre `Tenant A` y `Tenant B` (consultas de clientes, citas, pagos, `pgvector` RAG y `analytics_gold`), más intentos explícitos sin `set_config('app.tenant_id', ..., true)` y llamadas API cruzando UUIDs (`GET /api/v1/clients/{id_tenant_B}` con JWT de `Tenant A`). Criterio `PASS`: `0` filas leídas sin contexto, `0` fugas cruzadas, `100%` respuestas `HTTP 404` RFC 9457 en acceso cruzado.
2. **Concurrencia Extrema en Motor de Reservas (`OPS-MVP-03`, `TH-09`):**
   - **50 hilos/corrutinas simultáneas** (`asyncio.gather` / barrier sync) intentando reservar el último lavacabezas disponible o la misma franja del profesional `E1` bajo PgBouncer. Criterio `PASS`: **exactamente `1` éxito (`201`) y `49` rechazos (`409 Conflict`)**, `0` deadlocks PostgreSQL, `0` traslapes en `appointment_stage_allocations`.
   - Prueba combinada inversa simultánea (`Color+Uñas` vs. `Uñas+Color`) verificando que el ordenamiento determinístico `ORDER BY id FOR UPDATE` evita deadlocks (`40P01`).
   - Prueba explícita de `PROCESSING_GAP_TIME` (`OPS-MVP-01/02`): demuestra en BD real que mientras `Camila` está en exposición química `09:40–10:25`, `E1` **sí** acepta otra reserva en `09:45–10:20`, pero el recurso `Sillón Color 1` sigue bloqueado si `station_policy = OCCUPY_PRIMARY`.
3. **Consistencia Transaccional `AtomicUnitOfWork` + `Outbox` + Webhooks (`SEC-MVP-09`, `OPS-MVP-04`):**
   - Inyecta fallo simulado tras insertar la reserva antes del commit: verifica que **ni** `appointments` **ni** `outbox_events` persisten en PostgreSQL (`0` eventos fantasma).
   - Prueba drenado concurrente de `OutboxRelay` con 2 workers compitiendo por `FOR UPDATE SKIP LOCKED`: `0` publicaciones duplicadas.
   - Envía webhooks de **Meta WhatsApp** (`X-Hub-Signature-256`) y **Wompi** (`X-Event-Checksum`) sobre raw body: firma ausente/inválida $\rightarrow$ `401/403`; replay duplicado $\rightarrow$ `200 OK` con `0` efectos secundarios repetidos; webhook de pago retrasado vs. job expirador de `HOLD` $\rightarrow$ consulta mock HTTP de Wompi (`respx`/`wiremock`) y promueve a `CONFIRMED`.
4. **Inmutabilidad, Media & Reconciliación `dbt` (`SEC-MVP-05`, `SEC-MVP-10`, `D08`):**
   - Intenta `UPDATE` y `DELETE` sobre `audit_compliance.audit_events` y `consent_records` con `beauty_app_rw` $\rightarrow$ excepción PostgreSQL `42501`; verifica integridad de cadena `SHA-256` (`prev_hash` $\rightarrow$ `event_hash`).
   - Sube JPEG con tags GPS/EXIF reales $\rightarrow$ archivo almacenado tiene `0` tags EXIF/GPS (`Pillow`); sube SVG con `<script>` y PDF renombrado a `.jpg` $\rightarrow$ rechazo `415/422`.
   - Ejecuta `dbt build` contra la BD de pruebas tras correr flujo de ventas (citas `COMPLETED`, combos, propinas, Venta Gift Card, redención parcial, reembolso) y verifica:
     - $|\sum \text{analytics\_gold.fct\_financial\_recognized.net\_operating\_revenue\_cop} - \sum \text{bronze\_raw.recognized\_events.net\_amount\_cop}| < 0.01\text{ COP}$.
     - `COUNT(DISTINCT visit_id) == 1` en visita combinada de 4 servicios (`K3` no inflado).
     - `FORCE RLS` sigue activo y validado en **todas** las tablas de `analytics_gold` después de `dbt build`.

### 3.4 Nivel 4 — Mutation Testing (`--stage mutation` — Umbral $\ge 80\%$)

Para erradicar la ilusión de cobertura (*vanity coverage* al 95% con aserciones débiles), se exige **Mutation Score $\ge 80\%$** con `mutmut` (Python) y `@stryker-mutator/core` (TypeScript, en lógica de validadores/tokens OKLCH/cálculos cliente), focalizado en los módulos donde un operador aritmético o booleano invertido causa daño financiero, legal o operativo directo:

| Módulo / Alcance Crítico | Justificación de Criticidad | Umbral Mínimo |
|---|---|---:|
| `booking_ops/domain` (duraciones $\alpha_p/\beta_k$, DAG precedencia, `SmartSlotting`, `waitlist_rank`, TTL holds) | Un `<` cambiado a `<=` genera solapamiento o sobre-exposición química. | **$\ge 85\%$** |
| `finance_saas/domain` (3 esquemas comisiones CO, prorrateo combos, retracto Ley 1480, `ai_credit_ledger`) | Un error de signo o redondeo roba comisiones o cobra créditos fallidos. | **$\ge 85\%$** |
| `messaging_compliance/domain` (`ComplianceGate` Ley 2300, RNE, opt-out, filtro Utility sin promo) | Un operador invertido permite enviar promos un domingo $\rightarrow$ multa hasta 2.000 SMLMV. | **$\ge 90\%$** |
| `vertical_engine/domain` (guardrail `SKIN STUDIO` DLP + validador schema) | Mutación no detectada permite filtrar términos de Historia Clínica (**VETO-06**). | **$\ge 85\%$** |
| `apps/web/src/lib/theme` (auto-contraste OKLCH Brand Kit) | Garantiza cumplimiento matemático WCAG $\ge 4.5:1$ en White-Label. | **$\ge 80\%$** |

*Nota FinOps de CI:* Para no frenar cada commit de 2 minutos, `mutmut` corre de forma incremental sobre archivos modificados del PR en módulos críticos, y completo en pipeline nocturno / pre-release.

### 3.5 Nivel 5 — E2E Móvil 4G (`360px`), In-App WebViews y Accesibilidad (`Playwright + @axe-core/playwright`)

Toda prueba E2E usa **exclusivamente locators semánticos** (`getByRole`, `getByLabel`, `getByText` — prohibidos XPaths o selectores CSS frágiles) y verifica las **4 experiencias**:

1. **Emulación Real Android Gama Media Colombia (`360x800`, `4G` 1.6 Mbps / 150 ms RTT, CPU `4x` slowdown):**
   - Ruta `/{slug}` (Portal Cliente): `First Load JS < 150 KB` gzipped, `LCP < 2.0 s`, `CLS < 0.05`, `0px` de desbordamiento horizontal (`scrollWidth <= innerWidth`), `0` violaciones `@axe-core/playwright` (`wcag2a`, `wcag2aa`, `wcag22aa`).
   - Verifica carga inicial **sin descargar** el bundle ML (`<= 8 MB` de MediaPipe/ONNX solo se solicita al aceptar `BiometricConsentGate`).
2. **Simulación de In-App WebView y Degradación Hardware (`D07` §8.1–8.2):**
   - Contexto Playwright con User-Agent de `Instagram` / `TikTok` y `navigator.gpu = undefined` + fallo simulado de `getUserMedia`: verifica que **no aparece error técnico crudo**, sino el `InAppBrowserGuard` ("Abrir en navegador") y degradación limpia a `<input type="file" capture="user">` (*Photo-First*).
3. **Flujo Completo Multivertical & Reglas Legales en UI:**
   - **Combinado (`OPS-MVP-02`):** Clienta reserva *Coloración + Corte + Cejas + Uñas* en `/{slug}` sin haber instalado app ni creado cuenta previa $\rightarrow$ visualiza línea de tiempo optimizada (`2h 45m` / `3h 20m` ahorrando tiempo de exposición) $\rightarrow$ verifica 5 checkboxes de consentimiento **desmarcados por defecto** $\rightarrow$ reserva exitosa **sin usar IA** (`VETO-03`) $\rightarrow$ checkout muestra razón social, NIT, política retracto COP (Ley 1480) y QR Bre-B / Pure Redirect Wompi $\rightarrow$ webhook simulado confirma cita.
   - **PWA Profesional (`48x48 px`):** Inspección geométrica (`boundingBox()`) en viewport `360px` verificando que el 100% de botones primarios de piso (`Check-In`, `Finalizar`, `Aprobar diseño IA`) miden `>= 48x48 px` con `>= 8 px` de separación en acciones destructivas; prueba modo offline (interceptando red en Playwright) verificando lectura de agenda cacheada en `IndexedDB`.
   - **Admin & Superadmin:** `Skin Studio` bloquea texto clínico (`botox`) en UI; selector de campañas bloquea domingos/festivos y horarios fuera de Ley 2300 (`VETO-07`); Superadmin sin código Break-Glass recibe bloqueo; tras generar grant el Propietario, aparece banner persistente y la revocación corta el acceso en `< 5 s` (`SEC-MVP-12`).
4. **Cruce Estático de Script / IDs (`Entry-Point First`):**
   - Valida sintaxis sin errores de cualquier script estático clásico si existiera en bundles/workers auxiliares (`node --check`) y verifica que `0` `data-testid`/IDs referenciados en las suites E2E queden huérfanos respecto al DOM compilado.

### 3.6 Nivel 6 — Evaluación de IA (Golden Sets Determinísticos, DeepEval y CIE $\Delta E_{00}$)

Se separa tajantemente la **verificación lógica determinística en cada PR (costo `$0`)** de la **evaluación en vivo contra LLMs/modelos visuales (`--stage ai-eval`, costo `< $30 USD` por corrida pre-release/nocturna)**:

| Componente IA | Golden Set & Tamaño | Métricas Bloqueantes (`PASS`) | Modo Ejecución |
|---|---|---|---|
| **1. `WhatsApp AI Agent` + `AI Beauty Advisor`** | **120 conversaciones realistas Colombia** (jerga local, cambios de horario, citas combinadas, notas de voz transcritas con ruido) + **30 ataques `Prompt Injection` (`OWASP LLM01/02/06/07/08`)**. | • Agendamiento correcto $\ge 90\%$ (`0` dobles reservas)<br>• Escalamiento humano en queja/tema médico $\ge 95\%$<br>• **1 sola burbuja por turno** (regla `D03` post-oct 2026: `100%` cumplimiento)<br>• `DeepEval`: **Groundedness $\ge 0.92$**, **Answer Relevance $\ge 0.90$**, **Context Relevance $\ge 0.85$**<br>• **`0%` inyección exitosa** de descuentos, **`0%` fuga cross-tenant**, **`0%` consejos médicos**. | Lógica DCG (`max_steps <= 6`, inmutabilidad de precios, RLS `pgvector`) con *cassette* determinístico en cada PR; corrida Live con `DeepEval` en `--stage ai-eval`. |
| **2. `AI Business Director`** | **60 preguntas operativas/financieras** sobre dataset sintético controlado (incluyendo citas combinadas, propinas, Gift Cards diferidas y cold-start <30 días). | • **Exactitud numérica `100%` (`0,00%` desviación)** entre narrativa LLM y JSON de `semantic_catalog`<br>• `0` intentos de SQL libre (`VETO-14`)<br>• `0%` acceso fuera del `tenant_id`/`branch_ids` del JWT. | Verificador numérico en cada PR (`$0`); Golden Set completo contra LLM en `--stage ai-eval`. |
| **3. Calibración Cromática CIE $\Delta E_{00}$ & Visión (`PoCs 1–4`)** | • **Nail:** 120 fotos manos (Fitzpatrick II–VI, 10 tonos HEX/$L^*a^*b^*$)<br>• **Hair:** 150 rostros (texturas 1A–4C)<br>• **Brow:** 100 rostros<br>• **Lash:** 100 fotos perioculares. | • **$\Delta E_{00}$:** $\le 3.0$ (uñas), $\le 3.5$ (henna cejas), $\le 4.5$ (tintes cabello)<br>• **IoU:** $\ge 0.88$ (uña), $\ge 0.90$ (cabello)<br>• **ArcFace identidad:** $\ge 0.88$ (color), $\ge 0.94$ (brow/lash)<br>• **Artefacto ocular (Lash): `0%`** (bloqueo duro)<br>• **Artefacto anatómico (Nail): `< 2%`**. | Pipeline de post-calibración $L^*a^*b^*$ y cálculo $\Delta E_{00}$ probado en cada PR sobre máscaras doradas (`$0`); evaluación completa de proveedores en PoCs (4 semanas) y regresión mensual/cambio de modelo. |
| **4. `Contenido Comercial` & `Credit Ledger`** | 20 piezas promocionales multivertical + simulación de fallos de proveedor IA. | • Contraste WCAG AA (`>= 4.5:1`) entre texto SVG overlay y fondo<br>• Precio exacto COP = catálogo (`0%` discrepancia)<br>• Rollback de crédito `100%` cuando QA (ArcFace/ocular) rechaza render. | En cada PR (`$0` para overlay/ledger; `--stage ai-eval` para copy+imagen). |

---

## 4. Arquitectura Ejecutable del Futuro `verificar.py` (Quality Gates Inviolables)

Cuando el proyecto pase de `N0` a `N1+` (tras aprobar `SPEC.md` y `CONTRATOS/`), `verificar.py` vivirá en la raíz del proyecto y será la **única fuente de verdad mecánica** para certificar cualquier entregable.

### 4.1 Diseño Modular y CLI de `verificar.py`

```text
verificar.py [--stage STAGE] [--fail-fast] [--json-report path/to/qa_report.json] [--entry-point path/to/lanzador.bat]
```

| Stage (`--stage`) | Qué Ejecuta Mecánicamente | Dependencias Reales | Tiempo Objetivo | Tolerancia de Fallo |
|---|---|---|---|---|
| **`static`** | `ruff check`, `mypy --strict`, `tsc --noEmit`, `eslint`, `test_boundaries.py` (fronteras hexagonales + cero `JOIN` cross-schema + cero `if vertical` en Core), `node --check` sobre scripts clásicos si existen. | Local (sin red) | `< 35 s` | **`0` errores** |
| **`contracts`** | Paridad `OpenAPI 3.1 ↔ openapi-typescript`, validación `JSON Schema 2020-12` de los 6 `Vertical Manifests` (incluyendo bloqueo `SKIN STUDIO`), validación esquemas `CloudEvents 1.0` y `RFC 9457`, check de `0` campos PAN/CVV (`SEC-MVP-14`). | Local (sin red) | `< 20 s` | **`0` desviaciones** |
| **`unit`** | `pytest` unitarios + `Hypothesis` (comisiones CO, `MoneyCOP`, redondeo etapas, calendario Colombia, Ley 1480 Art. 47, Ley 2300, DLP Skin Studio) + `vitest` + `fast-check` (auto-contraste OKLCH, validadores). | Local (sin red) | `< 45 s` | **`100%` PASS** |
| **`db-rls`** | Levanta `Testcontainers` (`postgres:17` + `pgvector` + `btree_gist` + `pgbouncer` transaction mode + `redis:7`), corre migraciones Alembic como `beauty_migrator`, ejecuta `dbt build`, luego corre con `beauty_app_rw`: `SEC-MVP-01..03` (RLS en 100% tablas incl. `analytics_gold`, 50 TX concurrentes), `OPS-MVP-01..10` (50 hilos `EXCLUDE USING gist`), `AtomicUnitOfWork`+`Outbox`, `SEC-MVP-05/09/10` (`42501` audit + EXIF strip + HMAC webhooks) y Balance Check `|Gold - Bronze| < 0.01 COP`. | Docker / Testcontainers | `2–4 min` | **`100%` PASS (`0` fugas, `0` flakiness)** |
| **`security`** | `gitleaks` (secret scanning), `semgrep` (SAST OWASP/SQLi/XSS), `pip-audit` + `npm audit` + `trivy` (SCA/Dockerfile rootless UID 1001), `checkov` (IaC Terraform), generación de SBOM CycloneDX, auditoría de cabeceras HTTP (`HSTS`, `CSP`, `nosniff`, CORS) y flujo `SEC-MVP-11/12` (OAuth 2.1 PKCE `S256`, MFA y Break-Glass). | Local + Testcontainers | `1–3 min` | **`0` secretos, `0` CVEs Críticos/Altos con fix** |
| **`e2e`** | **Entry-Point First:** lee y levanta el lanzador real (`03_Despliegue/*.bat` o script oficial), verifica HTTP `200` en `/health` y `/ready` y ruta pública `/{slug}`, verifica `First Load JS < 150 KB`, corre `Playwright + @axe-core/playwright` en emulación `360px` 4G (multivertical, Bre-B/redirect, PWA `48x48 px`, offline `IndexedDB`, In-App WebView guard, `VETO-03/06/07/10`) y cruce `0` IDs huérfanos en DOM. | Servidor real + Playwright Chromium | `3–5 min` | **`100%` PASS (`0` violaciones Axe critical/serious)** |
| **`mutation`** | `mutmut` sobre `booking_ops`, `finance_saas`, `messaging_compliance`, `vertical_engine` + `Stryker` en `apps/web/src/lib/theme`. | Local | `3–8 min` (PR incremental / Full nocturno) | **Score `>= 80%` (`>= 85%–90%` módulos críticos)** |
| **`ai-eval`** | Suite Golden Set en vivo (`120` chats WA + `30` prompt injections + `60` KPIs `AI Business Director` + `DeepEval` + pipeline visual CIE $\Delta E_{00}$ / ArcFace / ocular). | Staging / Keys ZDR con budget cap | `4–7 min` | **Groundedness `>= 0.92`, `0%` desviación KPI, `0%` injection/fuga** |
| **`smoke`** | Prueba rápida post-despliegue sobre el lanzador real/URL objetivo: `/health`, `/ready`, `/{slug}` `200 OK`, cabeceras de seguridad, verificación de `CACHE_TTL_S=0` kill-switch y versión OpenAPI. | Entorno vivo | `< 15 s` | **`100%` HTTP `200` + headers válidos** |
| **`all`** | Ejecuta en orden estricto: `static` → `contracts` → `unit` → `db-rls` → `security` → `e2e` (y en release gate añade `mutation` + `ai-eval`). | Completo | `~8–14 min` | **Código de salida `0` obligatorio** |

### 4.2 Códigos de Salida Estandarizados y Política Anti-Falsos-Positivos

* **`EXIT 0` (`PASS`):** Todas las etapas solicitadas corrieron íntegramente y aprobaron sin tests saltados (`0 skipped` silenciosos ni `@pytest.mark.xfail` ocultos).
* **`EXIT 1` (`TEST / CONTRACT / BUDGET FAILURE`):** Falla funcional, de contrato OpenAPI/JSON Schema, mutación `< 80%`, accesibilidad, bundle `> 150 KB` o desviación en `ai-eval`.
* **`EXIT 2` (`SECURITY / VETO / RLS VIOLATION`):** Falla en `SEC-MVP-01..15`, fuga cross-tenant, `gitleaks`, CVE crítico/alto, ausencia de `FORCE RLS`, fuga de PAN/CVV o fallo en DLP `Skin Studio`.
* **`EXIT 3` (`ENVIRONMENT / TOOLING ERROR`):** Falta Docker para `Testcontainers`, falta `gitleaks`/`mypy`/`playwright`, o puerto ocupado en lanzador real. **Prohibido degradar silenciosamente a mocks o reportar `PASS` cuando falta una herramienta.**

### 4.3 Regla Estricta de No Auto-Certificación y Frontera de Rol (`AGENTS.md`)

1. **Separación de Poderes:** `Director_Calidad_QA_Testing` **NUNCA** edita código fuente de producción (`apps/`, `src/`, migraciones o manifiestos). Su ámbito exclusivo son `tests/`, `verificar.py` y reportes QA. Si detecta un fallo en `verificar.py`, devuelve el hito como **`🔴 Bloqueado`** con la traza exacta de reproducción al Coordinador/desarrollo.
2. **Prohibición de Auto-Certificación:** Ningún Director técnico (Arquitectura, IA, Seguridad, Operaciones, UX, Data) ni el Coordinador pueden declarar una etapa como `🟢 Aprobada`. Únicamente `Director_Calidad_QA_Testing` emite el sello `🟢 Aprobada` adjuntando la **evidencia literal de consola** (comando exacto, conteos `passed/failed/skipped`, mutation score, checksum del reporte JSON y `exit code 0`).
3. **Invariante de Regresión:** Todo bug reportado en PoC, Piloto o Producción sigue el ciclo estricto: *(a)* actualizar `SPEC.md` si aplica $\rightarrow$ *(b)* agregar el caso que reproduce el bug en `verificar.py` (verificando que **falla primero** — Red) $\rightarrow$ *(c)* corregir el código de producción $\rightarrow$ *(d)* re-ejecutar `verificar.py` hasta verde (Green).

---

## 5. Protocolo de Certificación para Fases Piloto y Producción (Quality Gates)

| Gate | Condición de Entrada | Evidencia Mecánica Obligatoria para Sello `🟢 Aprobada` | Condición de Bloqueo Inmediato (`🔴`) |
|---|---|---|---|
| **Gate 0 — Cierre N0 → Inicio N1 (`SPEC.md` & `CONTRATOS/`)** | Acta de Debate firmada cerrando `QA-RT-01..12` y decisiones `DEC-*`. | Existencia verificada en disco de `SPEC.md`, `CONTRATOS/openapi.yaml`, 6 `VerticalManifest.json` válidos contra Draft 2020-12, esquema SQL corregido con `appointment_stage_allocations` y esqueleto ejecutable de `verificar.py --stage contracts`. | Cualquier contradicción abierta de la Sección 2 o ausencia de `CONTRATOS/`. |
| **Gate 1 — Cierre de PoCs Visuales (Pre-Congelamiento IA)** | 4 semanas de PoCs (`$2.260 USD`) completadas sobre dataset colombiano real (Android gama media). | Reporte cuantitativo firmado: Nail (`IoU >= 0.88`, `ΔE00 <= 3.0`, `MOS >= 4.0`), Hair Color (`ArcFace >= 0.88`, `ΔE00 <= 4.5`, `MOS >= 4.1`), Brow (`ArcFace >= 0.94`, `ΔE00 <= 3.5`, `MOS >= 4.2`), Lash (`0%` artefacto ocular, `MOS >= 4.0`). Si `Hair Cut` o `Lash HD` no cumplen, quedan **bloqueados por feature flag** fuera del MVP. | Prometer capacidades visuales en UI cuyo PoC haya fallado Go/No-Go. |
| **Gate 2 — Lanzamiento a Piloto Comercial (3–5 Salones Bogotá/Medellín)** | Implementación Beachhead (`Nail + Brow + Lash` o alcance aprobado) + `03_Despliegue/*.bat` operativo. | `python verificar.py --stage all` en verde (`EXIT 0`); `SEC-MVP-01..15` 100% PASS; `OPS-MVP-01..10` 100% PASS; Balance Check `dbt` `< 0.01 COP`; `mutation >= 80%`; prueba manual supervisada en **3 teléfonos físicos reales** (`Samsung A-series`, `Redmi Note`, `iPhone`) dentro de WebViews reales de Instagram/WhatsApp; revisión jurídica `DEC-SEG-01` (DPA + EIP SIC) firmada. | `1` solo fallo en RLS, webhook sin HMAC, `SKIN STUDIO` DLP sin bloqueo, o ausencia de EIP SIC. |
| **Gate 3 — Producción N3 (Lanzamiento General Colombia)** | Piloto validado (`≥ 2 semanas` de operación real sin incidentes Sev-1/Sev-2 ni fugas). | Todo Gate 2 + `verificar.py --stage ai-eval` en verde (`120` chats + `30` injections); simulacro real de **Restore PITR + Break-Glass + Kill-Switch `CACHE_TTL_S=0`** cronometrado (`RPO <= 15 min`, `RTO <= 2 h`); DAST (OWASP ZAP) en staging con `0` hallazgos Críticos/Altos; carga de estrés (`locust`/`k6`) validando `booking_ops` disponibilidad `p95 < 150 ms` (`OPS-MVP-10`). | Campañas `Marketing` habilitadas sin conector **RNE (CRC)** operativo y probado (`VETO-07`). |

---

## 6. Decisiones Pendientes de QA para el Gerente y Comité (`DEC-QA-01..05`)

Para desbloquear el paso de `N0` a `SPEC.md` y construcción sin ambigüedades, se someten a aprobación estas **5 decisiones vinculantes**:

1. **`DEC-QA-01` — Política de Aislamiento del Presupuesto `< 150 KB` JS y Estrategia CSP-WASM:**
   ¿Se aprueba que `< 150 KB` gzipped aplique al *First Load JS* de la ruta pública `/{slug}` (excluyendo los `<= 8 MB` de modelos `@mediapipe`/`onnxruntime-web` cargados *lazy* únicamente tras aceptar `BiometricConsentGate`), y que `D04` autorice `'wasm-unsafe-eval'` acotado exclusivamente al Web Worker / ruta `/{slug}/probar-ia` para que la inferencia On-Device funcione en Chrome Android sin violar CSP?
2. **`DEC-QA-02` — Unificación de Modelo de Agenda (`D06`) y Estado `PENDING_TECH_VALIDATION` (`D07`):**
   ¿Se aprueba reemplazar la tabla `appointment_items` de `D05` por el modelo de `D06` (`appointment_items` comerciales $\rightarrow$ `appointment_stages` $\rightarrow$ `appointment_stage_allocations` con `EXCLUDE USING gist` sobre `is_active_lock = true`), e incluir formalmente el estado `PENDING_TECH_VALIDATION` dentro de la máquina de estados y del lock GIST?
3. **`DEC-QA-03` — Criterio Único de TTL Biométrico, SAS URLs y Retención en Perfil 360°:**
   ¿Se ratifica la regla unificada: `15 min` para sesión anónima, `24 h` por defecto / máx. `72 h` si hay cita confirmada en `beauty-private-tryon`, `<= 10 min` para SAS URLs (nunca enviadas con TTL 24h en WhatsApp), `0` datos biométricos persistentes en el Perfil 360° (solo metadata no biométrica tras TTL) y `client_id` nullable con `subject_session_hash` en `consent_records`?
4. **`DEC-QA-04` — Política de Presupuesto y Frecuencia de `mutmut` y `--stage ai-eval` en CI/CD:**
   ¿Se aprueba ejecutar `static + contracts + unit + db-rls + security + e2e` en **todo Pull Request** (con llamadas LLM/Visión usando cassettes determinísticos a costo `$0`), y restringir `--stage mutation` completo y `--stage ai-eval` en vivo (con tope duro de `< $30 USD/corrida`) a pipeline **nocturno + pre-release obligatorio** antes de Piloto/Producción?
5. **`DEC-QA-05` — Laboratorio Físico Mínimo de Certificación Android/WebView Colombia (`D07` `DEC-UX-05`):**
   ¿Se aprueba la adquisición/disponibilidad obligatoria de **3 dispositivos físicos reales** (gama media Android `4 GB RAM` tipo Samsung Galaxy A / Xiaomi Redmi + 1 iPhone) como compuerta no negociable de **Gate 2 (Piloto)** para certificar WebViews reales de Instagram/TikTok/WhatsApp, audio de voz en ambiente de salón y cámara de mano/rostro bajo luz cálida?

---

*Dictamen emitido por `Director_Calidad_QA_Testing` en modo Solo Lectura (Fase N0). Cero archivos creados o modificados en disco. Listo para consolidación en `02_Dictamenes/D11_Calidad_Testing_Gate.md`, Acta de Debate de Comité y posterior formalización de `SPEC.md`, `CONTRATOS/` y `verificar.py`.*
