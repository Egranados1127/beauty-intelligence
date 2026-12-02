# D08 — DICTAMEN DE CRM, CRECIMIENTO Y ANALÍTICA DE DATOS (LAKEHOUSE & CAPA SEMÁNTICA)

| Campo | Valor |
|---|---|
| **ID del Dictamen** | `D08_CRM_Crecimiento_Analitica` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Mercado inicial / Base monetaria** | Colombia (`COP`, zona horaria `America/Bogota`, `TRM = $3.498,46 COP/USD` Superfinanciera al `2026-11-29`; referencia Meta `$3.500 COP/USD`) |
| **Emisor** | Director de CRM, Crecimiento y Analítica de Datos (`Director_Data_BI`) |
| **Nivel SDD / Estado** | **N0 — Descubrimiento / Diseño Documental** (Nivel objetivo en construcción: **N3 — Producción Crítica**; `SPEC.md` y `verificar.py` aún `NO EXISTE`) |
| **Fuentes internas auditadas** | `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md`, `ESTADO_ACTUAL.md`, `D01_Investigacion_Mercado.md`, `D02_Beauty_AI_Engine.md`, `D03_Integraciones_WhatsApp_Pagos.md`, `D04_Seguridad_Cumplimiento.md` |
| **Estado de certificación** | 🟡 **PROPUESTA TÉCNICA PARA DEBATE DE COMITÉ — SIN CÓDIGO (FASE N0)** *(Prohibido auto-certificar; sujeto a aprobación del Gerente, cierre de vetos `D04` y certificación mecánica en `verificar.py` por `Director_Calidad_QA_Testing`)* |

---

## Resumen Ejecutivo

En la industria de belleza en Colombia (donde el SMMLV 2026 subió **+23%** a `$2.000.000 COP` con auxilio y las tasas de *no-show* oscilan entre **15% y 25%** sin automatización), un CRM pasivo que solo almacena teléfonos o un tablero con cifras contables ambiguas no genera retención ni justifica el ARPU del SaaS. **BEAUTY INTELLIGENCE** debe operar un motor unificado donde cada cita, diseño visual aprobado, anticipo, membresía y campaña se traduce en **crecimiento medible** y **verdad financiera única**.

### Diagnóstico Red-Team sobre el Estado Actual (N0)

- **🔴 Lo que está expuesto o roto si no se gobierna desde `SPEC.md`:**
  1. **Doble verdad financiera en reportes BI y `AI Business Director`:** El Brief exige analítica ejecutiva para Administrador, Superadministrador y `AI Business Director`, pero sin una **Capa Semántica Determinística**, el dashboard web, los reportes PDF/Power BI y el agente IA terminan calculando "Ingresos", "Ticket Promedio" y "Ocupación" con reglas distintas (por ejemplo: sumar venta de Gift Cards o anticipos no devengados como ingreso del día, mezclar propinas y retail con IVA 19%, o contar una cita combinada de 3 servicios como 3 visitas en el ticket promedio).
  2. **Riesgo de quema de caja y bloqueo por campañas WhatsApp sin segmentar:** Tras la reforma de Meta vigente desde el **1 de octubre de 2026**, cada plantilla **Marketing** en Colombia cuesta **`$43,75 COP`** (`15,6×` más que una **Utility** de `$2,80 COP`) y está sujeta a *Per-User Limits* (error `131049`), RNE (CRC) y ventanas estrictas de la **Ley 2300 de 2023**. Enviar campañas masivas indiscriminadas destruye el ROI del salón, degrada el *Quality Rating* del número `+57` y expone a multas hasta de **2.000 SMLMV (`$3.501.810.000 COP`)**.
  3. **Incompatibilidad de retención biométrica entre dictámenes (`D02` vs. `D04`):** `D02` sugiere retener diseños guardados en historial hasta `90 días` bajo Consentimiento Nivel 2, mientras `D04` (`DEC-SEG-07`) propone `24 h` por defecto y máximo `72 h` en `beauty-private-tryon`. El Perfil 360° debe resolver esta tensión explícitamente antes de congelar `SPEC.md`.
- **🟡 Lo que tiende a duplicarse o quedar huérfano:**
  - Fichas paralelas de la misma clienta cuando visita dos sucursales o dos verticales dentro de la misma empresa (ej. uñas en Sucursal Norte y color en Sucursal Centro de la **Empresa C**).
  - Lógica de segmentación RFM duplicada entre el cron nocturno de marketing y las consultas del `AI Business Director`.
- **🚀 Solución arquitectónica y comercial propuesta:**
  1. **Perfil Integral 360° Intra-Empresa / Aislado Inter-Empresa:** Identidad consolidada por `(tenant_id, phone_e164)` entre todas las sucursales y verticales de una misma empresa, blindada entre empresas competidoras con **PostgreSQL `FORCE ROW LEVEL SECURITY` (`SET LOCAL`)**.
  2. **Motor RFM + Reloj Biológico por Vertical:** Segmentación calibrada a los ciclos técnicos reales en Colombia (18 días Nail semipermanente, 21 días Lash retoque, 25 días Barber corte, 45 días Hair raíz), combinada con *No-Show Score* para gatillar anticipos inteligentes (**Bre-B / Wompi QR 1% + IVA**).
  3. **Motores de Monetización Real (sin puntos inflacionarios en MVP):** Membresías por usos, paquetes de sesiones, Gift Cards como pasivo redimible, referidos antifraude sobre citas `COMPLETED`, *yield management* en horas valle y *Win-Back* tras **Compliance Gate** Ley 2300/RNE.
  4. **Arquitectura Analítica Medallion Pragmática + Capa Semántica Única:** En MVP, **dbt Core + PostgreSQL (`analytics_gold` con RLS) + DuckDB/Parquet** para scoring y cohortes; en Fase 2–3, exportación incremental a **ADLS Gen2 (Delta Lake / Apache Iceberg)** y **Power BI**, exponiendo **un único catálogo de KPIs certificados** para Admin, Superadmin y `AI Business Director`, con pruebas de reconciliación contable $|\sum \text{Gold} - \sum \text{Bronze}| < 0.01\text{ COP}$ en `verificar.py`.

---

## 1. Perfil Integral 360° del Cliente (Unificado por Empresa, Multivertical y Multisucursal)

### 1.1 Resolución de Identidad Intra-Empresa vs. Aislamiento Inter-Empresa

El Brief v2.0 (Sección 6) plantea el escenario rector: una clienta asiste a **Sucursal Norte** para uñas (`Nail Studio`), a **Sucursal Centro** para coloración (`Hair Studio`) y se perfila cejas (`Brow Studio`) dentro de **Empresa C**, mientras también puede ser clienta ocasional de **Empresa A** (`Nail Studio`).

```
  [Empresa A — Tenant A]                  [Empresa C — Tenant C (Multi-sucursal)]
  ┌──────────────────────────┐            ┌──────────────────────────────────────────────┐
  │ client_id: UUID_A        │            │ client_id: UUID_C (Perfil 360° Único)        │
  │ tenant_id: A             │  AISLADO   │ tenant_id: C                                 │
  │ phone_e164: +57300111... │◄══ RLS ═══►│ phone_e164: +57300111...                     │
  │                          │  CERO      │  ├─ Sucursal Norte -> Nail Studio (ficha)    │
  │ Historial exclusivo de A │  CRUCE     │  ├─ Sucursal Centro -> Hair Studio (tintes)  │
  └──────────────────────────┘            │  └─ Sucursal Centro -> Brow Studio (henna)   │
                                          └──────────────────────────────────────────────┘
```

#### Reglas Determinísticas de Consolidación y Aislamiento

