# DICTAMEN D09 — MODELO FINANCIERO SAAS, ECONOMÍA UNITARIA Y VIABILIDAD ECONÓMICA: BEAUTY INTELLIGENCE (COLOMBIA)

| Campo | Detalle |
|---|---|
| **Código de Dictamen** | `D09_Modelo_Financiero_SaaS` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Mercado Inicial / Moneda** | Colombia — Pesos Colombianos (`COP`) con conversión referencial a `USD` |
| **TRM Base Verificada** | **`$3.498,46 COP/USD`** *(Superfinanciera al 2026-11-29 `[VERIFICADO: D01]`)* · Stress `+15%`: `$4.023,23` · Stress `+25%`: `$4.373,08` |
| **Ancla Macroeconómica 2026** | **SMMLV 2026:** `$1.750.905` + Aux. `$249.095` = **`$2.000.000 COP`** (`~$3,04M` costo empresa) · **UVT 2026:** `$52.374 COP` `[VERIFICADO: D01/D04]` |
| **WACC Referencial (Descuento)** | **`12,0% E.A.`** (`0,9489%` mensual equivalente) `[ESTIMADO: referencia corporativa industrial/tech]` |
| **Rol Emisor** | Director Financiero y de Valor de Negocio (`Director_Financiero_Valor_Negocio`) — **Con Poder de Veto Financiero (Secc. 16)** |
| **Fuentes Auditadas** | `BRIEF_BEAUTY_INTELLIGENCE_v2.0.md`, `ESTADO_ACTUAL.md`, `D01`..`D08` (Modo Solo Lectura — Fase N0; `SPEC.md`/`verificar.py` aún `NO EXISTE`) |
| **Veredicto Financiero** | 🟡 **`VIABLE CONDICIONADO A VALIDACIÓN DE WTP Y DISCIPLINA FINOPS`** *(Prohibido fijar tarifas definitivas ni liberar cuotas abiertas de IA antes de cerrar estudio Van Westendorp/Gabor-Granger `n ≥ 200`, PoCs IA `$2.260 USD` y vetos de margen aquí emitidos)* |

---

## Resumen Ejecutivo del CFO

**BEAUTY INTELLIGENCE** opera en un mercado con dolor operativo agudo —el alza del **+23% en el SMMLV 2026** (`$2.000.000 COP` base) y tasas de *no-show* del **15%–25%** `[VERIFICADO: D01]`— pero con una **asimetría financiera estructural**: el **100% de los ingresos SaaS se recaudará en COP**, mientras que **~78%–85% del COGS variable técnico** (APIs de IA visual/LLM, Cloud Azure, Meta WhatsApp) está indexado en **USD**.

Al auditar los dictámenes previos (`D01`–`D08`) bajo la regla de cero complacencia, este CFO detectó que **trasladar sin ajuste los cupos de créditos IA sugeridos en `D02` (`350–450` y `1.800–2.200` créditos/mes) a los precios competitivos de `D01` (`$249k` y `$610k COP`) destruye el margen bruto SaaS hasta `61,7%–69,6%`**, incumpliendo el umbral mínimo de viabilidad (`>= 75%`). Rebalanceando la arquitectura comercial hacia el embudo **On-Device primero (`$1,75 COP` / `0` créditos) + cuotas calibradas de Render HD (`25 / 100 / 220 / 450+200` créditos)**, manteniendo **pagos BYO Gateway (Wompi/Bre-B)** y difiriendo **POS DIAN salones** a Add-on Fase 2 (`D03`), el negocio alcanza fundamentos SaaS sólidos:

* **ARPU Ponderado Steady-State:** **`$218.880 COP/mes`** (`US$62,56`) `[HIPÓTESIS]`, con **Margen Bruto Unitario de `78,3%`** (y **`78,9%`** consolidado en M24 incluyendo infraestructura fija cloud AKS).
* **Economía Unitaria:** **CAC ponderado `$658.250 COP`**, **LTV ponderado `$7.172.815 COP`**, **LTV:CAC `10,9×`** y **Payback de CAC en `3,8 meses`**.
* **Punto de Equilibrio y Necesidad de Capital (Escenario Base):** Break-Even EBITDA en el **Mes 16** con **`551` salones activos** y **`$116,2M COP` de MRR** (`US$33.215/mes`). El pico máximo de caja negativa ocurre en el **Mes 15 (`-$484,2M COP` / `-$138.404 USD`)**, lo que exige asegurar una **ronda inicial / capital de trabajo de `$580M COP` (`~$166.000 USD`, incluyendo 20% de colchón)** antes de iniciar construcción a escala.
* **Retorno a 3 Años (36 meses, WACC `12% E.A.`):** **VAN `+$975,5M COP` (`+$278.840 USD`)**, **TIR `100,3% E.A.`**, **Relación B/C `1,28`** y **Payback total del proyecto en el Mes 26**.

---

## 🔴 1. Auditoría Red-Team: Costos Ocultos y Riesgos Financieros No Contemplados Hoy

Un caso de negocio de "costo marginal cercano a cero" es falso para un SaaS de belleza en Colombia con IA visual y mensajería oficial. Antes de autorizar el despliegue (Piloto Bogotá/Medellín → Escala), deben presupuestarse explícitamente **8 costos ocultos**:

| # | Costo Oculto / Riesgo Financiero | Magnitud Estimada | Origen Técnico / Legal | Impacto si No se Presupuesta |
|---|---|---|---|---|
| **1** | **Programa de 4 PoCs Visuales IA + Panel Ciego Colombia** | **`$7.906.520 COP`** (`$2.260 USD`) `[ESTIMADO: D02]` | 12 profesionales reales + APIs BFL/Vertex/Modal 4 semanas (`D02` §6.2). | Se contrata stack visual equivocado o se quiebra la promesa comercial en uñas/cejas/cabello. |
| **2** | **Asesoría Jurídica Especializada + EIP SIC (Circular 002/2024)** | **`$12.000.000 COP`** único + **`$800k/mes`** soporte `[ESTIMADO: D04]` | DPA Art. 2.2.2.25.5.2, EIP biométrica SIC, cláusulas Ley 1480 retracto y exclusión HCE Skin Studio (`D04 DEC-SEG-01`). | Exposición a sanciones SIC hasta **2.000 SMLMV (`$3.501,8M COP`)** o bloqueo de piloto. |
| **3** | **Laboratorio Físico de Dispositivos Android/iOS Colombia** | **`$3.500.000 COP`** CAPEX `[ESTIMADO: D07]` | 3 equipos reales (Samsung A-series 4GB RAM, Redmi 4G, iPhone) para probar WebViews de IG/TikTok (`D07 DEC-UX-05`). | Caída silenciosa de cámara/WebGPU y fuga de clientes en el primer clic desde Instagram. |
| **4** | **Fricción Cambiaria, 4×1000 y Retención/IVA Servicios Digitales USD** | **`+5,0%` sobre todo COGS en USD** `[ESTIMADO]` | Spread de tarjeta corporativa al pagar BFL/OpenAI/Anthropic/Modal/Azure + GMF (`4×1000`) + eventual retención de IVA por servicios digitales del exterior. | Subestima en `~5%–8%` el COGS real de IA y Cloud en el P&L colombiano. |
| **5** | **Mano de Obra Oculta de *Onboarding White-Glove* y Soporte *Coexistence*** | **`$90k–$250k COP/salón`** (incluido en CAC) + CS fijo `[ESTIMADO]` | Cargar catálogos, calibrar HEX de esmaltes/tintes, asistir verificación RUT en Meta Business y atender alertas de reconexión Coexistence cada 7–14 días (`D03`). | El dueño abandona en el Mes 1 ("no tuve tiempo de configurarlo"), disparando el churn >10%. |
| **6** | **Acantilado del IdP al Superar 50.000 MAUs (`Entra External ID`)** | **`~$700k–$1,1M COP/mes`** desde M17–M18 `[ESTIMADO: D04]` | 50.000 MAUs gratis cubren ~400 salones con ~125 clientas únicas/mes (`D04` §4.3); al cruzar 50k MAUs aplica tarifa por MAU o cómputo HA de **Keycloak en AKS** (`$200–$300 USD/mes`). | Salto abrupto de OpEx/COGS en el mes 18 si no se provisiona migración a Keycloak. |
| **7** | **Descuentos Promocionales de Piloto Fundadores (M1–M2)** | **50% de ingreso sacrificado en M1–M2** `[HIPÓTESIS: D01]` | `D01` §7.2 propone 3 meses al 50% para fundadores piloto; aquí acotamos 50% a M1–M2 en los primeros 16 salones. | Infla el MRR inicial de papel frente al flujo de caja real en los primeros 60–90 días. |
| **8** | **Falta de Tarjeta Empresarial en Salones para Cobro Meta / SaaS** | Riesgo de morosidad o fricción de alta `[VERIFICADO: D01]` | Solo **2,3%** usa tarjeta de crédito como medio principal en CO (`D01`). Meta exige tarjeta válida en Embedded Signup (`D03`), y cobrar el SaaS solo por tarjeta falla. | Tasa de fallos de cobro involuntario (*involuntary churn*) superior al 4% mensual sin dunning por **Bre-B/PSE/Nequi**. |

---

## 🟡 2. Supuestos Críticos por Certificar con Dueños de Proceso antes de DDI / `SPEC.md`

En cumplimiento de las reglas de rigor financiero (**prohibido auto-certificar supuestos no medidos en campo**), las siguientes variables quedan marcadas como **`[PENDIENTE / POR CERTIFICAR]`** y condicionan el Gate de Construcción/Lanzamiento:

1. **Curva Empírica de Disposición a Pagar (WTP) en Colombia (`[HIPÓTESIS]`):** Nuestros precios (`$59,9k / $139,9k / $259,9k / $459,9k+`) deben validarse mediante **Van Westendorp + Gabor-Granger (`n ≥ 200`)** y **preventa real (`≥ 15` salones pagando `$50k` reembolsable)** en Bogotá y Medellín (`D01` §7.2). Umbral `GO`: OPP para estudio 4–12 prof. `>= $180.000 COP/mes`.
2. **Tasa Real de Consumo de Renders HD vs. On-Device (`[HIPÓTESIS]`):** Asumimos en Base que un salón consume en promedio el **75%** de su cuota mensual de créditos IA y que el caché de 3 niveles reduce **20%** el costo API (`D02` §4.1). Requiere validación en PoCs + 60 días de piloto.
3. **CAC Real de Pauta Meta Ads + Conversión Demo-a-Pago (`[HIPÓTESIS]`):** Asumimos MQL a `$35k–$45k COP` y cierre consultivo del `18%` (Boutique/Estudio). Debe certificarse con el *Smoke Test* (`$3–$5M COP` de pauta en Semanas 5–6).
4. **Churn Mensual Real por Segmento en Colombia (`[HIPÓTESIS]`):** Modelamos `7,5%` (Starter), `4,2%` (Boutique), `2,5%` (Estudio) y `1,5%` (Multisede). Se requiere medir retención real de cohorte $M_0..M_3$ en piloto (`D08` K10).
5. **Cotización Formal DIAN (Alanube vs. Matias API) y Aprobación MAM ZDR Azure (`[PENDIENTE]`):** Confirmar costo por sub-NIT en volumen (`~$16k–$21k COP/mes` asumido para Fase 2) y aprobación escrita de `ContentLogging: false` en Azure OpenAI (`D04 DEC-SEG-04`).
6. **Línea Base de Valor en Clientes Piloto (Gate G6):** Para demostrar ROI al salón dueño (`>= 2×` suscripción), el piloto debe medir `no_show_rate` inicial (`15%–25%` según `D01`) vs. post-implementación (`<= 6%` meta `D06`) y `ai_v2b_conversion_rate` (`D08` K7).

---

## 🚀 3. Arquitectura de Planes Comerciales y Empaquetado Multimódulo

> **Nota Tributaria Colombia:** Todos los precios en esta sección están expresados en **COP/mes antes de IVA** (y su equivalente referencial en USD a TRM `$3.498,46`). Al operar en Colombia bajo régimen común, la factura electrónica de BEAUTY INTELLIGENCE discriminará el IVA del 19% cuando aplique según la normativa vigente del servicio SaaS/computación en la nube. Descuento por pago anual anticipado: **15%** (2 meses gratis aprox., mejora caja inmediata).

### 3.1 Matriz de Planes Principales (Alineada a Benchmark `D01` y Guardrails `D02`/`D03`)

