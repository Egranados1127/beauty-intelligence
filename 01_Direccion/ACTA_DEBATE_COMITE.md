# ACTA DE DEBATE RED-TEAM DEL COMITÉ DIRECTIVO — BEAUTY INTELLIGENCE (v2.0)

**Fecha:** 2026-11-29  
**Instancia:** Comité de Dirección Ampliado — Fase N0 (Pre-Especificación / Primer Entregable Obligatorio)  
**Marco Rector:** `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md` (Secciones 2, 16, 17 y 18) y `AGENTS.md` (Constitución del Súper Equipo)  
**Estado:** Consolidado — Pendiente de ratificación ejecutiva del Gerente General antes de redactar `SPEC.md`

---

## 1. Propósito y Reglas del Debate

En estricto cumplimiento de la **Sección 16 (Protocolo de Debate)** del Brief v2.0, los Directores no se limitaron a aprobar propuestas ajenas. Cada especialista emitió un dictamen independiente (`D01` a `D12`) y luego el Comité ejecutó una auditoría cruzada (*Red-Team*) coordinada por el **Director General de Producto y Estrategia**, con **Auditoria Transversal QA (`D11`)**, **Poder de Veto de Seguridad/Legal (`D04`)** y **Poder de Veto Financiero (`D09`)**.

> **Convención de Rigor Epistémico (Sección 17 del Brief):**
> - `[VERIFICADO]` Hecho respaldado en fuentes oficiales, documentación técnica o cálculo determinístico verificado en `D01`–`D12`.
> - `[INTERPRETACIÓN]` Traducción técnica de normativa colombiana sujeta a validación jurídica formal antes del Piloto (`DEC-SEG-01`).
> - `[ESTIMADO]` Orden de magnitud técnico (latencia, tokens, almacenamiento, desarrollo) basado en benchmarks o SKUs Azure (`East US 2`).
> - `[HIPÓTESIS]` Supuesto comercial o de adopción sujeto a validación empírica en campo (`n=40` entrevistas + `n>=200` encuesta Van Westendorp).
> - `[BRECHA]` Dato no observable públicamente que exige prueba de concepto (PoC), validación legal o confirmación con proveedor.

---

## 2. Composición del Comité y Dictámenes Base Auditados