1. **Llave canónica por Empresa (`UNIQUE (tenant_id, phone_e164)`):**
   - El número celular normalizado en formato E.164 (`+57XXXXXXXXXX`) es el identificador primario en Colombia (alineado a WhatsApp `wa_id` y OTP *passwordless*).
   - Una clienta que reserva en Sucursal Norte y luego en Sucursal Centro de **Empresa C** resuelve al **mismo `client_id`**, consolidando su LTV, *No-Show Score*, saldo de membresías/Gift Cards y fichas técnicas entre sedes (`home_branch_id` refleja la sucursal más frecuente, pero el historial es compartido dentro del tenant).
   - **Prohibición absoluta de tabla global de clientes:** No existe un "perfil universal cross-empresa". Si la misma persona visita **Empresa A**, se crea un registro totalmente independiente (`UUID_A`, `tenant_id = A`). Ni siquiera la existencia del cliente en Empresa C es inferible desde Empresa A (`D04` TH-12: respuestas anti-enumeración y tokens de portal acotados a `tenant_id`).
2. **Aislamiento en Base de Datos (`D04` VETO-01 / VETO-02):**
   - Todas las tablas del Perfil 360° (`clients`, `client_vertical_profiles`, `client_consent_state`, `client_wallet_ledger`, `client_memberships`, `ai_design_references`) llevan `tenant_id UUID NOT NULL` con `ENABLE ROW LEVEL SECURITY` y `FORCE ROW LEVEL SECURITY` para el rol `beauty_app_rw`.
   - Para sucursales con franquicia independiente (distinto NIT), cada franquiciado opera como su propio `tenant_id`, salvo que el contrato maestro Enterprise configure un `organization_group_id` con consentimiento explícito del titular bajo Ley 1581 para fidelización compartida de marca.
3. **Resolución de duplicados y fusión segura (`client_merge_audit`):**
   - Si una recepcionista crea una ficha en mostrador sin teléfono y luego la clienta reserva por WhatsApp con el mismo correo o cédula, el sistema sugiere fusión manual (*merge*) al Administrador. Al fusionar `client_source → client_target`, se reasignan citas, ledger financiero y consentimientos dentro de una transacción ACID dejando rastro inmutable en `client_merge_audit` (jamás `DELETE` físico).

### 1.2 Estructura del Perfil 360° (Núcleo + Extensiones por Vertical + Gobernanza)

El modelo evita columnas rígidas por vertical en la tabla maestra `clients` (cumpliendo Brief Secc. 17: *no acoplar los verticales al núcleo*):

| Bloque del Perfil 360° | Entidad / Tabla Lógica | Campos Clave y Reglas de Negocio |
|---|---|---|
| **A. Identidad y Contacto (`BEAUTY CORE`)** | `clients` | `client_id` (UUIDv7), `tenant_id`, `home_branch_id`, `full_name`, `phone_e164`, `wa_id`, `email` (opcional), `tax_id_type/number` (solo si solicita FEV/POS Fase 2), `birth_month_day` (`MM-DD` para campaña de cumpleaños sin exigir edad completa salvo validación `is_adult_verified >= 18` para IA visual por `D04` Art. 7 Ley 1581), `preferred_language`, `acquisition_source` (`ig_reel`, `click_to_wa`, `google_maps`, `referral`, `walk_in`), `created_at`, `anonymized_at`. |
| **B. Preferencias y Ficha Técnica por Vertical (`VERTICAL ENGINE`)** | `client_vertical_profiles` (`tenant_id`, `client_id`, `vertical_code`, `schema_version`, `attributes_jsonb`, `updated_by_pro_id`, `updated_at`) | Esquema validado por **Pydantic v2** según `vertical_code` (extensible a nuevas verticales sin alterar el DDL del núcleo):<br>• **`NAIL`:** `preferred_shape` (`almond`, `coffin`, `stiletto`, `square`, `oval`), `preferred_length` (`short`, `medium`, `long`), `cuticle_sensitivity`, `favorite_hex_codes[]`, `declared_cosmetic_sensitivities[]` (ej. acrilatos).<br>• **`HAIR`:** `hair_texture` (`1A–4C`), `porosity`, `scalp_type`, `color_formula_history[]` (`date`, `pro_id`, `brand`, `shade_code`, `oxidant_vol`, `grams`, `processing_min`, `notes_non_clinical`), `chemical_history[]` (keratina/alisado/decoloración).<br>• **`BROW`:** `preferred_arch`, `pigment_henna_shade`, `removal_method` (`thread`, `wax`, `tweezer`), `lamination_timing_min`.<br>• **`LASH`:** `curl_type` (`J/B/C/CC/D/L`), `length_range_mm`, `thickness_mm`, `mapping_style` (`cat_eye`, `doll_eye`, `natural`, `kim_k`), `adhesive_used`, `eye_sensitivity_flag`.<br>• **`BARBER`:** `fade_type`, `guard_numbers`, `beard_shape`, `hot_towel_preference`, `courtesy_drink`.<br>• **`SKIN` (Frontera `VETO-06` / `LEG-09`):** **Ficha Cosmética No Clínica** con listas cerradas (`perceived_skin_type`: seca/mixta/grasa/normal; `cosmetic_sensitivity`: baja/media/alta; `cosmetic_products_applied[]`; `preference_note <= 300 chars` protegida por **filtro DLP bloqueante** contra términos médicos/diagnósticos/fármacos). **Cero campos de Historia Clínica.** |
| **C. Historial de Diseños IA Aprobados** | `ai_approved_designs` | `design_id`, `tenant_id`, `client_id`, `vertical_code`, `catalog_style_id`, `target_hex_lab`, `appointment_id` (si convirtió a reserva), `approved_by_pro_id`, `consent_level_2_id`, `blob_uri_private` (solo si el cliente otorgó Consentimiento Nivel 2; TTL controlado, nunca embeddings biométricos ArcFace ni selfies crudas permanentes). |
| **D. Confiabilidad Operativa (*No-Show Score*)** | `client_reliability_metrics` | `reliability_score` (`0–100`, arranque neutro `80` para cliente nuevo), `completed_visits_count`, `late_cancellations_count` (`<12 h`), `no_show_count`, `consecutive_no_shows`, `requires_mandatory_deposit` (bandera booleana calculada), `last_no_show_at`.<br>**Fórmula determinística sugerida:** $\text{Score} = \text{clamp}\big(80 + 4\cdot V_{90d} - 15\cdot C^{\text{tardía}}_{90d} - 30\cdot NS_{90d} - 10\cdot NS_{91-365d},\ 0,\ 100\big)$. Si `Score < 55` o `consecutive_no_shows >= 2`, el Motor de Reservas exige **anticipo obligatorio del 30%–50%** incluso en servicios cortos. |
| **E. Valor Financiero y Saldos** | `client_financial_summary` (derivado de ledger Gold, nunca editado a mano) | `ltv_net_cop` (servicios completados + retail neto, excluyendo propinas y pasivos no redimidos), `ltv_12m_cop`, `avg_visit_ticket_cop`, `total_visits`, `last_visit_at`, `active_membership_id`, `active_packages_count`, `wallet_credit_cop` (saldo a favor por reprogramación o referidos), `giftcard_balance_cop`. |
| **F. Gobernanza y Consentimientos (`LEG-02`, `LEG-04`, `LEG-07`)** | `client_consent_state` + `consent_records` (*append-only*) | Banderas granulares con versión, timestamp UTC y canal: `core_service_accepted`, `biometric_ai_ephemeral`, `biometric_ai_history_opt_in`, `portfolio_public_opt_in`, `marketing_whatsapp_opt_in`, `marketing_email_opt_in`, `marketing_sms_opt_in`, `international_transfer_ack`, `rne_last_checked_at`, `rne_blocked` (booleano), `arco_claim_in_progress` (si `true`, UI muestra leyenda obligatoria **"RECLAMO EN TRÁMITE"** — `LEG-04`). |

---

## 2. Segmentación Automática RFM + Ciclo Biológico por Vertical

### 2.1 Por qué el RFM Tradicional Falla en Salones Multivertical

Un error clásico en CRMs genéricos es aplicar ventanas fijas universales de Recencia (ej. `R <= 30 días = Activo`, `R > 60 días = En Riesgo`). En una misma empresa (`Empresa C`), una clienta que se hace **balayage cada 75 días** con ticket de `$480.000 COP` estaría erróneamente marcada como "En Riesgo" al día 61 y recibiría descuentos innecesarios que erosionan margen; mientras que una clienta de **esmaltado semipermanente** que lleva **30 días** sin volver ya sobrepasó su ciclo técnico de 18 días y probablemente probó otro salón.

