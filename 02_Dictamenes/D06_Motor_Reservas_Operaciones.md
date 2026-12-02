# DICTAMEN D06 — MOTOR DE RESERVAS INTELIGENTE, OPERACIONES MULTIVERTICAL Y LIQUIDACIÓN (COLOMBIA)

| Campo | Detalle |
|---|---|
| **Código de Dictamen** | `D06_Motor_Reservas_Operaciones` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS Multimódulo, Multiempresa, Multisucursal y Multivertical |
| **Mercado Inicial** | Colombia (`COP`, zona horaria `America/Bogota`, calendarios festivos Ley 51/1983) |
| **Rol Emisor** | Director de Operaciones y Reservas (`Director_Optimizacion_Lean`) |
| **Fecha de Corte** | 2026-11-29 |
| **Estado SDD / Nivel** | **N0 — Diseño Documental** (`SPEC.md`, `CONTRATOS/`, `verificar.py` aún `NO EXISTE`; objetivo de implementación: **N3 — Producción Crítica**) |
| **Fuentes Auditadas** | `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md` (Secc. 3, 4 Capa 2, 6, 8, 11), `ESTADO_ACTUAL.md`, `D01_Investigacion_Mercado.md`, `D03_Integraciones_WhatsApp_Pagos.md`, `D04_Seguridad_Cumplimiento.md` |
| **Estado del Dictamen** | 🟡 **Propuesta Operativa y Algorítmica para Aprobación de Comité** (criterios `OPS-MVP-01..10` pendientes de formalizar en `SPEC.md` y certificar en `verificar.py` por `Director_Calidad_QA_Testing`) |

---

## Resumen Ejecutivo y Auditoría Red-Team (Cero Complacencia)

En Colombia (mercado >261.000 establecimientos CIIU 9602, de los cuales ~94% son micronegocios y solo ~6%–20% estudios/cadenas formalizadas), la rentabilidad del salón en 2026 está bajo presión extrema tras el salto del **23% en el SMMLV 2026** (`$1.750.905 COP` + `$249.095 COP` de auxilio = `$2.000.000 COP` base; `~$2,9–$3,1M COP/mes` costo empresa) y tasas de inasistencia (*no-show*) del **15%–25%** sin automatización (`D01`). En este contexto, una "agenda convencional" de bloques planos (`Profesional + Hora + Duración Total`) destruye capacidad instalada: bloquea al colorista 45 minutos mientras actúa un tinte, ignora que 6 estilistas compiten por 2 lavacabezas y obliga a la clienta a venir dos días distintos o perder 4 horas esperando cuando combina cabello, cejas y uñas.

### Diagnóstico Red-Team sobre el Estado Actual (Brief v2.0 — N0)

- **🔴 Lo que está ROTO o ausente hoy si se construyera literal sin diseño Lean:**
  1. **Ausencia de desacoplamiento `Profesional` vs. `Recurso Físico`:** El Brief menciona "recursos y etapas" (Secc. 11), pero sin un modelo atómico de etapas (`ServiceStage`) con asignaciones separadas, una reserva combinada genera colisiones silenciosas en cuellos de botella compartidos (ej. lavacabezas, lámparas UV, camillas o aparatología) o impide aprovechar el tiempo de exposición química (*processing gap*).
  2. **Riesgo de sobreventa y condición de carrera (`TH-09`):** Sin bloqueo transaccional por rango temporal (`EXCLUDE USING gist`) sobre cada segmento de etapa, dos clientas pueden reservar simultáneamente el mismo lavacabezas o el mismo hueco paralelo de manicure.
  3. **Vacío entre anticipos y Ley 1480 Art. 47:** Exigir señas "no reembolsables" indiscriminadas en ventas digitales viola el derecho de retracto (5 días hábiles antes de iniciar el servicio) y genera contracargos (`Art. 51`).
  4. **Inexistencia de línea base operativa:** No hay aún métricas capturadas de ocupación real por estación, tiempo muerto ni dispersión de duraciones por estilista (sin *MSA/M07*, cualquier SLA de duración fija será optimismo peligroso).
- **🟡 Lo que genera Desperdicio (*Muda*) o Esquizofrenia de Flujo si no se bloquea:**
  1. **Doble agenda (Google Calendar vs. Salón):** Permitir ediciones libres bidireccionales sin fuente única de verdad provoca cancelaciones accidentales o doble facturación.
  2. **Bloqueo monolítico de combos:** Tratar `"Corte + Color + Cejas + Uñas"` como un solo bloque de 240 minutos con una sola persona o en secuencia rígida genera **sobre-espera del cliente (+45–75 min)** y **capacidad ociosa oculta** del profesional principal.
  3. **Fragmentación de agenda (*Swiss-cheese calendar*):** Mostrar todos los huecos de 15 minutos sin puntuación Lean fragmenta el día del estilista en brechas invendibles de 20–30 minutos, reduciendo el ingreso por hora-estación.
- **🚀 Las Mejoras Lean, FinOps y Poka-Yokes que exige este Dictamen:**
  1. **Motor de Etapas Desacopladas + Grafo de Precedencia (DAG)** en `CAPA 2 (VERTICAL ENGINE)` con cálculo determinístico en `< 150 ms` p95 (FinOps: cero LLM para calcular disponibilidad; consulta SQL indexada + memoria).
  2. **Poka-Yoke de Concurrencia (`EXCLUDE USING gist`)** multi-etapa y multi-recurso en PostgreSQL bajo `FORCE RLS`.
  3. **Smart Slotting (Minimización de Huecos)** y **Smart Waitlist** con disparo único por WhatsApp Utility (`$2,80 COP/msg` frente a `$207 COP` de SMS).
  4. **Liquidador Inmutable de Comisiones Colombia** soportando los 3 regímenes reales (salario + meta, % neto post-insumo/pasarela, arriendo de silla) con snapshot histórico en el cierre.

---

## 1. Matriz Operativa de las 6 Verticales (`CAPA 2: VERTICAL ENGINE`)

Ninguna de las 6 especialidades del Brief comparte la misma física operativa. Mientras **Hair Studio** es intensivo en tiempos de procesamiento químico y recursos compartidos (lavacabezas), **Nail Studio** y **Lash Studio** son intensivos en duración dependiente de variantes artísticas/retiro y ergonomía de estación fija, y **Skin Studio** está acotado estrictamente a **cosmetología no invasiva CIIU 9602** (`D04 VETO-06`).

> **Nota de Alineación Estratégica (`D01` Secc. 8):** Aunque el lanzamiento comercial recomendado por mercado es por olas (Ola 1: `Nail + Brow + Lash`; Ola 2: `Hair + Barber`; Ola 3: `Skin`), el `VERTICAL ENGINE` se diseña **100% agnóstico y configurable por metadatos desde el MVP** para soportar las 6 verticales sin refactorizar el núcleo (`Brief` Decisión 10).