| Rol en Brief v2.0 / Constitución | Dictamen Base | Rol en Debate Red-Team | Estado de Firma N0 |
|---|---|---|---|
| **Director General de Producto y Estrategia (Coordinador)** | Síntesis y Gobernanza | Arbitrar contradicciones, evitar *scope creep* y consolidar decisiones para el Gerente. | ✅ Consolida y somete |
| **Director de Investigación de Mercado** | [`D01`](../02_Dictamenes/D01_Investigacion_Mercado.md) | Proveer realidad CIIU 9602, benchmark 11 competidores, pagos Bre-B y propuesta de Ola 1. | ✅ Con ajuste en WhatsApp y Recargas |
| **Director de Inteligencia Artificial** | [`D02`](../02_Dictamenes/D02_Beauty_AI_Engine.md) | Diseñar 9 capacidades AI, PoCs, CIE $L^*a^*b^*$ y costos unitarios `U1–U9`. | ✅ Con ajuste en Cuotas y TTL Biométrico |
| **Director de Integraciones** | [`D03`](../02_Dictamenes/D03_Integraciones_WhatsApp_Pagos.md) | WhatsApp Cloud API/Coexistence, Wompi BYO/Bre-B, DIAN SaaS vs POS, Outbox/DLQ. | ✅ Con ajuste en SAS URLs de diseño |
| **Director de Seguridad y Calidad Legal** | [`D04`](../02_Dictamenes/D04_Seguridad_Cumplimiento.md) | Guardián de **14 Vetos** (`Ley 1581`, `Ley 2300`, `Ley 1480`, `Ley 711`, `PCI SAQ A`, `OWASP`). | ✅ Condicionado a 7 decisiones `DEC-SEG` |
| **Director de Arquitectura de Software** | [`D05`](../02_Dictamenes/D05_Arquitectura_Ecosistema_Datos.md) | Monolito Modular Hexagonal (`FastAPI`), Vertical Engine, RLS, `ADR-01..14`, Modelo ER. | ✅ Con 3 parches de esquema ER (`QA-RT-01/05/07`) |
| **Director de Operaciones y Reservas** | [`D06`](../02_Dictamenes/D06_Motor_Reservas_Operaciones.md) | `ServiceStage`, DAG paralelo/secuencial, `EXCLUDE USING gist`, Comisiones CO, AMEF. | ✅ Con inclusión de `PENDING_TECH_VALIDATION` |
| **Director de UX/UI** | [`D07`](../02_Dictamenes/D07_Experiencia_Usuario_UX.md) | Design System 3 capas OKLCH, 6 UIs verticales, Portal Zero-App, PWA, `InAppBrowserGuard`. | ✅ Con ajuste en Checkout SAQ A, Hold TTL y DIAN UI |
| **Director de CRM, Crecimiento y BI** | [`D08`](../02_Dictamenes/D08_CRM_Crecimiento_Analitica.md) | Perfil 360°, RFM reloj biológico, `dbt + PG Gold RLS + DuckDB`, Capa Semántica `K1..K11`. | ✅ Con ajuste de `FORCE RLS` en `analytics_gold` y `MoneyCOP` |
| **Director Financiero y SaaS (CFO)** | [`D09`](../02_Dictamenes/D09_Modelo_Financiero_SaaS.md) | Guardián de **6 Vetos Financieros**, 4 Tiers COP, P&L 24–36m, VAN/TIR, Stress Tests. | ✅ Condicionado a cuotas FinOps y fondeo `$580M COP` |
| **Director Arquitecto de Especificaciones (SDD)** | [`D10`](../02_Dictamenes/D10_Alcance_MVP_Roadmap_SDD.md) | Reconciliación MVP, Roadmap 12 Fases paralelo, Riesgos y Blueprint `SPEC.md`/`CONTRATOS/`. | ✅ Listo para redactar `SPEC.md` post-aprobación |
| **Director de Calidad y QA (`verificar.py`)** | [`D11`](../02_Dictamenes/D11_Calidad_Testing_Gate.md) | Auditoría Red-Team `QA-RT-01..12`, Testing Trophy ISO 29119 y arquitectura `verificar.py`. | 🟡 **NO auto-certifica:** Certificación real solo en Gate QA con `verificar.py` en verde |
| **Director de SRE y FinOps Cloud** | [`D12`](../02_Dictamenes/D12_SRE_Disponibilidad_FinOps_Cloud.md) | OTel/W3C Trace Context, SLOs Burn-Rate, BOM Azure `East US 2`, PgBouncer, PITR `5m/30m`. | ✅ Con ajuste de PG `D2ds_v5`, `minReplicas=1` y RPO/RTO |

---

## 3. Arbitraje de las 15 Tensiones y Contradicciones Inter-Director

Todas las colisiones detectadas en `D11` (`QA-RT-01..12`), `D10` (`DEC-SDD-01..05`), `D09` (`VETO-FIN #1..6`) y `D12` quedan resueltas en esta acta para evitar cualquier ambigüedad en el Documento Maestro y en el futuro `SPEC.md`.

### Tensión 1 (`VETO FIN #1 y #2`): Cuotas de Créditos IA, Pack de Recarga y Límite Anónimo
* **Conflicto (`D01` / `D02` vs. `D09`):** `D02` propuso inicialmente cuotas de `350–450` créditos en planes medios y `1.800–2.200` en Multisede; `D01` sugirió un pack de `150` créditos por `$29.000 COP`. `D09` demostró aritméticamente que esas cuotas elevan el COGS de IA al `21%–29%` del ingreso y hunden el Margen Bruto unitario a **`61,7%–69,6%`** (por debajo del piso SaaS de `75%`), mientras vender a `$193,3/crédito` deja `0%` de margen si la TRM sube `+20%`.
* **Resolución del Comité (Aprobada por Veto CFO):**
  1. Se fijan las cuotas base mensuales en **`25 / 100 / 220 / 450 (+200 por sede adicional)` créditos HD**, complementadas con **`On-Device (U1)` ilimitado a `$0`**.
  2. El pack mínimo de recarga se fija en **`$29.900 COP` por `100` créditos (`$299/crédito`, vigencia 60 días)**, más packs de `300 cr` (`$79.900`) y `1.000 cr` (`$229.900`, vigencia 90 días).
  3. **Hard-Cap obligatorio en Redis + LiteLLM:** `On-Device ($0)` libre → máximo **`2` renders HD anónimos** tras `Turnstile` → hasta **`3` adicionales** al verificar **OTP WhatsApp** (convirtiendo consumo IA en *lead* capturado) y bloqueo estricto al `100%` de la cuota del salón salvo auto-recarga con tope COP.