Por ello, el motor de segmentación de BEAUTY INTELLIGENCE calcula la **Recencia Normalizada por Reloj Biológico/Técnico ($R_{\text{ratio}}$)** por cada `(client_id, vertical_code, service_category)`:

$$R_{\text{ratio}}(c, v) = \frac{\text{Días transcurridos desde última visita completada en } (c, v)}{C_v}$$

donde $C_v$ es el **ciclo técnico esperado en días** configurado en el `Vertical Engine` (con priors calibrados en `D01` Secc. 1.5 y `D02` Secc. 2.8, y ajustable por historial individual cuando el cliente supera $\ge 4$ visitas en esa categoría).

### 2.2 Tabla de Relojes Biológicos y Técnicos por Vertical (Colombia)

| Vertical / Categoría | Ciclo Técnico Base ($C_v$) | Ventana Saludable ($R_{\text{ratio}} \le 1.15$) | Ventana Óptima Recordatorio Re-reserva (Sin Cupón) | Umbral Alerta "En Riesgo" ($R_{\text{ratio}} > 1.25$) | Umbral "Dormido" ($R_{\text{ratio}} > 2.0$) | Fuente Calibración |
|---|---:|---|---|---|---|---|
| **Nail — Semipermanente** | **18 días** | `14–21 días` | **Día 15–16** post-cita | `> 23 días` | `> 36 días` | `D01` §1.5 / `D02` §2.8 |
| **Nail — Acrílicas / Polygel / Soft Gel** | **22 días** | `18–25 días` | **Día 19–20** post-cita | `> 28 días` | `> 44 días` | `D01` §1.5 / `D02` §2.8 |
| **Lash — Retoque Extensiones** | **18 días** | `15–21 días` | **Día 14–15** post-cita | `> 24 días` | `> 36 días` | `D01` §1.5 / `D02` §2.8 |
| **Lash — Lifting de Pestañas** | **40 días** | `35–45 días` | **Día 34–36** post-cita | `> 50 días` | `> 80 días` | `D02` §2.8 |
| **Brow — Perfilado / Henna / Laminado** | **25 días** | `21–30 días` | **Día 22–24** post-cita | `> 32 días` | `> 50 días` | `D01` §1.5 / `D02` §2.8 |
| **Barber — Corte Masculino** | **25 días** | `21–30 días` | **Día 21–23** post-cita | `> 32 días` | `> 50 días` | `D01` §1.5 |
| **Barber — Barba / Ritual** | **12 días** | `7–14 días` | **Día 10–11** post-cita | `> 16 días` | `> 25 días` | `D01` §1.5 |
| **Hair — Retoque Raíz / Tinte Global** | **38 días** | `30–45 días` | **Día 32–35** post-cita | `> 48 días` | `> 76 días` | `D01` §1.5 / `D02` §2.8 |
| **Hair — Corte Mujer** | **50 días** | `45–60 días` | **Día 45–48** post-cita | `> 65 días` | `> 100 días` | `D01` §1.5 |
| **Hair — Balayage / Mechas** | **75 días** | `60–90 días` | **Día 65–70** post-cita | `> 95 días` | `> 150 días` | `D01` §1.5 |
| **Skin — Limpieza Facial Cosmética** | **35 días** | `30–45 días` | **Día 28–32** post-cita | `> 45 días` | `> 70 días` | `D01` §1.5 |

### 2.3 Matriz de Segmentos Accionables RFM + Confiabilidad

El cómputo nocturno (batch determinístico en Fase 1; enriquecido con **LightGBM + Supervivencia Weibull/Cox** al superar 5.000 historiales por vertical en Fase 2 según `D02` §2.8) asigna a cada cliente un **Segmento Primario por Tenant** y **Sub-segmentos por Vertical**:

| Segmento CRM | Regla Determinística de Entrada | Peso Esperado Típico | Acción Comercial / Operativa Automatizada |
|---|---|---|---|
| **1. VIP / Embajadora** | Top 15% en `ltv_12m_cop` del tenant **Y** $\ge 4$ visitas en 6 meses (o $\ge 2$ verticales activas) **Y** `reliability_score >= 80`. | `~10%–15%` | **Cero descuentos de precio.** Acceso prioritario a agenda sábado, invitación a referidos VIP, atención preferente y prueba anticipada de nuevos servicios/renders. |
| **2. Frecuente Leal** | $\ge 3$ visitas en 6 meses **Y** $R_{\text{ratio}} \le 1.15$ en su vertical principal **Y** `reliability_score >= 65`. | `~25%–35%` | Recordatorio inteligente de mantenimiento en el día óptimo del ciclo (con enlace directo de re-reserva en 2 clics) + propuesta de *cross-sell* paralelo (ej. cejas mientras seca semipermanente). |
| **3. Nuevo sin 2.ª Visita** | `completed_visits_count == 1` y días desde 1.ª visita entre `3` y `1.4 × C_v`. | `~15%–25%` | **Máxima prioridad de retención:** encuesta rápida de satisfacción a las 24 h (si está en ventana Service WhatsApp, costo `$0`) + recordatorio amable antes de vencer el primer ciclo $C_v$ con beneficio *value-add* para asegurar la 2.ª visita. |
| **4. En Riesgo Técnico** | $\ge 2$ visitas históricas, $1.25 < R_{\text{ratio}} \le 2.0$ en su vertical ancla sin cita futura agendada. | `~15%–20%` | Disparador de **Win-Back Temprano** (solo con `marketing_opt_in = true` + RNE OK) ofreciendo cupo en horas valle o valor agregado (*upgrade* diseño/hidratación). |
| **5. Dormido / Inactivo** | $R_{\text{ratio}} > 2.0$ en todas sus verticales (o `> 120 días` sin visitas y sin cita futura). | `~20%–30%` | Máximo **1 campaña de reactivación por trimestre** (evita quemar `$43,75 COP/msg` cada mes en cuentas muertas); si no abre/responde tras 2 intentos en 180 días, pasa a `suppressed_cold` (ahorro neto en pauta WhatsApp). |
| **6. Cazador de Promos / Bajo Margen** | $\ge 70\%$ de visitas con descuento `>15%` y margen de contribución inferior al percentil 25 del salón. | `~5%–10%` | Excluido automáticamente de campañas con descuento alto; solo elegible para ofertas de llenado de última hora en horas valle con margen protegido. |
| **7. Reincidente *No-Show*** | `no_show_count >= 2` en 90 días **O** `reliability_score < 55`. | `~3%–8%` | **Regla Poka-Yoke en Motor de Reservas:** bloqueo automático de reserva sin pago; exige **anticipo del 30%–50%** vía QR Bre-B / Wompi en 30 min para confirmar el turno y excluye de recordatorios promocionales costosos. |

---

## 3. Motores de Crecimiento, Fidelización y Monetización para el Salón

El sistema prioriza mecánicas de crecimiento con **retorno comprobable en caja en COP**, evitando construir módulos complejos de baja adopción en el MVP.

### 3.1 Membresías Recurrentes (Ingresos Predecibles)

Ideal para **Barber Studio** (*"2 cortes + 2 barbas/mes"*), **Nail Studio** (*"2 semipermanentes + 1 perfilado de cejas/mes"*) y **Brow/Lash** (*"Mantenimiento mensual"*):

- **Arquitectura de datos:** `membership_plans` (reglas de beneficios por `service_id` o `vertical_code`, límite de usos/ciclo, vigencia en días, precio COP, regla de *rollover* por defecto `false`), `client_memberships` (estado: `ACTIVE`, `PAST_DUE`, `PAUSED`, `CANCELLED`), y `membership_usage_ledger` (consumo atómico ligado a `appointment_id`).
- **Cobro y Renovación en Colombia:** Dada la baja penetración de tarjeta de crédito (`2,3%` según BanRep en `D01` §3.2), el motor soporta **dos modos**:
  1. **Cobro recurrente automático (`payment_sources` Wompi)** cuando el cliente registra tarjeta.
  2. **Renovación asistida por Link de Pago Bre-B / PSE / Nequi (`Wompi`)** enviado **3 días antes del vencimiento** por WhatsApp (plantilla *Utility* transaccional si el cliente aceptó la suscripción recurrente, o recordatorio dentro de ventana de servicio; costo `$2,80 COP` + comisión QR Bre-B `1,19%`).