| Atributo del Plan | **1. Starter Solo** *(Self-Serve)* | **2. Boutique Pro** *(Beachhead 1A)* | **3. Estudio Crecimiento** *(Core ICP — Beachhead 1B)* | **4. Multisucursal / Cadena** *(Fase 2–3 / Escala)* |
|---|---|---|---|---|
| **Precio Mensual (COP / USD)** `[HIPÓTESIS]` | **`$59.900 COP`** (`US$17,12`) | **`$139.900 COP`** (`US$39,99`) | **`$259.900 COP`** (`US$74,29`) | **`$459.900 COP`** base 2 sedes (`US$131,46`) + **`$169.800`** sede extra *(Arquetipo 3 sedes: **`$629.700`** / `US$180,00`)* |
| **Precio Anual (-15% eq./mes)** | `$50.900 COP` | `$118.900 COP` | `$220.900 COP` | `$390.900 COP` base + `$144.300`/sede |
| **Segmento Objetivo** | Profesional independiente formal (`1` silla) | Estudio boutique (`2–4` prof.) | Salón mediano (`5–12` prof.) | Cadenas/franquicias (`2+` sedes, `20–50+` prof.) |
| **Sucursales y Profesionales** | `1` sede · `1` profesional | `1` sede · hasta `4` prof. | `1` sede · hasta `12` prof. *(amplía con add-on)* | `2` sedes + `20` prof. base *(`+1` sede / `+10` prof. por add-on)* |
| **Verticales Activas (`CAPA 2`)** | `1` vertical a elección *(Nail, Brow, Lash o Barber)* | Hasta **`2` verticales** *(ej. Nail + Brow/Lash)* | **Multivertical completo** *(todas las habilitadas)* | **Multivertical completo** + perfiles por sede |
| **Motor de Reservas (`D06`)** | Agenda simple + bloqueos + link web propio | Agenda combinada **paralelo/secuencial** + *processing time* + *Smart Slotting* + *Smart Waitlist* | Todo Boutique + **priorización de recursos compartidos** (lavacabezas/cabinas) + listas de espera multi-etapa | Todo Estudio + **rotación multi-sucursal de profesionales** + reglas corporativas |
| **Pagos Anticipos & Comisiones** | Llave Bre-B/Nequi manual asistida + Wompi BYO + caja básica | **Wompi BYO + QR Bre-B automático** + reglas condicionales anticipo + **3 esquemas comisiones Colombia** | Todo Boutique + **auditoría de descuentos insumos** + cierre diario multi-caja + Wallet/Paquetes sesiones | Todo Estudio + conciliación consolidada multi-sede + control franquiciados *(por `organization_group`)* |
| **WhatsApp Business (`D03`)** | Meta Cloud API (tarjeta salón o cupo ref. **`150` Utility/mes**); `1.000` Service gratis Meta. **Sin WA IA autónomo.** | Cloud API + **Coexistence** + cupo ref. **`500` Utility/mes** + **Bot WA IA (`U9`)** hasta `250` conv./mes | Cloud API + **Coexistence** + cupo ref. **`1.000` Utility/mes** + **Bot WA IA (`U9`)** hasta `700` conv./mes + `300` Service extra | Cloud API pura/Coexistence + **`2.000` Utility** base (`+800`/sede extra) + **Bot WA IA** `2.000+` conv./mes |
| **IA On-Device (`U1`) & ML (`U8`)** | **Ilimitado (`$0` créditos)** | **Ilimitado (`$0` créditos)** + Ciclo re-reserva | **Ilimitado (`$0` créditos)** + Ciclo RFM + Yield alerts | **Ilimitado (`$0` créditos)** + Scoring cross-sede |
| **Créditos IA Cloud (`U2/U6/U7`)** | **`25` créditos/mes** | **`100` créditos/mes** | **`220` créditos/mes** | **`450` créditos** base + **`200`/sede extra** *(650 en 3 sedes)* |
| **`AI Beauty Advisor` (`U4`) & `Business Director` (`U5/U6`)** | `Advisor` micro (`20` ses.) · Solo tablero KPI básico (sin Director IA semanal) | `Advisor` (`100` ses./mes) · `Director` KPI (`50` q/mes + `4` rep. sem.) | `Advisor` (`300` ses./mes) · `Director` completo (`120` q/mes + rep. sem.) | `Advisor` (`850+` ses./mes) · `Director` ejecutivo multi-sede + BI Gold/Power BI |
| **Posicionamiento vs. Benchmark (`D01`)** | Supera a Citalia (`$9,9k`) en pagos/IA; `14%` debajo de Fresha 1 prof. (`$69,8k`). | `32%` debajo de Bewe Growth (`$206,4k`); compite contra AgendaPro Premium (`$150k`) entregando **IA Visual + Bre-B + Coexistence**. | `10%` debajo de AgendaPro 5 prof+DIAN (`$290k`) y `32%` debajo de Booksy (`$384,8k`); justifica prima sobre WeiBook Ultra (`$136,4k`) vía **Visual-to-Booking + Agenda Paralela**. | Compite con AgendaPro Pro (`$510k+`) y Fresha 15 prof (`$784k+`) con CRM unificado cross-sede y AI Director. |

> **Equivalencia Canónica de Créditos IA (`D02`):** `0` créditos = Preview On-Device (`U1`), Recomendaciones ML (`U8`), consultas `fair-use` acotadas de Advisor/WA IA/Director KPI dentro del tope del plan. `1,0` crédito = 1 Render Visual HD (`U2`: Nail Art, Hair Color, Brow, Lash) o 1 Pieza Contenido Comercial HD (`U7`) o 1 Reporte Ejecutivo Semanal (`U6`, ya cubierto en planes Boutique+). `2,0` créditos = 1 Render Corte Complejo (`U3`, Fase 2). **Un render rechazado por ArcFace/QA hace `ROLLBACK` automático del crédito (`D02` §4.2).**

### 3.2 Política de Add-Ons y Expansión de NRR (*Net Revenue Retention*)