### Tensión 2 (`QA-RT-01` y `QA-RT-06`): Modelo de Datos de Reservas y Estado `PENDING_TECH_VALIDATION`
* **Conflicto (`D05` vs. `D06` + `D07`):** El diagrama ER inicial de `D05` (§10.2) colocó `professional_id`, `resource_station_id` y el `EXCLUDE USING gist` directamente en una tabla única `appointment_items`, bloqueando al estilista durante `PROCESSING_GAP_TIME` e impidiendo bloquear 2 recursos simultáneos en una etapa (ej. `MANI_TABLE` + `UV_LED_LAMP`). Además, `D07` diseñó la bandeja de aprobación de diseños complejos en estado `PENDING_TECH_VALIDATION`, ausente en la máquina de estados de `D06` y en el lock GIST de `D05`.
* **Resolución del Comité:**
  1. Se adopta en `booking_ops` la jerarquía desacoplada de 3 niveles de `D06`: **`appointments` → `appointment_items`** (unidad comercial, precio y comisión) **→ `appointment_stages`** (tipo `WORK_TIME` / `PROCESSING_GAP_TIME` / `FINISH_TIME` / `CLEANUP_BUFFER` y bandera `requires_pro_active`) **→ `appointment_stage_allocations`** (donde vive cada asignación individual de `professional_id` o `resource_station_id` con **`EXCLUDE USING gist` sobre `is_active_lock = true`**).
  2. Se incorpora formalmente el estado **`PENDING_TECH_VALIDATION`** con `validation_expires_at` acotado (default `2 h` en horario laboral) dentro de la máquina de estados y con lock GIST activo mientras dura la ventana de validación para evitar dobles reservas, o transición automática a liberación si vence el SLA.

### Tensión 3 (`QA-RT-02` y `QA-RT-07`): TTL Biométrico, SAS URLs, Historial 360° y Consentimiento Anónimo
* **Conflicto (`D02` vs. `D03` vs. `D04` vs. `D05` vs. `D07` vs. `D08`):** Coexistían TTLs contradictorios (`15 min`, `24 h`, `72 h`, `90 días`), `D03` proponía enviar por WhatsApp URLs firmadas Azure Blob de `24 h` (violando `SEC-MVP-06` que exige SAS `<= 10 min`), `D07` mostraba historial visual de 90 días y `D05` exigía `client_id NOT NULL` en `CONSENT_RECORD` aunque la prueba virtual anónima ocurre antes del login OTP.
* **Resolución del Comité (`DEC-QA-03` + `DEC-SDD-01`):**
  1. **TTL Único en `beauty-private-tryon`:** **`15 min`** para sesión anónima sin reserva iniciada; **`24 h`** por defecto; máximo **`72 h`** únicamente si la imagen está vinculada a una cita confirmada o pendiente de validación técnica del profesional. Se rechazan los 90 días en servidor.
  2. **Enlaces seguros de diseño (`<= 10 min` SAS):** Prohibido enviar SAS URLs de 24 h por WhatsApp. El envío al cliente o profesional usa la **Meta Media Upload API** (dentro de la ventana activa) o un **enlace autenticado del portal** que emite una **SAS URL efímera de `<= 10 min`** solo al abrirse tras validar sesión.
  3. **Perfil 360° (`D08`):** **`0` días** de persistencia biométrica tras expirar el TTL (`<= 24/72 h`); en `crm_growth` solo se guarda **metadata estructurada no biométrica** (`style_id`, `color_hex_lab`, `shape_code`).
  4. **Esquema `audit_compliance.consent_records`:** Se corrige a **`client_id UUID NULLABLE`** + **`subject_session_hash VARCHAR(64) NULLABLE`** con restricción `CHECK (client_id IS NOT NULL OR subject_session_hash IS NOT NULL)` y vínculo de promoción cuando el visitante completa su OTP.