- **Invariante Contable Obligatorio (Anti-Doble Verdad):** El pago de la membresía ingresa inicialmente como **Pasivo / Ingreso Diferido (`membership_deferred_cop`)**. El ingreso operativo se reconoce proporcionalmente al **completar cada sesión incluida** (base para liquidar la comisión justa al profesional que atendió) o por el remanente no utilizado al **expirar el periodo mensual** (*breakage*).

### 3.2 Paquetes de Sesiones y Gift Cards (Bonos Prepagados)

- **Paquetes de Sesiones:** Vitales en **Skin Studio** (ej. 6 limpiezas faciales hidratantes) y **Hair Studio** (4 rituales de hidratación/reparación).
  - Trazabilidad de 3 contadores por contrato: `sessions_total`, `sessions_reserved` (citas futuras confirmadas), `sessions_consumed` (citas `COMPLETED`), garantizando `sessions_available = sessions_total - sessions_reserved - sessions_consumed >= 0` mediante bloqueo optimista/transaccional para impedir sobre-redención concurrente.
- **Gift Cards Digitales:**
  - Compra online desde el portal del salón (sin app) o en recepción; emisión de código único opaco + tarjeta PDF/imagen generada por el compositor SVG (`D02` §2.7) lista para reenviar por WhatsApp.
  - Saldo decremental en `giftcard_ledger` en COP (permite uso parcial en varias visitas y entre distintas sucursales de la misma empresa). Contablemente, la venta entra a caja como **anticipo de terceros / pasivo por redimir** y solo suma a `net_operating_revenue_cop` en el momento de la redención en servicio o retail.
  - Cumplimiento **Ley 1480 Art. 50:** fecha de vencimiento (mínimo 6–12 meses configurable), restricciones y política de no canje por efectivo visibles antes de la compra.

### 3.3 Programa de Referidos Trazable y Antifraude

- **Flujo End-to-End:**
  1. Cada cliente con $\ge 1$ cita completada obtiene un enlace/código único (`portal.salonc.co/r/{short_code}`).
  2. La referida ingresa, reserva y **completa y paga** su primera cita con monto $\ge$ umbral mínimo configurado por el salón (ej. `$40.000 COP`).
  3. Al pasar la cita de la referida a estado `COMPLETED` con pago conciliado (evento Outbox `appointment.completed`), el motor abona automáticamente en `wallet_credit_ledger` el incentivo configurado (ej. `$15.000 COP` para la referida en su 1.ª o 2.ª visita y `$15.000 COP` para la referidora) y notifica a la referidora.
- **Controles Antifraude (6 candados):**
  1. Prohibido auto-referido: bloqueo por coincidencia de `phone_e164`, `wa_id`, `email` o `tax_id`.
  2. La referida **no puede tener citas previas** (`COMPLETED` o `CANCELLED`) en ninguna sucursal de ese `tenant_id`.
  3. El bono de la referidora **jamás** se abona al agendar (evita cuentas falsas); solo tras `appointment.completed` + pago verificado.
  4. Validación de huella de dispositivo / IP en creación web para frenar granjas de bots.
  5. Tope configurable de recompensas por mes por referidora (ej. máx. 5 referidas/mes).
  6. Caducidad del saldo promocional (ej. 60 días) para controlar pasivo acumulado en el salón.

### 3.4 Promociones Inteligentes de Horas Valle (*Yield Management*) y Recuperación (*Win-Back*)

Para llenar sillas ociosas (típico martes/miércoles de 9:00 a.m. a 1:00 p.m.) sin destruir el precio de lista ni violar reglas de Meta/Ley 2300:

1. **Detección Determinística de Huecos:** Un job analiza la ocupación proyectada a 72 horas por `(branch_id, vertical_code, hour_bucket)`. Cuando un bloque de 3+ horas tiene ocupación `< 40%`, propone al Administrador (HITL — *Human-in-the-Loop*, nunca envío autónomo sin aprobación) una micro-campaña dirigida.
2. **Regla de Segmentación Anti-Canibalización:**
   - **Excluye** a clientes con cita ya agendada en los próximos 14 días y a clientes `VIP` de sábado que pagan tarifa plena sin problema.
   - **Prioriza** clientes en segmento `En Riesgo Técnico` o `Frecuente` que históricamente han asistido entre semana y tienen `marketing_opt_in = true` y `rne_blocked = false`.
   - **Privilegia *Value-Add* sobre descuento plano:** Ej. *"Reserva mañana martes 10am–1pm y recibe diseño en 2 uñas o hidratación express incluida"* (protege percepción de marca y mantiene ticket).
3. **Embudo de Recuperación (*Win-Back*) y Diseño IA Abandonado:**
   - Si una clienta generó un render en `AI Nail/Brow/Hair Designer`, validó su WhatsApp y no reservó en **2 horas**, si la conversación aún está dentro de la **ventana Service de 24 h** (`$0 COP` dentro de los 1.000 mensajes/mes, o `$2,80 COP` >1k), se envía 1 único recordatorio consultivo dentro de esa misma ventana (cumpliendo reglas de Meta Service).
   - Si ya pasaron `> 24 h` (fuera de ventana), cualquier mensaje de recuperación o *win-back* a 30/45/60 días **DEBE usar obligatoriamente plantilla categoría Marketing (`$43,75 COP`)**, pasando por el **Compliance Gate** de Ley 2300 y RNE.
4. **Calculadora Previa de ROI en UI del Salón:** Antes de confirmar el disparo de una campaña WhatsApp Marketing a $N$ destinatarios filtrados, la interfaz muestra en tiempo real:
   - Destinatarios elegibles tras filtrar `opt_in`, RNE y `frequency_cap`.
   - **Costo estimado Meta + IA:** $N \times \$43,75\text{ COP}$ (ej. `300 envíos = $13.125 COP`) + `$0,52 COP × N` si usa micro-personalización (`$156 COP`).
   - **Punto de equilibrio de campaña:** *"Necesitas solo **1 cita de $50.000 COP** para obtener ROI positivo (>3,5×)"*.

---

## 4. Arquitectura de Datos Analíticos (Medallion + Capa Semántica Unificada)

### 4.1 Estrategia Pragmática: MVP (PostgreSQL + dbt + DuckDB) vs. Escala (Lakehouse Delta/Iceberg + Power BI)

En estricto cumplimiento de `skill-modern-data-bi` (`DEEP_ENGINEERING_GUIDE.md`), la Regla 17 del Brief (*no duplicar bases sin justificación* ni introducir infraestructura desproporcionada al volumen inicial) y `D04` (`FORCE RLS`), se define una arquitectura evolutiva sin reescritura de lógica de negocio:

| Capa / Componente | Fase 1 — MVP Integral (1 a ~500 Salones) | Fase 2–3 — Escala y Enterprise (500 a 10.000+ Salones) |
|---|---|---|
| **Capa Bronze (Raw Inmutable *Append-Only*)** | Tablas `bronze_*` en esquema dedicado dentro de **PostgreSQL Flexible Server** (o Read Replica) alimentadas por el **Transactional Outbox**, eventos de webhooks (`wompi`, `meta_wa`) y trazas LiteLLM/Langfuse. Cero `UPDATE`/`DELETE`. | Exportación continua (CDC / Outbox Relay) hacia **Azure Data Lake Storage Gen2 (ADLS Gen2)** en formato **Apache Iceberg / Delta Lake** particionado por `(year, month, tenant_bucket)`. |
| **Capa Silver (Limpia y Conformada)** | Modelos SQL incrementales en **dbt Core (`dbt-postgres`)** con *lookback window* de 3 días para capturar reembolsos/ajustes tardíos (`DEEP_ENGINEERING_GUIDE.md` §1): deduplicación, estandarización de zona horaria `America/Bogota`, SCD Tipo 2 para tarifas/comisiones históricas y separación fiscal estricta (**Servicio vs. Retail vs. Propina vs. Pasivo Diferido**). | Mismos modelos **dbt** ejecutando sobre **DuckDB / Spark Serverless** leyendo Silver en Delta/Iceberg, manteniendo exactamente los mismos contratos de pruebas. |
| **Capa Gold (Modelo Estrella Kimball)** | Esquema `analytics_gold` en PostgreSQL (tablas incrementales / vistas materializadas por partición) protegido por **`FORCE ROW LEVEL SECURITY` (`tenant_id`)**:<br>• **Hechos:** `fct_appointment_lines`, `fct_visit_headers`, `fct_financial_recognized`, `fct_payments_cashflow`, `fct_ai_usage_events`, `fct_crm_communications`.<br>• **Dimensiones:** `dim_tenant`, `dim_branch`, `dim_client_360`, `dim_service_vertical`, `dim_professional`, `dim_resource`, `dim_date_co` (incluye calendario oficial de festivos Colombia). | Tablas Gold en **ADLS Gen2 (Delta/Iceberg + Parquet)** servidas vía **DuckDB** (consultas vectorizadas SIMD de milisegundos para cohortes/ML) y **Power BI** (DirectLake / Import con RLS para cadenas multisucursal Enterprise). |
| **Motor de ML y Cohortes Ligeras** | **DuckDB embebido** en worker CPU de AKS leyendo snapshots Parquet cifrados por tenant (cuando el volumen supera el óptimo de PostgreSQL OLTP) para cálculo de cohortes $M_0..M_{12}$, reglas RFM y entrenamiento LightGBM (`U8`). | Pipeline programado dbt + DuckDB/LightGBM por vertical (entrenamiento sobre características numéricas sin PII cruda). |

### 4.2 Diagrama de Arquitectura Analítica y Capa Semántica Única

```mermaid
flowchart LR
    subgraph OLTP["Capa 1 y 5: Operación Transaccional (PostgreSQL RLS + Outbox)"]
        APP["BEAUTY CORE / Reservas / Pagos Wompi / WhatsApp / Ledger IA"]
        OUT["Transactional Outbox + Webhooks + Telemetria LiteLLM"]
    end

    subgraph MEDALLION["Pipeline de Datos como Código (dbt + DuckDB)"]
        direction TB
        BRZ["BRONZE (Inmutable Append-Only)<br/>Eventos Outbox, Webhooks Pagos/WA, Snapshots Diarios<br/>(MVP: PostgreSQL bronze_* -> Escala: ADLS Delta/Iceberg)"]
        SLV["SILVER (Cleaned & Conformed)<br/>Dedup, TZ America/Bogota, SCD2 Comisiones/Precios,<br/>Separacion Servicio / Retail / Propina / Anticipo"]
        GLD["GOLD (Modelo Estrella Kimball con FORCE RLS)<br/>fct_visit_headers, fct_appointment_lines, fct_financial_recognized,<br/>fct_ai_usage_events, dim_client_360, dim_date_co"]
        BRZ -->|"dbt incremental + tests"| SLV
        SLV -->|"dbt merge (3d lookback) + Balance Check"| GLD
    end

    subgraph SEMANTIC["CAPA SEMANTICA UNICA (Metrics as Code — Cero Text-to-SQL)"]
        CAT["Registro Oficial de KPIs Certificados<br/>(SQL / MetricFlow / Modelos Pydantic Tipados)<br/>Inyeccion obligatoria de tenant_id & branch_ids desde JWT"]
        GUARD["Verificador Numerico & Guardrail RLS<br/>(|Gold - Bronze| < 0.01 COP | 0% tolerancia AI)"]
    end

    subgraph CONSUMERS["Consumidores Simultáneos (Misma Verdad Matemática)"]
        ADM["Panel Administrador<br/>(KPIs Negocio/Sucursal/Vertical)"]
        SUP["Panel Superadministrador<br/>(MRR, Churn, COGS IA/WA — Cero PII Clientes)"]
        AIDIR["AI Business Director (LangGraph)<br/>Tools API Tipadas (U5/U6) + Reporte Semanal"]
        PBI["Power BI Enterprise (Fase 2-3)<br/>Cadenas Multisucursal con RLS"]
    end

    APP --> OUT
    OUT --> BRZ
    GLD --> CAT
    GLD -.->|"Export Parquet cifrado"| DUCK["DuckDB + LightGBM Worker (RFM / Cohortes)"]
    DUCK --> GLD
    CAT --> GUARD
    GUARD --> ADM
    GUARD --> SUP
    GUARD --> AIDIR
    CAT -.->|"Medidas DAX alineadas"| PBI
```

### 4.3 Capa Semántica Determinística ("Single Source of Truth")

Regla no negociable (`D02` §2.6, `D04` VETO-14 y `skill-modern-data-bi` §4): **Ningún componente de BI ni agente IA escribe SQL libre ni redefine fórmulas de negocio.** Todos los KPIs viven versionados en un único manifiesto semántico (`semantic_catalog/`) compilado a vistas SQL certificadas (y medidas DAX homólogas en Fase 2 Power BI).

#### Catálogo Formal de Métricas Certificadas (Fórmulas Exactas SQL/DAX)

> **Convención contable obligatoria:** Toda cifra financiera en Colombia se almacena en **COP enteros** (`BIGINT` o `NUMERIC(14,2)`) y diferencia explícitamente **Flujo de Caja (Recaudo)** de **Ingreso Operativo Devengado**.