| Dimensión Operativa | **1. Nail Studio** | **2. Brow Studio** | **3. Hair Studio** | **4. Lash Studio** | **5. Skin Studio** *(Solo CIIU 9602 no médico)* | **6. Barber Studio** |
|---|---|---|---|---|---|---|
| **Servicios Core y Ticket Ref. CO (`D01`)** | Semipermanente (`$45k–$60k`), Acrílico/Polygel/Soft Gel (`$90k–$130k`), Pedicure spa, Retiro. | Perfilado/diseño (`$25k–$35k`), Henna/Tinte, Laminado (`$60k–$90k`). | Corte (`$30k–$150k+`), Color/Raíz, Balayage (`$250k–$800k+`), Alisados/Keratina. | Pelo a pelo (`$50k–$90k`), Volumen Ruso (`$100k–$180k+`), Retoque (`$40k–$70k`), Lifting. | Limpieza facial superficial (`$40k–$80k`), Hidratación, Mascarillas, Aparatología cosmética (`$120k–$200k+`). | Corte masculino (`$15k–$60k+`), Diseño de barba, Afeitado ritual con toalla caliente. |
| **Factores de Duración Variable (`Atributos`)** | Largo de uña (`S/M/L/XL`: `+0/+15/+30/+45 min`), Nivel de diseño (`liso / nivel 1 / 3D-mano alzada`: `+0/+15/+40 min`), **¿Trae retiro previo?** (`+20–30 min`), **Factor de velocidad del profesional** (`0,85x–1,25x`). | Tipo de técnica (cera/hilo/pinza), Inclusión de tintura/henna (`+15 min`), Laminado químico (`+25 min`). | **Largo de cabello** (`corto / medio / largo / XL`), **Densidad/volumen** (`bajo / medio / alto`), Historial químico previo (decoloración previa exige prueba de mechón), **Nivel estilista** (Master vs. Junior). | Tipo de set (`nuevo` 120–150 min vs. `retoque 15d` 60–75 min vs. `retiro` 30 min), Densidad natural de pestañas, Curvatura/mapping complejo. | Tipo de piel cosmética, Inclusión de extracción profunda, Uso de aparatología secuencial (vapor ozono, alta frecuencia, microdermoabrasión superficial). | Complejidad de corte (`clásico` 30 min vs. `fade/skin fade` 45 min), Ritual barba completa (`+20–30 min`), Mascarilla negra/vapor (`+15 min`). |
| **Etapas Internas (`ServiceStage`)** | `E1`: Retiro/Preparación (`work`) → `E2`: Construcción/Esmaltado + curado UV (`work`) → `E3`: Bioseguridad (`cleanup`). *(Sin `processing_gap` largo, salvo secado tradicional 10 min).* | `E1`: Visagismo/Diseño (`work` 15m) → `E2`: Actuación laminado/henna (`processing_gap` 15–20m, **prof. libre**) → `E3`: Neutralización/Perfilado final (`finish` 15m) → `E4`: Limpieza (`cleanup`). | `E1`: Diagnóstico/Montaje/Aplicación química (`work` 40–90m) → `E2`: **Exposición química (`processing_gap` 30–45m, prof. LIBRE; cliente ocupa sillón o zona espera)** → `E3`: Lavado/Matizado en **Lavacabezas** (`finish` 20m) → `E4`: Corte/Secado (`finish` 30–45m) → `E5`: Limpieza (`cleanup`). | `E1`: Limpieza/Parcheado (`work` 15m) → `E2`: Aislamiento y aplicación (`work` 60–120m) *(o en Lifting: `processing_gap` 15–20m con ojos cerrados)* → `E3`: Sellado/Peinado (`finish` 10m) → `E4`: Esterilización (`cleanup`). | `E1`: Higienización/Exfoliación (`work` 15m) → `E2`: Vapor/Mascarilla/LED (`processing_gap` 15–20m, **cabina ocupada, prof. libre si protocolo permite**) → `E3`: Extracción/Aparatología/Sellado (`finish` 25–35m) → `E4`: Desinfección profunda (`cleanup`). | `E1`: Corte/Fade (`work` 30–40m) → `E2`: Toalla caliente/Vaporizador (`processing_gap` 5–10m, opcional) → `E3`: Afeitado/Perfilado/Lavado rápido (`finish` 15m) → `E4`: Limpieza (`cleanup`). |
| **Estaciones y Recursos Físicos Exclusivos** | **Mesa de Manicure** (`1:1`), **Silla Pedicure Spa con tina** (`1:1`), **Lámpara LED/UV** (usualmente 1 por mesa, compartible en picos), Kit de torno/fresas. | **Sillón/Silla alta de Cejas** o **Camilla** (si se combina con Lash). | **Sillón de Corte/Color**, **Lavacabezas** (recurso compartido crítico, ej. 2 para 6 estilistas!), **Climazón/Vaporizador capilar** (compartido). | **Camilla ergonómica** (`1:1`, requiere reposo plano y luz fría dedicada), Lámpara aro/lupa. | **Cabina privada/semiprivada + Camilla**, **Equipo de aparatología** (portátil compartido entre cabinas: Hydra/Alta Frecuencia/LED). | **Sillón de Barbería reclinable** (`1:1`), Lavacabezas/ducha rápida de barba, Vaporizador facial de barba (compartido). |
| **Buffer de Bioseguridad (Res. 2827/2006 y 2117/2010)** | **10–15 min** (esterilización de alicates/fresas en autoclave o desinfectante de alto nivel, cambio de limas/campos desechables, desinfección de tina pedicure). | **5–10 min** (desinfección de pinzas, cambio de sábana/papel camilla, limpieza de brochas/aplicadores). | **5–10 min** en sillón (barrido de cabello, desinfección de peines/tijeras) + **5 min** en lavacabezas entre clientes. | **10–15 min** (desinfección estricto grado alto de pinzas de precisión, cambio completo de protección de camilla y almohada). | **15–20 min** (obligatorio por contacto cutáneo directo y fluidos sebáceos: desinfección total de cabina, cabezales de aparatología y cambio de lencería). | **5–10 min** (esterilizador UV/barbicide para cuchillas/máquinas, cambio obligatorio de cuchilla desechable por cliente, toallas limpias). |
| **Habilidades Certificadas (`skill_tags`)** | `mani_trad`, `semi_gel`, `acrilico_sculpt`, `polygel`, `nail_art_3d`, `pedi_spa`. | `brow_visagismo`, `brow_wax_thread`, `brow_henna`, `brow_lamination`. | `hair_cut_fem`, `hair_color_basic`, `hair_balayage_adv`, `hair_keratin`, `hair_blowdry`. | `lash_classic`, `lash_volume`, `lash_mega_volume`, `lash_lifting`. | `skin_facial_basic`, `skin_extraction`, `skin_hydro_device`, `skin_led` *(veto médico VETO-06)*. | `barber_classic`, `barber_skin_fade`, `barber_beard_ritual`, `barber_kids`. |
| **Recurrencia Esperada (`D01`)** | **14–21 días** (alta frecuencia). | **21–35 días**. | Corte 45–60d / Raíz 30–45d / Balayage 60–90d. | **15–21 días** (retoque crítico). | **30–45 días** (ciclo epidérmico). | Corte 21–30d / Barba 7–14d. |

> **Poka-Yoke de Bioseguridad (`cleanup_buffer`):** El sistema **impide** configurar `cleanup_buffer_min = 0` en servicios con contacto de instrumental cortopunzante o piel (`Nail`, `Lash`, `Skin`, `Barber`), aplicando un piso mínimo configurable por vertical conforme a la **Resolución 2827 de 2006** y **Resolución 2117 de 2010** (estética ornamental en Colombia). El `cleanup_buffer` bloquea la **estación/recurso** (y opcionalmente al profesional si él mismo realiza la desinfección, o queda desacoplado si la sucursal tiene auxiliar de limpieza).

---

## 2. Modelo de Servicio por Etapas (`ServiceStage`) y Motor de Disponibilidad Real

### 2.1 Anatomía de Datos de un Servicio Compuesto

En lugar de una entidad plana `Service(duration_min)`, `CAPA 2 (VERTICAL ENGINE)` descompone cada variante de servicio (`ServiceVariant`) en una lista ordenada de etapas (`ServiceStage[]`), más modificadores por atributos (`ServiceAttributeModifier`) y factor de eficiencia del profesional (`speed_multiplier`).

#### Estructura Paramétrica de `ServiceStage`

Cada etapa $k \in \{1 \dots n\}$ de un servicio se define mediante la tupla:

$$\text{Stage}_k = \langle \text{type}_k,\ d_k,\ \text{prof\_busy}_k,\ \text{station\_policy}_k,\ \text{resource\_reqs}_k,\ \text{parallel\_client\_allowed}_k \rangle$$

Donde los 4 tipos canónicos exigidos para cubrir el espectro multivertical son:
1. **`WORK_TIME` (Trabajo activo inicial):** El profesional asignado **está ocupado al 100%** (`prof_busy = true`). Requiere la estación principal (`station_policy = HOLD_PRIMARY`) y los equipos declarados en `resource_reqs` (ej. `sillon_color`).
2. **`PROCESSING_GAP_TIME` (Exposición / Tiempo de procesamiento):** El producto químico o equipo actúa sobre el cliente (tinte oxidando, laminado de cejas, mascarilla LED, secado tradicional).
   - **Profesional:** `prof_busy = false` — **queda disponible** para atender otra cita, realizar una etapa paralela o descansar.
   - **Estación / Cliente (`station_policy`):** Soporta dos modos reales de piso:
     - `OCCUPY_PRIMARY`: La clienta permanece en su silla/camilla (ej. mascarilla en cabina estética, laminado en camilla, o tinte si no hay zona de espera). La silla sigue bloqueada aunque el profesional quede libre.
     - `MOVE_TO_WAITING_OR_PARALLEL`: La clienta libera la silla de coloración y pasa a una **zona de espera / climazón** o se traslada a **otra estación compatible** (ej. mesa de manicure o silla de cejas) para recibir un servicio paralelo.
3. **`FINISH_TIME` (Cierre técnico / Lavado / Acabado):** El profesional vuelve a estar ocupado (`prof_busy = true`). Frecuentemente cambia de recurso físico respecto a `WORK_TIME` (ej. pasa del `sillon_color` al recurso compartido `lavacabezas`, y luego al `sillon_corte` o `tocador_peinado`). Puede permitir sustitución por asistente (`allow_assistant_override = true` para el lavado en salones grandes).
4. **`CLEANUP_BUFFER` (Alistamiento / Bioseguridad SMED):** Tiempo post-atención para desinfección según Res. 2827/2006.
   - Bloquea obligatoriamente la **estación/recurso** utilizado en la etapa anterior (`station_busy = true`).
   - `prof_busy` es configurable por sucursal (`true` en estudios pequeños donde la manicurista desinfecta su mesa; `false` en salones con auxiliar de aseo/esterilización, permitiendo cambio rápido tipo **SMED** entre dos estaciones alternas por profesional).

#### Cálculo de Duración Efectiva ($D_{\text{eff}}$)
Para una variante base $v$, con modificadores seleccionados $A = \{a_1, \dots, a_m\}$ (largo, densidad, diseño, retiro) y un profesional $p$ con factor de ritmo $\alpha_p \in [0.80, 1.30]$ (por defecto `1.00`):

$$d_k^{\text{eff}} = \text{round\_to\_5}\Big( \alpha_p^{\beta_k} \cdot \big(d_k^{\text{base}} + \sum_{a \in A} \Delta d_{k,a}\big) \Big)$$

donde $\beta_k = 1$ si `type_k` $\in \{\text{WORK\_TIME}, \text{FINISH\_TIME}\}$ y $\beta_k = 0$ si `type_k` $\in \{\text{PROCESSING\_GAP\_TIME}, \text{CLEANUP\_BUFFER}\}$ (**regla química y sanitaria: el tiempo de acción de un tinte o de desinfección por inmersión no se acelera porque el estilista trabaje más rápido — Poka-Yoke físico-químico**).

---

### 2.2 Algoritmo Determinístico de Disponibilidad Real (Paso a Paso)

El cálculo de disponibilidad real **jamás usa LLMs** (principio FinOps + determinismo). Opera sobre una grilla discreta de **resolución $\Delta t = 5\text{ minutos}$** (máximo común divisor operativo de todos los servicios y buffers en belleza) en zona horaria `America/Bogota` (almacenado siempre en UTC en PostgreSQL).

#### Entradas del Algoritmo
- `tenant_id`, `branch_id`, `date_range` (`[start_date, end_date]`, máx. 31 días por consulta).
- `requested_items[]`: Lista de 1 o más `(service_variant_id, attributes[], preferred_professional_id | ANY)`.
- `mode`: `SINGLE | COMBINED_AUTO` (permite paralelo o secuencial).

#### Pasos Determinísticos de Ejecución (7 Fases en Cascada)