### Tensión 4 (`QA-RT-03`): Colisión entre CSP Estricta y WebAssembly Edge AI
* **Conflicto (`D04` vs. `D02` + `D07`):** `D04` (§7.3) prohíbe `'unsafe-eval'` en la cabecera CSP, pero `@mediapipe/tasks-vision` y `onnxruntime-web` (`WASM-SIMD`) fallan en Chrome Android si falta `'wasm-unsafe-eval'`, forzando el uso de GPU en nube y disparando el COGS.
* **Resolución del Comité:** `D04` y `D07` acuerdan habilitar **`'wasm-unsafe-eval'` acotado exclusivamente a la ruta `/{slug}/probar-ia` y su Web Worker dedicado de inferencia**, manteniendo prohibido `'unsafe-eval'` en todo el ecosistema y añadiendo validación E2E con cabeceras de producción en `verificar.py`.

### Tensión 5 (`QA-RT-05` + `D12` §3.1): Topología Backend/Cloud, `dbt` RLS y Dimensionamiento PostgreSQL Piloto
* **Conflicto (`D02`/`D03`/`D04`/`D08` vs. `D05` vs. `D12`):** `D02`/`D04` mencionaban AKS desde Día 1; `D05` propuso FastAPI unificado + `pgvector` RLS + Azure Container Apps (ACA) en Piloto migrando a AKS al cruzar `~150` salones; `D08` introdujo schemas `dbt` (`bronze`/`silver`/`analytics_gold`) sin especificar protección `FORCE RLS` ante `dbt run --full-refresh`; y `D12` auditó el BOM de ACA y la saturación de PgBouncer sobre PostgreSQL Burstable `B2ms`.
* **Resolución del Comité (`DEC-SDD-03` + `D12`):**
  1. Se ratifica el **Monolito Modular Hexagonal en Python 3.12 + FastAPI** + **`pgvector` con RLS** + **Azure Blob** + **rampa ACA → AKS** (`~120–150` salones o `12k–15k` renders GPU/mes).
  2. **Correcciones SRE obligatorias sobre ACA (`D12`):** `minReplicas = 1` en el plano síncrono (`api-core`, `experience-web`, `webhook-gateway`), contenedores OCI *rootless* (`UID 1001`), región primaria **`East US 2`** (`45–65 ms` RTT a Bogotá/Medellín + disponibilidad Azure OpenAI MAM) y DR en **`South Central US`**.
  3. **PostgreSQL en Piloto:** Recomendado **Flexible General Purpose `D2ds_v5`** (`2 vC / 8 GB` con PgBouncer nativo en puerto `6432`, BOM Piloto **`$385,68 USD/mes` = `$1.349.286 COP/mes`**) frente a Burstable (`$298,02 USD`), evitando SPOF en sábados comerciales. Obligatorio `statement_cache_size=0` en `asyncpg`.
  4. **Gobierno `dbt` + RLS:** `analytics_bronze`, `analytics_silver` y `analytics_gold` entran al catálogo gobernado por `FORCE ROW LEVEL SECURITY` (`VETO-01`). Queda prohibido ejecutar `CREATE OR REPLACE TABLE` destructivo sobre tablas Gold; `dbt` corre incrementalmente (`beauty_bi_ro` con `statement_timeout = 10 s` en Piloto y **Read Replica exclusiva** desde Crecimiento) y `verificar.py` corre `test_tenant_isolation.py` **después** de `dbt run`.

### Tensión 6 (`D04` vs. `D12` — `DEC-SRE-04`): Endurecimiento de RPO / RTO
* **Conflicto:** `D04` planteó línea base `RPO <= 15 min / RTO <= 2 h`. `D12` advirtió que `2 horas` de caída un sábado entre 10:00 a. m. y 12:00 m. destruye la confianza de cientos de salones y deja ventanas de pagos desincronizadas.
* **Resolución del Comité:** Se adopta el estándar endurecido de `D12`: **`RPO <= 5 min`** (PITR continuo) y **`RTO <= 30 min`** (con *failover* automático Zone-Redundant desde Crecimiento y simulacros mensuales *GameDay* automatizados verificando `FORCE RLS` + *hash chain* SHA-256 post-restore).