| # | KPI Oficial | Dueño de Definición | Fórmula Matemática / Lógica SQL & DAX Certificada | Trampa / Error Evitado |
|---|---|---|---|---|
| **K1** | **Ingreso Neto Operativo Devengado (`net_operating_revenue_cop`)** | Finanzas + BI | $$\sum_{\text{líneas } \in \text{COMPLETED}} (\text{precio\_bruto} - \text{descuento} - \text{iva\_cop})$$ Incluye únicamente **servicios completados** y **retail entregado**, más **redenciones** de Gift Cards/paquetes/membresías. **Excluye:** anticipos de citas futuras, venta inicial de Gift Cards/membresías sin consumir y **propinas**. | Evita inflar ingresos al vender bonos o cobrar anticipos de diciembre para citas de enero, y evita pagar comisiones sobre IVA o propinas. |
| **K2** | **Flujo de Caja Recaudado (`gross_cash_collected_cop`)** | Finanzas + BI | $$\sum_{\text{tx } \in \text{APPROVED}} \text{monto\_pagado\_cop} - \sum \text{reembolsos\_cop}$$ Desglosado por medio (`QR Bre-B`, `Nequi/PSE`, `Tarjeta`, `Efectivo`) y conciliado contra webhook Wompi. | Permite al dueño cuadrar caja diaria real sin confundirla con ingresos devengados o utilidad. |
| **K3** | **Ticket Promedio Real por Visita (`avg_ticket_visit_cop`)** | CRM + Operaciones | $$\frac{\text{Ingreso Neto Operativo (Servicios + Retail en citas)}}{\text{COUNT(DISTINCT visit\_id con estado COMPLETED)}}$$ *(DAX: `DIVIDE([Net_Visit_Revenue], DISTINCTCOUNT(fct_appointment_lines[visit_id]))`)* | **Crítico en multivertical:** si una clienta hace uñas + cejas + pestañas en 1 visita (`visit_id` único), el denominador es **1 visita**, no 3 filas de servicio! |
| **K4** | **Tasa de Ocupación Efectiva (`effective_occupancy_rate`)** | Operaciones | $$\frac{\sum \text{minutos\_productivos\_silla\_o\_profesional}}{\sum \text{minutos\_disponibles\_programados} - \sum \text{minutos\_bloqueo\_autorizado}}$$ Calculada sobre **slots reales ocupados** (en servicios simultáneos de un mismo profesional con *gap/processing time* de tintes, el tiempo del profesional cuenta 1× para no superar 100%, mientras la estación/silla cuenta según ocupación física de estación). | Evita ocupaciones imposibles del `140%` en coloración con tiempos de pose o citas combinadas paralelas. |
| **K5** | **Tasa de Re-reserva a 30d / 60d (`rebooking_rate_Nd`)** | CRM + Crecimiento | $$\frac{\text{Clientes únicas con visita COMPLETED en } M_0 \text{ que completan o agendan visita en } [t_0+1, t_0+N]}{\text{Total clientes únicas con visita COMPLETED en } M_0}$$ Complementada por **Re-reserva dentro de ciclo vertical** ($t_{\text{siguiente}} \le 1.25 \times C_v$). | Evita sesgar retención de Hair (ciclo 45–75d) al medirlo solo con ventana fija de 30d. |
| **K6** | **Tasa de *No-Show* y Pérdida Evitable (`no_show_rate`, `no_show_loss_cop`)** | Operaciones + CRM | $$\text{NoShowRate} = \frac{\text{COUNT(citas NO\_SHOW)}}{\text{COUNT(citas COMPLETED + NO\_SHOW + LATE\_CANCEL\_<2H)}}$$ $$\text{NoShowLossCOP} = \sum_{\text{NO\_SHOW}} (\text{valor\_servicio\_cop} - \text{anticipo\_retenido\_cop})$$ | Visibiliza el ROI directo de BEAUTY INTELLIGENCE frente al estándar colombiano (`15%–25%` $\rightarrow$ `<8%`). |
| **K7** | **Conversión *Visual-to-Booking* de IA (`ai_v2b_conversion_rate`)** | IA + CRM | $$\frac{\text{Sesiones con render IA (U1/U2) que terminan en cita CONFIRMED/COMPLETED en }\le 7\text{ días}}{\text{Total sesiones únicas con interacción AI Visual Designer}}$$ Se mide también **Ticket Lift IA:** $\text{Ticket}_{\text{con IA}} - \text{Ticket}_{\text{sin IA}}$. | Demuestra al dueño del salón cuánto dinero real le produjo el módulo de IA visual frente al costo de créditos. |
| **K8** | **Margen de Contribución por Vertical (`vertical_margin_cop`, `vertical_margin_pct`)** | Finanzas + Operaciones | $$\text{Ingreso Neto}_v - \text{Costo Insumos}_v - \text{Comisión Profesional}_v - \text{Fee Pasarela}_v$$ *(Donde `Fee Pasarela` incluye `1% + IVA` en QR Bre-B o `2,65% + $700 + IVA` en tarjetas/PSE).* | Revela si Nail Art o Balayage realmente dejan utilidad tras el alza del SMMLV 2026 y descuentos de tintes/acrílicos. |
| **K9** | **LTV Neto del Cliente (`client_net_ltv_cop`)** | CRM + Finanzas | Suma histórica (o ventana móvil 12M) del **Margen de Contribución** o **Ingreso Neto** atribuido al `client_id` dentro del `tenant_id`, diferenciando `LTV_Revenue` de `LTV_Gross_Margin` (para análisis de CAC del salón). | Evita sobreestimar el valor de clientes cazadores de promociones con bajo margen. |
| **K10** | **Retención de Cohortes ($M_0 \dots M_{12}$)** | CRM + BI | Para cada cohorte mensual de **primera visita completada** ($M_0$), porcentaje de clientes únicas de esa cohorte que regresan en el mes $M_k$ ($k \in \{1..12\}$). | Mide si los cambios operativos o campañas del salón realmente retienen a las clientas nuevas más allá del mes 2. |
| **K11** | **KPIs SaaS Superadministrador (Plano de Control)** | Finanzas SaaS + BI | `MRR_COP`, `ARR_COP`, `NRR_%`, `Logo_Churn_%`, `ARPU_COP`, `AI_WA_COGS_per_Tenant_COP`, `Gross_Margin_SaaS_%`, `Feature_Adoption_Verticals`. **Regla estricta (`VETO-10`):** opera sobre tabla de facturación SaaS y telemetría agregada; **jamás accede a PII de clientas finales**. | Aíslamiento total de plano de control vs. datos operativos de tenants. |

### 4.4 Integración con `AI Business Director` y Contratos de Datos en `verificar.py`

1. **Herramientas tipadas del `AI Business Director` (`U5` / `U6`):** El orquestador LangGraph expone herramientas determinísticas de solo lectura (`get_kpi_summary`, `get_vertical_margin_breakdown`, `get_occupancy_valleys`, `get_crm_risk_cohorts`, `get_ai_roi_report`). El backend inyecta `tenant_id` y `branch_ids` desde el JWT firmado (`VETO-14`). Un **nodo verificador numérico** valida con tolerancia **`0,00%`** que cada cifra en la narrativa generada exista exactamente en el JSON de la Capa Semántica.
2. **Contratos de Integridad Analítica en `verificar.py` (obligatorios para certificar Gold):**
   - **Reconciliación Contable (Balance Check):**
     $$\left|\sum \text{analytics\_gold.fct\_financial\_recognized.net\_operating\_revenue\_cop} - \sum \text{bronze\_raw.recognized\_events.net\_amount\_cop}\right| < 0.01\text{ COP}$$
   - **No-duplicación en Citas Combinadas:** Prueba unitaria sobre una visita de 3 servicios paralelos/secuenciales verificando que `COUNT(DISTINCT visit_id) = 1`, suma de ingresos = suma de las 3 líneas y ocupación de silla/profesional respeta rangos reales (`<= 100%`).
   - **Unicidad y No-Nulos (`dbt test`):** `unique` + `not_null` en todas las llaves subrogadas (`*_sk`), `tenant_id` y `client_id`.
   - **Aislamiento RLS en `analytics_gold`:** Suite automatizada verificando que consultar vistas Gold con `app.tenant_id = A` devuelve `0` filas de B, y que `AI Business Director` no tiene acceso a tablas `bronze`/`silver` ni SQL dinámico.
   - **Frescura (Freshness SLA):** Vistas operativas del día (`ocupación`, `caja`, `citas`) con latencia `<= 5–15 min`; modelos de cohortes/RFM nocturnos con SLA `<= 24 h`.

---

## 5. Cumplimiento Normativo CRM (Ley 1581 / Ley 2300 / RNE / Meta / Ley 1480)

Toda automatización CRM y analítica opera bajo los candados jurídicos definidos en `D03` y `D04`:

### 5.1 El `Compliance Gate` Obligatorio (Motor de Despacho Comercial)

Ninguna campaña de WhatsApp Marketing (`$43,75 COP`), Email promocional o SMS puede ejecutarse sin superar **6 compuertas secuenciales determinísticas** (`VETO-07` / `LEG-07`):

1. **Consentimiento Explícito Separado (`marketing_{channel}_opt_in = true`):** Nunca premarcado; prohibido atarlo al momento de reservar o pagar (Ley 2300 Art. 5 Par. 2).
2. **Cruce con Registro de Números Excluidos (RNE — CRC):** Verificación vigente contra la lista RNE de la CRC antes del despacho (`DEC-SEG-06`: mientras no exista integración operativa automatizada al RNE, el módulo de campañas promocionales masivas permanece deshabilitado).
3. **Ventana Horaria Colombia (`America/Bogota`) + Calendario de Festivos Ley Emiliani:**
   - Lunes a Viernes: **07:00 – 19:00**
   - Sábados: **08:00 – 15:00**
   - Domingos y Festivos oficiales de Colombia: **BLOQUEO DURO (`0` envíos comerciales)**. Los mensajes programados fuera de ventana se reencolan automáticamente al siguiente minuto hábil permitido.
4. **Control de Frecuencia Dual (Ley 2300 + Meta `131049`):**
   - Máximo **1 contacto comercial por día** y **1 único canal dentro de la misma semana** tras contacto directo (Ley 2300).
   - Regla adicional de negocio para rentabilidad: máximo **2–4 campañas Marketing/mes** por cliente; ante código Meta **`131049`** (*Per-User Marketing Limit*), supresión automática mínima de **48 horas** sin reintento inmediato.
