# DOCUMENTO MAESTRO DE DIRECCIÓN — BEAUTY INTELLIGENCE (v2.0)

**Versión:** `2.0` (Primer Entregable Obligatorio — Fase `N0`, Pre-Especificación `SPEC.md`)  
**Mercado Inicial:** Colombia (`COP`, zona horaria `America/Bogota`, expansión internacional multi-moneda preparada)  
**Modelo de Negocio:** SaaS por suscripción multimódulo + créditos IA + add-ons de escala  
**Arquitectura:** Multiempresa, Multisucursal y Multivertical (Monolito Modular Hexagonal + AI Desacoplado)  
**Estado de Gobierno:** Reconciliado por Comité Red-Team ([`ACTA_DEBATE_COMITE.md`](./ACTA_DEBATE_COMITE.md)) — **Pendiente de Aprobación Ejecutiva del Gerente General**

---

## Veredicto Ejecutivo del Comité y Reglas de Rigor

> **Veredicto Consolidado:** **`🟢 VIABLE Y ARQUITECTÓNICAMENTE COHERENTE`** bajo ejecución disciplinada (*Cero Vibe Coding*, FinOps estricto y cumplimiento regulatorio colombiano desde el Día 1).  
> * **Oportunidad real en Colombia:** Un mercado de `>261.000` unidades en CIIU 9602 (`~15.660–21.000` estudios/salones medianos formales como SAM inicial) donde **0 de 11 competidores** integrados (`AgendaPro`, `Fresha`, `Booksy`, `Vagaro`, `Bewe`, `Citalia`, `WeiBook`, etc.) ofrece **prueba virtual IA por especialidad (`Visual-to-Booking`) + agenda paralela por etapas (`processing_gap`) + WhatsApp Coexistence/Bot 1-burbuja + QR Bre-B nativo**.
> * **Viabilidad económica verificada (TRM `$3.498,46 COP/USD`, WACC `12% E.A.`):** ARPU ponderado `$218.880 COP`, Margen Bruto unitario **`78,3%`** (`78,9%` en M24), `LTV:CAC = 10,9×`, Payback CAC **`3,8 meses`**, **Break-Even EBITDA en M16** (`551` salones · `$116,2M COP` MRR), **VAN 3 años `+$975,5M COP`** (`TIR 100,3% E.A.`, `B/C 1,28`), sujeto a asegurar un capital de trabajo pico de **`$580M COP` (`~$166k USD`)** para cruzar el valle de caja en M15 (`-$484,2M COP`).
> * **Regla de Trazabilidad:** Este documento consolida y reconcilia los dictámenes [`D01`](../02_Dictamenes/D01_Investigacion_Mercado.md) a [`D12`](../02_Dictamenes/D12_SRE_Disponibilidad_FinOps_Cloud.md). Los rótulos **`[VERIFICADO]`**, **`[INTERPRETACIÓN]`**, **`[ESTIMADO]`**, **`[HIPÓTESIS]`** y **`[BRECHA]`** marcan el grado de certidumbre de cada dato. **Ningún código de producción será escrito antes de que el Gerente apruebe las decisiones de la Sección 18 y se congele `SPEC.md`.**

---

## 1. Investigación del Mercado Colombiano (`D01`)

### 1.1 Radiografía Estructural y Tamaño de Mercado (CIIU 9602)
* **Diferenciación crítica:** La cosmética retail en Colombia mueve miles de millones (`~USD 2.400M–3.500M` `[VERIFICADO]`), pero el cliente SaaS de BEAUTY INTELLIGENCE pertenece al sector de **servicios personales de belleza (CIIU 9602)**, con dinámica B2C local hiper-fragmentada.
* **Universo y brecha de formalidad `[VERIFICADO]`:** Más de **`261.000`** unidades operativas de peluquería, uñas y estética en Colombia; **`~94%`** son microempresas (`1–4` sillas) y más del **`87%`** opera con alta informalidad (uso intensivo de efectivo, Llaves Bre-B/Nequi P2P y WhatsApp personal).
* **Concentración geográfica (CENU 2024 DANE `[VERIFICADO]`):** Bogotá D.C. (`~30%+`), Antioquia/Medellín (`~15%`), Valle del Cauca/Cali (`~10%`) y Atlántico/Barranquilla (`~6%`) concentran más del **60%** del SAM bancarizado y con capacidad de pago SaaS.
* **Choque laboral 2026 `[VERIFICADO]`:** El **SMLMV 2026** fijado en **`$1.750.905 COP`** más auxilio de transporte **`$249.095 COP`** eleva el costo base legal a **`$2.000.000 COP`** (`~+23%` real con carga prestacional frente a ciclos previos), presionando a los salones a: **(a)** operar con esquemas híbridos (% neto de insumos, salario+meta o arriendo de silla), **(b)** eliminar sillas ociosas en tiempos muertos y **(c)** frenar pérdidas por *no-shows* (`15%–25%` en citas sin anticipo).

### 1.2 Segmentación Empresarial y Economías de la Clienta en Colombia
| Segmento | Tamaño Típico | Formalidad | Ticket / Visita (`COP`) `[HIPÓTESIS]` | Dolor Principal | Encaje BEAUTY INTELLIGENCE |
|---|---|---|---|---|---|
| **1. Autoempleo / Independiente Informal** | `1` puesto (casa/domicilio) | Muy baja | `$35k–$75k` | Agenda por WhatsApp y Nequi manual | **No prioritario** salvo canal *100% Self-Serve* (`$59.9k`). |
| **2. Estudio Boutique Especializado** | `2–4` prof. (`Nail/Brow/Lash`) | Media | `$70k–$140k` | Inasistencias y diseños largos sin cotizar | **🎯 Beachhead Ola 1A** (`Boutique Pro $139.9k`). |
| **3. Salón Integral / Estudio Mediano** | `5–12` prof. (multivertical) | Media-Alta | `$95k–$260k` | Caos en combos paralelos, tintes y comisiones | **🎯 Core ICP — Motor Económico** (`Estudio $259.9k`). |
| **4. Cadena / Franquicia Multisucursal** | `2+` sedes (`20–50+` prof.) | Alta (DIAN) | `$120k–$320k` | Silos entre sedes, BI fragmentado, control POS | **Escala Fase 2–3** (`Multisede $459.9k+`). |

### 1.3 Comportamiento Digital y Pagos en Colombia (2026)
* **Canales reales (`D01`/`D07`):** Más del **`83%–92%`** del descubrimiento y reserva ocurre vía **Instagram, TikTok y WhatsApp**, sin tolerancia a descargar una aplicación nativa del salón (`Zero-App-Install` obligatorio).
* **Revolución de pagos instantáneos (`[VERIFICADO]`):** El sistema **Bre-B** del Banco de la República supera **`36 millones` de usuarios** y **`116 millones` de llaves**, coexistiendo con Nequi/Daviplata/PSE. Los salones rechazan pagar `3,5%–4,5%` por comisión de tarjeta en cada anticipo si disponen de QR interoperable Bre-B (`1% + IVA` en pasarela Wompi o transferencia P2M validada).
* **Marco regulatorio operativo obligatorio (`D04` `[VERIFICADO/INTERPRETACIÓN]`):** **Ley 1581 de 2012** y **Circular Externa 002/2024 SIC** (protección reforzada de biometría facial/manos e IA), **Ley 2300 de 2023** (*"Dejen de Fregar"* — ventanas horarias estrictas y cruce obligatorio RNE de la CRC), **Ley 1480 de 2011** (precios en COP, retracto 5 días hábiles, reversión de pago) y **Ley 711 / Res. 2827/2006 / Res. 3100/2019** (estricta frontera entre cosmetología ornamental CIIU 9602 y medicina estética/historia clínica).

---

## 2. Benchmark Competitivo (`D01`)

Se auditaron **11 plataformas reales** activas o referentes en Colombia/LatAm/Global (con costos normalizados a un escenario de **Estudio de 5 profesionales** y TRM `$3.498,46`):

| Competidor | Modelo Comercial Verificado `[VERIFICADO]` | Costo Mensual 5 Prof. (COP) | Fortalezas | Debilidades Críticas frente a BEAUTY INTELLIGENCE |
|---|---|---|---|---|
| **AgendaPro** | Suscripción por módulos + WhatsApp pago extra | `~$200k–$290k` *(+`$90k` DIAN + `$200/WA`)* | Posicionamiento LatAm, factura DIAN add-on, caja | UX pesada en móvil; **0 IA Visual**; WhatsApp costoso (`~$200/msg`); agenda rígida sin `processing_gap` real. |
| **Fresha** | Suscripción + fee por nuevos clientes marketplace | `~$310k–$385k+` *(y `~20%` nuevos clientes)* | UX pulida, marca global | Cobra comisión dolorosa por captación marketplace; **0 IA Visual**; pobre adaptación a comisiones netas CO. |
| **Booksy** | Suscripción por profesional + Boost marketplace | `~$384,8k+` *(con boost/adicionales)* | Popular en barberías y uñas | Caro en escala COP; **0 IA Visual**; riesgo de fuga hacia competidores en su propio marketplace. |
| **Bewe** | SaaS gestión + CRM por niveles | `~$206,4k+` | Presencia en estética Colombia | Interfaz legacy; **0 IA Visual**; sin motores paralelos multi-recurso. |
| **WeiBook** | SaaS local Colombia con DIAN incluido | `~$136,4k` (`US$39`) | Incluye POS DIAN a bajo precio | Capacidad de producto genérica; **0 IA Visual**; sin motor paralelo ni WhatsApp Coexistence avanzado. |
| **Citalia** | Micro-plan entrada bajo costo | `~$9,99k` (`1` silla básico) | Precio ancla micro-autoempleo | Sin infraestructura N3, sin pagos Bre-B automáticos ni IA (`CAC > LTV` si se compite ahí). |
| **Vagaro / GlossGenius / Treatwell / Buk / MiSalon** | Modelos US/EU o genéricos | `$180k–$750k+` | Nichos locales (EU/US) o nómina | Desconectados de **Bre-B**, **Ley 2300/1581**, **Coexistence WhatsApp** o **0/11 en Prueba Virtual IA**. |