### Tensión 7 (`QA-RT-04` y `DEC-SDD-04`): Ventana `HOLD_PENDING_PAYMENT` y Umbral de Anticipo
* **Conflicto (`D03`/`D05` vs. `D06` vs. `D07` vs. `D01`):** `D03`/`D05` fijaban `30 min` para Wompi; `D06` diferenciaba `30 min` normal / `15 min` pico; `D07` escribía `10–15 min` en el checkout web; `D01` ejemplificaba anticipo `>$150.000 COP` y `D07` `>$120.000 COP`.
* **Resolución del Comité:**
  1. Se elimina la cifra `10 min` de `D07` por riesgo de que el usuario pague en PSE/Nequi cuando el cupo ya expiró.
  2. Se estandariza una sola función `resolve_hold_ttl(branch_id, slot_datetime)`: **`30 min` estándar / `15 min` en horas pico (vie/sáb)**, y se envía a Wompi `expiration_time = hold_expires_at - 60s`.
  3. Regla default de anticipo condicional (configurable por sucursal): **`>= $120.000 COP` o `duración > 90 min` o `reliability_score < 55`**.

### Tensión 8 (`QA-RT-10` + `VETO FIN #3 y #6`): Modelo de Cobro WhatsApp, Regla 1-Burbuja y Bloqueo RNE
* **Conflicto (`D01` vs. `D03` / `D04` / `D08` / `D09`):** `D01` sugirió incluir `500–1.000` mensajes Utility en los planes y revender bolsas Marketing a `$75–$90 COP/msg`; `D03` y `D09` advirtieron sobre carga financiera y fricción Meta; y `D04` (`VETO-07`, `DEC-SEG-06`) vetó envíos masivos sin cruce oficial con el RNE de la CRC (Ley 2300).
* **Resolución del Comité:**
  1. **Cobro en MVP (`DEC-INT-01` / `DEC-FIN-02` Opción A):** Modelo **BYO Meta Card** directo del salón vía Embedded Signup, comercializado con transparencia radical (**0% recargo**: tarifa directa Meta `$2,80 COP` Utility vs. `~$200 COP` de competidores, más `1.000` conversaciones `Service` gratis/mes/número). En Fase 2 puede evaluarse línea de crédito corporativa solo si la fricción bancaria supera `15%` de altas.
  2. **Protocolo Conversacional (`D03`):** Consolidación estricta de respuestas del agente a **1 burbuja por turno** (evitando sobrecosto tras reforma Meta Oct 2026) y política **AI Providers** acotada al negocio del salón.
  3. **Bloqueo duro de Marketing Masivo (`VETO-07`):** Hasta verificar e integrar el conector oficial del **RNE (CRC)** en producción, el envío masivo promocional permanece **bloqueado por feature flag duro en backend** (`MVP` opera `Utility` transaccional, `Service` reactivo 24 h y `Click-to-WhatsApp` 72 h gratis).

### Tensión 9 (`QA-RT-08` + `VETO FIN #4` + `DEC-SDD-02`): Facturación DIAN (SaaS vs. POS de Salones)
* **Conflicto (`D01` + `D07` vs. `D03` + `D05` + `D09`):** `D01` destacó que WeiBook ofrece POS DIAN en `$136k COP` y `D07` dibujó el botón *"Emitir Tirilla/Factura DIAN"* en Admin; `D03`, `D05` y `D09` demostraron que certificar multi-NIT de terceros retrasa el MVP `6–10` semanas y añade `~$21k COP/mes` de COGS por NIT.
* **Resolución del Comité:**
  1. **FEV SaaS propia de BEAUTY INTELLIGENCE = Obligatoria en MVP** (via Alanube o Matias API).
  2. **POS Electrónico DIAN de salones = Add-on pago de Fase 2 (M10, `$49.900 COP/mes`)**, priorizado como Sprint 1 tras el lanzamiento de Ola 1.
  3. **Regla Cero Vibe Features (`D11`):** En la UI de Caja del MVP se **elimina** el botón muerto DIAN POS y se reemplaza por **"Comprobante Interno No Fiscal + Export CSV para Contador"**.