5. **Opt-Out en 1 Paso (`STOP` / `BAJA`):** Toda plantilla Marketing incluye botón rápido **"No recibir promos"** que marca `marketing_whatsapp_opt_in = false` en `< 1 segundo` (máximo legal `< 1 minuto`) y registra evento inmutable en `audit_events`.
6. **Aislamiento Estricto Transaccional vs. Promocional:** Las plantillas **Utility** (`$2,80 COP` — confirmaciones, recordatorios 24h/2h, cancelaciones) pasan por validación estática prohibiendo lenguaje promocional, cupones o *upsell* (evita violar Ley 2300 en domingos/noches y evita reclasificación de tarifa Meta a `$43,75 COP` vía `message_template_category_update`).

### 5.2 Derechos ARCO, Anonimización y Tensión de Retención Biométrica (`D02` vs. `D04`)

- **Bandeja ARCO en el Perfil 360° (`LEG-04` / `LEG-05`):**
  - Contadores de días hábiles de Colombia: **10 días hábiles** para consultas (alerta día 7) y **15 días hábiles** para reclamos de corrección/supresión (alerta día 11).
  - Mientras haya un reclamo abierto, el perfil exhibe el badge obligatorio **"RECLAMO EN TRÁMITE"** (Art. 18 lit. f Ley 1581).
  - Ante solicitud de supresión, la función controlada `beauty_anonymizer` borra fotos, revoca tokens y anonimiza PII en `clients` reemplazándola por hash irreversible, manteniendo intactos los montos agregados en `fct_financial_recognized` para preservar la reconciliación contable/tributaria (`LEG-05`).
- **Resolución de contradicción `D02` vs. `D04` sobre retención de renders IA en historial:**
  - `D02` (§5.1) menciona hasta `90 días` bajo Consentimiento Nivel 2; `D04` (`DEC-SEG-07` y §5.1) fija `24 horas` por defecto y máximo `72 horas` (o galería privada cifrada opt-in) para `beauty-private-tryon`.
  - **Posición de Datos/CRM:** Adoptar el criterio más estricto de `D04` para **fotos crudas/selfies** (**borrado irreversible en ≤ 24 h**, extendido a ≤ 72 h solo si existe cita confirmada pendiente de validación por el profesional) y almacenar en el Perfil 360° permanente únicamente **metadata estructurada no biométrica** (`{"style": "almond_french", "color_hex": "#9E1B32", "service_id": "..."}`) que permite personalizar futuras visitas y alimentar el motor de recomendaciones con **riesgo biométrico cero**.

---

## 6. Alcance MVP vs. Fase 2 y Protocolo de Debate Crítico

### 6.1 Debate Crítico (Protocolo Sección 16 del Brief — Cero Complacencia)

En ejercicio del rol de **Director de CRM, Crecimiento y Analítica**, cuestiono formalmente cinco prácticas frecuentes en SaaS de belleza que destruyen la rentabilidad o la confiabilidad numérica:

1. **Cuestionamiento #1 — Contra el "Blast Marketing" por WhatsApp sin segmentación:**
   - *Riesgo:* Permitir a los salones subir un Excel o seleccionar "todos mis clientes" y disparar 2.000 mensajes promocionales de una vez. A `$43,75 COP/msg`, cuesta `$87.500 COP` por envío, dispara errores `131049`, hunde el *Quality Rating* de Meta y genera reportes de spam o quejas ante la SIC por Ley 2300/RNE.
   - *Propuesta superior:* Prohibir envíos masivos no segmentados; restringir campañas a audiencias RFM/ciclo con proyección previa de ROI en UI y cumplimiento estricto del `Compliance Gate` (y en MVP, si el conector RNE de la CRC no está en producción según `DEC-SEG-06`, bloquear campañas masivas salientes dejando activos únicamente flujos transaccionales, recordatorios de ciclo dentro de atención reactiva/opt-in validado y *Click-to-WhatsApp Ads*).
2. **Cuestionamiento #2 — Contra mezclar "Caja Bruta" con "Ingreso Devengado" y "Propinas" en BI:**
   - *Riesgo:* Muchos softwares locales muestran en el tablero principal todo dinero recibido en el día como "Ventas". Si una clienta compra una Gift Card de `$200.000`, paga `$50.000` de anticipo para el próximo mes y deja `$20.000` de propina, el tablero reporta `$270.000` de venta del día — distorsionando márgenes, comisiones e impuestos.
   - *Propuesta superior:* Separación contable estricta desde la capa Silver (`K1` Ingreso Neto Devengado vs. `K2` Flujo de Caja vs. `Pasivo Diferido` vs. `Propinas`).
3. **Cuestionamiento #3 — Contra un "Programa de Puntos Genéricos" en el MVP:**
   - *Riesgo:* Construir en el MVP un motor complejo de gamificación tipo *"acumula 1 punto por cada $1.000 COP y canjea niveles bronce/plata/oro"* consume 3–4 semanas de ingeniería, confunde contablemente el pasivo de puntos por expirar y tiene bajísima recordación en salones colombianos frente a beneficios tangibles.
   - *Propuesta superior:* En MVP priorizar **Wallet de Saldo a Favor (para reprogramaciones y referidos trazables)** + **Paquetes de Sesiones simples** + **Recordatorios de ciclo biológico**. Dejar **Membresías recurrentes** (con cobro automático/Bre-B y reconocimiento diferido) y **Gift Cards** para el cierre de MVP o arranque rápido de Ola 2 según prioridad de Barber/Nail Bar.
4. **Cuestionamiento #4 — Contra habilitar `AI Business Director` mediante Text-to-SQL libre:**
   - *Riesgo:* Como ratificamos con `D02` (§8.1) y `D04` (`VETO-14`), permitir que el LLM genere SQL ad-hoc garantiza errores de agregación en citas combinadas y riesgo de fuga cross-tenant.
   - *Propuesta superior:* **Capa Semántica Única (`semantic_catalog`)** con endpoints determinísticos compartidos entre tableros web y `AI Business Director`.
5. **Cuestionamiento #5 — Contra levantar un Lakehouse Distribuido (Spark/Databricks/Snowflake) en Día 1:**
   - *Riesgo:* Añadir infraestructura de Big Data para los primeros 50–300 salones eleva el costo fijo cloud innecesariamente y duplica pipelines de sincronización.
   - *Propuesta superior:* **dbt Core + PostgreSQL (`analytics_gold` con RLS) + DuckDB/Parquet** en MVP, preservando el diseño Medallion en esquemas/modelos para migrar sin fricción a **ADLS Gen2 + Delta/Iceberg + Power BI** al superar ~500 salones o cuentas Enterprise.

### 6.2 Matriz de Alcance: MVP Integral vs. Fase 2 vs. Fase 3