| Add-On / Expansión | Precio Sugerido (COP) | Costo Directo Estimado (COP) | Margen Bruto | Fase y Regla FinOps |
|---|---|---|---|---|
| **Sucursal Adicional** *(en Estudio Crecimiento)* | **`$139.900 COP/mes`** | `~$35.000 COP` | **~75%** | Incluye +10 prof., +180 créditos IA y +800 Utility ref. |
| **Profesional Adicional** *(sobre banda del plan)* | **`$19.900 COP/prof/mes`** | `~$2.500 COP` | **~87%** | Permite crecer 1–2 sillas sin salto traumático de plan. |
| **Pack Recarga IA — 100 Créditos** *(vigencia 60 días)* | **`$29.900 COP`** (`$299/cr`) | `$12.400–$15.400 COP` | **48%–58%** *(>75% con Qwen)* | **Corrige propuesta `D01` (150×`$29k`), vetada por riesgo FX.** |
| **Pack Recarga IA — 300 Créditos** *(vigencia 60 días)* | **`$79.900 COP`** (`$266/cr`) | `$37.200–$46.200 COP` | **42%–53%** *(>72% con Qwen)* | Auto-recarga opcional configurable por el dueño con tope COP. |
| **Pack Recarga IA — 1.000 Créditos** *(vigencia 90 días)* | **`$229.900 COP`** (`$230/cr`) | `$117.500–$154.000` *(cae a `$49k` con Qwen)* | **33%–49%** *(>78% en Ola 3)* | Orientado a cadenas / estudios de alto tráfico IG. |
| **Módulo POS & Facturación DIAN Colombia** *(por NIT)* | **`$49.900 COP/mes`** (≤500 docs) / **`$79.900`** (≤2k docs) | `~$21.000 COP/mes` (Alanube/Matias) | **~58%–65%** | **Fase 2 (M10+)** (`D03`). `44%` más barato que AgendaPro (`$90k`). |
| **Bolsa WhatsApp Marketing Prepago** *(opcional si no usa tarjeta en Meta)* | **`$34.900 COP`** (500 msgs = `$69,8/msg`) / **`$119.900`** (2.000 msgs) | `$21.865` (500×`$43,73`) + Wompi `~3%` | **~34%–36%** | **Fase 2 (post-RNE CRC, `D04 DEC-SEG-06`).** Por defecto el salón paga directo a Meta (`$43,73`). |
| **Silo BD Dedicado Enterprise + Power BI DirectLake** | **`+$350.000 COP/mes`** (sobre plan Multisede) | `~$140.000 COP` (PG Flexible dedicado) | **~60%** | **Fase 3** (`D05`/`D08`), para cadenas >15 sedes con exigencia de aislamiento físico. |

---

## 4. Estructura Completa de Costos (COGS por Arquetipo + Costos Fijos Cloud & OpEx)

### 4.1 COGS Variable Mensual por Arquetipo de Cliente (COP/mes — TRM `$3.498,46`)

Modelamos el escenario **conservador completo** (incluyendo `+5%` de fricción cambiaria/tributaria sobre USD, utilización del `75%` de créditos con `20%` de ahorro por caché `D02`, **y asumiendo que BEAUTY INTELLIGENCE absorbe la cuota de WA Utility/Service/OTP** para probar que el margen resiste aún sin passthrough; en el modelo BYO Meta Card de `D03`, el margen sube `+0,7` a `+1,7 pp` adicionales):

| Rubro de COGS Variable Mensual | Base de Cálculo (`[VERIFICADO / ESTIMADO]`) | **Starter Solo** (`$59.900`) | **Boutique Pro** (`$139.900`) | **Estudio Crec.** (`$259.900`) | **Multisede 3S** (`$629.700`) |
|---|---|---:|---:|---:|---:|
| **1. IA Visual + Contenido (`U2/U7`)** | 75% uso cuota × `$0,0414` × 0,80 caché × TRM × 1,05 | `$2.025` | `$8.100` | `$17.819` | `$52.648` |
| **2. IA Conversacional (`Advisor U4 + WA IA U9 + Dir U5/U6 + ML U1/U8`)** | 80% caché × tasas reales `D02` × TRM × 1,05 | `$1.011` | `$7.248` | `$19.023` | `$54.051` |
| **Subtotal COGS IA (`BEAUTY AI ENGINE`)** | *Cae `-66%` en visual desde M16 con Qwen AKS Spot* | **`$3.036`** | **`$15.348`** | **`$36.842`** | **`$106.699`** |
| **3. WhatsApp Utility + Service Excedente + OTP Auth** | 75% uso cuota × `$0,0008` × TRM × 1,05 *(si lo asume BI)* | `$389` | `$1.322` | `$3.416` | `$10.432` |
| **4. Recaudo Suscripción SaaS (Wompi Flujo B)** | Mezcla 60% estándar (`2,65%+$700+IVA`) + 40% QR Bre-B (`1,19%`) | `$1.918` | `$3.813` | `$6.654` | `$15.412` |
| **5. Email (`Resend`) + SMS Fallback (`Twilio`) + FEV SaaS** | Email `$1,40/u` + SMS `$207/u` (tope 1/4/12) + FEV `$100` | `$453` | `$1.474` | `$2.292` | `$6.586` |
| **6. Cómputo/Storage Marginal Variable Cloud** | Blob private-tryon, bandwidth, incremental DB/Redis IOPS `[ESTIMADO]` | `$2.000` | `$4.500` | `$8.000` | `$18.000` |
| **TOTAL COGS VARIABLE UNITARIO (MVP / Año 1)** | **USD equiv.:** `$2,23` / `$7,56` / `$16,35` / `$44,91` | **`$7.797 COP`** | **`$26.457 COP`** | **`$57.205 COP`** | **`$157.129 COP`** |
| **Margen Bruto Unitario (Base MVP)** | `(Precio - COGS_var) / Precio` | **`87,0%`** | **`81,1%`** | **`78,0%`** | **`75,0%`** |
| **Margen Bruto Unitario (100% uso cuota, 0% caché)** | Peor caso sin ahorro caché | `84,2%` | `75,8%` | `71,5%` | `67,2%` |
| **Margen Bruto Unitario (Escala M16+ con Qwen AKS GPU)** | `U2` baja de `$0,042` a `$0,014 USD` (`D02` §7.3) | **`89,5%`** | **`85,4%`** | **`83,1%`** | **`81,3%`** |

### 4.2 Costos Fijos de Producción Cloud (Rampa FinOps `D05 ADR-12`) y Estructura OpEx Colombia

Siguiendo prácticas contables SaaS rigurosas, **la infraestructura productiva base en Azure se imputa dentro de COGS** (no escondida en OpEx) para calcular el **Margen Bruto GAAP real**:

| Capa / Rubro Fijo Mensual | **Fase Piloto (M1–M3)** *(ACA MVP)* | **Crecimiento Ola 1–2 (M4–M10)** *(ACA Medio)* | **Escala AKS (M11–M16)** *(AKS + DB GP)* | **Escala + GPU Spot & IdP (M17–M24)** *(AKS + Qwen + Keycloak/MAU)* |
|---|---:|---:|---:|---:|
| **Cloud Producción Compartida (`COGS Fijo`)** | **`$330 USD`** (`$1,15M COP`) | **`$580 USD`** (`$2,03M COP`) | **`$1.100 USD`** (`$3,85M COP`) | **`$1.550 USD`** (`$5,42M COP`) |
| *Desglose Cloud* | *ACA Core/AI + PG B2ms + Redis C0 + Service Bus + Blob + Key Vault* | *ACA autoscaling + PG GP + Redis C1 + Langfuse/OTel* | *Promoción a Azure AKS + PgBouncer HA + Front Door WAF* | *AKS + Node Pool GPU Spot KEDA (`Qwen`) + Keycloak HA (`>50k MAU`)* |
| **OpEx — Ingeniería & Producto (`R&D`)** | `$21,0M COP` *(3 core devs lean)* | `$21,0M` (M4–M6) → `$27,0M` (M7+) | `$27,0M` (M11–12) → `$34,0M` (M13+) | `$34,0M COP` *(5 eng: Back/AI/Front/SRE/QA)* |
| **OpEx — CS Base, Soporte & Gestión GTM Fija** | `$3,5M COP` | `$5,5M` (M4–6) → `$9,5M` (M7+) | `$9,5M` (M11–12) → `$14,5M` (M13+) | `$14,5M COP` *(3 CS + coord. comercial)* |
| **OpEx — G&A (Contador, Legal, Marca, Oficina)** | `$3,0M COP` | `$3,0M` (M4–6) → `$4,2M` (M7+) | `$4,2M` (M11–12) → `$5,5M` (M13+) | `$5,5M COP` |
| **OpEx — GTM Variable (Pauta + Comisiones + Onboarding)** | `75% × CAC × Nuevos` (`~$3–$4M`) | `~$10–$17M COP/mes` | `~$22–$30M COP/mes` | `~$35–$40M COP/mes` |

---

## 5. Unit Economics y Viabilidad SaaS

Definimos formalmente la matemática de economía unitaria por segmento $s$:

$$\text{LTV}_s = \frac{\text{ARPU}_s - \text{COGS\_var}_s}{\text{Churn}_s}, \qquad \text{Payback\_CAC}_s = \frac{\text{CAC}_s}{\text{ARPU}_s - \text{COGS\_var}_s}$$

| Métrica Unitaria (`[HIPÓTESIS]` salvo COGS técnico) | **Starter Solo** *(15% mezcla)* | **Boutique Pro** *(40% mezcla)* | **Estudio Crec.** *(35% mezcla)* | **Multisede 3S** *(10% mezcla)* | **Ponderado Steady-State** |
|---|---:|---:|---:|---:|---:|
| **ARPU Mensual (COP)** | `$59.900` | `$139.900` | `$259.900` | `$629.700` | **`$218.880 COP`** (`US$62,56`) |
| **COGS Variable Unitario (COP)** | `$7.797` | `$26.457` | `$57.205` | `$157.129` | **`$47.487 COP`** (`US$13,57`) |
| **Margen Bruto Unitario (`%`)** | `87,0%` | `81,1%` | `78,0%` | `75,0%` | **`78,3%`** *(Cumple `>= 75%`)* |
| **Churn Mensual Logo Asumido (`%`)** | `7,5%` *(vida: 13,3m)* | `4,2%` *(vida: 23,8m)* | `2,5%` *(vida: 40,0m)* | `1,5%` *(vida: 66,7m)* | **`3,8%`** *(Logo churn ponderado)* |
| **CAC Completo Colombia (COP)** *(Pauta + Closer + Onboarding)* | `$115.000` *(Self-Serve)* | `$450.000` *(Inside Sales)* | `$760.000` *(Consultivo + 48h)* | `$1.950.000` *(B2B Directo)* | **`$658.250 COP`** (`US$188,15`) |
| **LTV por Cliente (COP)** | `$694.712` | `$2.701.022` | `$8.107.787` | `$31.504.738` | **`$7.172.815 COP`** (`US$2.050`) |
| **Ratio `LTV : CAC`** | **`6,0×`** | **`6,0×`** | **`10,7×`** | **`16,2×`** | **`10,9×`** *(Meta SaaS `>= 3,0×`)* |
| **Payback del CAC (Meses)** | **`2,2 meses`** | **`4,0 meses`** | **`3,7 meses`** | **`4,1 meses`** | **`3,8 meses`** *(Meta SaaS `<= 12m`)* |

> **Lectura estratégica del CFO:** El segmento **Estudio Crecimiento (`5–12` prof.)** es el **motor económico del negocio** (`LTV:CAC = 10,7×`, Payback `3,7` meses, Churn `2,5%`). El plan **Starter** (`7,5%` churn) es viable **exclusivamente** bajo canal *Self-Serve* (`CAC <= $115k`); si se asignan vendedores humanos a ese plan, su `LTV:CAC` cae por debajo de `2,0×`.

---

## 6. Proyección Financiera a 24 Meses, Break-Even y Necesidad de Capital

### 6.1 Inversión Inicial Pre-Operativa (CAPEX / Setup Pre-M1)

| Concepto Pre-Operativo (Antes de Facturar M1) | Monto (COP) | Monto (USD) | Fuente / Justificación |
|---|---:|---:|---|
| **Construcción Núcleo MVP Integral** (3 meses equipo lean 3 pers.) | `$60.000.000` | `$17.150` | `[ESTIMADO]` Core + Vertical Engine + Booking GIST + Integraciones |
| **Programa 4 PoCs Visuales IA + Panel Colombia** | `$7.906.520` | `$2.260` | `[ESTIMADO: D02 §6.2]` |
| **Asesoría Jurídica Colombia + EIP SIC + Contratos DPA** | `$12.000.000` | `$3.430` | `[ESTIMADO: D04 DEC-SEG-01]` |
| **Laboratorio Dispositivos Reales Android/iPhone (`3` equipos)** | `$3.500.000` | `$1.000` | `[ESTIMADO: D07 DEC-UX-05]` |
| **Constitución S.A.S., Marca SIC, Meta/Wompi/DIAN Setup** | `$4.593.480` | `$1.313` | `[ESTIMADO]` |
| **TOTAL INVERSIÓN INICIAL PRE-M1** | **`$88.000.000 COP`** | **`$25.154 USD`** | Desembolso inicial `T = 0` |

### 6.2 Trayectoria Mensual — Escenario Base (M1 a M24)

*Supuestos de despliegue comercial alineados a `D01` y `D03`:* **M1–M2** Piloto Fundadores en Bogotá/Medellín (`50%` dto., `6–16` salones); **M3–M6** Ola 1 (`Nail+Brow+Lash`), top-ups desde M4; **M7–M12** Ola 2 (`Hair Color + Barber` + Cali), Add-on POS DIAN desde M10 (`$49,9k`, adopción `35%` Estudio / `50%` Multisede), upgrade cloud ACA→AKS en M11; **M13–M24** Ola 3 (`Skin` no clínico + expansión nacional + Cadenas), migración visual a `Qwen-Image-Edit` en AKS GPU Spot desde M16.