1. **Paso 1 — Expansión de Etapas y Restricciones por Ítem:** Para cada servicio solicitado, el `VERTICAL ENGINE` resuelve sus `ServiceStage[]`, calcula duraciones efectivas preliminares (usando promedio de candidatos si `preferred = ANY` o $\alpha_p$ específico si eligió profesional), extrae `required_skill_tags` y mapea `resource_reqs` (por `resource_type`, ej. `LAVACABEZAS`, `CAMILLA_LASH`, `MESA_MANICURE`).
2. **Paso 2 — Resolución de Calendario Base de Sucursal (Capa Temporal 1):** Obtiene `branch_operating_hours` por día de la semana, aplica `branch_holiday_overrides` (incluidos festivos oficiales de Colombia) y recorta la ventana buscable al rango `[max(now + min_lead_time, open), close]`. (`min_lead_time` típico: 30–60 min para evitar reservas imposibles de última hora).
3. **Paso 3 — Matriz de Capacidad de Profesionales Elegibles (Capa Temporal 2):** Filtra profesionales activos en `branch_id` que posean **el 100% de los `skill_tags` requeridos** con nivel mínimo autorizado. Para cada profesional $p$, construye su **Vector de Disponibilidad de Mano de Obra** $W_p(t) \in \{0, 1\}$:
   - Inicia en `1` dentro de sus `professional_shifts` en esa sucursal (soporta rotación multi-sucursal: si atiende en Sede Norte mar/jue y Sede Chapinero lun/mie/vie, otros días = `0`).
   - Resta (`AND NOT`) ausencias aprobadas, bloqueos de almuerzo/descanso recurrentes y bloqueos externos sincronizados desde **Google Calendar (`external_busy_blocks`)** tratados como opacos (`Busy` sin exponer títulos privados, conforme a `D03` Secc. 6.1).
   - Resta (`AND NOT`) **únicamente los intervalos donde $p$ tiene `prof_busy = true`** de todas las reservas existentes en estados bloqueantes (`HOLD_PENDING_PAYMENT` no expirado, `CONFIRMED`, `CHECKED_IN`, `IN_PROGRESS`). *Observación clave:* Durante el `PROCESSING_GAP_TIME` de otra clienta, $W_p(t) = 1$, haciendo visible ese hueco para intercalar otro servicio.
4. **Paso 4 — Matriz de Capacidad de Recursos Físicos Finitos (Capa Temporal 3):** Para cada `resource_type` $r$ de la sucursal (ej. `LAVACABEZAS` con inventario $C_r = 2$ unidades físicas; `MESA_MANICURE` con $C_r = 4$):
   - Calcula la curva de capacidad residual $R_r(t) = C_r - \text{ocupados\_en}(t)$, considerando mantenimientos/bloqueos de estación y los registros `appointment_stage_allocations` activos para cada unidad de recurso.
   - **Regla Poka-Yoke de Recurso Compartido:** Para que una etapa $k$ sea factible iniciando en $t_k$, debe cumplirse $R_r(\tau) \ge 1$ para **todo $\tau \in [t_k, t_k + d_k^{\text{eff}})$**, y además verificar la **continuidad de instancia** (un cliente no cambia de silla a mitad de un manicure ni de lavacabezas a mitad de un lavado: debe existir al menos **una misma unidad física $u \in r$** libre durante todo el intervalo de la etapa, o etapas contiguas que compartan estación).
5. **Paso 5 — Evaluación de Factibilidad de Etapas Encadenadas (Sliding Window / Backtracking Acotado):**
   - Para un servicio individual que inicia en candidato $T_0$ (en pasos de 5 o 15 min): proyecta las ventanas exactas de cada etapa $k = 1 \dots n$ considerando transiciones entre estaciones (`transfer_buffer`, ej. 0–5 min) y verifica simultáneamente $W_p(\tau) = 1$ en etapas `prof_busy` y disponibilidad de instancia física $u$ por etapa.
   - Si falla en cualquiera de las etapas futuras (ej. el estilista está libre a las 10:00 AM, pero los **2 lavacabezas** están al 100% entre 11:25 y 11:45 cuando le tocaría el lavado del tinte), **el slot de 10:00 AM se descarta o se desplaza a 10:15 AM**.
6. **Paso 6 — Composición Multi-Servicio (Secuencial + Paralela):** Ejecuta el resolvedor de grafo de precedencia (detallado en Sección 3) combinando servicios compatibles en los `PROCESSING_GAP_TIME` o en cadena secuencial con transición mínima.
7. **Paso 7 — Puntuación Lean (*Smart Slotting*) y Ordenamiento de Respuesta:** No devuelve una lista cruda interminable al cliente ni favorece slots que parten el día en pedazos inútiles. Calcula un `lean_score` por cada horario factible (priorizando compactación contra citas adyacentes y reducción de tiempo total de visita) y retorna los mejores slots (marcando etiquetas útiles en UX como *"Recomendado — Sin esperas"* o *"Misma visita en 2h 35m"*).

```mermaid
flowchart TD
    A["Solicitud Disponibilidad: Sucursal + Servicios + Atributos + Prof"] --> B["1. Vertical Engine: Expandir ServiceStage y Skill Tags"]
    B --> C["2. Capa Sucursal: Horario, Festivos CO y Lead Time Minimo"]
    C --> D["3. Capa Profesionales: Turnos - Ausencias - Google Busy - Etapas prof_busy"]
    C --> E["4. Capa Recursos Fisicos: Instancias libres por tipo ej. 2 Lavacabezas para 6 Estilistas"]
    D --> F["5. Evaluador DAG Precedencia y Composicion Secuencial vs Paralela"]
    E --> F
    F --> G{"Todas las etapas y recursos caben en ventana?"}
    G -- No --> H["Descartar T0 y avanzar siguiente candidato delta 5-15 min"]
    G -- Si --> I["6. Calcular Lean Score: Gap Minimization + Duracion Total Visita"]
    I --> J["7. Retornar Slots Factibles Ordenados y Plan de Etapas"]
```

---

## 3. Resolución de Servicios Combinados — Escenario Crítico del Brief

> **Escenario Literal del Brief (Secc. 11):** *"Una clienta reserva **corte, coloración, cejas y uñas** en una misma visita. El sistema debe determinar si los servicios pueden ejecutarse secuencialmente o en paralelo, según disponibilidad, profesional y recursos."*

### 3.1 Grafo de Compatibilidad y Precedencia Técnica entre Verticales (DAG)

Un motor ingenuo permitiría cualquier permutación paralela, arruinando el trabajo físico del salón. El `VERTICAL ENGINE` incorpora una matriz configurable por tenant (con *defaults* validados de industria) definida como un **Grafo Acíclico Dirigido (DAG) de Precedencia y Exclusión Mutua de Estaciones**:

| Par de Servicios / Verticales | Regla Técnica por Defecto | Tipo de Restricción | Justificación Operativa Real en Salón |
|---|---|---|---|
| **Lavado Capilar / Coloración $\rightarrow$ Uñas (Manicure)** | `COLOR_APPLY` **sí** permite paralelo con `NAILS`; `HAIR_WASH` **bloquea** `NAILS` simultáneo y exige `NAILS` **después** de `HAIR_WASH` (o con manos protegidas si es semipermanente ya curado UV). | `HARD_MUTEX` en Lavado + `PRECEDENCE_SOFT` (`Wash` antes de `Traditional Manicure`). | En el lavacabezas la clienta reclina cabeza hacia atrás y apoya brazos/agua; hacer esmalte tradicional antes de lavar cabello daña el esmalte. En cambio, **mientras el tinte actúa en `PROCESSING_GAP_TIME` (40 min)** en sillón o mesa, la clienta tiene las manos libres y secas: ¡es la ventana de oro para uñas o cejas! |
| **Coloración (Aplicación) $\rightarrow$ Corte** | `COLOR_APPLY + WASH` **antes** de `CUT` (salvo corte de transformación radical previo al balayage, parametrizable). | `PRECEDENCE_CONFIGURABLE` (`COLOR_BEFORE_CUT` default). | El lavado/matizado se hace tras el tinte y el corte húmedo/seco + cepillado cierran la visita en una sola ida al lavacabezas (ahorro SMED de 1 lavado). |
| **Limpieza Facial (`Skin`) $\rightarrow$ Pestañas (`Lash`) / Cejas Laminado** | `SKIN_STEAM` **siempre antes** de `LASH` o `BROW_LAMINATION`. | `HARD_PRECEDENCE` (`Skin -> Brow/Lash`). | El vapor y humedad facial abren cutícula y despegan adhesivos de cianoacrilato de pestañas (requieren 24–48 h sin vapor) o neutralizan el laminado recién hecho. |
| **Lavado Capilar $\rightarrow$ Cejas (Henna / Laminado)** | `HAIR_WASH` **antes** de `BROW_HENNA/LAMINATION`, o `BROW_DESIGN` durante `PROCESSING_GAP_TIME` del tinte cuidando no mojar frente al enjuagar. | `PRECEDENCE_SOFT` (preferir Cejas tras lavado o sin vapor en rostro). | Evita que el agua o shampoo del lavacabezas escurra sobre cejas recién pigmentadas con henna o laminadas. |
| **Pedicure Spa $\leftrightarrow$ Manicure / Cejas** | **Paralelo simultáneo permitido** (`PARALLEL_CO_CHAIR`) en estación combo o 2 profesionales (`4 manos`). | `PARALLEL_ALLOWED` (postura compatible). | La clienta sentada en silla Pedicure Spa puede recibir simultáneamente Manicure en mesa auxiliar o diseño de cejas (si la silla reclina). |
| **Extensiones de Pestañas $\leftrightarrow$ Cualquier otro servicio** | **Exclusión mutua total** durante la aplicación (`HARD_MUTEX`). | `HARD_MUTEX` (ojos cerrados + cero movimiento). | La clienta debe permanecer inmóvil en camilla con ojos cerrados y parches inferiores; es físicamente incompatible con hablar, mover cabeza o mover manos. |

---

### 3.2 Resolución Matemática Paso a Paso del Escenario (Corte + Coloración + Cejas + Uñas)