| Capacidad CRM / Crecimiento / Analítica | MVP Integral (Lanzamiento Beachhead) | Fase 2 (Escalamiento — Ola 2 Barber/Hair) | Fase 3 (Cadenas Enterprise & LATAM) |
|---|---|---|---|
| **Perfil 360° Multivertical & Multisucursal** | Consolidación por `(tenant_id, phone_e164)` entre sedes del mismo tenant; fichas estructuradas para **Nail, Brow, Lash** (y base extensible para Hair/Barber/Skin no-clínico); *No-Show Score*; consentimientos `LEG-02`; bandeja ARCO `LEG-04`. | Ficha avanzada **Hair Studio** (fórmulas de tintes/oxidantes por visita) y **Skin Studio** (ficha cosmética no clínica + filtro DLP completo). | Perfil cross-franquicia bajo consentimiento de grupo empresarial (`organization_group_id`) + portabilidad automatizada. |
| **Segmentación RFM + Ciclo Biológico** | Reglas determinísticas por ciclo de vertical (`Nail 18d`, `Lash 18d`, `Brow 25d`, etc.) + 7 segmentos RFM + detección automática de *No-Show* reincidente. | **Motor ML LightGBM + Supervivencia (Weibull/Cox)** en AKS CPU (`U8`: `$0,52 COP` con micro-copy) al superar 5.000 historiales/vertical. | Propensión a *upsell* multi-vertical en tiempo real y atribución multi-toque (*IG Reel → Click-to-WA → IA → Reserva*). |
| **Fidelización y Monetización del Salón** | **Wallet de saldo a favor** (cancelaciones/anticipos); **Referidos trazables antifraude** (`COMPLETED`); **Paquetes básicos de sesiones** (saldo decremental). | **Membresías recurrentes** (Barber/Nail Club con renovación Wompi COF y link Bre-B/PSE + ingreso diferido); **Gift Cards digitales**; **Yield Management de horas valle** + **Win-Back automatizado** *(habilitado tras integrar RNE CRC — `DEC-SEG-06`)*. | Clubes VIP multi-sede con liquidación compensada entre sucursales de distinta razón social/franquicia. |
| **Compliance Gate (Ley 2300 / RNE / Meta)** | Horarios/festivos Colombia, opt-out `"STOP"`, separación estricta *Utility vs. Service*, bloqueo promocional en plantillas transaccionales. | Integración automatizada **RNE (CRC)** + manejo automático de error Meta `131049` para habilitar campañas Marketing masivas. | Reglas de privacidad y contacto por país (México PROFECO/REPEP, Chile SERNAC, Perú Indecopi). |
| **Arquitectura Analítica y BI** | **dbt Core + PostgreSQL (`analytics_gold` RLS)** + **DuckDB** para cohortes; Catálogo de 11 KPIs certificados en Capa Semántica; Tableros Admin + Superadmin + **`AI Business Director v1`**; pruebas contables en `verificar.py`. | Exportación incremental a **ADLS Gen2 (Delta Lake / Iceberg)**; conectores **Power BI** con RLS para cadenas multisucursal; reporte ejecutivo semanal automatizado (`U6`). | Benchmarks sectoriales anónimos por ciudad/vertical ($k$-anonimato $\ge 20$ salones) como valor agregado SaaS premium. |

---

## 7. Matriz de Riesgos de CRM, Crecimiento y Datos

| ID | Riesgo | Prob. | Impacto | Mitigación Determinística | Dueño |
|---|---|---|---|---|---|
| **R-DAT-01** | **Discrepancia de cifras ("Doble Verdad")** entre caja, dashboard Admin, Power BI y `AI Business Director`. | Alta | Crítico | Capa Semántica única (`semantic_catalog`), prohibición de text-to-SQL y test bloqueante de reconciliación $\|\sum \text{Gold} - \sum \text{Bronze}\| < 0.01\text{ COP}$ en `verificar.py`. | Data/BI + Arquitectura |
| **R-DAT-02** | **Sanción SIC / CRC o bloqueo Meta WABA** por campañas WhatsApp Marketing sin filtro RNE, fuera de horario Ley 2300 o con error `131049`. | Media | Crítico | `Compliance Gate` bloqueante, prohibición de campañas masivas si RNE no está integrado (`DEC-SEG-06`) y separación estricta de plantillas Utility sin contenido comercial. | Data/CRM + Seguridad + Integraciones |
| **R-DAT-03** | **Fuga cross-tenant en perfiles 360° o vistas materializadas `analytics_gold`**. | Baja | Crítico | `FORCE ROW LEVEL SECURITY` en todas las tablas y vistas Gold, `SET LOCAL` en PgBouncer, cero tablas globales de clientes y tests automatizados en CI (`SEC-MVP-03`). | Seguridad + Data/BI + Arquitectura |
| **R-DAT-04** | **Contaminación de métricas e inflación de ingresos** por venta de Gift Cards/membresías sin diferir o propinas mezcladas. | Alta | Alto | Ledger financiero en Silver separando explícitamente `net_operating_revenue_cop` (devengado), `gross_cash_collected_cop`, `deferred_liability_cop` y `tips_cop`. | Data/BI + Finanzas |
| **R-DAT-05** | **Fraude en referidos o sobre-redención concurrente de paquetes/Gift Cards**. | Media | Medio | Abono de referido únicamente tras `appointment.completed` + pago conciliado; bloqueo `phone_e164`/`device`; transacciones ACID con verificación de saldo $\ge 0$. | CRM + Operaciones + Arquitectura |
| **R-DAT-06** | **Almacenamiento indebido de datos clínicos o biometría permanente** en el Perfil 360°. | Media | Crítico | Ficha cosmética cerrada en Skin Studio con DLP (`VETO-06`); almacenamiento de solo metadata no biométrica en Perfil 360° tras borrado TTL 24–72 h de fotos crudas. | Seguridad + Data/BI + IA |

---

## 8. Decisiones Pendientes para Aprobación del Gerente y Comité

1. **`DEC-CRM-01` (Campañas Marketing Masivas en MVP vs. Integración RNE CRC):** En alineación con `DEC-SEG-06`, ¿aprueba el Gerente **deshabilitar los envíos masivos promocionales (horas valle / Win-Back masivo)** en el MVP hasta completar la integración técnica verificable con el **RNE de la CRC**, manteniendo en el MVP el motor de **recordatorios transaccionales Utility**, **atención/re-reserva reactiva dentro de ventana Service 24 h** y **captación vía Click-to-WhatsApp Ads (72 h gratis)**? *(Recomendación firme de Data/BI y Seguridad: SÍ).*
2. **`DEC-CRM-02` (Alcance de Fidelización en MVP — Membresías y Gift Cards vs. Fase 2):** ¿Se aprueba limitar el MVP de fidelización a **Wallet de saldo a favor + Referidos antifraude + Paquetes de sesiones simples**, dejando **Membresías recurrentes** (con cobro automático/Bre-B e ingreso diferido) y **Gift Cards digitales** para el arranque de **Ola 2 (Barber Studio + Hair Studio)**? *(Alternativa: incluir Membresías básicas en MVP si el piloto incluye barberías premium desde el mes 1).*
3. **`DEC-CRM-03` (Estandarización de Retención Biométrica entre `D02` y `D04`):** ¿Se ratifica guardar en el Perfil 360° permanente **únicamente metadata estructurada no biométrica** de los diseños IA aprobados (`style_id`, `color_hex_lab`), manteniendo la foto/render en `beauty-private-tryon` con **TTL 24 h (máx. 72 h con cita confirmada)** conforme a `DEC-SEG-07`?
4. **`DEC-CRM-04` (Separación Contable en Dashboard del Administrador):** ¿Se aprueba mostrar al dueño del salón dos tarjetas diferenciadas desde el Día 1 —**"Ingresos Operativos del Periodo (Servicios + Retail)"** y **"Recaudo Total en Caja (incl. Anticipos y Propinas)"**— para evitar errores en liquidación de comisiones y reportes contables?
5. **`DEC-CRM-05` (Stack Analítico MVP — Sin Infraestructura Big Data Prematura):** ¿Se aprueba ejecutar la arquitectura Medallion del MVP sobre **dbt Core + PostgreSQL (`analytics_gold` con `FORCE RLS`) + DuckDB/Parquet**, difiriendo el Lakehouse en **ADLS Gen2 (Delta Lake/Iceberg) + Power BI** a la Fase 2 (cuando se superen ~500 tenants o ingresen cadenas multisucursal)?
6. **`DEC-CRM-06` (Benchmarks Anónimos de Plataforma en Fase 3):** ¿Se aprueba incluir en el DPA de onboarding una cláusula facultativa transparente (con anonimización matemática estricta $k \ge 20$ salones por ciudad/vertical) para habilitar en Fase 3 comparativas sectoriales en el `AI Business Director` (ej. *"Tu tasa de re-reserva en Nail Studio en Chapinero está 8 pp por encima del promedio del sector"*)?

---
*Dictamen emitido por `Director_Data_BI` (Director de CRM, Crecimiento y Analítica de Datos) en modo Solo Lectura (Fase N0). Cero archivos creados o modificados en disco. Remitido al Coordinador para archivo en `02_Dictamenes/D08_CRM_Crecimiento_Analitica.md` y debate de Comité Directivo.*