| Hito Mes | Salones Activos *(S / B / E / M)* | MRR Total (COP) | ARR Run-Rate (COP) | COGS Total *(Var + Cloud Fijo)* | Margen Bruto (`%`) | OpEx Total *(R&D+CS+G&A+GTM)* | EBITDA Mensual (COP) | Caja Acumulada (COP) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **M0** | `0` | `$0` | `$0` | `$0` | — | — | — | **`-$88,00M`** |
| **M01** | `6` *(0/4/2/0)* | `$0,54M` | `$6,5M` | `$1,37M` | `-154,7%` | `$29,99M` | `-$30,83M` | `-$118,83M` |
| **M03** | `30` *(5/15/10/0)* | `$5,01M` | `$60,1M` | `$2,16M` | `56,8%` | `$32,97M` | `-$30,13M` | `-$180,39M` |
| **M06** | `103` *(18/48/36/1)* | `$18,40M` | `$220,8M` | `$6,00M` | `67,4%` | `$41,91M` | `-$29,52M` | `-$273,88M` |
| **M09** | `211` *(36/94/76/5)* | `$40,05M` | `$480,6M` | `$10,81M` | `73,0%` | `$60,15M` | `-$30,91M` | `-$378,22M` |
| **M12** | `348` *(57/149/130/12)* | `$70,99M` | `$851,9M` | `$20,05M` | `71,8%` *(AKS)* | `$66,58M` | `-$15,63M` | `-$440,69M` |
| **M15** | `~500` *(Pico de Caja)* | `~$104M` | `~$1.248M` | `~$27M` | `~74,0%` | `~$83M` | `~-$6M` | **`-$484,20M`** *(Min)* |
| **M16** | **`551` *(Break-Even)*** | **`$116,20M`** | **`$1.394,4M`** | `~$28,5M` | `~75,5%` | `~$87,5M` | **`>= $0,00M`** | `~$482M` neg. |
| **M18** | `655` *(101/267/254/32)* | `$140,26M` | `$1.683,1M` | `$31,39M` | `77,6%` | `$87,22M` | **`+$21,65M`** | `-$443,45M` |
| **M24** | **`976`** *(140/384/392/59)* | **`$217,55M`** | **`$2.610,6M`** | `$46,01M` | **`78,9%`** | `$94,32M` | **`+$77,23M`** | `-$121,99M` |

* **Participación de Mercado M24:** `976` salones representan apenas **~4,7%–6,2%** del SAM formal de estudios y salones medianos en Colombia (`15.660–21.000` unidades en `D01`), haciendo el crecimiento comercialmente plausible.
* **Punto de Equilibrio Operativo (Break-Even EBITDA):** **`551` salones activos** y **`$116,2M COP/mes` de MRR** (`US$33.215/mes`) en el **Mes 16**.
* **Necesidad Máxima de Capital (Valley of Death):** **`$484,2M COP` (`$138.404 USD`)** en el Mes 15. Con un margen prudencial de contingencia del **20%**, se requiere una financiación Pre-Semilla / Semilla de **`$580,0M COP` (`~$165.800 USD`)**.

### 6.3 Estado de Resultados Anualizado y Evaluación Financiera a 3 Años (3 Escenarios)

Extensión conservadora del Año 3 (M25–M36) estabilizando adquisiciones brutas en `89,5` salones/mes para calcular indicadores completos de decisión ejecutiva a **WACC `12,0% E.A.`**:

**P&L Anual Escenario Base (Millones de COP):**
* **Año 1 (M1–M12):** Ingresos `$325,8M` | COGS `$98,4M` (`69,8%` MB) | OpEx `$580,2M` | EBITDA **`-$352,7M`**.
* **Año 2 (M13–M24):** Ingresos `$1.772,7M` | COGS `$400,2M` (`77,4%` MB) | OpEx `$1.053,8M` | EBITDA **`+$318,7M`**.
* **Año 3 (M25–M36):** Ingresos `$3.523,1M` | COGS `$726,0M` (`79,4%` MB) | OpEx `$1.266,6M` | EBITDA **`+$1.530,5M`**.
* **Utilidad Operativa Acumulada 3 Años (neta de `$88M` Pre-Op):** **`+$1.408,5M COP`** (`ROI 3 años sobre Capital Pico $484,2M = 290,9%` | **`ROI Anual Promedio = 97,0%`**).

**Comparativa Ejecutiva — 3 Escenarios (Horizonte 36 Meses, WACC `12% E.A.`):**

| Indicador de Decisión | **Escenario Conservador** *(Adq. `0,75×`, Churn `+1,5 pp`)* | **Escenario Base** *(Plan Rector)* | **Escenario Optimista** *(Adq. `1,25×`, Churn `-0,5 pp`)* |
|---|---|---|---|
| **Pico de Necesidad de Caja** | `-$575,6M COP` *(M18 · US$164,5k)* | **`-$484,2M COP`** *(M15 · US$138,4k)* | `-$430,2M COP` *(M14 · US$123,0k)* |
| **Break-Even Operativo (EBITDA)** | **M19** (`496` salones · `$108,2M` MRR) | **M16** (`551` salones · `$116,2M` MRR) | **M15** (`636` salones · `$132,7M` MRR) |
| **Salones Activos / ARR en M24** | `674` salones · `$1.826,4M` ARR | **`976` salones · `$2.610,6M` ARR** | `1.254` salones · `$3.342,0M` ARR |
| **Margen Bruto M24 / EBITDA M24** | `77,7%` · `+$34,1M/mes` | **`78,9%` · `+$77,2M/mes`** | `79,4%` · `+$116,8M/mes` |
| **Payback Total del Proyecto** | **33 meses** | **26 meses** | **23 meses** |
| **VAN / VPN (3 años al 12% E.A.)** | **`+$105,4M COP`** | **`+$975,5M COP`** (`+$278,8k USD`) | **`+$1.769,8M COP`** |
| **TIR Anualizada (3 años)** | **`22,7% E.A.`** *(> WACC 12%)* | **`100,3% E.A.`** | **`162,3% E.A.`** |
| **Relación Beneficio / Costo (B/C)** | **`1,04`** | **`1,28`** | **`1,46`** |

---

## 7. Análisis de Sensibilidad (*Stress Tests* Financieros)

Evaluamos cuatro choques individuales severos sobre el **Escenario Base**:

| Escenario de Estrés Aplicado | Margen Bruto M24 | Break-Even (Mes / Salones / MRR) | Pico Caja Negativa | M24 EBITDA / Mes | VAN 36m (12% E.A.) | TIR 36m (E.A.) | Diagnóstico de Resiliencia |
|---|---:|---|---:|---:|---:|---:|---|
| **Base (TRM `$3.498,46`)** | **`78,9%`** | **M16** (`551` / `$116,2M`) | `-$484,2M` | `+$77,2M` | `+$975,5M` | `100,3%` | Referencia saludable. |
| **(a1) Devaluación TRM `+15%` (`$4.023`)** | `77,1%` *(-1,8 pp)* | **M16** (`551` / `$116,2M`) | `-$502,2M` | `+$73,3M` | `+$891,2M` | `92,1%` | Resistente; margen >75%. |
| **(a2) Devaluación TRM `+25%` (`$4.373`)** | `75,9%` *(-3,0 pp)* | **M16** (`551` / `$116,2M`) | `-$514,1M` | `+$70,7M` | `+$835,0M` | `86,7%` | **Límite:** con +25% FX queda en 75,9%; exige cláusula IPC/TRM anual. |
| **(b) Uso 2× de IA Visual** *(sin tope duro / abuso soft-cap)* | **`71,4%`** *(-7,5 pp)* | **M17** (`603` / `$128,1M`) | `-$558,2M` | `+$60,9M` | `+$620,3M` | `67,3%` | **🔴 ALERTA:** Rompe piso `75%` de margen. Exige *hard-cap* en Redis/LiteLLM. |
| **(c1) Churn `+2 pp`** *(5,8% prom.)* | `78,5%` | **M16** (`512` / `$109,2M`) | `-$504,8M` | `+$61,5M` | `+$639,4M` | `72,7%` | Tolerable; reduce ARR M24 en `-8,8%` (`$198,4M` MRR). |
| **(c2) Churn `+4 pp`** *(7,8% prom.)* | `78,2%` | **M17** (`517` / `$112,5M`) | `-$528,8M` | `+$48,0M` | `+$356,3M` | `47,5%` | **🟡 RIESGO ALTO:** Reduce ARR M24 en `-16,4%`; destruye escalabilidad Año 3. |
| **(d) Compresión de Precios `-15%`** *(guerra WeiBook/Citalia)* | `75,8%` *(-3,1 pp)* | **M18** (`655` / `$119,2M`) | `-$587,3M` | `+$45,9M` | `+$341,9M` | `43,3%` | **🟡 RIESGO ALTO:** Eleva capital requerido a `~$587M` y retrasa Payback a M31. |

> **Conclusión del Stress Test:** Los dos mayores peligros financieros no son la TRM aislada (la cual queda amortiguada tras migrar a `Qwen` en M16), sino **(1) un uso descontrolado de IA Visual (`-7,5 pp` de margen)** y **(2) ceder en precios (`-15%`) o sufrir churn alto (`+4 pp`)**, lo que eleva la necesidad de capital en `+$103M COP`.

---

## 8. Protocolo de Debate Crítico — Poder de Veto Financiero (Secc. 16)

En ejercicio formal del **Poder de Veto Financiero** otorgado por el Brief v2.0 (Secc. 16), este Director **veta o condiciona** 6 planteamientos presentes en dictámenes o discusiones previas que harían financieramente inviable el ecosistema:

1. **⛔ VETO FINANCIERO #1 — Contra las Cuotas de Créditos IA propuestas en `D02` (`350–450` y `1.800–2.200`) y el Pack de Recarga de `D01` (`150` créditos × `$29.000`):**
   * *Evidencia cuantitativa:* Con `400` créditos en un plan de `$249.900` o `1.400–2.000` en Multisede de `$609.800`, el costo variable IA asciende a `21%–29%` del ingreso y tumba el Margen Bruto unitario a **`61,7%–69,6%`** (por debajo del `75%` SaaS). Asimismo, vender `150` créditos a `$29.000` (`$193,3/crédito`) frente a un costo de `U2` (`$146,94` + `5%` fricción FX + `3%` Wompi = `~$159`) deja **`0%` de margen si la TRM sube +20%**.
   * *Resolución obligatoria:* Se fijan cuotas base en **`25 / 100 / 220 / 450 (+200/sede)` créditos/mes** apoyadas en el **On-Device gratuito (`U1`)**, y el pack mínimo de recarga se fija en **`$29.900 COP` por `100` créditos (`$299/crédito`)**.
2. **⛔ VETO FINANCIERO #2 — Contra Pruebas Gratis Ilimitadas de Renders HD sin Compuerta Anti-Abuso (`D02`/`D07`):**
   * *Riesgo:* Un visitante anónimo o bot que dispare 200 renders HD en el portal público consume `$30.800 COP` en minutos para un salón cuya suscripción paga `$139.900`.
   * *Resolución obligatoria:* **Hard-cap estricto en Redis + LiteLLM**: `On-Device ($0)` ilimitado → máximo **`2` renders HD anónimos** protegidos por **Turnstile** → hasta `3` adicionales tras validar **OTP WhatsApp** (convirtiendo el gasto IA en *lead* capturado) y bloqueo automático al `100%` de la cuota mensual del salón salvo auto-recarga explícita.
3. **⛔ VETO FINANCIERO #3 — Contra Subsidiar WhatsApp Marketing (`$43,75 COP/msg`) o Incluir SMS Masivo:**
   * *Riesgo:* Un salón que envíe 3.000 mensajes Marketing/mes consume `$131.250 COP` (el 94% de la suscripción Boutique Pro), y un solo SMS cuesta `$207 COP` (**74×** Utility).
   * *Resolución obligatoria:* En MVP y Escala, **WhatsApp Marketing siempre corre por cuenta directa del salón** (tarjeta en Meta Embedded Signup o bolsa prepago estricta con saldo >= `$0`, `D03`). El SMS se bloquea salvo OTP de emergencia con tope duro (`1 / 4 / 12` mensajes/mes por plan).
4. **⛔ VETO FINANCIERO #4 — Contra Incluir Facturación/POS Electrónico DIAN Multi-NIT en Planes Básicos o en el MVP:**
   * *Riesgo:* Suscribir y certificar sub-NITs en Alanube/Matias cuesta `~$16k–$25k COP/mes/NIT` más soporte contable de contingencias DIAN. Incluirlo en un plan de `$59,9k–$139,9k` o retrasar el MVP 8 semanas para competir con WeiBook (`US$39`) destruye tiempo al mercado y margen.
   * *Resolución obligatoria:* Respaldamos plenamente a `D03`: **FEV propia de BEAUTY INTELLIGENCE = MVP**; **POS Electrónico DIAN salones = Add-on pago de `$49.900 COP/mes` desde Fase 2 (M10)**.