> **Conclusión de Benchmark (`0/11`):** Ningún competidor en Colombia conecta **Visual-to-Booking (IA por vertical)** $\rightarrow$ **Motor Paralelo por Etapas (`processing_gap`)** $\rightarrow$ **WhatsApp Coexistence + 1-burbuja** $\rightarrow$ **Bre-B + Comisiones Netas CO**.

---

## 3. Análisis de Oportunidades y White Space (`D01`, `D06`, `D08`)

### 🚀 Oportunidades de Alto Valor (*White Space* Defendible)
1. **Conversión *Visual-to-Booking* con Fidelidad Cromática Real ($\Delta E_{00}$):** El salón pierde tiempo cotizando diseños complejos por chat y la clienta teme hacerse cambios de color/forma. Entregar un probador `On-Device` (`$0`) + render HD calibrado contra el inventario real de tintes/esmaltes del salón ($L^*a^*b^*$) multiplica conversión y ticket promedio.
2. **Monetización del `Processing Gap` y Recursos Cuello de Botella:** En salones multivertical, el `30%–45%` de la hora-estilista se pierde esperando oxidación de tintes/alisados o chocando en lavacabezas compartidos. Orquestar citas combinadas paralelas desbloquea capacidad oculta sin contratar nómina adicional tras el alza del SMMLV 2026.
3. **WhatsApp con Coexistencia Real (Sin Matar el Teléfono del Salón):** Los salones se niegan a perder sus grupos y chats diarios de su número de siempre. Soportar **Meta Cloud API + Coexistence (`smb_message_echoes`)** a tarifa directa Meta (`$2,80 COP` Utility vs. `~$200 COP` de competidores) elimina la barrera #1 de adopción.
4. **Checkout Híbrido `Bre-B + Wompi` contra *No-Shows*:** Pasar de `15%–25%` de inasistencias a `< 8%` pagando `1% + IVA` en QR Bre-B hace que evitar solo **3 *no-shows* al mes** pague toda la suscripción del salón.