### Tensión 10 (`QA-RT-09`): Checkout Pure Redirect SAQ A vs. QR Bre-B en Vivo
* **Conflicto (`D04` + `D05` vs. `D07`):** `D04` y `D05` exigieron **Pure Redirect** hacia Wompi para mantener el mínimo alcance **PCI DSS v4.0.1 SAQ A** sin requisitos `6.4.3 / 11.6.1`, mientras `D07` diseñó pago QR Bre-B inline con SSE/polling en `/{slug}/pagar`.
* **Resolución del Comité:** Arquitectura híbrida limpia compatible con **SAQ A Puro**: **(a)** **QR Bre-B P2M generado *server-side*** (solo imagen/llave transferible sin capturar datos de tarjeta ni cargar JS de pasarela) + escucha pasiva SSE de confirmación de webhook; **(b)** **Pure Redirect** hacia Wompi Hosted Checkout para PSE, Nequi y Tarjetas (`0` scripts de terceros ni inputs PAN/CVV en nuestro DOM).

### Tensión 11 (`DEC-SDD-05` + `D01` + `D07` + `D08`): 6 Verticales en Arquitectura vs. Despliegue Comercial por Olas y Fidelización
* **Conflicto (`Brief` vs. `D01`/`D07`/`D08`):** El Brief exige un MVP integral que soporte las 6 verticales y fidelización/membresías, pero `D01`, `D07` y `D08` probaron que lanzar comercialmente las 6 UXs, Membresías diferidas y `AI Hair Cut` el Día 1 diluye el foco y rompe el presupuesto/tiempo.
* **Resolución del Comité (Arquitectura Completa / Activación por Olas):**
  1. **Plano Técnico (Día 1 MVP):** `CAPA 1` y `CAPA 2` modelan, versionan y prueban en `verificar.py` los **`Vertical Manifests` de las 6 verticales** (`Nail`, `Brow`, `Lash`, `Hair`, `Barber`, `Skin` con DLP `VETO-06`).
  2. **Plano Comercial — Ola 1 (MVP Lanzamiento):** GTM y pulido de campo enfocados en **`Nail + Brow + Lash`**, con **`Wallet + Referidos antifraude + Paquetes simples`** y **`AI Nail / Brow / Hair Color`** (`AI Lash HD` sujeto a PoC 4).
  3. **Plano Comercial — Ola 2 (M7–M12):** Activación por Feature Flag de **`Hair Studio` + `Barber Studio`**, **`Membresías recurrentes + Gift Cards`**, **`Add-on POS DIAN`**, **`WhatsApp Marketing post-RNE`** y **`AI Hair Cut (Beta)`**.
  4. **Plano Comercial — Ola 3 (M13+):** Activación controlada de **`Skin Studio` (solo CIIU 9602 cosmético)**, **`Lakehouse ADLS/Power BI`**, **`Silo Enterprise`** y **`Qwen-Image-Edit` en AKS GPU Spot**.

### Tensión 12 (`D02` + `D10` + `D11`): Madurez Visual IA, Golden Sets y Evaluación en CI
* **Conflicto (`D02` vs. `D11`):** `D02` planteó pruebas con `120` fotos reales y paneles MOS de 3 estilistas; `D11` advirtió que ejecutar modelos generativos reales en cada PR dispara costos, tiempos y falsos fallos por estocasticidad (*"Vibe Testing"*).
* **Resolución del Comité:** Se divide en dos niveles: **(a)** **PoCs de 4 semanas (`$2.260 USD`)** + `--stage ai-eval` nocturno/pre-release (tope `< $30 USD/corrida`) con métricas CIE $\Delta E_{00}$ (`<=3.0` uña/ceja, `<=4.5` cabello) y ArcFace `>=0.85`; **(b)** **CI por Pull Request (`$0`)** con *cassettes* determinísticos probando la matemática $L^*a^*b^*$, reglas RAG (`Groundedness >= 0.92`, `0%` error numérico en `AI Business Director`) y filtros de seguridad `VETO-04/05`.