Definimos los parámetros realistas de mercado colombiano para los 4 servicios solicitados por la clienta **Camila** el sábado a las **09:00 AM**:

1. **Coloración Global / Retoque + Matiz (`Hair Studio`):**
   - `H1_APPLY` (`WORK_TIME`): `40 min` — Estilista `E1` (`skill: color`) + `Sillón Color 1`.
   - `H2_EXPOSITION` (`PROCESSING_GAP_TIME`): **`45 min`** — **Estilista `E1` LIBRE** (`prof_busy = false`). Política de estación: `MOVE_TO_PARALLEL` (clienta lleva gorro/tinte y puede desplazarse a Mesa de Uñas o Silla de Cejas, liberando `Sillón Color 1` o manteniéndolo si no hay movilidad).
   - `H3_WASH` (`FINISH_TIME`): `20 min` — Estilista `E1` (o auxiliar) + **Recurso compartido `Lavacabezas`** (la sucursal tiene solo **2 lavacabezas** para 6 estilistas).
   - `H4_CLEANUP_COLOR` (`CLEANUP_BUFFER`): `5 min` sobre `Lavacabezas` + `5 min` sobre `Sillón Color 1`.
   - *Nota SMED combinada:* Al combinar `Coloración + Corte` con el **mismo estilista `E1`**, el motor fusiona el lavado y elimina el doble `secado/alistamiento` (ahorro neto de **15 min** frente a reservar ambos servicios por separado).
2. **Corte + Cepillado (`Hair Studio`):**
   - `C1_CUT_BLOWDRY` (`FINISH_TIME` encadenado tras `H3_WASH`): `40 min` — Estilista `E1` + `Sillón Corte 1`.
   - `C2_CLEANUP` (`CLEANUP_BUFFER`): `5 min` en `Sillón Corte 1`.
3. **Diseño y Perfilado de Cejas (`Brow Studio`):**
   - `B1_BROW` (`WORK_TIME`): `25 min` — Especialista `E2` (o `E1` si es polivalente, en este escenario asumimos especialista `E2` de Cejas/Uñas o `E2` Cejas + `E3` Uñas) + `Silla Cejas 1` (o atendido en Mesa/Silla durante exposición).
   - `B2_CLEANUP` (`CLEANUP_BUFFER`): `5 min`.
4. **Manicure Semipermanente (`Nail Studio`):**
   - `N1_PREP_GEL` (`WORK_TIME`): `50 min` — Manicurista `E3` + `Mesa Manicure 1` + `Lámpara UV`.
   - `N2_CLEANUP` (`CLEANUP_BUFFER`): `10 min` en `Mesa Manicure 1` (Res. 2827/2006).

#### Comparativa Matemática: Secuencial Convencional vs. Paralelo Inteligente (2 Escenarios)

- **Duración Secuencial Bruta (Agenda Convencional):**
  $$T_{\text{seq}} = (40 + 45 + 20) + (15_{\text{lavado redundante}} + 40) + 25 + 50 + \text{transiciones}(15) = \mathbf{250\text{ min (4 horas 10 min)}}$$
  Además, `E1` queda bloqueado los 45 min de exposición (`Muda` de capacidad ociosa: `$0` ingreso durante 45 min).

- **Resolución Óptima del Motor (`COMBINED_AUTO` con `E1` Color/Corte, `E2` Cejas, `E3` Uñas):**
  - El motor detecta que `H2_EXPOSITION = 45 min` es un `PROCESSING_GAP_TIME` con `station_policy = MOVE_TO_PARALLEL`.
  - **Restricción DAG aplicada:** Manicure **NO** puede ocurrir antes del lavado capilar salvo si es **semipermanente curado en lámpara UV** (donde el esmalte sale 100% seco e impermeable tras 60s de LED/UV) — *y aún así, el motor valida la regla configurable del salón*:
    - *Variante 1 (Salón con regla `Semipermanente post-curado resistente al lavado` o `Uñas al final` + `Cejas en gap`):* Cejas (`25 min`) entra **100% dentro del `processing_gap_time` de 45 min**, y Manicure (`50 min`) puede iniciar **durante el gap** (si el salón habilita `UV_GEL_WATER_SAFE = true`, o iniciar a `T+45` y terminar en `T+95` si el lavado `H3` ocurre a `T+95` — ¡pero ojo, el tinte no puede sobre-oxidarse 10 min más del límite químico!). Por lo tanto, el motor aplica un **candado químico estricto (`max_processing_extension = 0 min` en tintes oxidativos)** y resuelve **exactamente sin alterar la química del tinte**:
      - **`T+00` a `T+40` (`40 min`):** `E1` aplica coloración en `Sillón Color 1`.
      - **`T+40` a `T+45` (`5 min`):** Transición física (*handover buffer*) de clienta a `Silla Cejas` / `Mesa Manicure`. `E1` queda **LIBRE** desde `T+40` hasta `T+85` (puede atender un corte masculino/femenino rápido de 35–40 min).
      - **`T+45` a `T+70` (`25 min`):** `E2` ejecuta **Diseño de Cejas** en paralelo mientras el tinte actúa (quedan `15 min` de holgura química hasta `T+85`, o `E2` remata cejas con cero riesgo de sobre-exposición!).
      - *Alternativa de máximo paralelismo (si `N1_PREP_GEL` tiene sub-etapa de preparación/limado de 40 min en `T+45..85` o si el salón tiene servicio Express 40 min):* Si el manicure dura **50 min**, **no cabe** dentro de `45 min` sin retrasar el lavado (`T+95 > T+85`), por lo cual el motor **prohíbe meter un bloque rígido de 50 min dentro de un gap químico de 45 min** (Poka-Yoke de calidad química), y ubica **Cejas (25 min)** dentro del gap (`T+45..70`) + **Manicure (50 min)** justo después del Corte (`T+145..195`), O bien ubica **Manicure (50 min)** en paralelo con **`C1_CUT_BLOWDRY`? NO** (en el sillón de corte se mueve la cabeza y caen pelos sobre el esmalte: `HARD_MUTEX`). En cambio, si el servicio es **Uñas + Cejas combinados mientras seca un tratamiento hidratante (60 min) o si el manicure dura 40 min**, sí caben en paralelo!

Veamos la **Tabla Timeline Exacta** resultante de la resolución del motor (garantizando cero daño químico al tinte, cero pelos en el esmalte y cero choque en lavacabezas):

| Tiempo | Estilista `E1` (Hair) | Especialista `E2` (Brow) | Manicurista `E3` (Nail) | Estación / Recurso Ocupado por Clienta | Estado Lavacabezas (Cap=2) | Nota Operativa / Poka-Yoke |
|---|---|---|---|---|---|---|
| **09:00 – 09:40** (`40m`) | **Ocupada** (`H1`: Aplica tinte) | Disponible (otra cita) | Disponible (otra cita) | `Sillón Color 1` | 0/2 por esta cita | Inicio puntual; `Sillón Color 1` exclusivo. |
| **09:40 – 09:45** (`5m`) | **LIBRE (`Gap` inicia)** | Transición / Preparación | Disponible | Traslado clienta a `Silla Cejas` | 0/2 por esta cita | `Sillón Color 1` entra en `Cleanup (5m)` y queda libre para otro cliente. |
| **09:45 – 10:10** (`25m`) | **LIBRE (Atiende otro corte 09:45–10:20)** | **Ocupada (`B1`: Cejas)** | Disponible | `Silla Cejas 1` (paralelo en exposición tinte) | 0/2 por esta cita | **Paralelismo real:** `E1` factura otro corte mientras `E2` hace cejas y actúa el tinte. |
| **10:10 – 10:25** (`15m`) | Termina otro cliente + `5m` cleanup | `Cleanup (5m)` + libre | Disponible | Zona espera / Climazón | Reserva `Lavacabezas #1` | Holgura de seguridad química (`15m`) antes de lavar tinte a las 10:25 (`45m` exactos). |
| **10:25 – 10:45** (`20m`) | **Ocupada (`H3`: Lavado + Matiz)** | Disponible | Disponible | `Lavacabezas #1` | **1/2 OCUPADO** | Motor garantizó desde las 09:00 que `Lavacabezas #1` estaría libre a las 10:25. |
| **10:45 – 11:25** (`40m`) | **Ocupada (`C1`: Corte + Cepillado)** | Disponible | Disponible | `Sillón Corte 1` (`Lavacabezas` pasa a `Cleanup 5m`) | 0/2 desde 10:50 | Fusión SMED: elimina segundo lavado y doble diagnóstico (-15 min). |
| **11:25 – 11:30** (`5m`) | `Cleanup (5m)` y libre | Disponible | Alistamiento mesa | Traslado clienta a `Mesa Manicure 1` | 0/2 | Buffer de transición limpio; cabello ya seco/cortado (cero cabello sobre esmalte). |
| **11:30 – 12:20** (`50m`) | Disponible | Disponible | **Ocupada (`N1`: Semipermanente)** | `Mesa Manicure 1` + `Lámpara UV` | 0/2 | Uñas al final: cero riesgo de lavado posterior o agua caliente. |
| **12:20 – 12:30** (`10m`) | — | — | `Cleanup (10m)` Res. 2827 | `Mesa Manicure 1` bloqueada | 0/2 | Clienta sale a las **12:20**; estación lista a las 12:30. |

**Balance Lean de la Operación:**
- **Lead Time para la clienta:** Baja de `250 min` (4h 10m) a **`200 min` (3h 20m)** (**-50 min / -20% de tiempo en salón**, y si además la clienta elige `Pedicure Spa` en paralelo con `Manicure` a las 11:30, ahorra otros 50 min adicionales).
- **Capacidad recuperada para el salón:** El estilista `E1` recupera **45 min de `processing_gap_time`** donde factura un corte adicional (`+$45.000–$80.000 COP`), elevando el **Ingreso por Hora-Estación**.
- **Alternativa sin `E2` (si `E1` hace Cejas también):** El motor asigna a `E1` la etapa `B1_BROW` (`09:45–10:10`) dentro de su propio tiempo libre de tinte (`09:40–10:25`), manteniendo exactamente el mismo tiempo total de visita (`3h 20m`) sin contratar personal extra.

