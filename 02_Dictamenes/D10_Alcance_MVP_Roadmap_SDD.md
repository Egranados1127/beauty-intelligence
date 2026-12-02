# DICTAMEN D10 — ALCANCE RECONCILIADO DEL MVP INTEGRAL, ROADMAP DE 12 FASES, MATRIZ DE RIESGOS Y BLUEPRINT SDD: BEAUTY INTELLIGENCE

| Campo | Detalle |
|---|---|
| **Código de Dictamen** | `D10_Alcance_MVP_Roadmap_SDD` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Mercado Inicial** | Colombia (`COP`, zona horaria `America/Bogota`, TRM ref. `$3.498,46 COP/USD` / `$3.500 COP/USD`) |
| **Rol Emisor** | Director de Arquitectura de Especificaciones (`Director_Arquitecto_Especificaciones`) |
| **Nivel de Rigor SDD Objetivo** | **N3 — Producción Crítica** *(manejo de dinero/anticipos, datos sensibles/biométricos Ley 1581, multi-tenancy SaaS, integración WhatsApp/Pasarelas/DIAN)* |
| **Estado Actual en Disco** | **N0 — Descubrimiento / Documento Maestro** (`SPEC.md`, `TAREAS.md`, `CONTRATOS/`, `verificar.py`, lanzador `.bat` = **`NO EXISTE`**) |
| **Modo de Ejecución** | **Solo Lectura** *(cero archivos creados o modificados en disco; sin auto-certificación QA)* |
| **Fuentes Auditadas** | `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md`, `ESTADO_ACTUAL.md`, `D01`–`D08` |
| **Fecha de Emisión** | 2026-11-29 |
| **Estado de Certificación SDD** | 🟡 **Listo para Debate de Comité, Decisión del Gerente y Formalización de `SPEC.md` / `CONTRATOS/`** *(La certificación `🟢 Aprobada` en construcción corresponde exclusivamente a `Director_Calidad_QA_Testing` tras ejecutar `verificar.py`)* |

---

## Resumen Ejecutivo y Auditoría SDD (Cero Complacencia)

La auditoría cruzada entre `BRIEF_BEAUTY_INTELLIGENCE_v2.0.md` y los ocho dictámenes de las Oleadas 1 y 2 (`D01`–`D08`) confirma que **BEAUTY INTELLIGENCE** posee un *white space* real y defendible en Colombia: ningún competidor local ni global (11 plataformas auditadas en `D01`) combina prueba virtual IA conectada al catálogo/agenda (*Visual-to-Booking*), motor de reservas multi-etapa paralelo/secuencial, pagos locales **Bre-B / Wompi** antifraude y **WhatsApp Cloud API directa** sin sobrecargos 70x.

Sin embargo, el análisis *Spec-Driven Development* (SDD) detecta una **fractura crítica de alcance y secuencia** que haría colapsar el proyecto si se iniciara construcción sin reconciliación formal:

1. **🔴 Tensión "MVP Integral" vs. Realidad Técnica, Comercial y Legal:** El Brief exige simultáneamente un *MVP integral* (Decisión 9), 6 verticales especializadas sin UI genérica, 6 motores de IA, automatización comercial completa por WhatsApp y gestión integral. En contraste, `D01` demuestra que atacar 6 segmentos y 4 modelos visuales de IA al mismo tiempo diluye el GTM y dispara el CAC; `D02` prueba que **AI Hair Cut** sufre alto riesgo de valle inquietante y duplica el COGS (`$0.085` vs `$0.042 USD`); `D03` demuestra que embeber **POS Electrónico DIAN para salones** en el MVP retrasa 6–10 semanas y expone a cierres de caja; y `D04` impone **14 Vetos bloqueantes** (entre ellos **VETO-06** en `Skin Studio` y **VETO-07** bloqueando campañas promocionales si no existe cruce automatizado con el **RNE de la CRC**).
2. **🔴 Desalineaciones Inter-Dictamen Detectadas:** Existen 5 contradicciones activas entre `D01`–`D08` (retención de imágenes `90 días` vs `24–72 horas`; ACA vs AKS desde Día 1; ventana de hold `10–15 min` vs `30 min`; alcance DIAN salones; y fidelización MVP) que **deben zanjarse en Comité antes de redactar una sola línea de `SPEC.md` o código**.
3. **🚀 Solución Arquitectónica SDD (Desacoplamiento Estructural vs. Activación por Olas):** Se resuelve formalmente separando **(a) Arquitectura Base Multivertical Completa desde el MVP** (`CAPA 1 BEAUTY CORE` + `CAPA 2 VERTICAL ENGINE` + `CAPA 4` Manifest-Driven UI listos y probados en `verificar.py` para las 6 especialidades sin acoplamiento) de **(b) Activación Comercial por Feature Flags y Olas de Mercado** (Ola 1 Beachhead `Nail + Brow + Lash` en Bogotá y Medellín; Ola 2 `Hair + Barber` + DIAN Salones + Membresías + Marketing RNE; Ola 3 `Skin Studio` + Cadenas Silo Enterprise + LATAM).

---

## 1. Alcance Reconciliado del "MVP Integral" (Sección 15 del Documento Maestro)

### 1.1 Resolución Formal de la Tensión Estrategia ↔ Ingeniería ↔ Regulación

Para honrar íntegramente las **10 Decisiones Estratégicas Aprobadas** del Brief (en especial la **Decisión 5** *multiempresa/multisucursal/multivertical*, **Decisión 9** *Lanzamiento: MVP integral* y **Decisión 10** *incorporar especialidades sin reconstruir la plataforma*) sin violar las **Reglas de Desarrollo (Secc. 17)** ni los **14 Vetos de Seguridad (`D04`)**, el "MVP Integral" se define sobre **tres planos independientes**:

1. **Plano 1 — Arquitectura Base Lista para 6 Verticales (Construcción Obligatoria Día 1):**
   - `CAPA 1 (BEAUTY CORE)` y `CAPA 2 (VERTICAL ENGINE)` se construyen **100% agnósticos a la vertical**, gobernados por *Vertical Manifests* versionados (`JSON Schema Draft 2020-12`) y `VerticalExperienceManifest` (`D05` + `D07`).
   - En `CONTRATOS/verticals/` y en la batería `verificar.py`, las **6 verticales iniciales** (`nail_studio`, `brow_studio`, `lash_studio`, `hair_studio`, `barber_studio`, `skin_studio`) quedan modeladas, validadas contra el esquema y probadas en concurrencia de agenda multi-etapa, demostrando mecánicamente cero acoplamiento (`if vertical == ...` prohibido).
2. **Plano 2 — Activación Comercial y Profundidad por Olas (`Feature Flags` por Tenant/Plataforma):**
   - **Ola 1 — Beachhead Comercial MVP (Meses 1–4 de operación comercial):** Estudios boutique (2–4 sillas) y salones especializados medianos (4–12 sillas) en Bogotá y Medellín en la tríada **`Nail Studio + Brow Studio + Lash Studio`**. Maximiza frecuencia de retorno (14–21 días), valida combos paralelos/secuenciales, explota los motores visuales con mayor madurez de PoC (`AI Nail`, `AI Brow`, y `AI Lash` condicionado al 0% artefacto ocular) y evita el riesgo regulatorio sanitario de `Skin Studio` (`CIIU 8692/RIPS`) y el valle inquietante de `AI Hair Cut`.
   - **Ola 2 — Expansión de Volumen, Ticket Alto y Monetización (Meses 5–9 / Fase 2):** Activación comercial de **`Hair Studio`** (coloración + `AI Hair Cut` Beta tras PoC 2) y **`Barber Studio`** (flujo express 3 toques + **Membresías recurrentes** + **Gift Cards**), Add-on **POS Electrónico DIAN para salones**, conector **RNE (CRC)** para habilitar **Campañas Marketing masivas / Win-Back / Yield Management**, **WhatsApp Flows** nativos, pasarelas **Mercado Pago / Bold**, **LightGBM Churn** y **Lakehouse ADLS / Power BI**.
   - **Ola 3 — Expansión Integral, Cadenas Enterprise y LATAM (Mes 10+ / Fase 3):** Activación comercial masiva de **`Skin Studio`** (estrictamente CIIU 9602 no invasivo bajo `VETO-06`), **Silo Enterprise** (BD PostgreSQL dedicada vía `TenantConnectionRouter` para cadenas >30 sedes), **Reserve with Google** & **Instagram Book Now Partner**, benchmarks anónimos ($k \ge 20$), y expansión MX/CL/PE. *(Nota SDD: si un cliente piloto de Ola 1 exige `Hair` sin corte IA o `Skin` cosmético puro, el Feature Flag puede habilitarse selectivamente porque la arquitectura y el guardrail `VETO-06` ya existen desde el MVP).*
3. **Plano 3 — Capacidades Diferidas o Fuera de Alcance:** Todo lo que rompe la ecuación FinOps, expone a riesgo legal SARLAFT/sanitario/DIAN o desvía el foco del Beachhead queda explícitamente excluido del MVP.

### 1.2 Tabla Exhaustiva de Alcance (`Dentro de MVP` / `Feature Flag` / `Fase 2` / `Fuera de Alcance`)