### Tensión 13 (`QA-RT-11`): Aritmética Monetaria (`MoneyCOP`) y Redondeo Único
* **Conflicto (`D03` vs. `D05` vs. `D06` vs. `D08`):** Divergencia entre `NUMERIC(19,4)`, `BIGINT`, `NUMERIC(14,2)`, centavos Wompi (`×100`) y prorrateos de combos con descuentos, poniendo en riesgo el Balance Check `|Gold - Bronze| < 0.01 COP`.
* **Resolución del Comité:** Biblioteca única `MoneyCOP` en `shared_kernel`: almacenamiento `NUMERIC(19,4)` en tablas financieras/analíticas, redondeo determinístico `ROUND_HALF_EVEN` al peso entero (`0` decimales) antes de enviar centavos a Wompi (`monto_cop × 100`), y método **Largest Remainder** asignado al último ítem en prorrateos de combos y comisiones.

### Tensión 14 (`QA-RT-12`): Presupuesto `< 150 KB` JS y Estrategia ante In-App WebViews Colombia
* **Conflicto (`D07` vs. `D05` + `D02`):** Se temía que Next.js + Radix/shadcn + Edge AI excedieran `< 150 KB` gzipped o fallaran dentro de WebViews de Instagram/TikTok (donde ocurre `83%–92%` del descubrimiento colombiano).
* **Resolución del Comité:** `< 150 KB` gzipped aplica al **First Load JS de `/{slug}`** (excluyendo el chunk *lazy* `<= 8 MB` de Edge AI cargado solo tras aceptar `BiometricConsentGate`), y se vuelve obligatorio el componente **`InAppBrowserGuard`** + fallback `<input type="file" capture="user">` probado en **laboratorio mínimo de 3 teléfonos físicos Colombia (`$3,5M COP`)** antes de Piloto (`DEC-UX-05` / `DEC-QA-05`).

### Tensión 15 (`D04` + `D09` + `AGENTS.md`): Canal *Self-Serve* para Microsalones, No Auto-Certificación QA y Calendario Oficial Colombia
* **Conflicto (`D01`/`D09` + `D11`):** Competir con fuerza de ventas contra planes de `$10k–$30k` destruye la caja (`LTV:CAC < 2×`); diferentes módulos calculaban festivos colombianos por separado; y los directores de construcción jamás pueden auto-certificarse.
* **Resolución del Comité:**
  1. **`Starter Solo ($59.900)` = 100% Self-Serve** (`VETO-FIN #5`, `0` horas de Closer). GTM consultivo 100% concentrado en `Boutique Pro ($139.900)` y `Estudio Crecimiento ($259.900)`.
  2. **`ColombiaCalendarService` único** en `shared_kernel` (Ley 51/1983 Emiliani + Semana Santa 2025–2030) consumido por Ley 2300, Ley 1480, ARCO y `dim_date_co`.
  3. **Inviolabilidad QA (`AGENTS.md` + `D11`):** Solo `Director_Calidad_QA_Testing` emite el sello `🟢 Aprobada` tras ejecutar `verificar.py` completo y adjuntar evidencia real en verde.

---

## 4. Consolidación de Poderes de Veto Vigentes (Inviolables)