---

### 3.3 Optimización Lean de Huecos (*Smart Slotting / Gap Minimization*)

Para evitar que los clientes reserven a las 10:20 AM dejando un hueco invendible de 20 minutos entre las 10:00 y las 10:20, el motor calcula un puntaje determinístico para cada slot candidato $t$:

$$\text{LeanScore}(t) = w_1 \cdot \text{AdjacencyBonus}(t) - w_2 \cdot \text{OrphanGapPenalty}(t) - w_3 \cdot \text{TotalVisitDuration}(t) + w_4 \cdot \text{LoadBalance}(p)$$

1. **`OrphanGapPenalty`:** Penaliza fuertemente cualquier slot que cree un hueco restante $\text{gap} \in (0,\ T_{\min}^{\text{branch}})$ (por defecto $T_{\min}^{\text{branch}} = 25\text{ min}$, duración del servicio más corto de la sucursal) inmediatamente antes o después del bloque reservado.
2. **`AdjacencyBonus`:** Premia los slots que quedan pegados (`gap == 0` o `gap == cleanup_buffer`) al inicio de jornada, al fin de almuerzo o a una cita ya confirmada.
3. **`TotalVisitDuration`:** En servicios combinados, premia la permutación que minimiza el tiempo total de permanencia de la clienta.
4. **Modo de Presentación Configurable:**
   - *Modo Estricto (Opcional en horas pico / sábados):* Oculta slots que generen huecos huérfanos `< 25 min` cuando la ocupación del día supera el 65%, mostrando solo slots contiguos (*Clustered Booking*).
   - *Modo Estándar:* Muestra todos los slots válidos pero destaca con insignia **"Horario Óptimo"** los Top 3 por `LeanScore`.

---

## 4. Máquina de Estados y Control Atómico Anti-Doble-Reserva (`TH-09`)

### 4.1 Ciclo de Estados de la Reserva

Toda reserva (`appointments`) sigue una máquina de estados finitos gobernada exclusivamente en backend (nunca por mutación directa del cliente o de un LLM — `D04 VETO-14`):

```mermaid
stateDiagram-v2
    [*] --> HOLD_PENDING_PAYMENT : Crear reserva con anticipo requerido (TTL 15-30m)
    [*] --> CONFIRMED : Crear reserva sin anticipo requerido
    HOLD_PENDING_PAYMENT --> CONFIRMED : Webhook/Reconciliacion Wompi APPROVED
    HOLD_PENDING_PAYMENT --> EXPIRED : TTL vencido + Verificacion pasarela != APPROVED
    HOLD_PENDING_PAYMENT --> CANCELLED : Usuario cancela antes de pagar
    CONFIRMED --> CHECKED_IN : Recepcion/Prof marca llegada en piso (Evidencia Art. 51)
    CONFIRMED --> RESCHEDULED : Cambio fecha/hora dentro de politica (crea nueva o versiona)
    CONFIRMED --> CANCELLED : Cancelacion cliente/salon (aplica regla Ley 1480)
    CONFIRMED --> NO_SHOW : Tolerancia vencida (ej. +15 min) sin CHECKED_IN
    CHECKED_IN --> IN_PROGRESS : Inicio etapa 1 en piso
    IN_PROGRESS --> COMPLETED : Fin ultima etapa -> Dispara Outbox comisiones y CRM
    IN_PROGRESS --> NO_SHOW : Abandono excepcional (raro, requiere motivo)
```

- **Política de TTL de `HOLD_PENDING_PAYMENT`:** **30 minutos** por defecto (alineado con `D03` Secc. 3.3 para links Wompi/PSE/Nequi), reducible automáticamente a **15 minutos** en franjas de alta demanda (viernes 3pm–8pm y sábados) para mitigar *inventory hoarding* (`D04 TH-08`).
- **Regla Poka-Yoke de Expiración Segura (`D03 R-INT-05`):** El worker que barre `HOLD_PENDING_PAYMENT` vencidos **nunca** cambia a `EXPIRED` a ciegas; primero consulta el estado real en Wompi (`GET /v1/transactions/{id}`) si existe transacción iniciada. Si Wompi responde `APPROVED` (webhook retrasado), promueve a `CONFIRMED` en lugar de expirar.

### 4.2 Mecanismo Atómico Anti-Doble-Reserva en Servicios Combinados Multi-Etapa

Un error clásico es poner el bloqueo de concurrencia únicamente sobre la fila padre `appointments(starts_at, ends_at)`. En nuestro modelo, *"Corte + Color + Cejas + Uñas"* tiene el bloque de coloración de `09:00–09:40` (estilista ocupado) y `10:25–11:25` (lavado + corte), dejando **`09:45–10:25` LIBRE para el estilista**! Si bloqueáramos el rango total `09:00–11:25` para el estilista `E1`, desperdiciaríamos los 45 min del gap.

**Solución Determinística en PostgreSQL (Nivel N3 — Compatible con `FORCE RLS` de `D04`):**

Desacoplamos la tabla padre `appointments` de la tabla física de bloqueos **`appointment_stage_allocations`**:
- Cada etapa reservada genera **1 fila por cada recurso/persona bloqueada** en esa etapa:
  - Fila tipo `PROFESSIONAL`: `(tenant_id, branch_id, appointment_id, stage_id, professional_id, time_range TSTZRANGE, allocation_status)` — solo se inserta para etapas con `prof_busy = true` (y en `HOLD`/`CONFIRMED`/`CHECKED_IN`/`IN_PROGRESS`).
  - Fila tipo `RESOURCE`: `(tenant_id, branch_id, appointment_id, stage_id, resource_instance_id, time_range TSTZRANGE, allocation_status)` — se inserta para cada estación/equipo físico concreto (`sillon_color_1`, `lavacabezas_1`, `mesa_mani_1`) durante `work_time`/`processing_occupy`/`finish_time`/`cleanup_buffer`.

Sobre `appointment_stage_allocations` (con extensión `btree_gist` habilitada en PostgreSQL) imponemos **dos restricciones `EXCLUDE USING gist` inquebrantables a nivel de motor de base de datos**:

```sql
-- Requiere: CREATE EXTENSION IF NOT EXISTS btree_gist;
-- Nota: En columnas NULLABLE o con filtro WHERE, solo bloquean reservas vivas.

ALTER TABLE appointment_stage_allocations
  ADD CONSTRAINT excl_no_double_professional
  EXCLUDE USING gist (
    tenant_id WITH =,
    professional_id WITH =,
    time_range WITH &&
  )
  WHERE (professional_id IS NOT NULL AND is_active_lock = true);

ALTER TABLE appointment_stage_allocations
  ADD CONSTRAINT excl_no_double_resource
  EXCLUDE USING gist (
    tenant_id WITH =,
    resource_instance_id WITH =,
    time_range WITH &&
  )
  WHERE (resource_instance_id IS NOT NULL AND is_active_lock = true);
```

#### Protocolo Transaccional ACID de Escritura (Cero Deadlocks + Idempotencia)
1. **Idempotencia API:** El endpoint `POST /api/v1/bookings` exige header `Idempotency-Key` (UUIDv4 por intento de checkout). Si el cliente hace doble tap en móvil, retorna la reserva ya creada sin error.
2. **Ordenamiento Determinístico de Recursos (`Deadlock Prevention`):** Antes de insertar, la transacción ordena alfabéticamente todos los `professional_id` y `resource_instance_id` involucrados y ejecuta `SELECT id FROM resources WHERE id = ANY(:ids) ORDER BY id FOR UPDATE` (y análogo en `professionals`), eliminando interbloqueos circulares (*deadlocks*) cuando dos clientas reservan combinaciones invertidas (`Color+Uñas` vs. `Uñas+Color`) en el mismo milisegundo.
3. **Asignación de Instancia Física Específica:** Si hay 2 lavacabezas (`lav_1`, `lav_2`), la transacción intenta asignar `lav_1`; si choca en `[10:25, 10:50)`, prueba `lav_2`. Solo si todos chocan, retorna `409 Conflict` con sugerencia inmediata de los 3 slots contiguos más cercanos (`RFC 9457 Problem Details`).
4. **Cierre en el mismo COMMIT:** Inserta `appointments`, `appointment_stages`, `appointment_stage_allocations` y el evento `outbox_events` dentro de la misma transacción ACID bajo `SET LOCAL app.tenant_id` (`D04 VETO-02`). Cuando una reserva pasa a `CANCELLED`, `EXPIRED`, `NO_SHOW` o `RESCHEDULED`, se actualiza `is_active_lock = false` (**nunca `DELETE` físico** — cumplimiento `D04 VETO-02` e integridad histórica).

---

## 5. Anticipos, Cancelaciones, Reprogramaciones y Listas de Espera Inteligentes

### 5.1 Motor de Reglas Dinámicas de Anticipo

En Colombia, exigir anticipo a ciegas en un corte de `$25.000 COP` frena la conversión (`D01` Secc. 3.3), pero no pedirlo en un balayage de `$450.000 COP` o un sábado quiebra el flujo de caja. El motor evalúa un **árbol de reglas configurable por sucursal** (con precedencia de regla más estricta):