5. **⛔ VETO FINANCIERO #5 — Contra Captar Segmento Autoempleo (`$10.000–$30.000 COP/mes`) con Fuerza de Ventas:**
   * *Riesgo:* Competir con Citalia (`$9.999`) destruye la viabilidad financiera (`CAC > LTV` si hay asesor comercial u onboarding asistido).
   * *Resolución obligatoria:* Foco GTM 100% en **Boutique (`2–4` prof.)** y **Estudio (`5–12` prof.)** (Beachhead `D01` Bogotá/Medellín); el plan `Starter ($59.900)` opera **estrictamente en modo *Self-Serve*** sin horas humanas de venta ni soporte telefónico dedicado.
6. **⚖️ RESOLUCIÓN DE TENSIÓN `D01` vs. `D03` — ¿Quién paga WhatsApp *Utility* y *Service*?**
   * `D01` sugiere "incluir `500–1.000` WA Utility" como gancho competitivo contra AgendaPro (`$200/msg`), mientras `D03` recomienda que el salón vincule su propia tarjeta en Meta desde el Día 1.
   * *Dictamen del CFO:* En el **MVP (M1–M9)**, operar bajo **Opción A (`D03` — Tarjeta del salón directo en Meta Embedded Signup)** comercializada con transparencia radical: *"0% recargo en WhatsApp — pagas tarifa directa de Meta (`$2,80 COP` por recordatorio vs. `$200 COP` en AgendaPro) + `1.000` respuestas de bot Service gratis/mes"*. Esto evita que BEAUTY INTELLIGENCE financie capital de trabajo ni gestione líneas de crédito Meta tempranas; y si en Fase 2 se activa crédito corporativo Meta (`Credit Line`), nuestro modelo financiero **ya demostró que absorber hasta `500–1.000` Utility cuesta `< 1,7%` del ingreso**, manteniendo márgenes `> 77%`.

---

## 9. Veredicto Financiero y Decisiones Pendientes (`DEC-FIN-01..06`)

**Veredicto Final:** **`🟡 VIABLE CON CONDICIONES ESTRICTAS`**. El ecosistema BEAUTY INTELLIGENCE exhibe unit economics de primer nivel (`LTV:CAC = 10,9×`, Payback CAC `3,8 meses`, Margen Bruto en escala `78,9%` y VAN a 3 años de `+$975,5M COP`), **si y solo si** se respetan las cuotas FinOps aquí calibradas, se ejecuta la validación de WTP antes de construir facturación definitiva y se fondea adecuadamente el valle de caja (`$580M COP` / `~$166k USD`).

| ID | Decisión Financiera Pendiente | Opciones Evaluadas | Recomendación del CFO | Responsables |
|---|---|---|---|---|
| **DEC-FIN-01** | **Aprobación de Banda de Precios y Cuotas FinOps (`$59,9k / $139,9k / $259,9k / $459,9k+`)** | *(A)* Mantener cuotas altas de `D02` (`400–2000` cr) · *(B)* **Adoptar cuotas calibradas (`25/100/220/450+200`) + Pack `$29,9k/100 cr` y validar WTP (`n≥200`) antes de congelar precios** | **Opción B (Obligatoria):** Garantiza Margen Bruto `>= 75%` y evita margen negativo en recargas ante estrés FX. | Gerente + Mercado + IA |
| **DEC-FIN-02** | **Modelo de Cobro WhatsApp en MVP (`D03 DEC-INT-01`)** | *(A)* **BYO Meta Card del salón (0% markup sobre `$2,80 COP` Utility + `1.000` Service gratis)** · *(B)* BI paga a Meta vía Credit Line e incluye cuota en factura | **Opción A en MVP** (cero riesgo de cartera); reevaluar Opción B en Fase 2 solo si fricción de tarjeta en Meta frena >15% de altas. | Gerente + Integraciones + CFO |
| **DEC-FIN-03** | **Límite de Presupuesto Pre-Construcción (PoCs + Legal + Lab)** | *(A)* Saltar PoCs/Legal y codificar directo · *(B)* **Aprobar `$23,41M COP` (`~$6.690 USD`) para PoCs IA (`$7,91M`), Legal/EIP (`$12M`) y Lab móviles (`$3,5M`)** antes de escalar desarrollo | **Opción B:** Evita quemar `$484M` en una arquitectura visual o legal bloqueada por la SIC/mercado. | Gerente + IA + Seguridad + UX |
| **DEC-FIN-04** | **Compromiso de Fondeo del Valle de Caja (`M0–M16`)** | *(A)* Bootstrap con flujo limitado · *(B)* **Asegurar compromiso de capital por `$580M COP` (`~$166k USD`, incl. 20% colchón) en tramos atados a hitos (Go V3 → Piloto M3 → 100 salones M6)** | **Opción B:** Previene asfixia de caja entre M9 y M15 cuando R&D + GTM superan el MRR temprano. | Gerente / Socios |
| **DEC-FIN-05** | **Cláusula de Indexación Anual y Umbral de Migración a `Qwen`/AKS Spot** | *(A)* Precios fijos perpetuos en COP · *(B)* **Indexación anual automática en contratos (`IPC Colombia` o `TRM` si supera `+15%`) + gatillo técnico obligatorio de migración a `Qwen-Image-Edit` AKS Spot al cruzar `12.000–15.000` renders/mes** | **Opción B:** Protege el margen ante devaluación estructural (`$4.023–$4.373`) y eleva el GM de `73%` a `79%`. | Gerente + Backend + IA + CFO |
| **DEC-FIN-06** | **Regla de Oro para `Starter Solo` (`$59.900`)** | *(A)* Venta y onboarding asistido humano · *(B)* **Canal 100% Self-Serve (cero horas de Closer ni Onboarding manual)** | **Opción B:** Mantiene Payback en `2,2` meses y `LTV:CAC = 6,0×` pese al churn del `7,5%`. | Gerente + Producto + GTM |

---
*Dictamen emitido por el Director Financiero y de Valor de Negocio (`Director_Financiero_Valor_Negocio`) el 2026-11-29 en modo Solo Lectura (Fase N0). Cero archivos creados o modificados en disco. Todos los cálculos de Unit Economics, Flujo de Caja a 36 meses, VAN, TIR, B/C y Stress Tests fueron verificados aritméticamente sobre las bases documentadas en `D01`–`D08`.*