### A. 14 Vetos de Seguridad, Privacidad y Cumplimiento Legal (`D04`)
| Veto | Regla Inviolable | Gate de Verificación (`verificar.py`) |
|---|---|---|
| **VETO-01** | PostgreSQL `FORCE ROW LEVEL SECURITY` fail-closed en 100% tablas multi-tenant (incl. `pgvector` y `analytics_gold`). | `SEC-MVP-01` |
| **VETO-02** | `set_config('app.tenant_id', ..., true)` transaccional en cada UoW + `beauty_app_rw` sin `BYPASSRLS` ni `DELETE`. | `SEC-MVP-02/03` |
| **VETO-03** | Consentimiento expreso, facultativo e independiente para selfies biométricas; **prohibido condicionar la reserva a la IA**. | `SEC-MVP-04` |
| **VETO-04** | Solo proveedores IA con **ZDR / `ContentLogging: false`** y DPA firmado antes de procesar rostros/uñas en producción. | Documental + Config Gateway |
| **VETO-05** | Eliminación obligatoria de metadatos **EXIF/GPS**, container privado CMK, **SAS `<= 10 min`** y borrado **TTL `<= 24 h` (`72 h` cita)**. | `SEC-MVP-05/06` |
| **VETO-06** | `SKIN STUDIO` restringido a CIIU 9602 no médico: catálogo cerrado + bloqueo `422` DLP de términos clínicos/diagnósticos. | `SEC-MVP-08` |
| **VETO-07** | Bloqueo estricto Ley 2300 (L–V 7am–7pm, Sáb 8am–3pm, 0 dom/fest, `"STOP"` `<1s`, **0 campañas masivas sin RNE CRC**). | `SEC-MVP-07` |
| **VETO-08** | Zero PAN/CVV (`PCI DSS SAQ A` Pure Redirect + QR Bre-B server-side); BEAUTY INTELLIGENCE jamás recauda fondos de citas de terceros. | `SEC-MVP-14` |
| **VETO-09** | Webhooks Meta/Wompi validados criptográficamente sobre *raw body* (`compare_digest`) + idempotencia + Outbox. | `SEC-MVP-09` |
| **VETO-10** | Protocolo *Break-Glass* para Superadmin (`grant <= 4h`, MFA step-up, JWT RFC 8693, revocación `<5s`, visible al Propietario). | `SEC-MVP-10` |
| **VETO-11** | Auditoría *append-only* con *hash chain* SHA-256 sin `UPDATE/DELETE` y exportación WORM de 5 años. | `SEC-MVP-11` |
| **VETO-12** | OAuth 2.1 + PKCE (`S256`) + MFA obligatorio Superadmin/Owner + cero secretos en repo/logs (`Key Vault Workload Identity`). | `SEC-MVP-12/15` |
| **VETO-13** | Pipeline DevSecOps bloqueante (SAST, SCA, `gitleaks`, Trivy, `Checkov`) + `Testcontainers` reales en `verificar.py`. | CI Gate + `verificar.py` |
| **VETO-14** | Cero SQL libre generado por LLM (`VETO Text-to-SQL`); IA lee únicamente Capa Semántica determinística con RLS inyectado por JWT. | `SEC-MVP-13` |

### B. 6 Vetos Financieros y Guardrails FinOps (`D09`)
1. **VETO-FIN #1:** Prohibido lanzar cuotas `D02` (`400–2.000` cr) o pack `$29k/150 cr`; obligatorio **`25/100/220/450+200`** y pack **`$29.900/100 cr`**.
2. **VETO-FIN #2:** Prohibidos renders HD ilimitados en portal público; hard-cap `2` anónimos (`Turnstile`) + `3` post-OTP + bloqueo al `100%` de cuota.
3. **VETO-FIN #3:** Prohibido subsidiar WhatsApp Marketing (`$43,75 COP`) o usar SMS masivo (`$207 COP`).
4. **VETO-FIN #4:** Prohibido regalar o meter en MVP el POS Electrónico DIAN Multi-NIT de salones (es Add-on `$49.900` de Fase 2).
5. **VETO-FIN #5:** Prohibido asignar vendedores/Closer o onboarding humano al plan `Starter Solo ($59.900)` (100% Self-Serve).
6. **VETO-FIN #6 (Tensión WA Utility):** MVP opera con tarjeta directa del salón en Meta (`0%` recargo), reservando Credit Line corporativa para evaluación en Fase 2.

---

## 5. Cierre de Acta y Transición al Siguiente Paso

El Comité declara cerradas las contradicciones técnicas de Fase N0 y consolida el diseño reconciliado en [`DOCUMENTO_MAESTRO_BEAUTY_INTELLIGENCE.md`](./DOCUMENTO_MAESTRO_BEAUTY_INTELLIGENCE.md). **Ningún Director iniciará desarrollo de código** hasta que el **Gerente General** apruebe el Documento Maestro y dirima las decisiones ejecutivas resumidas en su **Sección 18**, habilitando la redacción formal de `SPEC.md`, `CONTRATOS/` y `verificar.py` en Fase 3.