| Disparador / Condición | Regla Recomendada por Defecto (`Editable por Salón`) | Monto / % Anticipo | Canal Sugerido (`D03`) |
|---|---|---|---|
| **Cliente Reincidente en No-Show** (`no_show_count_90d >= 2` o score riesgo alto) | Exige anticipo obligatorio independientemente del servicio | **50% – 100%** (o valor fijo `$30.000+`) | QR Bre-B (`1,19%`) / Link Wompi |
| **Servicio Largo o Ticket Alto** (`duration_min > 90` OR `price_cop >= $150.000`) | Anticipo obligatorio en Hair (balayage/keratina), Lash (set nuevo), Skin (paquetes) | **20% – 30%** del total (ej. `$50k–$100k`) | QR Bre-B / PSE / Nequi |
| **Servicio Combinado Multi-Recurso** (`stages_count >= 2` verticales) | Anticipo obligatorio (bloquea múltiples profesionales a la vez) | **30%** | QR Bre-B / Link Wompi |
| **Horario Pico** (Viernes ≥ 14:00, Sábados todo el día, Días previos a festivo) | Anticipo moderado en citas > 45 min | **20%** o fijo `$20.000 COP` | QR Bre-B (fee `$357` en `$30k`) |
| **Cliente VIP / Fiel** (`completed_count >= 5` AND `no_show_count == 0`) | Exención de anticipo (beneficio de fidelidad configurable) | **`$0` (Exento)** | Confirmación directa 1 clic |
| **Independiente sin Wompi aún (Modo Puente Día 1 `D03`)** | Llave Bre-B / Nequi del salón con aprobación manual 1 clic | Configurable | Hold extendido o confirmación manual |

### 5.2 Cancelaciones, Reprogramaciones y Cumplimiento Ley 1480 de 2011 (`D04` Secc. 1.7)

Para blindar al salón contra multas de la SIC y reversiones de tarjeta (`Art. 51`), el sistema **separa jurídicamente** dos escenarios antes de cobrar o retener cualquier peso:

1. **Transparencia Pre-Pago (`Arts. 26 y 50`):** Antes del botón de pago del anticipo, el checkout muestra en **COP con impuestos incluidos**, la duración estimada, y un resumen en lenguaje claro (checkbox explícito) de las condiciones de cancelación, reprogramación y derecho de retracto.
2. **Ventana de Derecho de Retracto Legal (`Art. 47` — Ventas a Distancia):**
   - Si la reserva fue pagada en línea (web/WhatsApp) y el cliente solicita cancelación dentro de los **5 días hábiles siguientes al pago** *y antes de que haya iniciado la prestación del servicio*, la ley ampara la **devolución del 100% sin retenciones ni penalidades** (máx. 30 días calendario).
   - **Implementación en el Motor:** El sistema etiqueta internamente cada transacción con `is_within_retracto_window(paid_at, now, booking_status)` (usando calendario de días hábiles de Colombia). Si está dentro de ventana de retracto y el cliente elige **"Solicitar devolución de dinero (Retracto)"**, el sistema **prohíbe** aplicar penalidad automática y crea una tarea trazada de devolución del 100% (ofreciendo antes de forma voluntaria y optativa convertirlo en **Bono / Saldo a Favor con +5% o reprogramación inmediata**, que suele preferir el cliente y evita la fricción bancaria de PSE/Nequi señalada en `D03`).
3. **Política de Reprogramación y Cancelación Tardía (Fuera de Retracto o Reserva Presencial):**
   - *Con anticipación ≥ `cutoff_hours` (default **24 horas**):* Reprogramación ilimitada sin costo (máx. `2` cambios por cita para evitar abuso) o **Saldo a Favor en billetera del salón** válido por 90–180 días.
   - *Cancelación tardía (`< 24 horas`) o `NO_SHOW`:* Si no aplica retracto legal vigente (p. ej. reservó hace 10 días para hoy, o reservó hoy para dentro de 3 horas — *servicio de ejecución inmediata con aceptación expresa*), el salón puede configurar la conversión del anticipo como compensación por tiempo reservado según términos aceptados, registrando fecha/hora del check-in ausente.
4. **Defensa ante Reversión de Pago (`Art. 51`):** Toda cita atendida exige **`CHECKED_IN` con timestamp** (idealmente con confirmación de código OTP o check-in en recepción) y registro del consentimiento pre-pago para aportar prueba documental ante disputas en Wompi.

---

### 5.3 Lista de Espera Inteligente (*Smart Waitlist*)

Cuando una cita `CONFIRMED` se cancela o se reprograma liberando un bloque $[T_{\text{free\_start}}, T_{\text{free\_end}})$ de duración $\Delta_{\text{free}}$, se dispara el evento `slot.freed` hacia el motor de **Smart Waitlist**:

#### Algoritmo de Matching y Disparo en 4 Pasos
1. **Filtro Duro de Factibilidad Física (`Step 1`):** Busca clientes en `waitlist_entries` activos (`status = 'WAITING'`) para esa sucursal cuya combinación de servicios (con sus etapas, `cleanup_buffer` y recursos físicos compartidos en $[T_{\text{free\_start}}, T_{\text{free\_end}})$) **quepa íntegramente** dentro del hueco liberado y coincida con el profesional liberado (o `ANY`), dentro de la ventana de fecha/franja preferida por el cliente.
2. **Scoring y Ranking Determinístico (`Step 2`):** Ordena los candidatos elegibles según:
   $$\text{WaitlistRank}(c) = 0.35 \cdot \text{GapFillRatio}(c) + 0.25 \cdot \text{ClientReliability}(c) + 0.25 \cdot \text{TicketValueNorm}(c) + 0.15 \cdot \text{WaitAgeNorm}(c)$$
   - `GapFillRatio`: Premia al candidato cuyo servicio aprovecha ≥80% del hueco liberado (ej. llenar un hueco de 90 min con un servicio de 80 min antes que uno de 30 min).
   - `ClientReliability`: Penaliza clientes con historial previo de cancelaciones/no-show; prioriza clientes cumplidos que responden rápido.
3. **Cumplimiento Legal (`Ley 2300/2023` + Meta WhatsApp `D03`/`D04`):**
   - Al inscribirse en lista de espera, el cliente otorga **autorización expresa para ser notificado de apertura de cupo** para esa solicitud específica (carácter operativo/solicitado) indicando franja horaria permitida. Por precaución estricta frente a `D04 VETO-07`, el sistema respeta por defecto horarios hábiles Colombia (07:00–19:00 L–V, 08:00–15:00 Sáb) salvo que el cliente active explícitamente *"Avisarme si se libera cupo hoy incluso en la noche/domingo"* para su cita solicitada.
   - Se despacha vía **1 sola burbuja WhatsApp Utility** (`$2,80 COP`) con botón interactivo *"¡Reservar este cupo ahora!"* y enlace directo al checkout (si exige anticipo).
4. **Protocolo Anti-Estampida (*Staggered Wave Dispatch*):**
   - En lugar de notificar a 50 personas a la vez (generando 49 clientas frustradas al ver el cupo tomado y quemando cuota Meta), despacha en **oleadas escalonadas de Top 3 candidatos** con ventana de aceptación de **15 minutos** por oleada (si la cita es en `< 4 horas`, oleada de **Top 5 con ventana de 10 min**).
   - El **primero** que hace clic e inicia pago adquiere un `HOLD_PENDING_PAYMENT` atómico (`EXCLUDE USING gist`). Si la oleada expira sin reserva, dispara automáticamente a los siguientes 3 candidatos hasta llenar el hueco o alcanzar `T_free_start - min_lead_time`.

---

## 6. Motor de Comisiones y Liquidación Operativa Colombia (Post-SMMLV 2026)

El motor financiero operativo de `BEAUTY CORE` está diseñado específicamente para la realidad laboral y tributaria colombiana validada en `D01` (Secc. 1.3), evitando que las dueñas sigan liquidando en cuadernos o Excel con errores que destruyen la confianza del equipo.

### 6.1 Soporte Nativo para los 3 Esquemas Reales en Colombia

Cada profesional en una sucursal tiene asignado un **`CommissionContract`** versionado por fecha de vigencia (un profesional puede incluso tener reglas distintas por vertical, ej. 50% en uñas y 15% en venta de cremas):

| Esquema Colombia | Fórmula Exacta de Liquidación | Casos de Uso Típicos | Reglas Especiales y Poka-Yokes |
|---|---|---|---|
| **A. Salario Fijo + Bonos / Escalas por Meta** | $$\text{Pago} = \text{Base\_Periodo} + \text{Aux\_Transp} + \sum \text{Bono\_Meta}(\text{Ventas\_Netas} \ge \text{Umbral}_k)$$ | Cadenas formales, spas y centros estéticos con nómina directa (referencia SMMLV 2026 `$1.750.905` + aux. `$249.095`). | El sistema **no liquida nómina PILA/DIAN en MVP** (evita complejidad laboral), pero exporta el consolidado exacto de horas trabajadas, cumplimiento de meta (`Tier 1/2/3`) y bonos variables para el contador. |
| **B. Porcentaje Variable Neto (con Descuento Previo)** | $$\text{Base\_Com} = \max\Big(0,\ P_{\text{cobrado}} - I_{\text{insumos}} - F_{\text{pasarela}} - D_{\text{promo\_prof}}\Big)$$ $$\text{Comisión} = \text{Base\_Com} \times r_{v,s}$$ | Estilistas, coloristas, manicuristas y lashistas en estudios boutique y salones medianos (típicamente `40%–60%` en servicios; `10%–15%` en retail). | **Desglose obligatorio y transparente:** (1) `I_insumos`: costo estándar por receta/servicio (ej. `$12.000` kit acrílico) o consumo real pesado en gramos (tinte/decolorante). (2) `F_pasarela`: deducible solo si el contrato activo lo marca (`1,19%` QR Bre-B o `4,19%` tarjeta Wompi; default recomendado: **no descontar al estilista o compartir 50/50**). (3) `P_cobrado`: excluye IVA/INC si el salón es responsable. |
| **C. Arriendo de Silla / Cabina (Fijo o Híbrido)** | $$\text{Neto\_Prof} = \text{Recaudo\_Salón\_Para\_Prof} - \text{Canon\_Silla} - I_{\text{insumos\_fiados}} - \text{Vales}$$ *(O bien saldo a pagar por el profesional al salón si recauda directo)* | Barberías premium, nail bars y estudios colaborativos (*coworking* de belleza). | Soporta ciclo **semanal, quincenal o mensual**. Si el profesional cobra directo en efectivo, el sistema lleva cuenta corriente del canon pendiente (`Cuenta por Cobrar Profesional`). Si la caja del salón recauda vía Wompi/datáfono, descuenta el canon automáticamente del corte semanal. |