### ⛔ Batallas que NO Conviene Pelear
* **No competir por precio en el segmento autoempleo (`$10k–$30k COP`):** Quiebra el `LTV:CAC` si se asigna esfuerzo comercial humano (**VETO-FIN #5**).
* **No construir Marketplace B2C con comisión `20%–30%`:** Los salones odian pagar peaje por su propia clientela; BEAUTY INTELLIGENCE potencia el **link propio de marca del salón**.
* **No invadir Medicina Estética (`CIIU 8692`) ni Nómina PILA:** Evita riesgos sanitarios (**VETO-06**) y pasivos contables de alto costo sin retorno temprano.

---

## 4. Propuesta de Valor (`D01`, `D02`, `D06`, `D09`)

* **Para el Propietario / Administrador:** *"Convierte la conversación diaria de Instagram y WhatsApp en agenda llena, anticipos cobrados por Bre-B y comisiones exactas sin horas muertas ni sorpresas de costos ocultos."* — Deja de pagar sobreprecios de WhatsApp (`$200/msg`), reduce *no-shows* y controla ingresos devengados vs. caja real en un `AI Business Director` cero alucinaciones.
* **Para el Profesional (Manicurista / Estilista / Barbero / Lashista):** *"Recibe clientas que ya eligieron su diseño, trabaja con tus citas combinadas sin choques de tiempo y consulta tus comisiones y propinas transparentes desde tu celular con una mano."*
* **Para el Cliente Final:** *"Abre el enlace del salón desde Instagram o WhatsApp sin instalar apps, visualiza cómo te quedarán tus uñas, cejas, pestañas o color antes de reservar, agenda varios servicios en una sola visita optimizada y paga tu anticipo en segundos con Bre-B o Nequi."*

---

## 5. Arquitectura General del Ecosistema (`D05`, `D12`)

### 5.1 Decisión Arquitectónica Rectora (`ADR-01`, `ADR-12`)
El Comité ratifica un **Monolito Modular Hexagonal en Python 3.12 + FastAPI** (para `CAPA 1 Beauty Core` + `CAPA 2 Vertical Engine` + `CAPA 5 Adaptadores`), acompañado de un **Servicio/Workers AI Desacoplado en Python** (`CAPA 3 Beauty AI Engine` — LangGraph, LiteLLM, ONNX/SAM2/Kontext), **`CAPA 4 Experience Engine` en Next.js 16 (TypeScript)** sincronizado mecánicamente vía `OpenAPI 3.1` + `openapi-typescript`, y **PostgreSQL 17 con `FORCE ROW LEVEL SECURITY` + `pgvector` + PgBouncer (Transaction Mode)**.

* **Por qué Monolito Modular y NO Microservicios desde el Día 1:** Cero latencia de red inter-módulo en cálculos críticos de agenda GIST, una sola transacción ACID para `reserva + crédito + outbox`, menor costo de observabilidad y despliegue unificado.
* **Rampa Cloud FinOps (`East US 2` Primaria + `South Central US` DR):** Inicia en **Azure Container Apps (`ACA`)** con contenedores OCI *rootless* (`UID 1001`) y **`minReplicas >= 1` en servicios síncronos** (BOM Piloto **`$385,68 USD/mes` = `$1.349.286 COP/mes`** incluyendo PG GP `D2ds_v5`), promocionando sin reescribir código a **Azure AKS** al cruzar **`120–150` salones** o **`12.000–15.000` renders GPU/mes**.

### 5.2 Diagrama de Arquitectura del Ecosistema en 5 Capas

```mermaid
flowchart TB
    subgraph Channels["Canales Externos y WebViews"]
        WA["WhatsApp Business Platform<br/>Cloud API + Coexistence"]
        WEB["Portal Cliente Link Propio<br/>IG / TikTok WebView Guard"]
        PWA["PWA Profesional & Consola Admin<br/>Next.js 16 + W3C OKLCH"]
    end

    subgraph Edge["Borde Zero Trust — Azure Front Door + WAF"]
        EDGE_AI["Edge AI On-Device ($0)<br/>MediaPipe + ONNX WASM-SIMD"]
        AFD["WAF OWASP + Turnstile + CSP"]
    end

    subgraph CoreHost["CAPA 1, 2 y 5: Monolito Modular Hexagonal (Python 3.12 / FastAPI)"]
        EX_API["CAPA 4 Backend BFF + OAuth 2.1 PKCE"]
        CORE["CAPA 1 BEAUTY CORE<br/>IAM · Catalog · Booking ACID · Finance · CRM"]
        VERT["CAPA 2 VERTICAL ENGINE<br/>Vertical Manifests JSON Schema 2020-12"]
        PUENTES["shared_kernel / Puentes + MoneyCOP + CalendarCO"]
        DATA_ENG["CAPA 5 DATA & INTEGRATION<br/>Webhooks HMAC · Outbox · Ley 2300 Gate · Audit WORM"]
    end

    subgraph AIHost["CAPA 3: BEAUTY AI ENGINE (Desacoplado + Privacy Gateway)"]
        GW["AI Privacy Gateway<br/>EXIF Strip · Consent · ZDR MAM · Redis Hard-Caps"]
        VIS["AI Visual Studio<br/>Nail · Brow · Hair Color · Lash (LAB ΔE00)"]
        ADV["AI Advisor (pgvector RLS)<br/>WA Agent (LangGraph) · Business Director (Semantic Layer)"]
    end

    subgraph Storage["Persistencia, Colas y Externos (East US 2)"]
        PGB["PgBouncer :6432 Transaction Mode"]
        PG[("PostgreSQL 17 FORCE RLS<br/>8 Schemas + pgvector + analytics_gold")]
        REDIS[("Redis 7<br/>t:{tenant_id}:* + Kill-Switch")]
        ASB["Azure Service Bus<br/>q.payments.critical / q.wa.tx / q.ai.hd / q.wa.marketing (DLQ)"]
        BLOB["Azure Blob CMK<br/>private-tryon TTL <= 24h/72h + WORM 5a"]
        EXT["Externos: Meta Cloud · Wompi/Bre-B · Alanube DIAN · Azure AI / BFL"]
    end

    WEB & PWA --> AFD --> EX_API
    WEB -. "Web Worker wasm-unsafe-eval" .-> EDGE_AI
    WA --> DATA_ENG
    EX_API --> CORE & VERT
    CORE <--> PUENTES <--> VERT
    CORE <--> DATA_ENG
    EX_API --> GW --> VIS & ADV
    CORE & VERT & DATA_ENG & ADV --> PGB --> PG
    CORE & GW & EX_API --> REDIS
    DATA_ENG --> ASB --> EXT
    GW --> BLOB
    GW --> EXT
```

---

## 6. Mapa de Módulos y Fronteras Hexagonales (`D05`)

Regla de integridad verificable en CI (`test_boundaries.py`): dependencias unidireccionales (`domain -> application -> infrastructure -> presentation`), cero `JOIN` SQL entre schemas de módulos distintos, comunicación síncrona exclusiva vía `Puentes` (`contract/`) y asíncrona vía `Outbox (CloudEvents 1.0)`, con respuestas de error estándar **IETF RFC 9457** (`404` ante fugas cross-tenant).

| Capa | Módulo | Responsabilidad Única | Qué NO Hace (Frontera Estricta) |
|---|---|---|---|
| **Capa 1** | `core_iam` | Tenants, sedes, roles, OAuth 2.1 PKCE, PEP (RBAC+ABAC), *Break-Glass* (`<=4h`). | NO liquida pagos, NO conoce agenda ni reglas verticales. |
| **Capa 1** | `catalog_core` | Precios base `MoneyCOP`, combos, inventario insumos/retail y tonos HEX/$L^*a^*b^*$. | NO define atributos de especialidad ni reglas clínicas. |
| **Capa 1** | `booking_ops` | Recursos, `ServiceStage`, DAG combinado, holds `EXCLUDE USING gist`, comisiones CO. | NO conoce lógica de uñas/cabello (lee de `Vertical Engine`); NO llama APIs externas. |
| **Capa 1** | `finance_saas` | Auxiliar anticipos flujo A, comisiones (3 esquemas), suscripciones SaaS, créditos IA. | NO guarda PAN/CVV (**VETO-08**); NO recauda fondos de citas de salones. |
| **Capa 1** | `crm_growth` | Perfil 360° por tenant, RFM ciclo biológico, Wallet/Referidos/Paquetes, ARCO 10/15d. | NO despacha mensajes WA directo; NO guarda fotos biométricas ni HCE. |
| **Capa 2** | `vertical_engine` | Registro y activación de `Vertical Manifests` (`2020-12`), validación atributos, DLP **VETO-06**, UI descriptors. | NO gestiona pagos ni calendarios; NO acopla `Capa 1` a una especialidad. |
| **Capa 3** | `ai_privacy_gateway` | Consentimiento **VETO-03**, EXIF strip **VETO-05**, proxy ZDR/MAM **VETO-04**, LiteLLM + hard-caps Redis. | NO persiste selfies más allá del TTL ni entrena modelos. |
| **Capa 3** | `ai_visual_studio` | Orquestación Nail/Brow/HairColor/Lash (`On-Device` + HD), post-calibración $\Delta E_{00}$ y QA ArcFace. | NO crea reservas ni debita dinero directo (`CreditLedgerPort`). |
| **Capa 3** | `ai_conversational` | `AI Beauty Advisor` (`pgvector` RLS), `WA Agent` (1 burbuja), `AI Business Director` (Capa Semántica). | **Prohibido Text-to-SQL (`VETO-14`)**; no altera precios ni ejecuta pagos sin HITL. |
| **Capa 3** | `ai_content_ml` | Copies/imágenes promo SVG + scoring re-reserva (Bayesiano MVP → LightGBM en Fase 2). | NO envía campañas sin pasar por `messaging_compliance`. |
| **Capa 4** | `experience_web` | 4 portales Next.js 16 (`public-portal`, `pro-pwa`, `admin`, `superadmin`) + Edge AI + WebView Guard. | NO contiene secretos ni lógica autoritativa de negocio. |
| **Capa 5** | `integration_webhooks` | Webhooks raw-body HMAC (`<50 ms`), idempotencia, Outbox Relay y DLQ Service Bus. | NO ejecuta lógica de negocio en la capa HTTP. |
| **Capa 5** | `messaging_compliance` | Meta Cloud API / Coexistence, Email/Push, **Compliance Gate Ley 2300 + RNE CRC** (`VETO-07`). | NO envía marketing fuera de horario ni sin RNE activo. |
| **Capa 5** | `payment_dian_adapters` | Adaptador Wompi BYO + QR Bre-B server-side + Flujo B SaaS + Alanube/Matias FEV SaaS. | NO almacena tarjetas; NO sustituye pasarela regulada. |
| **Capa 5** | `audit_compliance` | Tablas `INSERT/SELECT` inmutables (*hash chain* SHA-256), `consent_records` y export WORM 5 años. | NO admite `UPDATE` ni `DELETE` por ningún rol aplicativo. |

---

## 7. Modelo de Activación de Verticales (`CAPA 2 — VERTICAL ENGINE`) (`D05`, `D06`, `D07`, `D10`)

El núcleo (`Capa 1`) jamás contiene sentencias `if vertical == "NAIL"`. Cada especialidad es un **Plugin Declarativo (`Vertical Manifest v1.0`)** validado por **JSON Schema Draft 2020-12** e interpretado dinámicamente por `Vertical Engine`, `Booking Engine` y `Experience Engine`:

1. **Anatomía del `Vertical Manifest`:** Define `vertical_code`, `required_capabilities` (`professional_skills`), `required_resources` (ej. `MANI_TABLE` + `UV_LED_LAMP`), `stage_templates` (`WORK_TIME`, `PROCESSING_GAP_TIME`, `FINISH_TIME`, `CLEANUP_BUFFER` con mínimo de bioseguridad Res. 2827), `compatibility_dag_rules`, `attribute_schema` (validando `JSONB` de servicios y perfil cliente — **`additionalProperties: false`** en `SKIN`), `ai_visual_hooks`, `biological_cycle_days` (para RFM/re-reserva) y `ui_widget_descriptors`.
2. **Activación Multinivel (Sin Reconstruir el Núcleo):** Se registra globalmente (`vertical_manifests`) y se activa por empresa/sucursal en `vertical_activations`. Así operan simultáneamente sobre la misma BD: **Empresa A (`Nail`)**, **Empresa B (`Hair + Brow`)** y **Empresa C (`Nail + Lash + Brow + Hair`)**.
3. **Estrategia de Lanzamiento Reconciliada (Arquitectura Completa vs. Despliegue Comercial por Olas):**
   * **Día 1 Técnico:** Los **6 `Vertical Manifests`** (`Nail`, `Brow`, `Lash`, `Hair`, `Barber`, `Skin`) se modelan, versionan y validan automáticamente en `verificar.py`.
   * **Ola 1 Comercial (MVP):** `Nail Studio`, `Brow Studio` y `Lash Studio` (ciclo corto `14–21` días, alto ROI visual).
   * **Ola 2 Comercial (M7–M12):** Activación GTM de `Hair Studio` (incl. `AI Hair Cut Beta`) y `Barber Studio` (+ Membresías/Gift Cards + POS DIAN).
   * **Ola 3 Comercial (M13+):** Activación controlada de `Skin Studio` (solo CIIU 9602 no invasivo + filtro DLP `VETO-06`).

---

## 8. Arquitectura Multiempresa, Multisucursal y Multivertical (`D04`, `D05`, `D08`, `D12`)

* **Jerarquía Canónica:** `Platform (BEAUTY INTELLIGENCE)` $\rightarrow$ `Tenant / Company` (NIT, DPA, Plan SaaS, llaves cifradas) $\rightarrow$ `[VerticalActivations + Client Unificado por Empresa + Branches]` $\rightarrow$ `[Stations/Resources + Professional (Multi-Sede + Multi-Skill)]`.
  * **Cliente Unificado Intra-Empresa vs. Aislado Inter-Empresa (`D08`):** Laura tiene **un solo `client_id`** entre Sede Chapinero y Sede Usaquén de la Empresa C (historial multivertical, wallet y preferencias compartidas), pero **registros e identidad OTP completamente independientes** entre Empresa A y Empresa C.
* **Defensa en Profundidad en PostgreSQL 17 + PgBouncer (`VETO-01/02`):**
  1. `100%` de tablas operativas y analíticas (`core_iam`, `verticals`, `booking_ops`, `finance_saas`, `crm_growth`, `ai_engine` incl. `pgvector`, `integration_ops` y `analytics_gold`) tienen `tenant_id UUID NOT NULL` + `ENABLE/FORCE ROW LEVEL SECURITY` *fail-closed*: `tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid`.
  2. Uso exclusivo de `set_config('app.tenant_id', :tid, true)` (`SET LOCAL`) al abrir cada `AtomicUnitOfWork` sobre **PgBouncer puerto `6432` (Transaction Mode)** con `statement_cache_size=0` en `asyncpg`.
  3. Rol aplicativo `beauty_app_rw` sin `SUPERUSER`, sin `BYPASSRLS` y sin `DELETE` físico (borrado lógico `deleted_at` + anonimización ARCO por función `SECURITY DEFINER` `beauty_anonymizer`).
  4. Origen criptográfico de `tenant_id` (JWT firmado OIDC en app; dominio/slug verificado en portal público; verificación HMAC *raw body* previa en webhooks).
  5. **Silo-Ready (`TenantConnectionRouter`):** Cadenas Enterprise (`>15–30` sedes) pueden migrar a servidor PG dedicado cambiando únicamente su mapa de conexión sin alterar el código de negocio.

---

## 9. Arquitectura del Motor de Reservas Inteligente (`D06`, `D07`, `D11`)

No es un calendario de bloques simples: es un **Motor de Planificación por Etapas (`ServiceStage`) con Precedencia DAG y Bloqueo Físico GIST**.

### 9.1 Modelo por Etapas (`ServiceStage`) y Bloqueo Atómico (`QA-RT-01` Resuelto)
Cada servicio se descompone en etapas ordenadas: `WORK_TIME` (requiere profesional activo + estación), `PROCESSING_GAP_TIME` (exposición química/secado donde **`requires_pro_active = false`** liberando al profesional para atender a otro cliente o a la misma clienta en otra vertical), `FINISH_TIME` (lavado/cierre) y `CLEANUP_BUFFER` (desinfección obligatoria Res. 2827/2006, bloqueado en `422` si se intenta poner en `0` en Nail/Lash/Skin/Barber).

* **Esquema reconciliado (`booking_ops`):** `appointments` $\rightarrow$ `appointment_items` (unidad comercial y base de comisión) $\rightarrow$ `appointment_stages` $\rightarrow$ **`appointment_stage_allocations`** (una fila por cada `professional_id` o `resource_station_id` bloqueado en esa etapa). Las restricciones **`EXCLUDE USING gist`** con `WHERE (is_active_lock = true)` viven en `appointment_stage_allocations`, impidiendo matemáticamente dobles reservas bajo alta concurrencia (`50` TX simultáneas = `1` éxito `201` + `49` `409 Conflict`).
* **Máquina de Estados Completa:** `DRAFT` $\rightarrow$ [`PENDING_TECH_VALIDATION` (solo si el cliente adjunta diseño IA complejo, con lock GIST acotado y SLA de validación del profesional)] $\rightarrow$ `HOLD_PENDING_PAYMENT` (**`30 min` normal / `15 min` horas pico vie/sáb**, con `Wompi expiration_time = hold_expires_at - 60s`) $\rightarrow$ `CONFIRMED` $\rightarrow$ `CHECKED_IN` (evidencia Ley 1480 Art. 47) $\rightarrow$ `IN_PROGRESS` $\rightarrow$ `COMPLETED` (o `NO_SHOW` / `CANCELLED` / `EXPIRED`).

### 9.2 Resolución Real del Escenario Combinado del Brief (*Corte + Color + Cejas + Uñas*)

```mermaid
gantt
    title Escenario Combinado Sabado 09:00 AM — Reduccion 250 min a 200 min (-20%) + 45 min Recuperados
    dateFormat HH:mm
    axisFormat %H:%M

    section Estilista E1 (Hair)
    H1 Aplica Tinte (Sillon Color 1)         :active, e1_1, 09:00, 40m
    GAP LIBRE - E1 Factura Otro Corte 35m    :crit, e1_gap, 09:40, 45m
    H3 Lavado y Matiz (Lavacabezas 1 de 2)   :active, e1_2, 10:25, 20m
    C1 Corte y Cepillado Fusion SMED (-15m)  :active, e1_3, 10:45, 40m

    section Especialista E2 (Brow)
    B1 Diseno Cejas en Paralelo (Silla Cejas):done, e2_1, 09:45, 25m
    Cleanup Silla Cejas (5m)                 :e2_c, 10:10, 5m

    section Manicurista E3 (Nail)
    N1 Manicure Semipermanente (Mesa+UV LED) :active, e3_1, 11:30, 50m
    Cleanup Bioseguridad Res 2827 (10m)      :e3_c, 12:20, 10m
```

* **Por qué el motor decide así:** *(1)* Detecta el `PROCESSING_GAP_TIME` de `45 min` del tinte y libera a `E1`; *(2)* Inserta **Cejas (`25 min`)** dentro del gap sin violar el límite químico (`max_processing_extension = 0`); *(3)* Fusiona el lavado (`SMED -15 min`) y reserva con anticipación 1 de los 2 `Lavacabezas` compartidos a las `10:25`; *(4)* **Bloquea por DAG** meter Manicure (`50 min > 45 min`) antes del lavado para no sobre-oxidar el tinte ni dañar el esmalte bajo agua caliente/pelos de corte; *(5)* Reduce la visita de `250 min` (`4h 10m`) a **`200 min` (`3h 20m`)** y habilita a `E1` para facturar otro corte en `09:40–10:25`. *(Si `E1` también domina Cejas, el motor puede auto-asignarle Cejas en su propio gap).*

### 9.3 Anticipos, Retracto, Waitlist y Comisiones Colombia
* **Anticipos condicionales (default configurable):** Exigidos si `total_cop >= $120.000 COP` o `duración > 90 min` o `reliability_score < 55`.
* **Ley 1480 de 2011 (`Art. 47`):** Devolución `100%` automática ante retracto dentro de **5 días hábiles** (contados por `ColombiaCalendarService`) siempre que el servicio no haya iniciado (`CHECKED_IN` auditado). Fuera de ventana aplica reprogramación sin costo o abono a Wallet.
* **Smart Slotting & Smart Waitlist:** `LeanScore(t)` evita huecos huérfanos `< 25 min`; ante cancelación, la lista de espera filtra solo clientes cuya duración quepa en el hueco y notifica por oleadas de máximo 3 mensajes `Utility`.
* **Comisiones Colombia:** Soporta nativamente **(A) Salario base SMLMV 2026 + meta**, **(B) % sobre Neto descontando insumos reales**, y **(C) Arriendo fijo de silla**, con liquidación diaria inmutable usando `MoneyCOP` (propinas `100%` exentas de comisión).

---

## 10. Modelo de Datos Preliminar (`D05`, `D06`, `D08`, `D11`)

Base de datos unificada **PostgreSQL 17** dividida en **9 schemas lógicos gobernados por `FORCE ROW LEVEL SECURITY`**: `core_iam`, `verticals`, `booking_ops`, `finance_saas`, `crm_growth`, `ai_engine` (`pgvector`), `integration_ops`, `audit_compliance` (*append-only* SHA-256) y `analytics_gold` (capas `dbt` protegidas contra `DROP/CREATE` sin RLS). Convención monetaria única: **`MoneyCOP`** (`NUMERIC(19,4)` almacenamiento, redondeo `ROUND_HALF_EVEN` al peso entero en cobros).

```mermaid
erDiagram
    TENANT ||--o{ BRANCH : opera
    TENANT ||--o{ VERTICAL_ACTIVATION : activa
    TENANT ||--o{ CLIENT : unifica_por_empresa
    VERTICAL_MANIFEST ||--o{ VERTICAL_ACTIVATION : instancia
    VERTICAL_MANIFEST ||--o{ SERVICE_DEFINITION : define
    BRANCH ||--o{ RESOURCE_STATION : contiene
    BRANCH ||--o{ APPOINTMENT : agenda
    PROFESSIONAL }o--o{ BRANCH : asignado_a
    PROFESSIONAL ||--o{ PROFESSIONAL_SKILL : domina
    SERVICE_DEFINITION ||--o{ SERVICE_STAGE : descompone
    CLIENT ||--o{ APPOINTMENT : solicita
    APPOINTMENT ||--|{ APPOINTMENT_ITEM : factura
    APPOINTMENT_ITEM ||--|{ APPOINTMENT_STAGE : planifica
    APPOINTMENT_STAGE ||--|{ APPOINTMENT_STAGE_ALLOCATION : "bloquea_EXCLUDE_GIST"
    PROFESSIONAL ||--o{ APPOINTMENT_STAGE_ALLOCATION : atiende
    RESOURCE_STATION ||--o{ APPOINTMENT_STAGE_ALLOCATION : ocupa
    APPOINTMENT ||--o{ PAYMENT_TRANSACTION : respalda
    APPOINTMENT_ITEM ||--o| COMMISSION_LEDGER : liquida
    CLIENT ||--o{ CONSENT_RECORD : "otorga_opcional"
    TENANT ||--o{ CONSENT_RECORD : custodia
    TENANT ||--o{ AI_CREDIT_LEDGER : consume
    TENANT ||--o{ OUTBOX_EVENT : emite
    TENANT ||--o{ ANALYTICS_GOLD_FCT : consolida

    APPOINTMENT_STAGE_ALLOCATION {
        uuid id PK
        uuid tenant_id FK
        uuid appointment_stage_id FK
        uuid branch_id FK
        uuid professional_id FK
        uuid resource_station_id FK
        tstzrange time_slot
        boolean is_active_lock
    }
    CONSENT_RECORD {
        uuid id PK
        uuid tenant_id FK
        uuid client_id "NULLABLE CHECK con session_hash"
        varchar subject_session_hash
        varchar purpose_code
        boolean accepted
        timestamptz expires_at
    }
    AI_CREDIT_LEDGER {
        uuid id PK
        uuid tenant_id FK
        varchar entry_type "GRANT|HOLD|COMMIT|ROLLBACK"
        int credits_delta
        numeric cost_usd
    }
```

> **Invariantes clave del Modelo de Datos:** *(1)* `APPOINTMENT_STAGE_ALLOCATION` desacopla profesional vs. recursos múltiples y aloja las exclusiones GIST; *(2)* `CONSENT_RECORD` admite consentimiento anónimo pre-OTP vía `subject_session_hash` y se concilia tras OTP; *(3)* `audit_events` bloquea `UPDATE/DELETE` con error SQL `42501`; *(4)* `CRM` y `ai_engine` almacenan **cero embeddings o fotos biométricas permanentes** (solo metadata no biométrica tras TTL `24–72 h`).

---

## 11. Experiencias de Usuario (`CAPA 4 — EXPERIENCE ENGINE`) (`D07`, `D11`)

### 11.1 Beauty Design System y Reglas Móviles Colombia
* **Tokens W3C OKLCH en 3 capas:** Tokens base $\rightarrow$ tokens semánticos adaptados por vertical (paleta/contraste auto-calculado WCAG 2.2 AA desde el logo y color primario del salón — **`DEC-UX-02`**, evitando CSS roto).
* **5 Estados obligatorios por componente:** `Idle`, `Loading` (*skeleton*), `Success`, `Empty` (CTA claro) y `Error` (RFC 9457 amigable + recuperación).
* **Presupuesto 4G Colombia (`Android 360px`):** **`< 150 KB` JS gzipped** en *First Load JS* de `/{slug}` (chunk *lazy* `<= 8 MB` de Edge AI cargado solo tras aceptar `BiometricConsentGate`), **`LCP < 2.0 s`**, **`INP < 200 ms`**, `0` errores críticos `axe-core`.
* **Blindaje `InAppBrowserGuard`:** Dado que el `83%–92%` entra desde WebViews de Instagram/TikTok, el portal permite navegar y cotizar adentro sin rebote, y activa un modal de 1 toque (*Abrir en Chrome/Safari*) o cámara nativa OS (`<input capture="user">`) únicamente al activar cámara en vivo o pago PSE/Nequi.

### 11.2 Experiencias Especializadas por Perfil y Vertical
1. **Portal del Cliente (Link Compartible, Zero-App):** Descubrimiento del salón, selector **especializado por vertical** (no genérico: morfología de uña + tono inventario en *Nail*; proporción áurea facial en *Brow*; curvatura/longitud C/CC/D/L y ojo abierto en *Lash*; subtono/altura en *Hair*; largo barba/fade en *Barber*; mapa facial no invasivo cosmético en *Skin*), agenda combinada automática, **Checkout Híbrido SAQ A** (QR Bre-B server-side en vivo + Pure Redirect Wompi PSE/Nequi/Tarjeta), consentimientos granulares (5 checkboxes desmarcados) y Centro ARCO.
2. **PWA del Profesional (Ergonomía Piso de Salón):** Diseñada para **1 sola mano (*Thumb Zone*)** con objetivos táctiles **`>= 48×48 px`** (ej. guantes de látex), 4 pestañas limpias (`Agenda`, `Diseños por Validar`, `Clientes/Portafolio`, `Mis Comisiones`), botón `"+15m"` en tiempo real con alerta de colisión, bandeja `PENDING_TECH_VALIDATION` y soporte **Offline-First (`IndexedDB`)** para consultar la agenda del día sin Wi-Fi estable.
3. **Consola del Propietario / Administrador:** Setup guiado `< 30 min`, activación de verticales y sedes, regla visual de anticipos/comisiones, **dos tarjetas contables separadas (`Ingresos Operativos Devengados` vs. `Recaudo Caja incl. Anticipos/Propinas`)**, **"Comprobante Interno No Fiscal + Export CSV"** en MVP (sin botones muertos de DIAN POS), monitor de créditos IA y `AI Business Director`.
4. **Backoffice Superadministrador (Plano de Control):** Suscripciones SaaS, consumo agregado por tenant, activación de manifests, observabilidad y consola **`Break-Glass`** (cero acceso silencioso a datos de clientas; requiere grant de `<= 4 h` emitido por el Propietario + MFA step-up).

---

## 12. Arquitectura de Inteligencia Artificial (`BEAUTY AI ENGINE`) (`D02`, `D08`, `D09`, `D11`)

### 12.1 Arquitectura en Tres Planos y Control de Costos (`U1–U9`)
1. **Plano 1 — Edge On-Device (`$0` COGS):** `@mediapipe/tasks-vision` (Hand/Face Landmarker 21/468 puntos) + `onnxruntime-web` (`WASM-SIMD`/`WebGPU`, máx. `<= 8 MB` INT8) en Web Worker con CSP `'wasm-unsafe-eval'` acotado. Entrega prueba instantánea de formas y tonos (`U1`), degradando limpiamente a **Captura Foto Guiada (`Photo-First`)** en móviles `<= 3 GB` RAM.
2. **Plano 2 — Visual Generativo Cloud ZDR (`U2` `$0,0414 USD` MVP $\rightarrow$ `~$0,014 USD` Escala):** Enrutamiento multi-proveedor sin *vendor lock-in*: **SAM 2** (segmentación precisa en Modal L4 / servidor) + **FLUX.1 Kontext Pro / Imagen 3 / Gemini Image** con **post-procesamiento determinístico CIE $L^*a^*b^*$** ($\Delta E_{00} \le 3.0$ en uña/ceja, $\le 4.5$ en cabello) y preservación facial **ArcFace (`>= 0.85`)**. En Escala (`>12k–15k` renders/mes, M16+) migra a **`Qwen-Image-Edit` sobre AKS GPU Spot**, reduciendo el costo visual en **`-66%`**.
3. **Plano 3 — Agentes y Analítica (`U4–U9`):**
   * `AI Beauty Advisor` (`U4`, Hybrid RAG `pgvector` RLS + BM25 + `bge-reranker-v2-m3`, `~$0,0021/sesión`).
   * `WhatsApp AI Agent` (`U9`, LangGraph máquina de estados acotada, **`1` burbuja/turno**, `~$0,0031/conv.`).
   * `AI Business Director` (`U5/U6`, sobre **Capa Semántica única `K1..K11` — Cero Text-to-SQL** con verificador numérico `0,00%` error, `~$0,0029/consulta`).
   * `Contenido Comercial` (`U7`, copy + imagen + overlay vectorial SVG determinístico) y `Recomendaciones` (`U8`, Bayesiano MVP $\rightarrow$ LightGBM supervivencia en F2).

### 12.2 Madurez por Capacidad, PoCs y Seguridad IA (`VETO-03/04/05/14`)
* **Dentro de MVP (sujeto a PoCs 1, 2A, 3, 4 — `$2.260 USD` / `4` semanas):** `AI Nail`, `AI Brow`, `AI Hair Color` (`On-Device` + HD), `AI Lash` (Modo A seguro en MVP; HD condicionado a `0%` artefacto periocular en PoC 4), `Advisor`, `Director v1`, `Contenido` y `WA Agent`.
* **Diferido a Fase 2:** `AI Hair Cut / Peinados` (`U3 = $0,085 USD`) por riesgo de *valle inquietante* en rizos 3B–4C.
* **AI Privacy Gateway & FinOps:** Strip obligatorio de EXIF/GPS al ingresar la imagen; ZDR contractual (`Azure OpenAI MAM ContentLogging: false`, BFL, Vertex); TTL `15 min` / `24 h` / `72 h` cita (`0` permanencia biométrica en 360°); *Ledger* doble entrada con *hold/rollback* automático ante fallos; y compuerta **`2` HD anónimos (`Turnstile`) + `3` con OTP WhatsApp**.

---

## 13. Arquitectura de WhatsApp y Notificaciones (`D03`, `D04`, `D08`, `D09`)

* **Integración Oficial Directa (`Meta Tech Provider + Embedded Signup`):** Cero intermediarios BSP con sobrecosto (`Twilio` cobra `7,25×`). Soporta **WhatsApp Coexistence** para salones que conservan su número comercial actual en app WhatsApp Business (`20 MPS`, webhook `smb_message_echoes` y monitor proactivo automático de la regla de actividad móvil cada `7–14` días).
* **Modelo Económico en MVP (`DEC-INT-01` / `DEC-FIN-02`):** **BYO Meta Card** con **0% recargo** sobre tarifas directas Meta Colombia (`$2,80 COP` Utility, `1.000` conversaciones `Service` gratis/mes/número, ventana `Click-to-WhatsApp` `72 h` gratis). Consolida respuestas IA a **1 burbuja por turno** para contener costos tras reforma Meta Oct 2026.
* **Arquitectura Resiliente + `Compliance Gate` Ley 2300 (`VETO-07/09`):**
  * Recepción webhook `POST` con validación `X-Hub-Signature-256` sobre *raw body* en `< 50 ms`, idempotencia en Redis/BD y colas segregadas en **Azure Service Bus** (`q.wa.tx` prioritaria vs. `q.wa.marketing` aislada + DLQ).
  * Bloqueo estricto de horario (`L–V 7am–7pm`, `Sáb 8am–3pm`, `0` domingos/festivos Colombia via `ColombiaCalendarService`), cancelación inmediata `"STOP"` (`< 1 s`), prohibición de mezcla promocional en plantillas `Utility`, y **deshabilitación dura de campañas masivas `Marketing` en MVP hasta integrar el RNE de la CRC (`DEC-SEG-06`)**.
* **Canales complementarios en MVP:** Email transaccional vía **Resend** (FEV SaaS, ARCO, recibos), **Web Push PWA** para profesionales (alertando limitación iOS sin instalación en pantalla inicio), y **SMS Twilio** (`~$207 COP`) bloqueado salvo OTP de emergencia con tope duro (`1/4/12` por plan).

---

## 14. Modelo Financiero SaaS (`D09`)

*Base monetaria: COP antes de IVA · TRM `$3.498,46 COP/USD` · Descuento pago anual: `-15%`.*

### 14.1 Planes Comerciales, Cuotas Calibradas y Add-Ons
| Plan | Mensual (`COP / USD`) `[HIPÓTESIS]` | Alcance Operativo | Cuota IA Cloud (`U1` gratis) | Margen Bruto Unitario |
|---|---|---|---|---|
| **1. Starter Solo** *(100% Self-Serve)* | **`$59.900 COP`** (`US$17,12`) | `1` sede · `1` prof. · `1` vertical · Link + BYO Bre-B/Wompi | **`25` cr/mes** (`20` Advisor) | **`87,0%`** |
| **2. Boutique Pro** *(Beachhead 1A)* | **`$139.900 COP`** (`US$39,99`) | `1` sede · `<=4` prof. · `2` vert. · Combos + QR Bre-B + 3 comisiones | **`100` cr/mes** (`250` WA IA) | **`81,1%`** |
| **3. Estudio Crecimiento** *(Core ICP)* | **`$259.900 COP`** (`US$74,29`) | `1` sede · `<=12` prof. · Multivertical + Recursos + Wallet/Paquetes | **`220` cr/mes** (`700` WA IA + Dir) | **`78,0%`** |
| **4. Multisede / Cadena** *(Fase 2–3)* | **`$459.900`** (2 sedes) + **`$169.800`** extra | `2+` sedes · `20+` prof. · Rotación multi-sede + BI Ejecutivo | **`450` cr** + **`200`/sede** | **`75,0%`** |

* **Add-Ons de Expansión NRR:** Pack `100 cr` **`$29.900 COP`** (`60d`), `300 cr` **`$79.900 COP`**, `1.000 cr` **`$229.900 COP`**; Profesional extra **`$19.900/mes`**; Sucursal extra Estudio **`$139.900/mes`**; **POS Electrónico DIAN Salones (Fase 2 M10+)** **`$49.900/mes`** (`<=500` docs); Silo BD Enterprise (Fase 3) **`+$350.000/mes`**.

### 14.2 Unit Economics y Trayectoria Financiera a 36 Meses (Escenario Base)
* **Ponderado Steady-State (`15% / 40% / 35% / 10%` mezcla):** ARPU **`$218.880 COP`** (`US$62,56`) · COGS Variable **`$47.487 COP`** · Margen Bruto Unitario **`78,3%`** · Churn Ponderado `3,8%` · CAC **`$658.250 COP`** · LTV **`$7.172.815 COP`** · **`LTV:CAC = 10,9×`** · **Payback CAC = `3,8 meses`**.
* **Inversión Pre-Operativa (`M0`):** **`$88.000.000 COP`** (`$60M` núcleo MVP + `$7,91M` PoCs IA + `$12M` Legal/EIP + `$3,5M` Lab móviles + `$4,59M` S.A.S./setup).

| Hito / Año | Salones Activos | MRR / Ingresos Anuales | Margen Bruto | EBITDA | Caja Acumulada / Indicador Clave |
|---|---:|---:|---:|---:|---|
| **M03** | `30` | `$5,01M` MRR | `56,8%` | `-$30,13M` | `-$180,39M COP` (ACA Piloto) |
| **M06** | `103` | `$18,40M` MRR | `67,4%` | `-$29,52M` | `-$273,88M COP` (Cierre Ola 1) |
| **M12** *(Año 1)* | `348` | `$70,99M` MRR (`$325,8M` Año 1) | `71,8%` (`69,8%` A1) | `-$15,63M` (`-$352,7M` A1) | `-$440,69M COP` (Promoción AKS M11) |
| **M15** *(Valle Caja)* | `~500` | `~$104M` MRR | `~74,0%` | `~-$6M` | **`-$484,20M COP`** (**Requiere `$580M` / `~$166k USD` c/ 20% colchón**) |
| **M16** *(Break-Even)* | **`551`** | **`$116,20M` MRR** (`$1,39B` ARR) | `~75,5%` | **`>= $0,00M`** | Punto de Equilibrio Operativo |
| **M24** *(Año 2)* | **`976`** *(~5% SAM)* | **`$217,55M` MRR** (`$2,61B` ARR) | **`78,9%`** (`77,4%` A2) | **`+$77,23M/m`** (`+$318,7M` A2) | `-$121,99M COP` (ya opera `Qwen` GPU Spot) |
| **M36** *(Año 3)* | Escala estable | `$3.523,1M` Ingresos Año 3 | `79,4%` | **`+$1.530,5M` Año 3** | **Payback `26m` · VAN `+$975,5M` · TIR `100,3%` · B/C `1,28`** |

* **Sensibilidad crítica:** El modelo resiste `+25%` de devaluación TRM (`GM 75,9%`, `TIR 86,7%`), pero rompe el piso de `75%` si se permite uso `2×` sin topes de IA Visual (`71,4%`) y exige `+$103M` extra si se cae en guerra de precios `-15%` o churn `+4 pp`. Cláusula obligatoria en contratos: indexación anual automática (`IPC` o `TRM +15%`).

---

## 15. Alcance del MVP Integral Reconciliado (`D10`, `D01`–`D12`)

El MVP Integral resuelve la tensión entre completitud multivertical y velocidad segura al mercado dividiendo **Capacidad Arquitectónica Lista Día 1** vs. **Activación Comercial Progresiva**:

| Categoría | Incluye en MVP Integral | Diferido / Feature Flag Controlado (Fase 2–3) | Fuera de Alcance (Prohibido) |
|---|---|---|---|
| **Núcleo & Seguridad (`Capas 1 y 5`)** | PG 17 `FORCE RLS` (9 schemas incl. `analytics_gold`), OAuth 2.1 PKCE, MFA, Break-Glass `<=4h`, Audit WORM SHA-256, Outbox Service Bus, FEV SaaS propia (`Alanube/Matias`), PITR `5m/30m`. | Silo Enterprise BD dedicada, promoción ACA $\rightarrow$ AKS (`>150` salones), API Pública / Webhooks salientes B2B. | Microservicios separados por módulo, credenciales estáticas o acceso admin silencioso. |
| **Verticales (`Capa 2`)** | **6 `Vertical Manifests` completos y validados**; **Ola 1 Comercial:** `Nail + Brow + Lash` Studio. | **Ola 2:** `Hair` + `Barber`; **Ola 3:** `Skin` CIIU 9602 (bloqueado hasta DLP `SEC-MVP-08` + legal). | Medicina estética invasiva (`CIIU 8692`), Historia Clínica / RIPS. |
| **Agenda & Comisiones** | `ServiceStage`, DAG combinado paralelo/secuencial, `appointment_stage_allocations` GIST, `PENDING_TECH_VALIDATION`, Hold `30m/15m`, Retracto Ley 1480, 3 esquemas comisiones CO, Smart Waitlist v1. | Smart Waitlist con ML de probabilidad y rotación multi-sede corporativa avanzada. | Nómina electrónica PILA o pagos directos sin pasarela regulada. |
| **UX/UI (`Capa 4`)** | 4 experiencias Next.js 16 OKLCH (`<150 KB` JS), `InAppBrowserGuard`, PWA Pro (`>=48px`, `IndexedDB`), Comprobante Interno No Fiscal + CSV. | Botón y flujo POS DIAN multi-NIT en Caja Admin (oculto en MVP); panel Power BI DirectLake. | App nativa obligatoria iOS/Android para cliente final; botones muertos sin backend. |
| **IA (`Capa 3`)** | `AI Nail`, `AI Brow`, `AI Hair Color` (`On-Device` + HD $\Delta E_{00}$), `AI Lash` (Modo A + HD sujeto PoC 4), `Advisor` RAG, `Director` Capa Semántica `K1..K11`, `WA Agent` 1-burbuja, Contenido SVG. | `AI Hair Cut` (`U3`), `Qwen-Image-Edit` AKS GPU Spot (M16+), LightGBM supervivencia (`U8`). | Text-to-SQL libre (`VETO-14`), retención `>72h` de selfies biométricas, SDKs AR cerrados por MAU. |
| **Pagos, WA & CRM** | Meta Cloud API + Coexistence (`BYO Card`), Wompi BYO + QR Bre-B `1%+IVA` + Pure Redirect SAQ A, Google Calendar/Maps, Perfil 360° + ARCO + Wallet + Referidos + Paquetes simples. | **WA Marketing Masivo / Win-Back** (bloqueado hasta integrar **RNE CRC**), Membresías recurrentes + Gift Cards (Ola 2), Mercado Pago/Bold, WA Flows nativos, Lakehouse ADLS. | Agregación de fondos de salones (SARLAFT), envío promo sin RNE (`VETO-07`), SMS masivo. |

---

## 16. Roadmap en 12 Fases con Pistas Paralelas SDD (`D10`)

Cada fase integra **Objetivos, Responsables, Dependencias, Entregables, Riesgos y Criterios de Aceptación verificables**. **Regla anti-cuello de botella:** trámites externos de varias semanas (Meta Tech Provider, Azure ZDR MAM, validación WTP y 4 PoCs IA) inician en paralelo desde la **Semana 1**.

```mermaid
flowchart LR
    F1["F1: Investigacion WTP, Legal y 4 PoCs IA ($23.4M)"] --> F2["F2: Estrategia y UX/UI Mobile-First"]
    F1 -. "Paralelo Sem 1: Meta Tech Provider + Azure MAM" .-> F9
    F2 --> F3["F3: Arquitectura RLS, SPEC.md y CONTRATOS/"]
    F3 --> G0{{"GATE SDD-0: Aprobacion Gerente + Firmas"}}
    G0 --> F4["F4: Beauty Core (IAM/Catalog/Finance/CRM)"]
    G0 --> F5["F5: Vertical Engine (6 Manifests)"]
    G0 --> F8["F8: Beauty AI Engine (Gateway/Visual/RAG)"]
    G0 --> F9["F9: Meta WA, Wompi/Bre-B, Outbox y DIAN SaaS"]
    F4 & F5 --> F6["F6: Motor Reservas GIST y Comisiones"]
    F6 & F8 & F9 --> F7["F7: Integracion MVP Integral y 4 Portales"]
    F7 --> F10["F10: Red-Team, Testcontainers y QA verificar.py"]
    F10 --> GQA{{"GATE QA-N3: Sello Exclusivo Director QA"}}
    GQA --> F11["F11: Piloto Comercial Ola 1 (6-20 Salones BOG/MED)"]
    F11 --> F12["F12: Lanzamiento y Escala Ola 2/3 (AKS + Qwen + DIAN)"]
```

| Fase | Objetivo Clave | Dueños Principales | Dependencias | Entregables y Criterio de Aceptación (`Gate`) |
|---|---|---|---|---|
| **1. Investigación y Validación** | Validar WTP (`n=40` + `n>=200`), 4 PoCs IA (`$2.260 USD`), EIP legal (`$12M`) y trámites Meta/ZDR. | Mercado · IA · Seguridad · Integraciones | Aprobación presupuesto pre-construcción `$23,41M` | Reporte WTP, MOS `>=4.0–4.2` y $\Delta E_{00}$ en PoCs, dictamen jurídico Ley 1581/711, radicado Meta. |
| **2. Estrategia y UX/UI** | Cerrar flujos *Visual-to-Booking*, Design System OKLCH, 6 UI verticales y prototipos en 3 celulares físicos. | Producto · UX/UI · Operaciones | Hallazgos PoC/WTP Fase 1 | Prototipo Figma validado en `360px` + IG/TikTok WebView; `0` flujos muertos. |
| **3. Arquitectura, BD y `SPEC.md`** | Congelar **SPEC.md (CU-01..14)**, `CONTRATOS/` (OpenAPI/JSON Schema/SQL RLS) y `verificar.py` esqueleto. | Arquitecto SDD · Backend · Seguridad · SRE · QA | **Aprobación Documento Maestro (Secc. 18)** | **Gate SDD-0:** Firmas de Directores + 0 contradicciones en `CONTRATOS/`. |
| **4. `Beauty Core` (Paralela)** | Construir `core_iam`, `catalog_core`, `finance_saas`, `crm_growth`, `audit_compliance` WORM y `MoneyCOP`. | Backend · Seguridad · Data/BI | Gate SDD-0 | `SEC-MVP-01/02/03/10/11` y `test_boundaries.py` verdes en Testcontainers. |
| **5. `Vertical Engine` (Paralela)** | Implementar cargador `Vertical Manifest 2020-12`, 6 manifests iniciales y filtro DLP `VETO-06`. | Backend · UX/UI · Operaciones | Gate SDD-0 | `test_vertical_manifests.py` + `SEC-MVP-08` (bloqueo `422` términos clínicos) verdes. |
| **6. Motor Reservas Inteligente** | Implementar `ServiceStage`, DAG combinado, `appointment_stage_allocations` GIST, `PENDING_TECH_VALIDATION` y comisiones CO. | Operaciones · Backend | Fases 4 y 5 | **`OPS-MVP-01..10` verdes** (`50` TX paralelas = `1` éxito / `49` `409`; `p95 < 150ms`). |
| **7. Integración MVP y Portales** | Unir los 4 portales Next.js 16 + `Experience Engine` + `dbt analytics_gold` RLS + lanzador oficial. | UX/UI · Backend · Data/BI · SRE | Fases 6, 8 y 9 | `<150 KB` First Load JS, `LCP < 2.0s` 4G, `|Gold - Bronze| < 0.01 COP`, `axe-core` = 0. |
| **8. `Beauty AI Engine` (Paralela)** | Desplegar `AI Privacy Gateway`, Edge AI, Visual Nail/Brow/HairColor/Lash, RAG, WA Agent y Director Semántico. | IA · Seguridad · Data/BI | Fases 1 (PoCs/MAM) y Gate SDD-0 | `SEC-MVP-04/05/06/13`, Golden Sets (`Groundedness >= 0.92`, `0%` error numérico), `ROLLBACK` créditos. |
| **9. WhatsApp, Pagos y DIAN SaaS** | Conectar Meta Cloud/Coexistence, Wompi BYO + QR Bre-B, Ley 2300 Gate, FEV SaaS (`Alanube/Matias`) y Service Bus. | Integraciones · Seguridad · SRE | Trámites Meta/Wompi de F1 + Gate SDD-0 | `SEC-MVP-07/09/14`, `SRE-MVP-02/05`, `0` mensajes marketing sin RNE, <50 ms webhooks. |
| **10. Pruebas, Seguridad y QA Gate** | Ejecutar suite completa `verificar.py` (`static`, `contracts`, `mutation >=80%`, `db-rls`, `e2e`, `ai-eval`, PITR `GameDay`). | **Director QA (Único Certificador)** · SRE · Seguridad | Fase 7 integrada | **Gate QA-N3:** Únicamente `Director_Calidad_QA_Testing` emite `🟢 Aprobada` con salida real en verde. |
| **11. Piloto Comercial Ola 1** | Despliegue en `6–20` salones `Nail/Brow/Lash` (Bogotá/Medellín) midiendo línea base, *no-shows*, WebViews y SLOs 99.9%. | Producto · Operaciones · SRE · Finanzas | Gate QA-N3 en verde | Error Budget positivo, `<8%` *no-show*, NPS piloto y reconciliación caja `100%`. |
| **12. Escalamiento (Ola 2 y 3)** | Activar `Hair + Barber`, Membresías/GiftCards, POS DIAN (`$49.9k`), RNE Marketing, `AKS` (`~150` salones), `Qwen` GPU Spot (M16) y `Skin`. | Comité Completo | Estabilidad Piloto F11 + RNE CRC | Break-Even M16 (`551` salones), `GM >= 78%`, promoción sin downtime a AKS. |

---

## 17. Matriz de Riesgos Consolidada (`D10`, `D04`, `D06`, `D09`, `D12`)

| ID | Riesgo Consolidado | Prioridad | Disparador Temprano | Mitigación Determinística Comprometida |
|---|---|---|---|---|
| **RSK-01** | Uso clínico/invasivo en `SKIN STUDIO` o HCE (`Ley 711 / Res. 3100`, **VETO-06**). | **🔴 P0** | Intento de crear servicio/nota con términos médicos. | Catálogo cerrado cosmético + filtro DLP `422` + disclaimer + lanzamiento diferido a Ola 3. |
| **RSK-02** | Fuga cross-tenant vía ORM, PgBouncer, `pgvector` o `dbt` (**VETO-01/02**, `TH-01`). | **🔴 P0** | Falla en `test_tenant_isolation.py` o error PgBouncer. | `FORCE RLS` en los 9 schemas + `set_config(..., true)` + `beauty_app_rw` sin `DELETE/BYPASSRLS` + cero `CREATE OR REPLACE` en `dbt`. |
| **RSK-03** | Sanción SIC hasta `2.000 SMLMV` por biometría/EXIF/ZDR (`Ley 1581 / Circ. 002`, **VETO-03/04/05**). | **🔴 P0** | Demora Azure MAM o selfie >72 h / SAS >10 min. | On-Device `$0` primero, 5 checkboxes desmarcados, EXIF strip, SAS `<=10m`, TTL `24h/72h`, `0` biometría en 360°, ZDR obligatorio. |
| **RSK-04** | Multas `Ley 2300` o bloqueo Meta por campañas sin RNE CRC / error `131049` (**VETO-07**). | **🔴 P0** | Envío dominical/festivo o promo sin registro RNE. | `Compliance Gate` con `ColombiaCalendarService`, `"STOP"` `<1s`, y **Marketing masivo bloqueado por código hasta integrar RNE CRC**. |
| **RSK-05** | Colapso de margen SaaS por abuso IA HD (`LLM10`) o choque FX (`VETO-FIN #1/2`). | **🔴 P0** | Consumo `>70%` cuota en semana 1 o tráfico bot. | Cuotas `25/100/220/450` + hard-cap `2` anon Turnstile + `3` OTP + `ROLLBACK` en fallo + migración `Qwen` GPU Spot M16 + cláusula IPC/TRM. |
| **RSK-06** | Suspensión Meta *"AI Providers"* o desconexión **Coexistence** (regla 7–14 días). | **🟠 P1** | `smb_message_echoes` ausente `>5` días o chat fuera de dominio. | Tech Provider Sem 1, router acotado al salón + 1 burbuja/turno + alerta al dueño al día 5/10 sin abrir app móvil WA. |
| **RSK-07** | Fraude de pantallazos, webhook Wompi perdido o disputas retracto `Ley 1480 Art. 47`. | **🟠 P1** | Pago `PENDING >15m` o reclamo `<5` días hábiles. | BYO Wompi + QR Bre-B SAQ A Pure Redirect, HMAC raw-body, job reconciliación pre-expiración de holds y flag automático retracto 5d. |
| **RSK-08** | Efecto dominó en coloración (`OP-AMEF-01`, NPR=378) o violación DAG en combos. | **🟠 P1** | Exceso en `WORK_TIME` o choque de lavacabezas. | `ServiceStage` + `EXCLUDE USING gist` en asignaciones + bloqueo químico rígido + botón `"+15m"` en PWA Pro. |
| **RSK-09** | Objeción comercial por ausencia de POS DIAN nativo en MVP frente a `WeiBook` (`US$39`). | **🟠 P1** | Pérdida de demos 5–12 sillas por exigencia DIAN inmediata. | Posicionar ROI (`3` *no-shows* + WA `$2,80`) y ejecutar Add-on POS DIAN (`$49.9k`) como Sprint 1 de Ola 2 (M10). |
| **RSK-10** | Rebote en WebViews IG/TikTok, Android 4G Mali OOM o valle inquietante `Hair Cut`. | **🟠 P1** | Rebote `>40%` en bio links IG o MOS `<4.0`. | `InAppBrowserGuard` + `<input capture="user">` + `Photo-First`, `<150 KB` JS, Lab 3 teléfonos físicos CO y diferir `AI Hair Cut` a F2. |
| **RSK-11** | "Doble Verdad" contable (`Caja` vs `Devengado`) o alucinación numérica IA (`VETO-14`). | **🔴 P0** | Descuadre `> $0.01 COP` entre cierre y tablero Gold. | Prohibido Text-to-SQL; `semantic_catalog` `K1..K11` + `MoneyCOP` + Balance Check automático en `verificar.py`. |
| **RSK-12** | Estrés operativo de sábados o saturación PgBouncer / caída Azure sin recuperación rápida. | **🟠 P1** | Latencia `>150 ms` o `burn-rate` > umbral SLO `99.9%`. | `D2ds_v5` GP DB + PgBouncer `6432`, `minReplicas>=1`, Service Bus colas segregadas, degradación automática HD $\rightarrow$ On-Device y **`RPO<=5m / RTO<=30m`**. |

---

## 18. Decisiones Pendientes para Aprobación del Gerente General

Para cerrar la Fase `N0` y autorizar al `Director_Arquitecto_Especificaciones` a redactar `SPEC.md` y `CONTRATOS/`, se someten a resolución ejecutiva **10 decisiones rectoras** (que consolidan `DEC-SEG-01..07`, `DEC-ARQ-01..06`, `DEC-OPS-01..06`, `DEC-UX-01..05`, `DEC-CRM-01..06`, `DEC-FIN-01..06`, `DEC-QA-01..05`, `DEC-SRE-01..05` y `DEC-SDD-01..05`):

| # | Decisión Ejecutiva (IDs Consolidados) | Opción Recomendada por el Comité | Alternativa Evaluada | Impacto Clave |
|---|---|---|---|---|
| **1** | **Estrategia de Lanzamiento Multivertical y Fidelización MVP** (`DEC-SDD-05`, `DEC-CRM-02`) | **Arquitectura de 6 Verticales lista Día 1 + GTM Ola 1 (`Nail+Brow+Lash`, Wallet/Referidos/Paquetes)**; `Hair/Barber` + Membresías/GiftCards en Ola 2; `Skin` (solo CIIU 9602 + DLP) en Ola 3. | Lanzar comercialmente las 6 verticales y membresías completas en Ola 1. | Evita dilución de UX/GTM y protege calidad de PoCs en Nail/Brow/Lash. |
| **2** | **Cuotas FinOps IA, Precios y Canal `Self-Serve`** (`DEC-FIN-01/05/06`, `DEC-UX-04`) | **Planes `$59.9k / $139.9k / $259.9k / $459.9k+` con cuotas `25/100/220/450+200` + Pack `$29.9k/100 cr`**; On-Device libre + `2` HD Turnstile + `3` OTP; `Starter` 100% Self-Serve; indexación anual IPC/TRM y validar WTP (`n>=200`). | Cuotas altas de `D02` (`400–2.000`) o fuerza de ventas para `Starter`. | Garantiza Margen Bruto `>= 75%` (`78,9%` M24) y `LTV:CAC 10,9×`. |
| **3** | **Presupuesto Pre-Construcción y Fondeo del Valle de Caja** (`DEC-FIN-03/04`, `DEC-QA-05`) | Aprobar **`$23,41M COP` (`~$6.690 USD`)** iniciales (4 PoCs IA `$7,91M` + Legal/EIP `$12M` + Lab 3 celulares físicos CO `$3,5M`) y plan de capitalización **`$580M COP` (`~$166k USD`)** por hitos (pico M15). | Saltar PoCs/Legal o *bootstrap* sin colchón en M9–M16. | Mitiga riesgo de invalidez SIC/UX y asfixia financiera pre Break-Even M16. |
| **4** | **WhatsApp: Cobro BYO Meta Card vs. Marketing RNE** (`DEC-INT-01`, `DEC-FIN-02`, `DEC-SEG-06`, `DEC-CRM-01`) | **MVP BYO Meta Card (`0%` recargo sobre `$2,80` Utility + `1.000` Service gratis)** + **1 burbuja/turno** + **deshabilitar Marketing Masivo hasta integrar RNE CRC** (mantener reactivo 24h y Click-to-WA 72h). | Subsidiar mensajes incluidos vía Credit Line o lanzar campañas sin RNE. | Cero riesgo de cartera en MVP y cumplimiento estricto de `Ley 2300` (**VETO-07**). |
| **5** | **Facturación DIAN y Modo de Checkout** (`DEC-SDD-02`, `DEC-INT-03`, `DEC-SEG-05`, `DEC-ARQ-06`) | **FEV SaaS propia en MVP (`Alanube/Matias`)** + **POS DIAN salones como Add-on Ola 2 (`$49.9k/mes`)** *(sin botón muerto en MVP)*; **Checkout Pure Redirect Wompi + QR Bre-B server-side (SAQ A puro)**. | POS DIAN multi-NIT en MVP o widget embebido con controles PCI 6.4.3/11.6.1. | Evita retraso de `6–10` semanas en salida al mercado y minimiza alcance PCI DSS. |
| **6** | **Privacidad Biométrica, Menores y CSP-WASM** (`DEC-SDD-01`, `DEC-SEG-02/07`, `DEC-QA-01/03`) | **TTL `15m` anónimo / `24h` defecto / `72h` cita pendiente**, SAS `<=10m`, `0` biometría en 360°, **`client_id` nullable**, **bloqueo estrictamente `>=18` años en IA MVP**, y **`'wasm-unsafe-eval'` acotado a `/{slug}/probar-ia`**. | Retener fotos 90 días, flujo parental complejo en MVP o bloquear WASM. | Blindaje total ante SIC `Ley 1581 / Circ. 002/2024` sin sacrificar Edge AI `$0`. |
| **7** | **Stack Técnico, Topología Azure `East US 2` y RPO/RTO** (`DEC-SDD-03`, `DEC-ARQ-01..04`, `DEC-SRE-01..04`) | **Python 3.12 + FastAPI unificado + `pgvector`/`analytics_gold` bajo `FORCE RLS` + ACA (`min>=1`, PG `D2ds_v5`, `$385,68/mes`) $\rightarrow$ AKS (`120–150` salones)** en **`East US 2` (+ DR `South Central US`)**, **`RPO<=5m / RTO<=30m`** + **Entra External ID** (tras PoC OTP WA) + **Service Bus**. | Dual stack NestJS+FastAPI, AKS desde Día 1 o PG Burstable `B2ms`. | Ahorra `~$300–$450/mes` en piloto con paridad OCI/PgBouncer y resiliencia de sábados. |
| **8** | **Reglas del Motor de Reservas y Validación Técnica IA** (`DEC-OPS-01..06`, `DEC-UX-03`) | Hold **`30m` normal / `15m` pico vie/sáb**, anticipo default **`>=$120k / >90m / score<55`**, **retracto 5 días hábiles (`Ley 1480`)**, auto-paralelismo para pro polivalente, estado `PENDING_TECH_VALIDATION` en diseños complejos y recarga dinámica $\alpha_p$ con aprobación Admin. | Hold fijo `30m` siempre o aprobación ciega de diseños artísticos sin SLA. | Equilibra conversión en días valle con blindaje anti-acaparamiento los sábados. |
| **9** | **Política UX de Brand Kit y WebViews In-App** (`DEC-UX-01/02`) | **Navegación fluida dentro de WebView IG/TikTok** pidiendo abrir Chrome/Safari (o `<input capture="user">`) solo en cámara en vivo/PSE; **Brand Kit estructurado** (Logo + Primario OKLCH + 3 pares tipográficos). | Bloquear portal completo en WebViews o CSS libre sin restricción. | Cero rebote en links de redes sociales y garantía matemática WCAG 2.2 AA. |
| **10** | **Gobernanza QA (`verificar.py`), CI Cost-Guard y Benchmarks Fase 3** (`DEC-QA-04`, `DEC-CRM-05/06`, `DEC-SRE-05`) | Suite determinística (`$0` IA) en cada PR + `--stage mutation` & `--stage ai-eval` (`<$30/corrida`) nocturno/pre-release; `dbt + PG Gold + DuckDB` en MVP; `keep-warm` Modal vie/sáb + sampling OTel `10%/100%`; cláusula opt-in de benchmarks anónimos ($k \ge 20$) para Fase 3. | Ejecutar LLMs en vivo en cada commit o instalar Lakehouse/Power BI en MVP. | Velocidad de ingeniería N3 sin costos ocultos de CI ni infraestructura prematura. |

---

*Documento Maestro consolidado el 2026-11-29 en estricto cumplimiento del Brief v2.0 (Secciones 16, 17, 18 y 20) y `AGENTS.md`. Siguiente paso tras aprobación del Gerente General: redacción formal de `SPEC.md`, `CONTRATOS/` y `verificar.py` en Fase 3.*