| Capacidad / Módulo | Capa Brief | Clasificación | Justificación Cruzada (`D01`–`D08`) | Criterio de Activación / Gate |
|---|---|---|---|---|
| **Núcleo Multi-Tenant con `FORCE RLS` + PgBouncer (`SET LOCAL`) + 8 Schemas** | Capa 1 / 5 | **Dentro de MVP** | `D04` (`VETO-01/02`), `D05` (`ADR-02`). Imposible agregar RLS después sin reescribir BD. | `SEC-MVP-01/02/03` 100% verde en `verificar.py`. |
| **OAuth 2.1 + PKCE (`S256`), MFA Privilegiado, RBAC+ABAC, Break-Glass (`<=4h`) y Auditoría WORM SHA-256** | Capa 1 / 5 | **Dentro de MVP** | `D04` (`VETO-10/11/12/14`), `D05` (`ADR-11`). Seguridad N3 desde Día 1. | `SEC-MVP-10/11/12` verde; MFA FIDO2 en Superadmin. |
| **Gestión Multiempresa, Multisucursal, Profesionales Multi-Habilidad y Recursos Físicos** | Capa 1 | **Dentro de MVP** | Brief Secc. 6, `D05` §8.1, `D06` §1–2. | Tests contractuales de multi-sede y multi-habilidad. |
| **Vertical Engine (`Plugin Manifest` JSON Schema Draft 2020-12) para las 6 Verticales** | Capa 2 | **Dentro de MVP** | Brief Dec. 10, `D05` (`ADR-06`). Contratos de las 6 verticales creados y validados. | `test_vertical_manifests.py` valida 6 manifests sin código acoplado. |
| **Activación Comercial `Nail Studio`, `Brow Studio`, `Lash Studio`** | Capa 2 / 4 | **Dentro de MVP (Ola 1)** | `D01` §8.2 (Beachhead 14–21d recurrencia), `D07` §8.3. | PoCs 1, 3 y 4 ejecutados; UX probada en Android 4G real. |
| **Activación Comercial `Hair Studio` (Color/Corte sin AI Hair Cut) y `Barber Studio`** | Capa 2 / 4 | **Feature Flag (Listo en Core/UI; GTM Ola 2)** | `D01` §8.2, `D05` §7.4, `D06` §3.2 (escenario combinado Brief). Motor soporta `processing_gap` desde Día 1; GTM comercial escala en Ola 2. | Activación por tenant con manifest `v1.0`; UX completa validada antes de GTM Ola 2. |
| **Activación Comercial `Skin Studio` (Solo CIIU 9602 no médico + DLP `VETO-06`)** | Capa 2 / 4 | **Feature Flag Diferido (GTM Ola 3)** | `D04` (`VETO-06`, Ley 711 vs Res. 3100), `D01` §8.1. Manifest, ficha cerrada y filtro DLP probados en MVP (`SEC-MVP-08`), pero bloqueada venta abierta hasta Ola 3. | Disclaimer HCE firmado + `SEC-MVP-08` verde + revisión legal `DEC-SEG-01`. |
| **Motor de Reservas Inteligente (`ServiceStage`, DAG Paralelo/Secuencial, `EXCLUDE USING gist`, Smart Slotting, Smart Waitlist)** | Capa 1 / 2 | **Dentro de MVP** | `D06` (`OPS-MVP-01..10`), `D05` (`ADR-07`). Diferenciador central frente a 11 competidores. | `OPS-MVP-01..10` verdes (`50` TX concurrentes = 1 éxito / 49 `409`). |
| **Motor de Comisiones Colombia (3 esquemas: Salario+Meta, % Neto Insumos, Arriendo Silla) + Cierre Diario Inmutable** | Capa 1 | **Dentro de MVP** | `D01` Hallazgo 5 (SMMLV 2026 +23%), `D06` §6. | `OPS-MVP-08` y cuadre decimal exacto en `COP`. |
| **Portal Cliente Brand-First (Zero-App, `<150 KB` JS, `InAppBrowserGuard`) + PWA Profesional Offline-First + Admin + Superadmin** | Capa 4 | **Dentro de MVP** | `D07` §1–7, `D01` §3.1 (sin app nativa). | `LCP < 2.0s` 4G, `axe-core` WCAG 2.2 AA = 0 críticas, `>=48px` PWA. |
| **AI Privacy Gateway (ZDR/MAM `ContentLogging: false`, EXIF Strip, TTL `<=24h/72h`, Credit Ledger Doble Entrada)** | Capa 3 / 5 | **Dentro de MVP** | `D02` §4–5, `D04` (`VETO-03/04/05/14`). | `SEC-MVP-04/05/06` + aprobación MAM Azure OpenAI / ZDR BFL/Vertex. |
| **AI Nail Designer (`On-Device` + HD $L^*a^*b^*$), AI Brow Designer, AI Hair Color (`On-Device` + HD)** | Capa 3 | **Dentro de MVP** | `D02` §2.1–2.3, §8.2. Diferenciador *Visual-to-Booking*. | Superar PoC 1, PoC 2A, PoC 3 ($\Delta E_{00} \le 3.0/4.5$, MOS `>= 4.0–4.2`). |
| **AI Lash Designer HD (Edición Periocular)** | Capa 3 | **Feature Flag (Condicionado a PoC 4)** | `D02` §2.4 y §6.2. Modo A interactivo (curvatura/efecto) entra seguro en MVP; Render Foto HD solo si `0%` artefacto ocular. | PoC 4 con `0%` deformación iris/esclerótica y separabilidad `>= 85%`. |
| **AI Hair Cut / Peinados Complejos (`U3`: `$0.085 USD`)** | Capa 3 | **Fase 2 (Diferido)** | `D02` §8.1 Cuestionamiento #1 (valle inquietante en texturas 3B–4C, costo 2x). | PoC 2B con ArcFace `>= 0.85` y MOS estilistas `>= 3.8/5.0` + etiqueta Beta. |
| **AI Beauty Advisor (Hybrid RAG `pgvector` RLS) + AI Business Director v1 (Capa Semántica) + Contenido Comercial SVG** | Capa 3 | **Dentro de MVP** | `D02` §2.5–2.7, `D08` §4.3. Cero Text-to-SQL (`VETO-14`). | Golden Set DeepEval (`Groundedness >= 0.92`, `0%` error numérico, `0` fugas RLS). |
| **WhatsApp Cloud API Directa (Tech Provider + Embedded Signup + Coexistence + `smb_message_echoes` + Bot 1-burbuja `Service/Utility`)** | Capa 5 / 3 | **Dentro de MVP** | `D03` §1, §9 (ahorra markup Twilio 7,25x; reforma Meta Oct 2026). | Aprobación Meta Tech Provider + `SEC-MVP-09` + Golden Set 120 chats (`0` injection). |
| **WhatsApp Marketing Masivo / Win-Back / Yield Management Automatizado (Plantillas Marketing `$43,75 COP`)** | Capa 5 / 1 | **Feature Flag Bloqueado → Fase 2 (Post-RNE)** | `D04` (`DEC-SEG-06`, `VETO-07`), `D08` (`DEC-CRM-01`). Prohibido enviar sin cruce automático RNE CRC. *(En MVP solo reactivo Service 24h y Click-to-WA 72h gratis).* | Conector RNE (CRC) en producción + `SEC-MVP-07` verde + `131049` handler. |
| **WhatsApp Flows Nativo (`endpoint-backed`)** | Capa 5 | **Fase 2** | `D03` §1.4. En MVP se usa flujo híbrido botones + enlace web mobile-first para IA y pago. | MVP estable + certificación cifrado RSA-OAEP/AES-GCM Flows. |
| **Pagos Flujo A (BYO Gateway Wompi + QR Bre-B `1%+IVA` + Pure Redirect SAQ A + Puente Llave Bre-B Manual) & Flujo B (SaaS Wompi COF)** | Capa 5 / 1 | **Dentro de MVP** | `D03` §3, `D04` (`VETO-08/09`), `D01` Hallazgo 2. | `SEC-MVP-09/14` + `OPS-MVP-04` (reconciliación cada 5 min). |
| **Adaptadores Mercado Pago (OAuth) y Bold (Datáfonos) + API Bre-B Llaves Dinámicas Directas** | Capa 5 | **Fase 2** | `D03` §9 Matriz de Alcance. | Demanda verificada de salones fuera de ecosistema Bancolombia/Wompi. |
| **Facturación Electrónica DIAN propia de BEAUTY INTELLIGENCE (Flujo B SaaS vía Alanube o Matias API)** | Capa 5 / 1 | **Dentro de MVP** | `D03` §4.1 (obligación legal desde venta #1). | Emisión FEV UBL 2.1 + CUFE automática tras webhook Flujo B. |
| **POS Electrónico DIAN / FEV para Salones (Multi-NIT) + Conectores Alegra / Siigo** | Capa 5 / 1 | **Fase 2 (Add-on Prioritario)** | `D03` §4.2–4.4 (evita retraso 6–10 sem. en MVP); `D01` `RM-05` exige priorizarlo al iniciar Ola 2. *(MVP emite comprobante interno no fiscal + CSV).* | Cierre de MVP Ola 1 + acuerdo comercial con Alanube/Matias multi-NIT. |
| **Perfil 360° Unificado + ARCO (10/15 días hábiles) + RFM Reloj Biológico + Wallet Saldo a Favor + Referidos Antifraude + Paquetes Simples** | Capa 1 / 5 | **Dentro de MVP** | `D08` §1–3, §6.2; `D04` (`LEG-04/05`). | `beauty_anonymizer` verificado + `0` fraude auto-referido. |
| **Membresías Recurrentes (Barber/Nail Club) y Gift Cards Digitales (con Pasivo Diferido)** | Capa 1 | **Fase 2 (Inicio Ola 2)** | `D08` (`DEC-CRM-02`). Prioritario al lanzar `Barber Studio` en Ola 2. *(Si piloto incluye barbería, activar flag).* | Validación contable de reconocimiento diferido en Capa Silver/Gold. |
| **Motor ML LightGBM + Supervivencia Weibull/Cox (`U8`) y Lakehouse ADLS Gen2 (Delta/Iceberg) + Power BI DirectLake** | Capa 3 / 5 | **Fase 2 (Escala >5k hist. / >500 tenants)** | `D02` §2.8, `D08` §4.1 (`DEC-CRM-05`). MVP usa Bayesiano + **PostgreSQL Gold RLS + dbt Core + DuckDB** con los mismos 11 KPIs (`K1..K11`). | `>5.000` historiales/vertical o ingreso primer cliente Enterprise Power BI. |
| **Google Calendar Bidireccional (Sensitive scopes sin CASA) + Google Maps (`FieldMask` + caché)** | Capa 5 | **Dentro de MVP** | `D03` §6.1, §6.3; `D06` (`OP-AMEF-04`). | Google OAuth App Verification aprobada (3–10 días). |
| **Reserve with Google Partner, Instagram Book Now Partner, Outlook Calendar & API Pública / Webhooks Salientes B2B** | Capa 5 | **Fase 2 / Fase 3** | `D03` §6.1–6.4 (requiere tracción >100–200 locales o contratos Enterprise). | Superar 100 sucursales verificadas en Google Business Profile. |
| **Silo Enterprise (BD PostgreSQL Dedicada) + Clúster Azure AKS Completo + Node Pool GPU Spot (`Qwen-Image-Edit`)** | Capa 5 / 3 | **Fase 3 / Escala (>150–500 tenants)** | `D05` (`ADR-12`), `D04` §3.1, `D02` §7.3. MVP inicia en **Azure Container Apps + Pool RLS + Modal L4 Serverless**. | Traspasar `~150` salones o `12.000` renders GPU/mes o contrato Enterprise Silo. |
| **Marketplace B2C Abierto con Comisión 20–30%, Historia Clínica Médica (`CIIU 8692 / RIPS`), Nómina PILA Electrónica, SDKs AR Cerrados (ModiFace/Banuba MAU), Agregador de Fondos Terceros** | N/A | **Fuera de Alcance** | `D01` §6 (batallas perdidas), `D04` (`VETO-06`, SARLAFT), `D03` §3.2, `D02` §3.1, `D06` §6.1. | Prohibido salvo nuevo Brief v3.0 aprobado por Gerencia y revisión legal integral. |

---

## 2. Roadmap Completo en 12 Fases (Sección 16 del Documento Maestro / Sección 17 del Brief)

### 2.1 Alineación Metodológica (Brief Secc. 15 ↔ Roadmap 12 Fases ↔ Ciclo SDD N3)

El Brief establece 12 fases macro en su Sección 15 (*Investigación* → *Escalamiento*) y la estructura del proyecto requiere ejecutar las **12 fases operativas de producto e ingeniería** garantizando que el **Ciclo SDD (`SPEC.md` → `CONTRATOS/` → `TAREAS.md` → Código → `verificar.py`)** gobierne toda construcción desde antes de escribir la primera línea de código.

**Regla de Paralelismo SDD (Eliminación de Cuellos de Botella en Ruta Crítica):**
- **Pistas Paralelas Tempranas (Durante Fases 1–3):** Trámite legal/corporativo ante **Meta Tech Provider & App Review** (tarda 2–6 semanas, `D03 R-INT-01`), solicitud de **Azure OpenAI Modified Abuse Monitoring (ZDR)** (`D04 RSK-04`), validación de mercado (`n=40` entrevistas + `n>=200` Van Westendorp, `D01` §7.2), estudio jurídico Colombia (`DEC-SEG-01`) y programa de **4 PoCs Visuales IA** (`$2.260 USD`, `D02` §6.2) corren en paralelo mientras se cierran UX, Arquitectura y `SPEC.md`.
- **Pistas Paralelas de Construcción (Fases 4, 5, 6, 8 y 9):** Una vez firmado el **Gate SDD-0 (Congelamiento de `SPEC.md` + `CONTRATOS/`)** al cierre de Fase 3, no se trabaja en cascada ciega: **`Fase 4 (Beauty Core)`**, **`Fase 5 (Vertical Engine)`** y el esqueleto de **`Fase 9 (Webhooks/Outbox/Wompi/Meta)`** arrancan en paralelo sobre los contratos bloqueados (`OpenAPI 3.1` + `Vertical Manifests`); **`Fase 6 (Motor Reservas)`** integra sobre `Fase 4+5`; **`Fase 8 (Beauty AI Engine)`** corre en su servicio desacoplado paralelo consumiendo los mismos contratos; y todas convergen en **`Fase 7 (MVP Integral End-to-End)`** y **`Fase 10 (Seguridad, Estrés y Certificación QA)`**.

```mermaid
flowchart LR
    F1["Fase 1: Investigacion, WTP, Legal y PoCs IA"] --> F2["Fase 2: Estrategia, Producto y Diseno UX/UI"]
    F1 -. "Paralelo Sem 1: Meta Tech Provider + Azure ZDR" .-> F9
    F2 --> F3["Fase 3: Arquitectura, BD RLS, SPEC.md y CONTRATOS"]
    F3 --> G0{{"GATE SDD-0: Gerente + Firmas Directores"}}
    G0 --> F4["Fase 4: Beauty Core y Schemas Base"]
    G0 --> F5["Fase 5: Vertical Engine y Manifests"]
    G0 --> F8["Fase 8: Beauty AI Engine Desacoplado"]
    G0 --> F9["Fase 9: WhatsApp, Wompi/Bre-B y DIAN SaaS"]
    F4 --> F6["Fase 6: Motor Inteligente Reservas y Comisiones"]
    F5 --> F6
    F6 --> F7["Fase 7: Integracion MVP Integral y Experience Engine"]
    F8 --> F7
    F9 --> F7
    F7 --> F10["Fase 10: Red-Team Seguridad, Carga y QA verificar.py"]
    F10 --> GQA{{"GATE QA-N3: Director QA Aprueba en Verde"}}
    GQA --> F11["Fase 11: Lanzamiento Piloto Ola 1 Bogota y Medellin"]
    F11 --> F12["Fase 12: Lanzamiento Comercial y Escalamiento Ola 2/3"]
```

---

### 2.2 Desarrollo Detallado de las 12 Fases

#### FASE 1 — Investigación de Mercado, Validación WTP, Marco Legal y PoCs Visuales
* **Objetivo:** Cerrar las brechas empíricas de mercado (`BRECHA-01..05` de `D01`), validar disposición a pagar (WTP), confirmar viabilidad técnica/calidad de los 4 motores visuales de IA (`PoC 1..4`) y asegurar factibilidad jurídica en Colombia antes de diseñar arquitectura definitiva.
* **Actividades clave:**
  1. Ejecutar entrevistas cualitativas (`n=40` estudios/salones en Bogotá y Medellín) y encuesta cuantitativa Van Westendorp / Gabor-Granger / MaxDiff (`n>=200`, `D01` §7.2), más adquisición de base RUES CIIU 9602 y *mystery shopping* Beunik/Reservo.
  2. Ejecutar *Smoke Test* de preventa (*Click-to-WhatsApp*, `>=15` cartas de intención / preventa piloto).
  3. Ejecutar **Programa de 4 PoCs Visuales** (`D02` §6.2: 120 manos Nail, 150 rostros Hair Color/Cut, 100 rostros Brow, 100 ojos Lash) evaluados a ciegas (MOS) por 12 profesionales colombianos en Android gama media 4G.
  4. Contratar revisión jurídica Colombia (`DEC-SEG-01`: DPA Art. 2.2.2.25.5.2, EIP Circular 002/2024 SIC, Ley 1480 retracto, Skin Studio Ley 711) y radicar **Meta Tech Provider** + **Azure OpenAI MAM (ZDR)** en paralelo.
* **Responsables del Comité:** **Líder:** `Dir. Investigación de Mercado` + `Dir. IA` + `Dir. Financiero` | **Apoyo/Veto:** `Dir. Seguridad` (legal/EIP) + `Dir. Integraciones` (Meta/Wompi tarifas Bre-B) + `Gerente General`.
* **Dependencias:** `BRIEF_BEAUTY_INTELLIGENCE_v2.0.md` y Dictámenes `D01`–`D12` aprobados en Comité.
* **Entregables exactos:** Informe de Validación WTP (`Van Westendorp / MaxDiff`), Reporte de Benchmark PoCs Visuales `PoC 1..4` con decisión Go/No-Go para `AI Lash HD` y `AI Hair Cut`, Matriz tarifaria Bre-B/Alanube/Matias, Concepto jurídico firmado + borrador DPA y EIP.
* **Riesgos:** OPP de Van Westendorp `< $120.000 COP/mes`; fracaso de `PoC 4` (artefacto ocular) o `PoC 2B` (cabello 3B–4C); demora en App Review de Meta.
* **Criterio de Aceptación / Gate SDD:** `OPP >= $180.000 COP/mes` (salones 4–12 sillas), `>=15` preventas piloto, PoCs 1 y 3 superan MOS `>=4.0` y $\Delta E_{00} \le 3.0/3.5$, y `DEC-SDD-01..05` resueltas por el Gerente.

#### FASE 2 — Estrategia de Producto, Modelo SaaS y Diseño UX/UI por Vertical
* **Objetivo:** Traducir la propuesta de valor validada y el modelo financiero SaaS en flujos completos *mobile-first*, el *Beauty Design System* (tokens W3C OKLCH) y prototipos probados en dispositivos Android reales y WebViews de Instagram/TikTok.
* **Actividades clave:**
  1. Congelar empaquetamiento comercial definitivo (planes, cuotas de créditos IA, políticas de *top-up* y margen objetivo `>=75%`).
  2. Diseñar sistema de diseño en 3 capas (`D07` §1) con auto-contraste OKLCH, los 5 estados obligatorios por componente (`Idle/Loading/Success/Empty/Error`) y cumplimiento WCAG 2.2 AA (`>=44px` cliente / `>=48px` PWA Pro).
  3. Prototipar flujos especializados para las 6 verticales (`NailShapeLengthSelector`, `BrowFramingGuide`, `HairTimeBreakdownBar`, `LashCurlEffectSelector`, `SkinNonClinicalIntake`, `BarberExpress3Tap`), el flujo combinado paralelo/secuencial y `InAppBrowserGuard`.
  4. Diseñar pantallas de cumplimiento: 5 checkboxes facultativos desmarcados, Checkout Ley 1480 (Bre-B QR primero), Bandeja ARCO (`RECLAMO EN TRÁMITE`), Simulador Ley 2300 y banner *Break-Glass* (`VETO-10`).
  5. Test de usabilidad en 3 teléfonos físicos Colombia (`Samsung A-series`, `Redmi Note`, `iPhone`) dentro de WebViews reales.
* **Responsables del Comité:** **Líder:** `Dir. UX/UI` + `Dir. Producto` | **Apoyo/Veto:** `Dir. Financiero` (pricing/créditos) + `Dir. Seguridad` (vetos UI) + `Dir. Operaciones` (flujo reservas/comisiones).
* **Dependencias:** Cierre de Fase 1 (WTP, resultados PoCs y concepto jurídico `DEC-SEG-01`).
* **Entregables exactos:** `Figma Design System` (tokens JSON DTCG), Prototipos interactivos de las 4 experiencias (Cliente, Pro, Admin, Superadmin), Esquema `VerticalExperienceManifest`, Acta de pruebas de campo en Android 4G/WebView.
* **Riesgos:** Fricción en In-App WebViews rompiendo cámara o redirección PSE/Nequi; sobrecarga visual en móviles `360px`.
* **Criterio de Aceptación / Gate SDD:** `>=85%` de tasa de completitud de reserva combinada y prueba IA en test moderado con usuarios reales en Android 4G; `0` objeciones de `Dir. Seguridad` sobre consentimientos, Skin Studio y PCI SAQ A.

#### FASE 3 — Arquitectura Técnica, Modelo de Datos, `SPEC.md` y `CONTRATOS/` (Gate SDD-0)
* **Objetivo:** Especificar formalmente el ecosistema N3 sin ambigüedades, congelando `SPEC.md`, los esquemas de base de datos PostgreSQL (`FORCE RLS`), todos los `CONTRATOS/` ejecutables (`OpenAPI 3.1`, `Vertical Manifests`, `CloudEvents`, `semantic_catalog.yaml`) y el desglose `TAREAS.md`. **Cero código de aplicación (`src/`) antes de aprobar este Gate.**
* **Actividades clave:**
  1. Redactar `SPEC.md` completo (Nivel N3) con criterios **Dado-Cuando-Entonces** para todos los casos de uso críticos, Poka-Yokes y los 14 Vetos de `D04`.
  2. Diseñar DDL de los 8 schemas PostgreSQL 17 (`core_iam`, `verticals`, `booking_ops`, `finance_saas`, `crm_growth`, `ai_engine`, `integration_ops`, `audit_compliance`), políticas `FORCE RLS`, roles segregados (`beauty_migrator`, `beauty_app_rw`, `beauty_anonymizer`) y constraints `EXCLUDE USING gist`.
  3. Definir `CONTRATOS/` formales: `OpenAPI 3.1` + RFC 9457, 6 *Vertical Manifests* (`Draft 2020-12`), AsyncAPI `CloudEvents 1.0`, `semantic_catalog.yaml` (`K1..K11`) y catálogo de reglas Ley 2300/ARCO/DLP.
  4. Definir infraestructura como código (Terraform + Docker rootless UID 1001 + Azure Container Apps/VNet/PgBouncer/Key Vault) y pipeline CI/CD bloqueante (`gitleaks`, Semgrep, Trivy, CycloneDX, `Testcontainers`).
  5. Redactar `TAREAS.md` con trazabilidad `REQ-XX → TASK-XX → TEST-XX` y crear el esqueleto ejecutable de `verificar.py` (pruebas en rojo iniciales TDD/SDD).
* **Responsables del Comité:** **Líder:** `Dir. Arquitecto de Especificaciones (SDD)` + `Dir. Arquitectura Software` | **Apoyo/Veto:** Todos los Directores firman su sección (`Seguridad`, `QA`, `Data/BI`, `IA`, `Integraciones`, `Operaciones`, `UX`, `SRE`, `Finanzas`).
* **Dependencias:** Cierre de Fase 2 y resolución de `DEC-SDD-01..05`.
* **Entregables exactos:** `SPEC.md` v1.0, carpeta `CONTRATOS/` completa, `TAREAS.md`, ADRs irrevocables (`ADR-01..14`), DDL inicial + `rls_policies.sql`, `verificar.py` base y `ESTADO_ACTUAL.md` actualizado.
* **Riesgos:** Deriva entre esquemas frontend/backend o vacíos de contratos entre Core, Vertical Engine y AI Engine.
* **Criterio de Aceptación / Gate SDD (`GATE SDD-0`):** Firma unánime de las secciones de `SPEC.md` por los Directores especialistas, validación sintáctica de todos los archivos en `CONTRATOS/` (`openapi-spec-validator`, `jsonschema`), `0` vetos abiertos en diseño y aprobación explícita del **Gerente General** para iniciar construcción.

#### FASE 4 — Construcción de `BEAUTY CORE` (Capa 1 + Cimientos de Seguridad y Datos)
* **Objetivo:** Construir el monolito modular hexagonal (`apps/api-core` en Python 3.12 + FastAPI) con aislamiento multi-tenant irrompible, IAM OAuth 2.1, catálogo base COP, CRM unificado, ledger financiero y auditoría inmutable. *(Ejecutado en paralelo con Fases 5, 8 y 9).*
* **Actividades clave:**
  1. Provisionar base PostgreSQL 17 + `pgvector` + `btree_gist` + PgBouncer (Transaction Mode) + Redis 7 + Azure Blob Storage (3 contenedores) + Key Vault Workload Identity en ambiente Dev/Staging.
  2. Implementar `shared_kernel` (`AtomicUnitOfWork` con `set_config('app.tenant_id', ..., true)`, `Puentes`, RFC 9457, `TenantRedisClient` con Kill-Switch `CACHE_TTL_S=0`).
  3. Implementar `core_iam` (tenants, sucursales, profesionales multi-sede, RBAC+ABAC 4D, OIDC/PKCE `S256`, MFA, *Break-Glass* JIT `<=4h`).
  4. Implementar `catalog_core`, `crm_growth` (Perfil 360°, `UNIQUE(tenant_id, phone_e164)`, Wallet saldo a favor, Referidos antifraude, Paquetes simples, Bandeja ARCO 10/15 días + `beauty_anonymizer`), `finance_saas` y `audit_compliance` (*append-only* SHA-256).
* **Responsables del Comité:** **Líder:** `Dir. Arquitectura Software` (Construcción) | **Auditores:** `Dir. Seguridad` + `Dir. Data/BI` + `Dir. QA`.
* **Dependencias:** `GATE SDD-0` aprobado (Fase 3).
* **Entregables exactos:** Módulos hexagonales de Capa 1 + migraciones Alembic + suite `test_boundaries.py` y `test_tenant_isolation.py` en `verificar.py`.
* **Riesgos:** Contaminación de contexto RLS en PgBouncer bajo concurrencia; fugas en `JOIN` cruzados entre schemas.
* **Criterio de Aceptación / Gate SDD:** `SEC-MVP-01, 02, 03, 10, 11, 12` en verde sobre `Testcontainers` + PgBouncer (50 TX concurrentes = 0 fugas), `test_boundaries.py` = 0 violaciones hexagonales, cobertura unitaria/integración `>=85%`.

#### FASE 5 — Construcción de `VERTICAL ENGINE` (Capa 2 — Motor Plugin Multivertical)
* **Objetivo:** Implementar el motor declarativo de especialidades (`vertical_engine`) que permite activar, validar y servir cualquiera de las 6 verticales iniciales (y futuras) sin lógica hardcodeada en `BEAUTY CORE`.
* **Actividades clave:**
  1. Implementar `VerticalManifestRegistry` y `VerticalActivator` (versionado `semver`, activación por `tenant_id` y opcional `branch_id`, bloqueo `403` si vertical inactiva).
  2. Implementar `AttributeSchemaValidator` (`JSON Schema Draft 2020-12` compilado en carga para `service_definitions` y `client_vertical_profiles`).
  3. Implementar `GuardrailsEngine` obligatorio de **Skin Studio (`VETO-06`)**: catálogo cosmético cerrado, disclaimer HCE bloqueante en activación y filtro DLP clínico (`422` ante términos médicos/fármacos).
  4. Implementar `UiDescriptorProvider` sirviendo `VerticalExperienceManifest` y el grafo DAG configurable de compatibilidad/precedencia entre verticales.
  5. Cargar y versionar los **6 Vertical Manifests v1.0** (`Nail`, `Brow`, `Lash`, `Hair`, `Barber`, `Skin`).
* **Responsables del Comité:** **Líder:** `Dir. Arquitectura Software` | **Apoyo/Veto:** `Dir. Operaciones` (etapas/DAG), `Dir. UX/UI` (descriptores), `Dir. Seguridad` (`VETO-06`).
* **Dependencias:** `GATE SDD-0` y tablas base `core_iam` de Fase 4.
* **Entregables exactos:** Módulo `vertical_engine`, 6 manifests validados, pruebas de activación simultánea multiempresa (Empresa A Nail vs Empresa B Hair+Brow vs Empresa C 4 verticales).
* **Riesgos:** Acoplamiento implícito de reglas de uñas o cabello dentro de `booking_ops`; bypass del filtro DLP de Skin Studio.
* **Criterio de Aceptación / Gate SDD:** `SEC-MVP-08` (Skin Studio) en verde; test automático agregando una 7.ª vertical sintética (`test_extensibility_7th_vertical`) sin modificar una sola línea de `CAPA 1` o `CAPA 4`.

#### FASE 6 — Construcción del Motor Inteligente de Reservas, Agenda Combinada y Comisiones
* **Objetivo:** Construir el corazón operativo determinístico (`booking_ops` + liquidación en `finance_saas`) capaz de resolver disponibilidad multi-recurso en `<150 ms` p95, servicios combinados paralelo/secuenciales, holds ACID anti-doble-reserva, Ley 1480 y comisiones colombianas.
* **Actividades clave:**
  1. Implementar expansión de etapas (`WORK_TIME`, `PROCESSING_GAP_TIME`, `FINISH_TIME`, `CLEANUP_BUFFER`) con cálculo de duración efectiva $d_k^{\text{eff}}$ (preservando tiempos químicos y piso mínimo de bioseguridad Res. 2827/2006).
  2. Implementar el resolvedor determinístico de 7 pasos + Grafo DAG de precedencia (`Corte + Color + Cejas + Uñas`) + `Smart Slotting` (`LeanScore` anti-huecos huérfanos).
  3. Implementar `appointment_stage_allocations` con `EXCLUDE USING gist` + ordenamiento determinístico anti-deadlock + `Idempotency-Key` + máquina de estados completa (`HOLD 30/15m` → `CONFIRMED` → `CHECKED_IN` → `IN_PROGRESS` → `COMPLETED` / `NO_SHOW`).
  4. Implementar motor de reglas condicionales de anticipo, cumplimiento Ley 1480 Art. 47 (calendario hábiles Colombia para retracto 5 días) y **Smart Waitlist** por oleadas escalonadas (Top 3 cada 15 min).
  5. Implementar liquidador de comisiones (3 regímenes Colombia + prorrateo combos + propinas intocables + snapshot inmutable de cierre diario).
* **Responsables del Comité:** **Líder:** `Dir. Operaciones y Reservas` + `Dir. Arquitectura Software` | **Auditores:** `Dir. QA` + `Dir. Seguridad`.
* **Dependencias:** Fases 4 (`BEAUTY CORE`) y 5 (`VERTICAL ENGINE`).
* **Entregables exactos:** Módulo `booking_ops`, liquidador de comisiones en `finance_saas`, suite completa `OPS-MVP-01..10` en `verificar.py`.
* **Riesgos:** Deadlocks en reservas combinadas concurrentes; violaciones del DAG químico; degradación p95 `>150 ms` con cientos de citas.
* **Criterio de Aceptación / Gate SDD:** **10/10 pruebas `OPS-MVP-01..10` en verde** (`50` peticiones concurrentes = `1` éxito / `49` `409`; p95 `<150 ms`; `0` violaciones bioseguridad; `0,00 COP` error en comisiones).

#### FASE 7 — Integración del MVP Integral, `EXPERIENCE ENGINE` (Capa 4) y Capa Semántica BI
* **Objetivo:** Ensamblar la primera versión end-to-end del producto (`apps/web` Next.js 16 + API Core + AI Engine + Integraciones) conectando las 4 experiencias de usuario, el pipeline analítico Medallion (`dbt` + `analytics_gold` RLS) y los flujos completos *Discovery → Try-On → Reserva Combinada → Anticipo Bre-B/Wompi → Confirmación WhatsApp → Cierre Caja*.
* **Actividades clave:**
  1. Construir `apps/web` con cliente isomórfico generado desde `OpenAPI 3.1`, rutas segregadas `(public-portal)`, `(pro-pwa)`, `(admin)`, `(superadmin)` y cargador dinámico de componentes por `VerticalExperienceManifest`.
  2. Implementar inferencia On-Device (`@mediapipe/tasks-vision` + `onnxruntime-web` INT8 `<=8 MB` con cascada `WebGPU -> WASM-SIMD -> Foto Fija`) y `InAppBrowserGuard` para WebViews de IG/TikTok.
  3. Implementar PWA Profesional *Offline-First* (`IndexedDB` + `Background Sync` + Web Push), Bandeja de Validación de Diseños IA, Consola Admin (Onboarding DPA bloqueante, Tablero FinOps IA en COP, Break-Glass) y Backoffice Superadmin.
  4. Construir modelos `dbt Core` (Bronze → Silver → Gold `analytics_gold` con RLS), el `semantic_catalog` de 11 KPIs (`K1..K11`) y conectar tableros Admin/Superadmin y `AI Business Director`.
* **Responsables del Comité:** **Líder:** `Dir. UX/UI` + `Dir. Data/BI` + `Dir. Producto` | **Apoyo:** Todo el comité.
* **Dependencias:** Fases 4, 5, 6 y disponibilidad de endpoints de Fases 8 y 9.
* **Entregables exactos:** Monorepo integrado funcional, lanzador oficial único de desarrollo/staging, pipeline `dbt` Gold certificado, pruebas E2E Playwright (`axe-core`, budget 4G `<150 KB`, reconciliación `|Gold - Bronze| < 0.01 COP`).
* **Riesgos:** Inflación de bundle JS por imports cruzados entre verticales; inconsistencia entre KPIs de Admin y `AI Business Director`.
* **Criterio de Aceptación / Gate SDD:** Flujo E2E completo ejecutable en staging sin intervención manual; `JS <150 KB`, `LCP <2.0s`, `0` errores `axe-core` críticos/serios, `|Gold - Bronze| < 0.01 COP`, sincronización `OpenAPI ↔ TypeScript` 100% exacta.

#### FASE 8 — Construcción de `BEAUTY AI ENGINE` (Capa 3 Desacoplada y FinOps IA)
* **Objetivo:** Implementar el servicio autónomo `apps/ai-engine` (FastAPI + LangGraph + LiteLLM Proxy + Workers GPU serverless en Modal L4) con privacidad biométrica ZDR, calibración cromática $L^*a^*b^*$ y control estricto de costos/cuotas. *(Inicia en paralelo tras `GATE SDD-0`).*
* **Actividades clave:**
  1. Implementar `ai_privacy_gateway`: verificación de consentimiento `LEG-02`, *strip* EXIF/GPS, SAS URLs `<=10 min`, Lifecycle Azure Blob `<=24h/72h`, proxy ZDR sin PII hacia Azure OpenAI (MAM), Vertex AI y BFL (`FLUX.1 Kontext Pro`) con fallback open-weights (`Qwen-Image-Edit`).
  2. Implementar `ai_credit_ledger` doble entrada en Redis/PostgreSQL (pre-hold/commit/rollback automático si falla QA), caché de 3 niveles (Render Hash, Semantic `pgvector` RLS, Prompt Caching) y telemetría Langfuse en USD/COP (TRM diaria).
  3. Implementar pipelines visuales (`AI Nail`, `AI Brow`, `AI Hair Color`, y `AI Lash` según resultado PoC 4) con post-calibración CIE $L^*a^*b^*$ y validador QA ArcFace / integridad ocular en memoria RAM.
  4. Implementar agentes LangGraph DCG (`max_steps <= 6`): `AI Beauty Advisor` (Hybrid RAG `pgvector` RLS + RRF + `bge-reranker-v2-m3` ONNX), `AI Business Director` (conectado únicamente al `semantic_catalog`), `Contenido Comercial` (imagen + SVG determinístico) y `Recomendador` bayesiano por ciclo.
* **Responsables del Comité:** **Líder:** `Dir. Inteligencia Artificial` | **Auditores:** `Dir. Seguridad` (`VETO-03/04/05/14`), `Dir. Data/BI`, `Dir. Financiero`.
* **Dependencias:** `GATE SDD-0` y resultados de PoCs de Fase 1; aprobaciones ZDR/MAM iniciadas en Fase 1.
* **Entregables exactos:** Servicio `apps/ai-engine`, Golden Sets ejecutables en `verificar.py` (visuales $\Delta E_{00}$/ArcFace + textuales DeepEval/TruLens + 30 ataques Red-Team Prompt Injection).
* **Riesgos:** Rechazo de MAM en Azure OpenAI; latencia `>12 s` en renders HD; ataques *Denial of Wallet* (`OWASP LLM10`).
* **Criterio de Aceptación / Gate SDD:** `SEC-MVP-04/05/06/13` verdes; Golden Set `Groundedness >= 0.92`, `0%` error numérico en Business Director, `0` fugas `pgvector` cross-tenant, `0` inyecciones exitosas y rollback verificado de créditos ante fallo simulado.

#### FASE 9 — Integración WhatsApp Business Platform, Pasarelas de Pago y Conectores Externos (Capa 5)
* **Objetivo:** Implementar la Capa 5 transaccional resiliente (`apps/workers` + gateways de webhooks) conectando oficialmente Meta Cloud API, Wompi/Bre-B, facturación DIAN SaaS, Resend, Google Calendar y Google Maps sin intermediación financiera ilegal ni puntos únicos de fallo. *(Inicia en paralelo tras `GATE SDD-0`).*
* **Actividades clave:**
  1. Implementar **Transactional Outbox Relay** (`FOR UPDATE SKIP LOCKED` → CloudEvents 1.0 → Azure Service Bus / Redis Streams con DLQ y backoff exponencial) y receptores HTTP `<50 ms` con validación HMAC/SHA-256 sobre *raw body* e idempotencia.
  2. Implementar integración **Meta Tech Provider**: flujo *Embedded Signup* + **Coexistence** (`smb_message_echoes` pausando el bot ante intervención humana + monitor alerta día 5/10), ruteo por `phone_number_id`, Token Bucket `20 MPS`, orquestador WhatsApp IA consolidado en **1 burbuja por turno** + transcripción de notas de voz (`gpt-4o-mini-transcribe`).
  3. Implementar **Compliance Gate** determinístico (`VETO-07`): validación estricta de plantillas *Utility* sin texto promocional, bloqueo `"STOP"` en `<1 s` y candado duro deshabilitando campañas masivas Marketing hasta integrar RNE CRC en Fase 2.
  4. Implementar `PaymentGatewayPort`: **Wompi BYO Gateway** (Pure Redirect SAQ A + QR Bre-B `1%+IVA` + modo puente llave Bre-B manual + job reconciliación cada 5 min), **Wompi SaaS recurrente** (Flujo B) y emisión automática de **FEV propia SaaS** vía Alanube/Matias API.
  5. Implementar **Resend** (`EmailPort`), **Web Push VAPID** (solo PWA Pro/Admin), **Google Calendar** bidireccional (scopes *Sensitive* sin CASA) y **Google Maps** con `FieldMask` mínimo + caché de sucursal.
* **Responsables del Comité:** **Líder:** `Dir. Integraciones` | **Auditores:** `Dir. Seguridad` (`VETO-07/08/09`), `Dir. Operaciones`, `Dir. Financiero`.
* **Dependencias:** `GATE SDD-0` y trámites Meta Tech Provider iniciados en Fase 1.
* **Entregables exactos:** `apps/workers` + gateway de webhooks, suite `SEC-MVP-07/09/14` y `OPS-MVP-04`, simuladores/mocks contractuales para CI y tablero SRE de salud WABA/DLQ.
* **Riesgos:** Retraso en aprobación Meta Tech Provider; webhooks Wompi duplicados o perdidos; reclasificación de plantillas Utility → Marketing.
* **Criterio de Aceptación / Gate SDD:** `SEC-MVP-07/09/14` verdes; webhook con firma alterada retorna `401/403`; replay duplicado genera `0` dobles cobros/citas; bot WhatsApp consolida 100% turnos en 1 burbuja y supera `>=90%` éxito en 120 conversaciones Golden Set.

#### FASE 10 — Hardening de Seguridad, Pruebas de Estrés, Observabilidad SRE y Certificación QA (`Gate N3`)
* **Objetivo:** Someter el ecosistema completo integrado a auditoría Red-Team, pruebas de carga/estrés, verificación de continuidad (RPO/RTO), observabilidad OpenTelemetry/FinOps y ejecución integral de `verificar.py` para certificación formal por `Director_Calidad_QA_Testing`.
* **Actividades clave:**
  1. Ejecutar pipeline de seguridad completo: `gitleaks`, Semgrep (SAST), Trivy/pip-audit/npm-audit (SCA), Checkov (Terraform), OWASP ZAP (DAST en staging), generación SBOM CycloneDX y firma Cosign de contenedores rootless.
  2. Ejecutar pruebas de carga y estrés (k6/Locust) simulando picos de sábado en Colombia (disponibilidad `<150 ms`, `50` reservas concurrentes, ráfagas webhooks WhatsApp/Wompi y failover de proveedor IA en LiteLLM).
  3. Ejecutar simulacro de desastre en BD verificando **RPO `<=15 min`** (PITR PostgreSQL) y **RTO `<=2 horas`**, validación de *hash chain* WORM en `audit_events` y activación/revocación de *Break-Glass* `<5 s`.
  4. Ejecutar corrida completa e ininterrumpida de **`verificar.py`** desde el lanzador real de producción/staging (cero mocks de BD, todo contra `Testcontainers`/staging real).
* **Responsables del Comité:** **Líder Certificador:** `Director_Calidad_QA_Testing` + `Director_Seguridad_DevSecOps` + `Director_SRE_Disponibilidad` | **Apoyo:** Todos los Directores corrigiendo hallazgos sin crear deuda.
* **Dependencias:** Fases 7, 8 y 9 completadas (*feature freeze* de MVP).
* **Entregables exactos:** Reporte JSON/HTML en verde de `verificar.py`, Reporte DAST/SAST/SCA (0 críticos/altos), Reporte de Carga/Estrés, Runbook SRE + Alertas Golden Signals, **Acta de Certificación `🟢 Aprobada` emitida exclusivamente por QA**.
* **Riesgos:** Latencia p95 excedida en consultas combinadas bajo carga; falsos positivos/negativos en DLP o Golden Sets; CVE crítico de última hora en dependencias.
* **Criterio de Aceptación / Gate SDD (`GATE QA-N3`):** **100% de pruebas en `verificar.py` en verde** (`SEC-MVP-01..15`, `OPS-MVP-01..10`, contratos OpenAPI/TS, Golden Sets IA, E2E Playwright WCAG, reconciliación Gold `|Gold - Bronze| < 0.01`), `0` vetos activos de Seguridad y firma formal del **Gerente General** autorizando paso a Piloto.

#### FASE 11 — Lanzamiento Piloto Controlado (Ola 1 Beachhead: Bogotá y Medellín)
* **Objetivo:** Operar en producción real con **15 a 25 establecimientos fundadores** de Ola 1 (`Nail + Brow + Lash` en Bogotá y Medellín) bajo acompañamiento *white-glove*, capturando línea base operativa real (`M07` Lean) y validando economía unitaria real (CAC, COGS IA/WA, *no-show*, conversión *Visual-to-Booking*).
* **Actividades clave:**
  1. Desplegar entorno de Producción N3 en **Azure Container Apps** (VNet privada, Front Door + WAF, PostgreSQL Flexible Server + PgBouncer, Key Vault, Service Bus, Langfuse/OpenTelemetry).
  2. Ejecutar onboarding *white-glove* (<48 h por salón): firma DPA electrónico, Embedded Signup Coexistence, conexión Wompi/Bre-B, carga de catálogo/esmaltería y capacitación en piso a profesionales.
  3. Monitorear diariamente KPIs operativos y FinOps durante 6–8 semanas: tasa de *no-show*, latencia 4G real, Quality Rating WABA, tickets soporte *Break-Glass* y exactitud de liquidación de comisiones.
  4. Aplicar protocolo SDD ante cualquier bug en campo: actualizar `SPEC.md` → crear test de regresión en `verificar.py` → corregir → re-certificar.
* **Responsables del Comité:** **Líder:** `Dir. Producto` + `Dir. Operaciones` + `Dir. SRE` | **Apoyo:** `Dir. Financiero` (unit economics), `Dir. UX/UI` (feedback en piso), `Dir. IA`.
* **Dependencias:** `GATE QA-N3` aprobado y EIP/contratos jurídicos vigentes.
* **Entregables exactos:** 15–25 salones operando con pagos y citas reales, Tablero de Economía Unitaria Real del Piloto (COGS IA/WA real vs proyectado, LTV/CAC, *No-Show* antes vs después), Registro de Bugs Blindados en `ESTADO_ACTUAL.md`.
* **Riesgos:** Desconexión de Coexistence por inactividad móvil (regla 7–14 días); rechazo de clientas a anticipos; rotación de estilistas abandonando la PWA.
* **Criterio de Aceptación / Gate SDD:** `>=80%` retención de salones piloto al mes 2, reducción de *no-show* `>=40%` respecto a línea base, `0` incidentes de seguridad/fuga cross-tenant, disponibilidad `>=99.9%` y validación de margen bruto real `>=70%` por tenant.

#### FASE 12 — Lanzamiento Comercial Abierto y Escalamiento Progresivo (Ola 2 → Ola 3)
* **Objetivo:** Abrir adquisición comercial masiva en Ola 1, ejecutar el roadmap incremental de **Ola 2** (`Hair + Barber` + DIAN POS Salones + Membresías/Gift Cards + RNE CRC Marketing + LightGBM + ADLS/Power BI) y **Ola 3** (`Skin Studio` + Silo Enterprise + AKS GPU Spot + expansión LATAM) sin reconstruir el núcleo.
* **Actividades clave:**
  1. **Lanzamiento Público Ola 1:** Activar embudo digital B2B (*Click-to-WhatsApp* + referidos B2B + alianzas distribuidores de insumos) en Bogotá y Medellín.
  2. **Incremento SDD — Ola 2 (Meses 5–9):** Actualizar `SPEC.md` y `CONTRATOS/` para activar: Add-on **POS Electrónico DIAN Salones** (Alanube/Matias + Alegra/Siigo), integración **RNE (CRC)** desbloqueando campañas Marketing / *Yield Management* / *Win-Back*, **Membresías + Gift Cards**, **Mercado Pago/Bold**, **WhatsApp Flows**, **AI Hair Cut Beta** (si PoC 2B pasa), **LightGBM** y **ADLS Gen2 + Power BI**.
  3. **Incremento SDD — Ola 3 (Mes 10+):** Activar comercialmente **`Skin Studio`** (no clínico CIIU 9602), **Reserve with Google Partner**, **Silo Enterprise** para cadenas >30 sedes, promoción IaC de **Azure Container Apps → Azure AKS** + **Node Pool GPU Spot (`Qwen-Image-Edit`)** al cruzar `~150` salones / `12.000` renders/mes, y apertura México/Chile/Perú.
* **Responsables del Comité:** **Líder:** `Gerente General` + `Dir. Producto` + `Dir. Financiero` | **Apoyo:** Comité Directivo completo por ola funcional.
* **Dependencias:** Aprobación del Gate de Piloto (Fase 11) y cumplimiento de cada Gate SDD de regresión para cada incremento de Ola 2 y Ola 3.
* **Entregables exactos:** Plataforma comercial escalada multi-ciudad Colombia, módulos Add-on monetizando expansión de NRR (`>110%`), infraestructura promovida a AKS + Lakehouse, y dossier de expansión internacional.
* **Riesgos:** Presión de precios de competidores (WeiBook/Bewe); deuda técnica al acelerar Ola 2 sin actualizar `SPEC.md`; sobrecostos si no se migra inferencia visual a GPU Spot/open-weights a escala.
* **Criterio de Aceptación / Gate SDD:** Cada incremento de Ola 2/Ola 3 pasa su propio ciclo completo `SPEC.md → CONTRATOS → verificar.py` antes de producción; margen bruto SaaS consolidado `>=75%`, NRR `>=105%`, churn mensual `<3,5%` y `0` violaciones regulatorias SIC/DIAN/CRC.

---

## 3. Matriz Consolidada de Riesgos del Ecosistema (Sección 17 del Documento Maestro)

Esta matriz consolida y prioriza los riesgos críticos detectados en `D01`–`D08` across todas las dimensiones del negocio y la ingeniería:

| ID | Categoría | Riesgo Consolidado | Prob. | Impacto | Prioridad | Disparador Temprano (*Early Trigger*) | Mitigación Determinística | Dueño |
|---|---|---|---|---|---|---|---|---|
| **RSK-ECO-01** | **Legal / Sanitario** | Uso indebido de `SKIN STUDIO` para procedimientos médicos invasivos o registro de Historias Clínicas (`CIIU 8692 / Res. 3100 / Res. 1995`, **VETO-06**). | Alta | Crítico | **🔴 P0** | Centro estético intenta crear servicio *"bótox/relleno"* o escribir diagnósticos/fármacos en notas. | Catálogo cosmético cerrado, ficha estructurada sin texto libre clínico, disclaimer bloqueante en activación, filtro DLP (`422`) y GTM diferido a Ola 3. | Seguridad + Producto + Legal |
| **RSK-ECO-02** | **Seguridad / Arquitectura** | Fuga de datos cross-tenant por olvido de filtro ORM o reciclaje de sesión en PgBouncer (**VETO-01/02**, `TH-01`). | Baja-Media | Catastrófico | **🔴 P0** | Alerta de auditoría `404` anómalo o falla en `test_tenant_isolation.py` en CI. | PostgreSQL `FORCE ROW LEVEL SECURITY` fail-closed + `set_config(..., true)` transaccional + `beauty_app_rw` sin `BYPASSRLS`/`DELETE` + `pgvector` bajo RLS. | Seguridad + Arquitectura |
| **RSK-ECO-03** | **Legal / IA Biométrica** | Sanción SIC (hasta 2.000 SMLMV = `$3.501M COP`) por tratamiento de selfies sin consentimiento facultativo, ZDR real o EXIF/GPS (`Ley 1581 / Circ. 002/2024`, **VETO-03/04/05**). | Media | Crítico | **🔴 P0** | Demora en aprobación Azure OpenAI MAM (`ContentLogging: false`) o rechazo de usuario por condicionamiento. | On-Device `$0` por defecto, 5 checkboxes desmarcados, reserva funcional sin IA, *strip* EXIF/GPS, SAS `<=10m`, TTL `<=24h/72h`, AI Privacy Gateway ZDR y EIP previa a Piloto. | Seguridad + IA |
| **RSK-ECO-04** | **Legal / Mensajería** | Multas por **Ley 2300 ("Dejen de Fregar")** o bloqueo WABA por campañas sin RNE (CRC), fuera de horario o con error Meta `131049` (**VETO-07**). | Media-Alta | Crítico | **🔴 P0** | Intentos de envío dominical/nocturno, reclasificación `Utility→Marketing` o pico de reportes spam. | `Compliance Gate` con calendario festivos CO (`America/Bogota`), plantillas Utility bloqueadas sin promo, `"STOP"` `<1s`, y bloqueo de campañas masivas hasta integrar RNE CRC. | Integraciones + Data/BI + Seguridad |
| **RSK-ECO-05** | **Financiero / IA** | Quiebra de margen bruto SaaS por **Denial of Wallet (`LLM10`)**, renders HD sin control o choque de costos USD vs ARPU COP (`TRM`). | Alta | Crítico | **🔴 P0** | Consumo >70% de cuota mensual en primera semana o tráfico bot en portal anónimo. | On-Device gratuito primero, Turnstile + WhatsApp OTP desde 2.º–3.er render HD, Ledger doble entrada con *pre-hold/rollback*, hard-caps en LiteLLM y ruta `Qwen-Image-Edit` GPU Spot en escala. | IA + Finanzas + UX |
| **RSK-ECO-06** | **Integraciones / WhatsApp** | Suspensión por política Meta **"AI Providers"** (chatbot generalista), desconexión de **Coexistence** (regla 7–14 días) o retraso en **Tech Provider**. | Media-Alta | Alto | **🟠 P1** | `smb_message_echoes` ausente `>5 días`; consultas fuera de dominio; App Review pendiente en Semana 4. | Iniciar Tech Provider en Semana 1, router estricto acotado al salón + botón escalamiento humano, consolidación a **1 burbuja/turno** y alerta proactiva al dueño al día 5/10 sin uso móvil. | Integraciones + IA |
| **RSK-ECO-07** | **Pagos / Legal** | Fraude de pantallazos falsos, webhook Wompi perdido (`HOLD` expirado tras pago) o disputas por retracto **Ley 1480 Art. 47 / Art. 51**. | Media | Alto | **🟠 P1** | Transacciones `PENDING > 15 min` sin webhook o reclamo de devolución dentro de 5 días hábiles. | BYO Gateway Wompi/QR Bre-B (`1%+IVA`) en Pure Redirect SAQ A, HMAC sobre *raw body*, reconciliación cada 5 min antes de expirar holds, `CHECKED_IN` auditable y regla automática de retracto 5 días hábiles. | Integraciones + Operaciones + Seguridad |
| **RSK-ECO-08** | **Operativo (AMEF)** | Efecto dominó en piso por retraso en coloración (`OP-AMEF-01`, NPR=378) o violación de precedencia química en combos (`OP-AMEF-02`, NPR=216). | Alta | Alto | **🟠 P1** | Etapa `WORK_TIME` excede `T+0` o cliente intenta agendar lavado tras manicure tradicional. | DAG de precedencia dura en `VERTICAL ENGINE`, `EXCLUDE USING gist` por etapa, buffer adaptativo `first_time`, botón `"+15m"` en PWA con re-simulación de colisiones y alertas a Recepción. | Operaciones |
| **RSK-ECO-09** | **Mercado / GTM** | Guerra de precios de **WeiBook (`US$39` con DIAN) / Bewe** y objeción por falta de POS DIAN nativo en MVP (`D01 RM-01/05`). | Alta | Alto | **🟠 P1** | Objeción recurrente en demos *"¿y la factura DIAN?"* o pérdida de cuentas frente a `$136k COP`. | No competir en precio plano: anclar ROI en *Visual-to-Booking*, combos paralelos y anticipos Bre-B (evitar 3 *no-shows* paga el plan); acelerar Add-on DIAN (Alanube/Matias) al inicio de Ola 2. | Producto + Finanzas + Mercado |
| **RSK-ECO-10** | **IA / UX Móvil** | Valle inquietante en `AI Hair Cut`, desalineación cromática ($\Delta E_{00} > 5$) o fallos en **WebViews IG/TikTok** y Android 4G Mali. | Alta | Alto | **🟠 P1** | MOS `<4.0` en PoCs, tasa de rebote `>40%` desde link en bio de Instagram o OOM en Chrome Android. | Diferir `AI Hair Cut` a Fase 2; calibración determinística CIE $L^*a^*b^*$; `InAppBrowserGuard` + `<input capture="user">`; cascada `WebGPU -> WASM-SIMD -> Foto Fija` (`<=8 MB` INT8). | IA + UX/UI |
| **RSK-ECO-11** | **Datos / BI** | **"Doble Verdad" contable** entre caja, panel Admin y `AI Business Director` (mezcla de propinas/anticipos/Gift Cards como ingreso) o alucinación numérica (`LLM09`). | Alta | Crítico | **🔴 P0** | Diferencia `!= 0` entre cierre diario y tablero Gold, o discrepancia del agente IA frente a KPIs. | Prohibido Text-to-SQL; `semantic_catalog` único (`K1..K11`); separación Silver de Devengado vs Caja vs Pasivo Diferido vs Propinas; test bloqueante `|Gold - Bronze| < 0.01 COP` en `verificar.py`. | Data/BI + IA + Finanzas |
| **RSK-ECO-12** | **Operativo / Churn** | Alto *churn* temprano por rotación de estilistas, complejidad de onboarding o bloqueo de agenda con Google Calendar (`OP-AMEF-04`). | Media-Alta | Alto | **🟡 P2** | Salón no publica portal tras 7 días del alta o profesional no abre PWA en la semana 1. | Onboarding guiado <30 min + *White-Glove* 48h, PWA profesional de 4 tabs (`>=48px` *thumb-zone*) con comisiones transparentes en vivo, y jerarquía estricta de citas pagadas sobre eventos externos Calendar. | UX/UI + Operaciones + Producto |

---

## 4. Blueprint SDD Post-Aprobación (Arranque de Construcción N3 sin *Vibe Coding*)

### 4.1 Estructura Exacta de `SPEC.md` (Nivel N3 — Producción Crítica)

Una vez el Gerente apruebe el Documento Maestro y cierre las decisiones `DEC-SDD-01..05`, `Director_Arquitecto_Especificaciones` redactará `/SPEC.md` en la raíz del proyecto como **Fuente Única de Verdad**, con esta estructura obligatoria:

1. **Metadatos y Clasificación N3:** Nivel `N3: Producción Crítica`, Versión `1.0.0`, Stack unificado (`Python 3.12 + FastAPI + PostgreSQL 17 FORCE RLS + Next.js 16`), Alcance Ola 1 vs Feature Flags Ola 2/3, Lanzador real (`Entry-Point First`) y Referencia a `ADR-01..14`.
2. **Problema, Bounded Contexts y Módulos Críticos (🔴):** Fronteras estrictas de las 5 Capas y los 8 Schemas PostgreSQL; exclusiones explícitas (Marketplace B2C, CIIU 8692/RIPS, Agregador de fondos).
3. **Casos de Uso con Criterios Dado-Cuando-Entonces (CU-01 a CU-18):**
   - `CU-01` Aislamiento Multi-Tenant & PgBouncer (`SET LOCAL`).
   - `CU-02` Onboarding Bloqueante (DPA + Disclaimer Skin Studio `VETO-06` + Embedded Signup + Wompi).
   - `CU-03` Reserva Simple y Combinada Multi-Etapa (`Corte + Color + Cejas + Uñas` en paralelo/secuencial + DAG).
   - `CU-04` Concurrencia Extrema Anti-Doble-Reserva (`EXCLUDE USING gist`).
   - `CU-05` Poka-Yoke Datos Incompletos / Bioseguridad (`cleanup_buffer_min > 0`) / DLP Skin Studio (`422`).
   - `CU-06` Checkout Ley 1480 + Anticipo Wompi/Bre-B SAQ A + Reconciliación de Hold Expirado.
   - `CU-07` Retracto Legal (5 días hábiles Art. 47) vs Reprogramación / Saldo a Favor.
   - `CU-08` Smart Waitlist por Oleadas (Top 3 cada 15 min) + Compliance Gate Ley 2300 / RNE (`VETO-07`).
   - `CU-09` Prueba Virtual IA On-Device → Render HD ($L^*a^*b^*$, Consentimiento Facultativo, EXIF Strip, Rollback Créditos).
   - `CU-10` Bot WhatsApp IA (1 burbuja/turno, nota de voz, pausa automática por `smb_message_echoes`, anti-injection).
   - `CU-11` AI Business Director sobre Capa Semántica Determinista (0% desviación aritmética).
   - `CU-12` Liquidación de los 3 Esquemas de Comisiones Colombia + Cierre Diario Inmutable.
   - `CU-13` Bandeja ARCO (10/15 días hábiles + `"RECLAMO EN TRÁMITE"` + `beauty_anonymizer`).
   - `CU-14` Protocolo *Break-Glass* de Superadministrador (`<=4h`, MFA step-up, revocación `<5s`, auditoría WORM).
4. **Contratos Técnicos e Invariantes (14 Vetos `D04` + Errores RFC 9457):** Mapeo directo a `CONTRATOS/`.
5. **Requisitos No Funcionales (RNF) Cuantitativos:** Latencia disponibilidad `p95 < 150 ms`, webhooks HTTP `< 50 ms`, Portal Cliente `JS < 150 KB` / `LCP < 2.0 s` 4G / `INP < 150 ms` / `CLS < 0.05`, disponibilidad `>= 99.9%`, `RPO <= 15 min`, `RTO <= 2 h`, cobertura unit/int `>= 85%`.
6. **Matriz de Trazabilidad Completa** y **Bloque de Firmas Obligatorias de Directores** (Backend, UX, Seguridad, IA, Integraciones, Operaciones, Data/BI, Finanzas, SRE y QA).

### 4.2 Mapa Exacto de la Carpeta `CONTRATOS/`

Antes de generar modelos ORM o componentes React, se congela `CONTRATOS/` como fuente generadora de código y validación:

```text
CONTRATOS/
├── openapi/
│   ├── beauty_intelligence_v1.yaml      # OpenAPI 3.1 + RFC 9457 ProblemDetails (genera cliente TS via openapi-typescript)
│   └── ai_gateway_internal_v1.yaml      # Contrato interno Core <-> apps/ai-engine (Pydantic v2)
├── verticals/
│   ├── vertical_manifest.schema.json    # Meta-Schema JSON Schema Draft 2020-12 (reglas, etapas, DAG, UI descriptors)
│   ├── nail_studio.v1.json              # Activo Ola 1 (formas, largos, swatches HEX/Lab, bioseguridad 10m)
│   ├── brow_studio.v1.json              # Activo Ola 1 (visagismo, henna/laminado, processing_gap)
│   ├── lash_studio.v1.json              # Activo Ola 1 (curvaturas J-L, efectos, HARD_MUTEX ocular, checklist 24h)
│   ├── hair_studio.v1.json              # Listo Core/UI - Flag Ola 2 (etapas color/lavado/corte, delta E<=4.5)
│   ├── barber_studio.v1.json            # Listo Core/UI - Flag Ola 2 (3-tap express, ritual barba, membresía)
│   └── skin_studio.v1.json              # Listo Core/UI - Flag Ola 3 (CIIU 9602, additionalProperties:false, DLP VETO-06)
├── events/
│   ├── asyncapi_cloudevents_v1.yaml     # CNCF CloudEvents 1.0 (tenantid, traceparent W3C)
│   └── schemas/                         # booking.confirmed.v1, payment.approved.v1, ai_design.generated.v1,
│                                        # whatsapp.inbound.v1, smb_message_echo.v1, slot.freed.v1, audit.recorded.v1
├── bi/
│   └── semantic_catalog.yaml            # Definición única Metrics-as-Code de KPIs K1..K11 (SQL + DAX + Pydantic)
└── compliance/
    ├── ley2300_colombia_rules.json      # Ventanas L-V/Sab, calendario festivos Ley Emiliani, frecuencia, STOP
    ├── skin_studio_dlp_blocklist.json   # Taxonomía prohibida VETO-06 (procedimientos invasivos, fármacos, CIE-10)
    └── arco_sla_rules.json              # 10 días consulta (alerta 7) / 15 días reclamo (alerta 11) + prórrogas
```

### 4.3 Tabla de Trazabilidad Punta a Punta (`Brief → Módulo → ADR/Veto → Tareas → verificar.py`)

| ID Req. | Requisito del Brief v2.0 | Módulo / Capa | ADR / Veto Vinculante | Tarea Trazable (`TAREAS.md`) | Test ID en `verificar.py` |
|---|---|---|---|---|---|
| **REQ-01** | Aislamiento multiempresa en BD y backend (Secc. 6) | `core_iam` / Capa 1 & 5 | `ADR-02`, `VETO-01`, `VETO-02` | `TASK-01..03` | `SEC-MVP-01`, `SEC-MVP-02`, `SEC-MVP-03` |
| **REQ-02** | Fronteras hexagonales limpias sin microservicios prematuros (Secc. 17) | Todos / Capa 1–5 | `ADR-01`, `ADR-03`, `ADR-14` | `TASK-04..05` | `test_boundaries.py`, `test_openapi_ts_sync` |
| **REQ-03** | Activación multivertical sin acoplar ni reconstruir núcleo (Dec. 10, Secc. 3 & 4) | `vertical_engine` / Capa 2 | `ADR-06` | `TASK-06..09` | `test_vertical_manifests`, `test_extensibility_7th_vertical` |
| **REQ-04** | Blindaje no médico de Skin Studio (Secc. 3 + Ley 711) | `vertical_engine` + `crm_growth` | `ADR-05`, `ADR-06`, `VETO-06` | `TASK-10` | `SEC-MVP-08` |
| **REQ-05** | Motor de reservas por etapas, combos paralelo/secuencial y recursos (Secc. 11) | `booking_ops` / Capa 1 & 2 | `ADR-05`, `ADR-07` | `TASK-11..15` | `OPS-MVP-01`, `OPS-MVP-02`, `OPS-MVP-03`, `OPS-MVP-09`, `OPS-MVP-10` |
| **REQ-06** | Bioseguridad, Smart Waitlist, anticipos condicionales y Ley 1480 (Secc. 11) | `booking_ops` + `finance_saas` | `ADR-07`, `ADR-08` | `TASK-16..18` | `OPS-MVP-04`, `OPS-MVP-05`, `OPS-MVP-06`, `OPS-MVP-07` |
| **REQ-07** | Liquidación comisiones profesionales Colombia (Secc. 5 & 8) | `finance_saas` / Capa 1 | `ADR-04`, `ADR-05` | `TASK-19` | `OPS-MVP-08` |
| **REQ-08** | Pagos BYO Wompi / QR Bre-B sin tocar PAN/CVV ni fondos de terceros (Secc. 7) | `payment_dian_adapters` / Capa 5 | `ADR-08`, `VETO-08`, `VETO-09` | `TASK-20..22` | `SEC-MVP-09`, `SEC-MVP-14`, `test_dian_saas_fev` |
| **REQ-09** | WhatsApp Business API oficial + Coexistence + Bot acotado (Secc. 13) | `messaging_compliance` / Capa 5 | `ADR-09`, `VETO-07`, `VETO-09` | `TASK-23..26` | `SEC-MVP-07`, `SEC-MVP-09`, `test_wa_golden_120`, `test_wa_1_bubble` |
| **REQ-10** | Beauty AI Engine visual (Nail, Brow, Hair Color, Lash*) con ZDR y $L^*a^*b^*$ (Secc. 12) | `ai_privacy_gateway` + `ai_visual_studio` | `ADR-10`, `VETO-03`, `VETO-04`, `VETO-05` | `TASK-27..31` | `SEC-MVP-04`, `SEC-MVP-05`, `SEC-MVP-06`, `test_ai_visual_golden_lab` |
| **REQ-11** | AI Beauty Advisor, AI Business Director & Capa Semántica única (Secc. 4 & 12) | `ai_conversational` + `dbt` Gold | `ADR-05`, `ADR-10`, `VETO-14` | `TASK-32..35` | `SEC-MVP-13`, `test_rag_rls`, `test_bi_gold_reconciliation` |
| **REQ-12** | Experiencias web/PWA especializadas sin app para cliente (Secc. 7–10) | `experience_web` / Capa 4 | `ADR-14`, `VETO-03`, `VETO-06` | `TASK-36..41` | `test_axe_wcag22_aa`, `test_4g_budget_150kb`, `test_e2e_dom_ids` |
| **REQ-13** | IAM OAuth 2.1, Break-Glass Superadmin, ARCO 10/15d y Auditoría WORM (Secc. 4 & 10) | `core_iam` + `audit_compliance` | `ADR-11`, `VETO-10`, `VETO-11`, `VETO-12` | `TASK-42..45` | `SEC-MVP-10`, `SEC-MVP-11`, `SEC-MVP-12`, `test_arco_sla_anonymizer` |
| **REQ-14** | Cadena DevSecOps, Secretos Key Vault y Kill-Switch Cache (Secc. 17) | Infra / CI-CD | `ADR-12`, `ADR-13`, `VETO-12`, `VETO-13` | `TASK-46..48` | `SEC-MVP-15`, `test_redis_kill_switch` |

### 4.4 Contradicciones Detectadas entre `D01`–`D08` para Zanjar en el Acta de Debate (`DEC-SDD-01..05`)

Ninguna de las siguientes 5 colisiones entre dictámenes debe quedar ambigua al redactar `SPEC.md`:

1. **`DEC-SDD-01` — Retención de Imágenes Biométricas/Diseños IA (`D02` vs. `D04` vs. `D08`):**
   * *Contradicción:* `D02` (`D-IA-04`) propone retener diseños aprobados hasta **90 días** con Consentimiento Nivel 2; `D04` (`DEC-SEG-07`, `VETO-05`) impone **24 horas** por defecto y máximo **72 horas** si hay cita pendiente de validación profesional; `D08` (`DEC-CRM-03`) propone guardar **24–72 h** la imagen en `beauty-private-tryon` y persistir permanentemente en Perfil 360° **solo metadata no biométrica** (`style_id`, `color_hex_lab`).
   * *Propuesta SDD para aprobación:* **Adoptar `D04 + D08`** (`15 min` efímero / `24 h` default / `72 h` máx. con cita pendiente de validación; cero fotos biométricas a 90 días; historial permanente solo en metadata no biométrica).
2. **`DEC-SDD-02` — POS Electrónico DIAN para Salones en MVP vs. Fase 2 (`D01` vs. `D03`):**
   * *Contradicción:* `D01` (Hallazgo 3 y `RM-05`) advierte que WeiBook incluye DIAN desde `US$39/mes` y sugiere integrarlo desde el lanzamiento comercial en Plan Negocio; `D03` (§4.4 y Debate #4) recomienda excluirlo del MVP por retraso de 6–10 semanas y riesgo operativo multi-NIT, dejando solo FEV propia del SaaS en MVP y POS DIAN salones como Add-on de Fase 2.
   * *Propuesta SDD para aprobación:* **Ratificar `D03` para MVP Ola 1** (salones boutique reciben comprobante interno no fiscal + export CSV para contador; BEAUTY INTELLIGENCE sí emite FEV SaaS propia desde Día 1), pero comprometer el **Add-on POS DIAN (Alanube/Matias)** como **Sprint 1 prioritario de Fase 2 (Ola 2)** al atacar salones medianos de 5–12 sillas.
3. **`DEC-SDD-03` — Runtime Backend Unificado y Compute Cloud Inicial (`D02`/`D04`/`crear-proyecto` vs. `D05`):**
   * *Contradicción:* `D02` y `D04` referencian **Azure AKS** desde el arranque (y la plantilla `crear-proyecto` contempla NestJS + FastAPI + Qdrant + MinIO); `D05` (`ADR-01`, `ADR-12`, Debate #1 y #2) unifica Core + AI en **Python 3.12 + FastAPI**, sustituye Qdrant/MinIO por **`pgvector` bajo RLS + Azure Blob Storage** y propone **Azure Container Apps (ACA)** en MVP/Piloto migrando a **AKS** en escala (`>150` salones o GPU Spot), ahorrando `~$300–$450 USD/mes`.
   * *Propuesta SDD para aprobación:* **Ratificar `D05`** (`FastAPI unificado + pgvector RLS + Azure Blob + ACA -> AKS`), por cumplimiento estricto de `VETO-14`, contrato único Pydantic/OpenAPI 3.1 y disciplina FinOps.
4. **`DEC-SDD-04` — Duración de `HOLD_PENDING_PAYMENT` y Umbral de Anticipo por Defecto (`D03` vs. `D06` vs. `D07` vs. `D01`):**
   * *Contradicción:* `D03` plantea **30 min** de hold para pagos Wompi; `D06` (`DEC-OPS-01`) propone **30 min estándar / 15 min horas pico (vie/sáb)**; `D07` (§3.3) menciona **10–15 min** al cerrar el navegador. Asimismo, `D01` ejemplifica regla de anticipo en `>$150.000 COP` y `D07` en `>$120.000 COP`.
   * *Propuesta SDD para aprobación:* **Estandarizar en `SPEC.md` `30 min` estándar / `15 min` horas pico (`D06 DEC-OPS-01`)** (eliminando el valor "10 min" de `D07` por riesgo de expiración prematura en PSE/Bre-B móvil) y fijar regla default configurable por sucursal en **`>= $120.000 COP` o `> 90 min` o `reliability_score < 55`**.
5. **`DEC-SDD-05` — Fidelización en MVP (`Membresías/Gift Cards` vs. `Wallet/Referidos/Paquetes`) y Activación de Verticales (`D01`/`D07`/`D08` vs. `Brief`):**
   * *Contradicción:* `Brief` incluye membresías y 6 verticales; `D01` y `D07` priorizan Ola 1 (`Nail + Brow + Lash`), dejando `Barber` (principal consumidor de membresías) y `Hair` para Ola 2 y `Skin` para Ola 3; `D08` (`DEC-CRM-02`) difiere Membresías recurrentes y Gift Cards a Ola 2 manteniendo Wallet + Referidos + Paquetes en MVP.
   * *Propuesta SDD para aprobación:* **Aprobar arquitectura completa de las 6 verticales y contratos desde MVP + activación comercial Ola 1 (`Nail + Brow + Lash`, `Wallet + Referidos + Paquetes`)**, activando `Barber + Hair + Membresías + Gift Cards` por Feature Flag al iniciar **Ola 2** y `Skin Studio` en **Ola 3**.

---

## 5. Firmas Pendientes por Director (Para Enrutamiento del Coordinador antes de Fase 3 / `SPEC.md`)

1. **`Gerente General (Usuario)`:** Aprobación soberana del Alcance Reconciliado MVP (Sección 1), Roadmap 12 Fases (Sección 2), presupuesto de PoCs (`$2.260 USD`, `D02`) y resolución formal de **`DEC-SDD-01..05`** + decisiones pendientes de `D01`–`D09`.
2. **`Director_Financiero_Valor_Negocio` (`D09`):** Validación de márgenes unitarios bajo `ACA → AKS`, presupuesto PoCs, política de créditos IA (`U1..U9`), *passthrough* WhatsApp Meta (`DEC-INT-01`) y punto de equilibrio con planes Ola 1.
3. **`Director_Calidad_QA_Testing` (`D11`):** Diseño del plan maestro de verificación (`verificar.py`), estrategia `Testcontainers` + PgBouncer, Golden Sets (`D02`/`D03`/`D08`) y criterios de emisión exclusiva del sello `🟢 Aprobada` en Fase 10.
4. **`Director_SRE_Disponibilidad` (`D12`):** Validación de topología `ACA → AKS`, SLOs multi-ventana (`>=99.9%`), observabilidad OpenTelemetry/Langfuse, RPO `<=15 min` / RTO `<=2 h`, FinOps Cloud y alertas de DLQ / Coexistence.
5. **`Director_Seguridad_DevSecOps` (`D04`):** Ratificación de levantamiento de condiciones previas a construcción sobre `DEC-SDD-01` (retención `24–72h`), `DEC-SDD-03` (`pgvector` bajo RLS) y cierre de `DEC-SEG-01..07`.

---
*Dictamen emitido por `Director_Arquitecto_Especificaciones` en modo Solo Lectura (Fase N0). Cero archivos creados o modificados en disco. Remitido al Coordinador (`ebb5e2aa-a7ac-4477-82f5-b20d49feb5a6`) para archivo en `02_Dictamenes/D10_Alcance_MVP_Roadmap_SDD.md`.*