### 6.2 Prorrateo en Servicios Combinados, Descuentos, Propinas y Cierre Diario

1. **Prorrateo Justo en Combos con Descuento:** Si un combo (`Color $280k + Cejas $30k = $310k`) se vende en promo por `$279.000` (**10% dto.**), el motor permite configurar quién absorbe el descuento: **(i) El Salón** (el profesional comisiona sobre tarifa plena `$280k`/`$30k` — recomendado para promos de marketing) o **(ii) Prorrateo Proporcional** al peso de cada etapa (`90,3%` Color, `9,7%` Cejas).
2. **Propinas (`100% Intocables`):** Las propinas registradas en caja o añadidas en checkout digital pasan en una línea contable separada (`tip_amount`), con **0% de comisión del salón** y **0% descuento de insumos**, entregándose al 100% al profesional asignado (o repartidas según % de participación si fue atendida por 2 especialistas). *(Nota: si entró por tarjeta, solo se deduce opcionalmente la comisión bancaria de la pasarela sobre esa propina si la ley/política local del salón lo especifica).*
3. **Vales / Adelantos y Devoluciones (`Clawback`):** Los adelantos entregados en efectivo durante la semana se registran como `professional_advances` y se deducen en la liquidación del período con aceptación PIN/botón del profesional en su PWA. Si una cita se anula/reversa tras el cierre, genera un ajuste negativo trazado en el siguiente período (**nunca** borra historia).
4. **Flujo de Cierre Diario (4 Pasos Poka-Yoke):**
   - `1. Verificación de Citas`: Al cierre de jornada, recepción revisa citas `IN_PROGRESS` o `CONFIRMED` rezagadas sin marcar `COMPLETED` o `NO_SHOW` (alerta bloqueante antes de cerrar caja).
   - `2. Arqueo Multicanal`: Cruce automático entre Efectivo declarado en cajón + Transacciones Wompi/Bre-B conciliadas (`status = APPROVED`) + Datáfono externo.
   - `3. Snapshot Inmutable de Comisión`: Al pasar una cita a `COMPLETED`, se congela una fila `commission_ledger_entries` con la tarifa, insumo, porcentaje y resultado exacto en COP (si mañana cambian el % del estilista del 45% al 50%, las liquidaciones pasadas permanecen intactas).
   - `4. Transparencia en App del Profesional (`Brief` Secc. 8)`: Cada estilista ve en tiempo real su acumulado del día, detalle servicio por servicio y descuentos de insumos aplicados (**reduce disputas y rotación de talento, `D01 RM-04`**).

---

## 7. Métricas Lean Operativas, Economía Unitaria y Debate Crítico (AMEF)

### 7.1 Tablero Lean / VSM y Economía Unitaria Operativa

En coherencia con `skill-lean-performance` y la ruta mínima Lean Six Sigma (`M07 Indicadores`, `A05 AMEF`, `C01 Plan de Control`), el sistema calcula nativamente estas métricas para el Administrador (`Brief` Secc. 9) y alimenta la Capa Semántica de `D08`:

| Categoría | KPI Operativo | Fórmula Determinística | Línea Base Típica Salón CO (`D01`) | Meta BEAUTY INTELLIGENCE |
|---|---|---|---|---|
| **Flujo y Capacidad (VSM)** | **Ocupación Efectiva por Estación (`EOU`)** | $\frac{\sum \text{Minutos\_Ocupados\_Pagos}}{\sum \text{Minutos\_Disponibles\_Sucursal}} \times 100$ | `45% – 58%` | **`≥ 75%`** (en horas hábiles) |
| **Eficiencia Paralela** | **Tasa de Aprovechamiento de `Processing Gap`** | $\frac{\text{Minutos\_Gap\_Reasignados\_a\_Citas}}{\text{Total\_Minutos\_Processing\_Gap}} \times 100$ | `~0% – 15%` (manual) | **`≥ 55%`** en `Hair/Brow/Skin` |
| **Desperdicio de Espera** | **Índice de Fragmentación (*Tiempo Muerto Invendible*)** | $\frac{\sum \text{Huecos\_Huérfanos} < 25\text{ min}}{\text{Horas\_Turno\_Profesional}}$ | `35 – 60 min/día/prof` | **`≤ 15 min/día/prof`** |
| **Calidad de Agenda** | **Tasa de *No-Show*** | $\frac{\text{Citas\_NO\_SHOW}}{\text{Citas\_CONFIRMED\_Esperadas}} \times 100$ | `15% – 25%` | **`≤ 6%`** (con WA + anticipos) |
| **Confiabilidad (`%C&A`)** | **Puntualidad de Inicio y Cumplimiento de Duración** | $\frac{\text{Citas\_Iniciadas\_y\_Terminadas} \le \pm 10\text{ min}}{\text{Total\_Citas\_COMPLETED}} \times 100$ | Sin medición | **`≥ 88%`** |
| **FinOps / Productividad** | **Ingreso por Hora-Estación (`RevPASH`)** | $\frac{\text{Ingresos\_Netos\_COP}}{\text{Horas\_Estación\_Disponibles}}$ | `$22k–$38k COP/h` *(Nail/Hair)* | **`+20% a +35%`** sobre línea base en 90 días |
| **Recuperación** | **Tasa de Llenado de *Smart Waitlist*** | $\frac{\text{Huecos\_Cancelados\_Reocupados}}{\text{Huecos\_Elegibles\_Cancelados}} \times 100$ | `~10%` (manual) | **`≥ 40%`** |
| **FinOps Cómputo** | **Costo Infraestructura + Mensajería por Cita Completada** | $\frac{\text{Costo\_Cómputo\_Agenda} + \text{WA\_Utility}}{\text{Citas\_COMPLETED}}$ | N/A | **`< $15 COP/cita`** *(agenda SQL determinística + ~3 WA Utility `$8,40 COP`)* |

---

### 7.2 Debate Crítico y Matriz AMEF de Casos Límite (Protocolo Secc. 16)

El paralelismo y las etapas desacopladas aportan un salto enorme de productividad, **pero introducen acoplamientos operativos peligrosos en el piso del salón**. Como Director de Operaciones y Lean, cuestiono cualquier implementación optimista y presento los **5 Modos de Falla Críticos (AMEF — `SEV >= 9` exige Poka-Yoke obligatorio)**:

| ID | Caso Límite / Modo de Falla Operativa | Efecto en Piso y Negocio | `S` | `O` | `D` | `NPR` | Contramedida / Poka-Yoke Obligatorio en el Motor |
|---|---|---|---|---|---|---|---|
| **OP-AMEF-01** | **Efecto Dominó por Retraso en Coloración / Alisado (`SEV=9`):** La clienta llega 15 min tarde o su cabello oscuro exige **25 min extra de decoloración** en `H2_EXPOSITION`. Ese retraso choca con: (a) el turno paralelo reservado en `Uñas` con `E3` a las 10:30, y (b) el **otro corte** que `E1` aceptó atender durante el *gap*, o la reserva del `Lavacabezas` por otro estilista a las 10:45. | Colapso en cascada de 3 agendas simultáneas; clienta con tinte quemado o esperando en lavacabezas ocupado; conflicto físico entre estilistas. | **9** | **7** | **6** | **378** | **1) Buffer adaptativo p75** automático en diagnósticos nuevos (`first_time_color = +15 min` en aplicación). **2) Semaforización en vivo en PWA de Piso:** si `H1_APPLY` no se marca completado en T+0, o si `E1` pulsa botón **"+15 min procesamiento"**, el motor simula instantáneamente el árbol de colisiones y dispara **alerta amarilla/roja** a Recepción sugiriendo: *(a) reasignar el lavado `H3` a un estilista/auxiliar libre o al otro lavacabezas, (b) correr el servicio paralelo `N1` al final de la visita si no hay holgura, o (c) reasignar al cliente del gap de `E1` a un profesional flotante*. **Nunca** auto-cancelar silenciosamente. |
| **OP-AMEF-02** | **Incompatibilidad Química/Cosmética entre Verticales (`SEV=9`):** Clienta reserva Manicure Tradicional + Lavado Capilar en orden invertido, o Limpieza Facial con vapor después de Extensiones de Pestañas. | Daño físico al servicio recién terminado (esmalte dañado o pestañas despegadas en 24h), reclamo, retrabajo gratis (`Muda` de defectos) y pérdida de reputación. | **9** | **6** | **4** | **216** | **Grafo DAG de Precedencia Obligatoria** en `VERTICAL ENGINE` (`HARD_PRECEDENCE` y `HARD_MUTEX`) que **ordena automáticamente** los servicios válidos durante la cotización de slots y bloquea combinaciones destructivas en el portal cliente (solo un Administrador con permiso explícito puede hacer *override* manual en recepción). |
| **OP-AMEF-03** | **Estampida o Rechazo en `Smart Waitlist` (`SEV=7`):** Se libera un hueco de sábado y 20 clientas reciben WhatsApp simultáneo; 19 hacen clic y encuentran el cupo ya ocupado. | Frustración severa de marca, spam percibido y desperdicio de mensajes WhatsApp. | **7** | **6** | **4** | **168** | **Despacho por oleadas escalonadas (Top 3 cada 15 min)** + verificación en vivo antes de generar el link Wompi + respuesta automática de cortesía si el cupo ya fue tomado (*"Otro cliente confirmó hace 2 minutos; sigues en prioridad para el próximo cupo"*). |
| **OP-AMEF-04** | **Bloqueo Fantasma por Google Calendar Externo (`SEV=8`):** Estilista bloquea en su Google Calendar personal una cita médica 10 min después de que una clienta pagó anticipo en la web por ese mismo horario (latencia o carrera de sincronización). | Doble compromiso del estilista; obligación de cancelar una reserva ya pagada por cliente final. | **8** | **5** | **5** | **200** | **Jerarquía de Fuente de Verdad:** BEAUTY INTELLIGENCE manda sobre pagos confirmados. Si un evento `Busy` entrante de Google Calendar colisiona con una cita `CONFIRMED/IN_PROGRESS`, el sistema **NO** cancela la cita pagada; crea una **Incidencia Crítica de Conflicto** con alerta Push al Administrador y al Profesional para reasignar profesional o gestionar reprogramación humana asistida. |
| **OP-AMEF-05** | **Discrepancia por Duración Subestimada en Servicios con IA Visual (`SEV=8`):** Clienta selecciona un diseño complejo de uñas 3D en `AI Nail Designer`, pero el catálogo lo asocia a un servicio estándar de 45 min en lugar de 90 min. | Manicurista colapsada 45 min tarde el resto del día; pérdida de margen por cobrar diseño básico. | **8** | **6** | **5** | **240** | **Acoplamiento Obligatorio `Visual-to-Booking` (`D01`):** Cada diseño o nivel de complejidad de `BEAUTY AI ENGINE` lleva metadatos estructurados (`complexity_tier`, `extra_duration_min`, `required_skill_level`), y los diseños complejos pasan por flujo de **validación rápida del profesional** (`Brief` Secc. 8) antes de confirmar precio/duración final si no pertenecen a plantilla estándar. |

---

## 8. Ruta Lean Six Sigma, Decisiones Pendientes y Criterios para `SPEC.md`

### 8.1 Ruta Mínima Lean Six Sigma Aplicada al Motor (`lean-sigma-ms`)
Para no sobre-documentar, la construcción e implantación piloto del Motor de Reservas seguirá esta ruta mínima de 5 herramientas:
1. **`D02 SIPOC` + `M01 Mapa de Proceso TO-BE`:** Flujo punta a punta desde intención WhatsApp/Web hasta `COMPLETED` y cierre de caja diario.
2. **`M07 Indicadores y Línea Base`:** Captura obligatoria durante las primeras 2 semanas de *onboarding* de cada salón piloto (medir línea base real de *no-show*, ocupación y desviación de tiempos antes de ajustar parámetros).
3. **`A05 AMEF` + `I03 Poka-Yoke`:** Incorporar en `SPEC.md` los 5 controles de la Sección 7.2 y `EXCLUDE USING gist`.
4. **`C01 Plan de Control`:** Tablero semanal de control de *no-show*, uso de `processing_gap`, conflictos de recursos y tasa de conciliación de pagos.

### 8.2 Decisiones Pendientes para Aprobación del Gerente y Comité

| ID Decisión | Tema | Alternativas | Recomendación del Director de Operaciones | Actores Involucrados |
|---|---|---|---|---|
| **DEC-OPS-01** | **Ventana de `HOLD_PENDING_PAYMENT` por defecto** | (A) 30 min fijos siempre · (B) **30 min normal / 15 min en horas pico (vie/sáb)** | **Opción B:** Protege conversión en días valle (PSE/Bre-B sin prisa) y evita acaparamiento (`TH-08`) en sábados críticos. | Gerente + Integraciones + Operaciones |
| **DEC-OPS-02** | **Estrategia de `PROCESSING_GAP_TIME` en salón con 1 solo especialista por vertical** | (A) Solo permitir paralelo entre 2 profesionales · (B) **Permitir auto-asignación del mismo profesional polivalente** si tiene el `skill_tag` (ej. estilista que hace color y cejas) | **Opción B:** Maximiza ingresos en estudios boutique de 2–3 puestos donde una misma persona domina varias técnicas. | Gerente + UX/UI + Operaciones |
| **DEC-OPS-03** | **Política de Cancelación / Retracto por defecto en MVP** | (A) Devolución monetaria automática en toda cancelación · (B) **Retracto 100% conforme a Ley 1480 Art. 47 (5 días hábiles pre-servicio) + Saldo a favor / Reprogramación fuera de ventana** | **Opción B:** Cumple estrictamente la ley colombiana sin destruir la caja del salón por fricción bancaria de PSE/Nequi (`D03`/`D04`). | Gerente + Seguridad/Legal + Integraciones |
| **DEC-OPS-04** | **Modo de bloqueo de huecos huérfanos (*Smart Slotting*)** | (A) Ocultar huecos huérfanos `< 25 min` siempre · (B) **Ocultar solo si el salón activa "Modo Compacto" en horas pico; en estándar ordenar por `LeanScore`** | **Opción B:** No frustra a clientes nuevos en días vacíos y optimiza picos en salones maduros. | Gerente + UX/UI + Producto |
| **DEC-OPS-05** | **Descuento de comisión de pasarela en liquidación del profesional** | (A) Siempre asume 100% el salón · (B) **Configurable por contrato de profesional (default: asume el salón en QR Bre-B 1,19%; prorrateable opcional en tarjeta 4,19%)** | **Opción B:** Refleja la realidad contractual heterogénea de Colombia y promueve adopción de QR Bre-B en caja. | Gerente + Financiero + Operaciones |
| **DEC-OPS-06** | **Recalibración dinámica del factor de velocidad $\alpha_p$ del profesional** | (A) Manual por el Administrador · (B) **Sugerido automáticamente tras $\ge 20$ citas `COMPLETED` medidas (con aprobación del Admin)** | **Opción B:** Elimina suposiciones usando datos reales de piso (`M05/M07`), evitando cambios sorpresa sin aprobación humana. | Operaciones + IA/BI + Gerente |

### 8.3 Criterios de Aceptación Verificables Mecánicamente (`SPEC.md` → `verificar.py`)

Estos 10 criterios obligatorios deben integrarse en `SPEC.md` y validarse automáticamente en `verificar.py` por `Director_Calidad_QA_Testing` antes de certificar el Motor de Reservas:

| ID Test | Requisito Verificado | Prueba Automatizada Exigida en `verificar.py` | Criterio `PASS` |
|---|---|---|---|
| **OPS-MVP-01** | **Cuello de botella de recurso compartido** | Escenario simulado: 6 estilistas libres, **2 lavacabezas** ocupados en `[10:25, 10:50)`. Solicitar 3.ª coloración a las `09:00` cuyo lavado cae a las `10:25`. | Motor **excluye** `09:00` y ofrece `09:15`/`09:20` cuando un lavacabezas se libera. |
| **OPS-MVP-02** | **Escenario combinado del Brief (Paralelo + DAG)** | Simular *"Corte + Color + Cejas + Uñas"* con `E1`, `E2`, `E3`. Verificar orden de etapas, inserción de `Cejas (25m)` en `processing_gap (45m)` y bloqueo de `Manicure (50m)` dentro de un gap de `45m`. | Tiempo total `<= 205 min`, `E1` libre en `09:40–10:25`, `0` violaciones del DAG (`Uñas` nunca antes de `Lavado` si `UV_SAFE=false`). |
| **OPS-MVP-03** | **Anti-doble-reserva atómico (`TH-09`)** | Disparar **50 peticiones concurrentes** (`asyncio`/threads) intentando reservar el último lavacabezas o mismo slot de `E1` bajo PgBouncer. | Exactamente **`1` éxito (`201`)** y **`49` rechazos (`409 Conflict`)**; `0` solapamientos en `appointment_stage_allocations`. |
| **OPS-MVP-04** | **Liberación segura de `HOLD` vs. pago retrasado** | Crear `HOLD_PENDING_PAYMENT` con TTL vencido mientras mock Wompi retorna `APPROVED`. Ejecutar job expirador. | El job consulta pasarela y **promueve a `CONFIRMED`** en lugar de marcar `EXPIRED`. |
| **OPS-MVP-05** | **Frontera Ley 1480 Art. 47 (Retracto)** | Cancelar una reserva pagada hace 2 días para cita en 10 días (sin iniciar). Luego cancelar otra comprada hace 10 días para hoy (`< 24h`). | Caso 1 habilita devolución `100%` sin penalidad (`within_retracto = true`); Caso 2 aplica política de cancelación tardía configurada. |
| **OPS-MVP-06** | **Cálculo de `Smart Waitlist` y oleadas** | Cancelar cita de 60 min; tener 6 clientes en espera (4 caben en 60 min, 2 requieren 90 min). | Solo los 4 factibles califican; primera oleada despacha **máximo 3 mensajes Utility**; los 2 de 90 min no son notificados. |
| **OPS-MVP-07** | **Poka-Yoke de Bioseguridad (`Res. 2827/2006`)** | Intentar crear servicio de `Nail/Lash/Skin/Barber` vía API con `cleanup_buffer_min = 0`. | API retorna `422 Unprocessable Entity` exigiendo mínimo de bioseguridad por vertical. |
| **OPS-MVP-08** | **Los 3 esquemas de comisiones + Inmutabilidad** | Liquidar: (A) salario+meta cumplida, (B) 50% neto tras descontar `$12.000` insumo + propina `$10.000`, (C) arriendo silla `$300.000`. Luego cambiar % del prof. B a 60%. | Liquidación B = `(Precio - 12.000) * 0.50 + 10.000 propina intacta`; cambio posterior de regla **no altera** registros `COMPLETED` previos. |
| **OPS-MVP-09** | **No-alteración química y `Alpha` del profesional** | Configurar estilista con `speed_multiplier = 0.80` en servicio de Coloración (`work=40m, processing_gap=45m, cleanup=10m`). | `work` baja a `30–35m`, pero `processing_gap` permanece en **`45m` exactos** y `cleanup` intacto. |
| **OPS-MVP-10** | **Rendimiento FinOps del Motor de Disponibilidad** | Ejecutar consulta de disponibilidad de 7 días para sucursal con 12 profesionales, 200 citas existentes y combo de 3 verticales. | Latencia **p95 `< 150 ms`** sin llamadas externas a LLM ni consultas N+1 a BD. |

---
*Dictamen emitido en modo solo lectura por el Director de Operaciones y Reservas (`Director_Optimizacion_Lean`), 2026-11-29. Sujeto a revisión de Comité, aprobación del Gerente General, formalización en `SPEC.md` y certificación mecánica posterior en `verificar.py` por `Director_Calidad_QA_Testing`.*
