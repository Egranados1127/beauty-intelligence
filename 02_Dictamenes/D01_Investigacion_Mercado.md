# DICTAMEN D01 — INVESTIGACIÓN DE MERCADO Y BENCHMARK COMPETITIVO: BEAUTY INTELLIGENCE (COLOMBIA)

| Campo | Valor |
|---|---|
| **Código de Dictamen** | `D01_Investigacion_Mercado` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Rol Emisor** | Director de Investigación Determinística & Estudios Profundos (Mercado) |
| **Fecha de Corte** | 2026-11-29 |
| **Veredicto Determinístico** | **`Viable con Condiciones`** *(mercado atractivo y white space verificable; inviable lanzar 6 verticales + 4 motores de IA visual simultáneamente en el MVP sin segmentación beachhead ni validación empírica de WTP)* |
| **Tasas de Cambio de Referencia** | **TRM USD/COP:** `$3.498,46` *(vigente 28–30 nov 2026)* `[VERIFICADO: Superfinanciera / La República — https://www.superfinanciera.gov.co | https://www.larepublica.co]` · **Paridad EUR/COP:** `~$3.850` *(rango $3.800–$3.909)* `[VERIFICADO: Wise — https://wise.com]` |
| **Ancla Macroeconómica 2026** | **SMMLV 2026:** `$1.750.905 COP` (+23% YoY) + **Auxilio de Transporte:** `$249.095 COP` = **`$2.000.000 COP/mes`** `[VERIFICADO: Decretos 1469/1470 de 2025 vía Actualícese/SOI — https://actualicese.com]` |
| **Alcance del Entregable** | Alimenta Secciones 1, 2, 3, parte de 4 y 14 del Documento Maestro (Fase 1, sin código) |

---

## Resumen Ejecutivo

El mercado colombiano de belleza y cuidado personal presenta fundamentos macroeconómicos sólidos, pero una estructura operativa altamente fragmentada y presionada en márgenes. Mientras la industria de productos cosméticos y aseo factura **US$6.861 millones** (**US$3.565 millones** en belleza y cuidado personal, creciendo al **8,6%**) `[VERIFICADO: ANDI — https://www.andi.com.co]`, la oferta de servicios (CIIU 9602) supera los **261.000 establecimientos**, de los cuales **~94% son micronegocios** con alta informalidad multidimensional `[VERIFICADO: DANE / Cámaras de Comercio — https://www.dane.gov.co]`. El incremento del **23% en el SMMLV 2026** (`$2.000.000 COP` con auxilio) vuelve crítica la ocupación por silla, el control de inasistencias (*no-shows* del **15%–25%**) y la liquidación transparente de comisiones.

El benchmark verificado de **11 plataformas** revela tres cambios estructurales recientes: (1) **Fresha eliminó su modelo gratuito** y hoy cobra suscripción por profesional (`US$14,95/mes`) más **20%** por cliente nuevo de marketplace; (2) **Citalia (`citalia.co`)** sí existe en Bogotá con precios ultrabajos (`$9.999 COP/mes` individual), pero carece de pasarela de pagos y DIAN; y (3) **WeiBook (`weibook.co`)** y **Bewe (`bewe.ai`)** ya operan asistentes de IA por WhatsApp en Colombia, y WeiBook incluye facturación DIAN desde **US$39/mes** (`~$136.440 COP`).

Sin embargo, **0 de los 11 competidores** integra prueba virtual AR/IA nativa conectada a un motor de reservas combinadas paralelo/secuencial, pagos inmediatos **Bre-B** (>36M usuarios) antifraude y WhatsApp Business API sin márgenes abusivos. El dictamen concluye **`Viable con Condiciones`**: mantener la arquitectura multivertical en el núcleo, pero ejecutar un lanzamiento **beachhead en estudios boutique y salones medianos (2–12 puestos) de Bogotá y Medellín**, priorizando la tríada **Nail + Brow + Lash Studio** antes de escalar a Hair, Barber y Skin.

---

## Top 5 Hallazgos que Impactan Arquitectura o Pricing

| # | Hallazgo Verificado | Impacto Directo en Arquitectura / Producto | Impacto Directo en Pricing / Unit Economics |
|---|---|---|---|
| **1** | **Arbitraje extremo en WhatsApp Business API Colombia (`+57`):** Meta cobra **`US$0,0008`** (`$2,80 COP`) por mensaje *Utility* y **`US$0,0125`** (`$43,73 COP`) por *Marketing* `[VERIFICADO: Meta / WSmartSender — https://developers.facebook.com]`. AgendaPro y Reservo cobran **`$200 COP/mensaje`** en paquetes extra (`71,4x` el costo Meta *Utility*). | Diseñar integración directa a **WhatsApp Cloud API oficial** (sin BSPs con sobrecargos) separando estrictamente plantillas *Utility* (confirmaciones/recordatorios) de *Marketing* (campañas) y aprovechando la ventana gratuita de 72h de *Click-to-WhatsApp Ads*. | Incluir **500–1.000 recordatorios *Utility*/mes sin cargo extra** cuesta `<$2.800 COP/tenant/mes`. Permite atacar frontalmente los costos ocultos de AgendaPro/Reservo manteniendo >95% de margen bruto en mensajería. |
| **2** | **Disrupción de pagos en Colombia con Bre-B + fraude de comprobantes falsos:** Bre-B superó **36M de usuarios y 116M de llaves** en 2026 `[VERIFICADO: BanRep — https://www.banrep.gov.co]`; mientras tanto, los pequeños comercios sufren estafas por pantallazos falsos de Nequi/DaviPlata `[VERIFICADO: Semana — https://www.semana.com]` y Wompi cobra **`2,65% + $700 + IVA`** (`4,82%` efectivo en un anticipo de `$50.000 COP`) `[VERIFICADO: Wompi — https://wompi.com]`. | La capa de pagos debe abstraer múltiples rieles locales (**Wompi/QR 1%, PSE, Nequi Push y Bre-B vía agregador con webhook de conciliación automática**) y jamás depender de capturas enviadas por chat. | Reducir el costo de recaudo de anticipos del `~4,8%` a `≤1,2%` elimina la principal objeción del dueño de salón para activar señas obligatorias en servicios técnicos largos. |
| **3** | **WeiBook y Fresha redefinieron el techo y el piso del mercado en Colombia:** Fresha ya cobra **`US$14,95/profesional/mes`** (`~$261.510 COP` para 5 sillas) sin DIAN `[VERIFICADO: Fresha — https://www.fresha.com]`. WeiBook entrega hasta 10 profesionales + POS + comisiones + **DIAN incluida** por **`US$39/mes`** (`~$136.440 COP`) y plan ilimitado con IA por **`US$99/mes`** (`~$346.348 COP`) `[VERIFICADO: WeiBook — https://weibook.co]`. | **Facturación/POS Electrónico DIAN (CUDE + QR)** dejó de ser un "lujo enterprise": es obligatorio desde julio 2024 para todo contribuyente obligado y Régimen Simple `[VERIFICADO: DIAN — https://www.dian.gov.co]`. Integrarse vía API a un Proveedor Tecnológico DIAN (ej. Alegra/Siigo/BTW/Factus) es mandatorio en el roadmap temprano. | Un SaaS sin diferenciación real no puede cobrar más de `$140.000–$180.000 COP/mes` a un estudio de 5 sillas compitiendo con WeiBook. El *pricing power* de BEAUTY INTELLIGENCE debe anclarse en **conversión incremental (IA visual + WhatsApp conversacional + agenda combinada)**, no solo en calendario. |
| **4** | **Ninguno de los 11 competidores ofrece Prueba Virtual (AR/IA) nativa, pero su costo de inferencia es alto:** 0/11 plataformas analizadas ofrecen try-on nativo de uñas, cabello, cejas o pestañas `[VERIFICADO: búsqueda cruzada — https://weibook.co | https://agendapro.com]`. Proveedores especializados (Perfect Corp, Banuba) cobran por créditos/API o licencias desde `US$49–$1.599+/mes` `[VERIFICADO: Perfect Corp / Banuba — https://www.perfectcorp.com | https://www.banuba.com]`. | **Desacoplar `BEAUTY AI ENGINE`** mediante adaptadores multimodelo y cuotas medidas por tenant (*token/credit ledger*). Evaluar edición generativa asíncrona sobre foto (menor costo/latencia web móvil) frente a AR 3D en tiempo real (alto costo SDK + consumo móvil). Cumplir **Ley 1581/2012** para datos biométricos faciales. | **Prohibido incluir IA visual ilimitada en la tarifa plana.** Monetizar mediante **créditos de IA incluidos por plan + recargas (*overage*)**, garantizando que el costo marginal de inferencia nunca destruya el margen bruto SaaS (objetivo ≥75%). |
| **5** | **Shock salarial 2026 (+23% SMMLV) acelera la profesionalización y modelos de comisión/arrendamiento de silla:** Un empleado formal mínimo cuesta `>$2.000.000 COP/mes` antes de prestaciones/parafiscales `[VERIFICADO: Actualícese — https://actualicese.com]`. | El motor de comisiones y liquidador (`BEAUTY CORE`) debe soportar nativamente los **3 modelos reales en Colombia**: (a) salario fijo + bonos, (b) porcentaje variable por servicio/producto descontando costo de insumo (tintes/acrílico), y (c) arriendo fijo/híbrido de silla. | Posicionar el ROI del software en términos tangibles en COP: **evitar 2 *no-shows* de `$80.000 COP` al mes paga la suscripción completa** del plan negocio. |

---

## 1. Mercado Colombiano de Belleza y Cuidado Personal

### 1.1 Distinción Estructural: Industria Cosmética vs. Servicios de Belleza (CIIU 9602)

Un error frecuente en casos de negocio del sector es sumar o confundir el mercado de manufactura/retail cosmético con el mercado de prestación de servicios personales. Para dimensionar correctamente BEAUTY INTELLIGENCE es obligatorio separarlos:

* **Industria Cosmética y de Aseo (productos manufacturados y retail):** Según la Cámara de la Industria Cosmética y de Aseo de la **ANDI**, las ventas totales del sector en Colombia alcanzaron **US$6.861 millones** (crecimiento del **5,4%**, equivalente al **1,61% del PIB** y más de **61.300 empleos directos**), con exportaciones por **US$1.104 millones** (+11,1%) y un gasto per cápita consolidado cercano a **`$530.000 COP/año`** `[VERIFICADO: ANDI / Tecser / Forbes Colombia — https://www.andi.com.co | https://forbes.co]`. Al aislar exclusivamente el segmento de **belleza y cuidado personal** (excluyendo aseo doméstico y absorbentes), el tamaño asciende a **US$3.565 millones**, con un dinamismo del **8,6%** anual y proyecciones CAGR de **6%–7,5%** `[VERIFICADO: ANDI / Invest in Colombia — https://www.andi.com.co | https://investincolombia.com.co]`. En gasto total de hogares (productos + servicios de cuidado personal), estimaciones sectoriales superan los **`$20 billones COP` anuales** `[VERIFICADO: Nación Paisa / Fenalco — https://nacionpaisa.com]`.
* **Servicios de Peluquería y Tratamientos de Belleza (CIIU Rev. 4 A.C. `9602`):** Es el mercado directamente direccionable (TAM) para BEAUTY INTELLIGENCE. Bajo la clasificación DANE/DIAN, el código **9602** comprende: lavado, corte, peinado, tintura, coloración y alisado capilar; afeitado y arreglo de barba (barberías); manicura, pedicura y uñas artificiales; maquillaje, diseño de cejas y pestañas; depilación y bronceado no invasivo; y tratamientos estéticos faciales/corporales no médicos `[VERIFICADO: DIAN / DANE vía Numbi — https://www.dane.gov.co]`.
* **Fronteras regulatorias excluidas de CIIU 9602 (relevante para `Skin Studio`):** Los tratamientos estéticos bajo supervisión médica o invasivos pertenecen al código **CIIU 8692** (exigen habilitación en salud, historias clínicas normadas y reportes **RIPS**); los tatuajes, piercings y micropigmentación/maquillaje permanente pertenecen al **CIIU 9609**; y el comercio al por menor exclusivo de cosméticos al **CIIU 4773** `[VERIFICADO: Actividades DIAN — https://www.dian.gov.co]`.

### 1.2 Universo de Establecimientos, Formalidad e Informalidad

| Indicador del Mercado de Servicios (Colombia) | Cifra | Etiqueta de Evidencia | Implicación para BEAUTY INTELLIGENCE |
|---|---|---|---|
| **Unidades económicas totales de peluquería y belleza** | **>261.000 establecimientos** | `[VERIFICADO: DANE / Cámaras de Comercio vía La Gran Noticia y Nación Paisa — https://www.dane.gov.co]` | Universo TAM enorme, pero altamente atomizado; requiere filtrado estricto de SAM/SOM. |
| **Participación de micronegocios (<10 ocupados)** | **~94%** (~245.000 unidades) | `[VERIFICADO: DANE EMICRON / Gremios — https://www.dane.gov.co]` | La vasta mayoría opera en autoempleo o economía familiar de subsistencia; no todo el TAM es rentable como cliente SaaS. |
| **Establecimientos medianos, cadenas y estudios consolidados** | **~6%–20%** según corte formal (estimado 15.600–52.000 unidades) | `[VERIFICADO: La República (~80% un dueño / 20% cadenas-estudios) — https://www.larepublica.co]` · `[ESTIMADO: 6% sobre 261.000 = 15.660 unidades no-micronegocio]` | **Núcleo rentable (SAM):** los 15.000–35.000 estudios formalizados o en proceso de formalización con ≥2 sillas. |
| **Informalidad multidimensional en micronegocios urbanos de servicios (IMIE)** | **>87%** en el agregado de micronegocios urbanos | `[VERIFICADO: DANE CENU/IMIE vía Semana — https://www.semana.com]` | Alta fricción de bancarización empresarial y aversión a contratos anuales; exige pagos mensuales flexibles vía Nequi/Bre-B/PSE. |
| **Creación periódica de matrículas mercantiles CIIU 9602** | **>6.800 nuevas matrículas** por periodo medido (Top servicios) | `[VERIFICADO: Confecámaras — https://www.confecamaras.org.co]` | Flujo constante de aperturas (alta rotación / natalidad emprendedora); oportunidad de captación en el mes 0 de apertura. |
| **Stock exacto de matrículas renovadas activas CIIU 9602 en RUES 2026** | Dato abierto consolidado no publicado gratuitamente | `[BRECHA: dato público no disponible; requiere extracción masiva pagada en RUES/Confecámaras o Datos Abiertos por Cámara]` | Cerrar en Fase 2 adquiriendo base RUES filtrada por CIIU 9602 en Bogotá, Medellín, Cali y Barranquilla. |
| **Tamaño económico de peluquerías en Bogotá (referencia local)** | **~$500.000 millones COP/año** | `[VERIFICADO: Fenalco / CCB vía Valora Analitik y La República — https://www.valoraanalitik.com]` | Confirma escala económica suficiente en un solo nodo metropolitano para sostener la fase piloto y Serie Semilla. |

### 1.3 Empleo y Presión de Costos Operativos 2026

En la práctica colombiana de salones y barberías coexisten tres esquemas laborales `[VERIFICADO: La República / MinTrabajo — https://www.larepublica.co | https://www.mintrabajo.gov.co]`: (1) contrato laboral directo (predominante en cadenas, franquicias y spas formales), (2) esquema por comisión porcentual sobre servicio ejecutado (usualmente 40%–60% tras descontar insumos), y (3) arrendamiento de silla o cabina por valor fijo semanal/mensual. `[BRECHA: dato público no disponible sobre el número exacto de ocupados exclusivamente en CIIU 9602 para 2026 en la GEIH/EMICRON desagregada a 4 dígitos]`.

El hito macroeconómico determinante de 2026 es el alza del **23% en el SMMLV** (`$1.750.905 COP` + `$249.095 COP` de auxilio = `$2.000.000 COP` base, antes de carga prestacional y seguridad social que eleva el costo empresa por encima de **`~$2,9–$3,1 millones COP/mes`** `[ESTIMADO: factor prestacional legal colombiano ~1,52x sobre SMMLV + auxilio]`). Esto genera una urgencia directa en dueños de salones formales: cada hora ociosa por huecos de agenda o *no-show* erosiona inmediatamente el punto de equilibrio.

### 1.4 Concentración Geográfica (Proxy CENU 2024 DANE)

El **Censo Económico Nacional Urbano (CENU) 2024** del DANE contabilizó **2.005.613 unidades económicas visibles** en Colombia, donde **comercio (53,1%)** y **servicios (32,3%)** dominan la estructura urbana `[VERIFICADO: DANE / Valora Analitik / Cámara Directa — https://www.dane.gov.co | https://www.valoraanalitik.com]`. Aunque el DANE aún no publica en abierto el cruce municipal exacto a 4 dígitos para CIIU 9602 `[BRECHA: dato público no disponible]`, la distribución urbana CENU ofrece un proxy determinístico de concentración comercial y de servicios:

| Nodo Geográfico | Unidades Económicas Urbanas (CENU 2024) | % Nacional CENU | Estimación Proporcional Establecimientos Belleza (sobre 261.000) | Relevancia Estratégica para BEAUTY INTELLIGENCE |
|---|---|---|---|---|
| **Bogotá D.C.** | **360.565** `[VERIFICADO: DANE/Valora Analitik]` | **18,0%** | **~47.000** `[ESTIMADO: proporción CENU 18%]` | **Prioridad 1A.** Mayor volumen absoluto, mayor densidad de estratos 4–6 y nail/brow studios; ~$500.000M COP/año en peluquerías (Fenalco). |
| **Antioquia (Medellín y Valle de Aburrá)** | **250.574** (Medellín: 118.678) `[VERIFICADO: DANE/Valora Analitik]` | **12,5%** | **~32.600** `[ESTIMADO: proporción CENU 12,5%]` | **Prioridad 1B.** Epicentro estético, sede de Expobelleza, altísima cultura de cuidado personal, turismo estético y alta adopción digital. |
| **Valle del Cauca (Cali)** | **193.974** (Cali: 99.208) `[VERIFICADO: DANE/Valora Analitik]` | **9,7%** | **~25.300** `[ESTIMADO: proporción CENU 9,7%]` | **Prioridad 2.** Fuerte cultura capilar, estética y uñas; tercer clúster nacional. |
| **Santander (Bucaramanga)** | **110.548** `[VERIFICADO: Forbes/Semana]` | **5,5%** | **~14.400** `[ESTIMADO: proporción CENU 5,5%]` | **Prioridad 3.** Alta formalidad relativa en servicios urbanos del oriente colombiano. |
| **Atlántico (Barranquilla)** | **83.911** `[VERIFICADO: Forbes Colombia]` | **4,2%** | **~11.000** `[ESTIMADO: proporción CENU 4,2%]` | **Prioridad 3.** Hub del Caribe, alto gasto estético per cápita en estratos medio-altos. |
| **Eje Cafetero (Pereira, Manizales, Armenia)** | `[BRECHA: dato agregado CENU 2024 no desglosado en fuentes abiertas consultadas]` | `~4%–5%` `[ESTIMADO: peso poblacional/PIB regional]` | **~10.500–13.000** `[ESTIMADO]` | **Prioridad 3.** Cuna de cadenas profesionalizadas como Grupo Fígaro (Pereira) `[VERIFICADO: Forbes — https://forbes.co]`. |
| **Subtotal Top 3 (Bogotá + Antioquia + Valle)** | **805.113** `[VERIFICADO: Valora Analitik]` | **40,1%** | **~104.900** `[ESTIMADO]` | Concentrar GTM inicial en Bogotá y Medellín captura >30% del mercado nacional y >50% del gasto *premium*. |

### 1.5 Ticket Promedio, Frecuencia y Valor Anual por Especialidad (COP)

El gasto anual estimado por cliente recurrente en cada vertical ($G_v$) se modela como:

$$G_v = T_v \times \left(\frac{365}{F_v}\right)$$

donde $T_v$ es el ticket medio representativo en COP (segmento boutique/medio-alto en ciudades principales) y $F_v$ es el intervalo promedio de recurrencia en días.

| Especialidad (Vertical Brief) | Servicios Representativos | Rango de Precio Mercado Colombia (COP) | Frecuencia de Visita Típica | Gasto Anual Estimado por Cliente Fiel ($G_v$) |
|---|---|---|---|---|
| **Nail Studio** | Semipermanente (`$45k–$60k`, prom. `$51k`); Acrílicas/Polygel/Soft Gel (`$90k–$130k`, prom. `$111k`) | **`$45.000 – $130.000`** `[VERIFICADO: Glami — https://glami.co]` | Cada **14–21 días** (2–3 semanas) `[VERIFICADO: AgendaPro / Fenalco — https://agendapro.com]` | **`$1.040.000 – $2.080.000 COP/año`** `[ESTIMADO: 17–20 visitas × $60k–$105k prom. mezcla mantenimiento/set]` |
| **Brow Studio** | Perfilado/diseño (`$25k–$35k` en estudio; `$10k–$15k` rápido); Laminado con tinte (`$60k–$90k`) | **`$25.000 – $90.000`** `[VERIFICADO: Fresha / mercado local — https://www.fresha.com]` | Cada **21–35 días** (3–5 semanas) `[ESTIMADO: ciclo crecimiento vello/laminado]` | **`$360.000 – $840.000 COP/año`** `[ESTIMADO: 12 visitas × $30k–$70k]` *(suele combinarse con Nail/Lash)* |
| **Lash Studio** | Extensiones pelo a pelo (`$50k–$90k`); Volumen Ruso (`$100k–$180k+`); Retoque (`$40k–$70k`) | **`$50.000 – $180.000`** `[VERIFICADO: Mia Secret Colombia — https://miasecretcolombia.com]` | Cada **15–21 días** (retoques) `[ESTIMADO: ciclo técnico extensiones 2–3 semanas]` | **`$1.000.000 – $1.600.000 COP/año`** `[ESTIMADO: 2 sets + 14 retoques]` |
| **Hair Studio** | Corte mujer (`$30k–$150k+`); Balayage estándar (`$250k–$400k`); Balayage gama alta (`$450k–$800k+`) | **`$30.000 – $800.000+`** `[VERIFICADO: El Mago del Color / Wikli — https://elmagodelcolor.com]` | Corte: **45–60 días**; Raíz: **30–45 días**; Balayage: **60–90 días** `[VERIFICADO: estudios consumo Colombia]` | **`$1.200.000 – $3.200.000 COP/año`** `[ESTIMADO: 4–6 visitas técnicas/año + cortes/tratamientos]` |
| **Skin Studio** *(No médico CIIU 9602)* | Limpieza facial básica/profunda (`$40k–$80k`); Aparatología/spa alta gama (`$120k–$200k+`) | **`$40.000 – $200.000+`** `[VERIFICADO: Beunik / La Barbería — https://beunik.co | https://labarberiabogota.com]` | Cada **30–45 días** `[ESTIMADO: ciclo renovación celular 28–30 días]` | **`$640.000 – $1.920.000 COP/año`** `[ESTIMADO: 8–12 sesiones × $80k–$160k]` |
| **Barber Studio** | Corte barrio (`$15k–$25k`); Corte/ritual barbería premium (`$35k–$60k+`) | **`$15.000 – $60.000+`** `[VERIFICADO: ColombiaMove / WeiBook / La Barbería — https://weibook.co]` | Corte: **21–30 días**; Barba: **7–14 días** `[VERIFICADO: La República / estudios sector]` | **`$540.000 – $1.440.000 COP/año`** `[ESTIMADO: 15–24 visitas × $35k–$60k en segmento premium]` |

> **Lectura de negocio crítica:** Las verticales **Nail + Lash + Brow** generan una **recurrencia de alta frecuencia (14–21 días)** ideal para retención automatizada por WhatsApp y membresías, mientras que **Hair Studio** concentra los **tickets más altos (`$250k–$800k COP`)** y las mayores pérdidas por *no-show* (exigiendo anticipos obligatorios).

### 1.6 Marco Regulatorio Operativo Obligatorio en Colombia

1. **Documento Equivalente Electrónico POS / Factura Electrónica DIAN:** Bajo la **Resolución 000165 de 2023** y **Resolución 000008 de 2024**, todo establecimiento obligado a facturar (incluidos los acogidos al Régimen Simple de Tributación — Grupo 1 peluquerías) que emita tirilla POS debe transmitirla electrónicamente con validación previa (**CUDE + código QR**). Los plazos vencieron entre mayo y julio de 2024; además, **se eliminó el antiguo tope de 5 UVT** para el POS electrónico `[VERIFICADO: DIAN / Siempre Al Día / INCP — https://www.dian.gov.co | https://siemprealdia.co]`.
2. **Protección de Datos Personales y Biometría (Ley 1581 de 2012):** El procesamiento de fotografías faciales o de manos para *Virtual Try-On* (IA visual) y la gestión de consentimientos para campañas de WhatsApp exigen autorización previa, expresa e informada y políticas estrictas de retención/borrado de imágenes (dato sensible biométrico bajo supervisión de la SIC).

---

## 2. Segmentación Empresarial en Colombia

Sobre el universo verificado de **>261.000 establecimientos** (94% micronegocios) `[VERIFICADO: DANE/Cámaras]`, se construye la matriz de segmentación de los 7 perfiles empresariales del país:

| Segmento Empresarial | Peso / Volumen Estimado en Colombia | Dolores Principales | Herramientas Actuales Predominantes | Madurez Digital | Capacidad / Disposición de Pago (COP/mes) | Prioridad BEAUTY INTELLIGENCE |
|---|---|---|---|---|---|---|
| **1. Profesional independiente / domicilio** *(autoempleo, 1 persona)* | **~55%–65%** (~145.000–170.000) `[ESTIMADO: mayoría del 94% micronegocios EMICRON]` | Saturación de chats WhatsApp en horario no laboral; plantones sin respaldo; confusión de ingresos personales vs. negocio; informalidad total. | WhatsApp personal, Instagram DM, cuaderno físico, Nequi/efectivo. | **Baja** *(smartphone-only, sin PC)* | **Muy baja** (`$0–$35.000`) `[HIPÓTESIS: validar; ancla Citalia $9.999 y WeiBook $52.477]` | **Baja en Fase 1** *(alto churn, alto costo soporte, bajo ARPU).* Evaluar plan *self-serve* en Fase 3. |
| **2. Estudio boutique pequeño (1–3 puestos)** *(ej. estudio de uñas, cejas/pestañas o colorista)* | **~20%–25%** (~52.000–65.000; ~15.000–20.000 en estratos 4–6 urbanos) `[ESTIMADO]` | Dueña atiende clientes y administra a la vez; pierde 20%–25% citas por *no-show*; le cuesta liquidar comisiones; necesita diferenciarse en Instagram. | WhatsApp Business básico, Instagram, Excel/cuaderno; adopción incipiente de Citalia/Fresha/Beunik. | **Media** *(fuerte en redes sociales, débil en ERP/finanzas)* | **Media** (`$70.000–$160.000`) `[HIPÓTESIS: validar]` | **ALTA (Beachhead 1A)** en subsegmento urbano de ticket medio-alto. |
| **3. Salón mediano (4–12 puestos)** *(multiespecialidad o especializado consolidado)* | **~6%–8%** (~15.000–21.000 establecimientos) `[ESTIMADO: cruce 94% micro vs. 20% consolidados La República]` | Caos en **servicios combinados** (cabello + uñas + cejas); cálculo complejo de comisiones con descuento de tintes/insumos; robo hormiga de inventario; obligatoriedad **POS DIAN**; presión salarial SMMLV 2026. | AgendaPro, WeiBook, Bewe, Fresha o híbrido Excel + Siigo/Alegra + recepcionista en WhatsApp. | **Media-Alta** *(tiene recepción/PC/tablet y contador externo)* | **Alta** (`$160.000–$380.000`) `[HIPÓTESIS: validar]` | **MÁXIMA (Beachhead 1B — Core ICP).** Mejor relación LTV/CAC y necesidad real del ecosistema multimódulo. |
| **4. Cadena multisucursal / franquicia** *(3 a 40+ sedes; ej. Super Wow, Grupo Fígaro)* | **<1%** (~300–800 marcas / ~2.500–5.000 locales) `[ESTIMADO]` | Estandarización de precios y calidad entre sedes; consolidación financiera multi-NIT/franquiciado; rotación de talento; fidelización unificada y membresías cross-sede. | Desarrollos propios (apps nativas como Super Wow), AgendaPro Pro, WeiBook Unlimited, ERPs contables. | **Alta** *(gerencia operativa y área de TI/marketing)* | **Muy Alta** (`$350.000–$1.200.000+` total red o `$120k–$250k/sede`) `[HIPÓTESIS: validar]` | **Media en Fase 1 / Alta en Fase 2** *(ciclo de venta B2B largo 3–6 meses y exigencias custom; validar tras probar producto en salones medianos).* |
| **5. Nail Bars especializados** *(4–15 estaciones de mani/pedi + cejas/pestañas)* | Subsegmento en expansión dentro de 2, 3 y 4 (~4.000–8.000 locales urbanos formales) `[ESTIMADO]` | Altísima rotación de turnos cortos (45–75 min); asignación de estaciones (silla pedicure vs. mesa manicure); venta cruzada con cejas/pestañas en paralelo; dificultad para que la clienta elija diseño rápido. | Fresha, Beunik, AgendaPro, WeiBook, WhatsApp manual. | **Media-Alta** *(público joven, muy visual en IG/TikTok)* | **Media-Alta** (`$150.000–$350.000`) `[HIPÓTESIS: validar]` | **MÁXIMA (Vertical Estrella Piloto).** Caso de uso perfecto para AI Nail Designer + combos paralelos. |
| **6. Barberías (tradicionales vs. premium)** | Masivo en barrio; **~3.000–6.000 barberías premium** (4–10 sillas en centros comerciales/zonas rosa) `[ESTIMADO]` | *Tradicionales:* cero presupuesto software. *Premium:* picos extremos viernes-sábado, alta rotación de barberos, demanda de membresías mensuales (corte+barba), gestión de fila/espera y bebidas/productos. | *Tradicional:* sin software. *Premium:* Booksy, Beunik, WeiBook, Fresha. | *Tradicional:* Baja. *Premium:* **Media-Alta** | *Tradicional:* `$0–$25k`. *Premium:* **`$120.000–$280.000`** `[HIPÓTESIS: validar]` | **Alta en Ola 2** *(segmento premium con membresías; evitar barrio low-cost).* |
| **7. Centros de estética y spas** *(faciales, corporales, cabinas, aparatología)* | ~6.000–12.000 centros urbanos (mezcla CIIU 9602 no médico y CIIU 8692 médico) `[ESTIMADO]` | Gestión de **paquetes de sesiones** (ej. 10 sesiones reductores/faciales), cruce de **cabina + máquina + esteticista**, fichas de evolución fotográfica, consentimientos informados y (en 8692) **RIPS**. | Reservo, AgendaPro Premium, Bewe, WeiBook Flex. | **Media-Alta** | **Alta** (`$180.000–$450.000`) `[HIPÓTESIS: validar]` | **Media-Baja en Fase 1 (Ola 3).** Requiere módulos de paquetes de sesiones y fichas clínicas; evitar 8692/RIPS en MVP. |

---

## 3. Comportamiento del Cliente Final Colombiano

### 3.1 Conectividad, Descubrimiento y Hábitos de Reserva

Según los informes **DataReportal Digital Colombia 2025/2026**, Colombia cuenta con **53,2–53,6 millones de habitantes** (~83% urbanos), **41,7–43,7 millones de usuarios de internet** (**77,8%–80,9%** de penetración), **78–83 millones de conexiones móviles** (>145% densidad) y **37,7 millones de identidades activas en redes sociales** (~90% de internautas) `[VERIFICADO: DataReportal / MinTIC / Branch — https://datareportal.com | https://www.mintic.gov.co]`:

* **WhatsApp (el sistema operativo comercial de Colombia):** Alcanza una penetración del **91%–92%** entre los usuarios de internet colombianos, siendo el canal dominante para atención, cotización y reserva en belleza `[VERIFICADO: DataReportal / MinTIC — https://datareportal.com]`.
* **Instagram (el portafolio de decisión estética):** Penetración del **83%–86%** entre internautas y alcance publicitario de **21,5–22,5 millones de usuarios** `[VERIFICADO: DataReportal — https://datareportal.com]`. En Colombia, el cliente final valida la calidad de un colorista, lashista o nail artist revisando sus *Reels*, historias destacadas con precios y fotos de trabajos reales antes de escribir por DM o saltar al enlace de WhatsApp en la bio.
* **TikTok (motor de tendencias virales):** **~74%** de penetración entre internautas (y >90% de alcance en adultos conectados) `[VERIFICADO: DataReportal — https://datareportal.com]`, detonando picos repentinos de demanda de técnicas específicas (ej. *soft gel*, laminado de cejas, cortes *mullet/fade*, *balayage* miel).
* **Google Maps y Voz a Voz:** Decisivos para búsquedas de proximidad inmediata (*"barbería cerca"*, *"nail spa Chapinero"*), donde el volumen y puntaje de reseñas verificadas definen la conversión.
* **Fricción crítica frente a apps nativas:** El consumidor colombiano presenta alta resistencia a descargar una aplicación exclusiva por cada salón o crear cuentas con contraseña solo para pedir un turno de manicura. La experiencia óptima exige **portal web móvil sin instalación** (carga rápida desde enlace en bio de IG/WhatsApp/Google Maps) y **reserva conversacional asistida dentro de WhatsApp**.

### 3.2 Medios de Pago en Colombia (Radiografía 2026)

El ecosistema de pagos colombiano atraviesa la mayor transformación de su historia reciente, combinando persistencia del efectivo con explosión de transferencias inmediatas:

| Instrumento de Pago | Adopción / Participación Verificada en Colombia (2026) | Fuente | Relevancia para Salones y Anticipos |
|---|---|---|---|
| **Efectivo** | **65,7%** de las transacciones y **64,8%** del valor (cayó **13,8 pp** entre 2023 y 2026; era ~90% en 2019). | `[VERIFICADO: BanRep EPBMIP vía Colombia Fintech — https://www.banrep.gov.co | https://colombiafintech.co]` | Sigue siendo el medio dominante en el pago presencial en caja (especialmente tickets <`$50.000 COP`), pero inservible para anticipos remotos. |
| **Transferencias electrónicas** | **26,1%** como instrumento principal en valor en 2026 (vs. **3,3%** en 2019). El **74%** de comercios las acepta. | `[VERIFICADO: BanRep EPBMIP — https://www.banrep.gov.co]` | Medio predilecto para pagos en salones boutique, pero hoy operado manualmente enviando pantallazos por WhatsApp (expuesto a fraude). |
| **Billeteras digitales (Nequi, DaviPlata, dale!, Movii)** | **>54 millones de usuarios registrados** (uso simultáneo múltiple). Nequi ya opera como neobanco independiente del Grupo Cibest. | `[VERIFICADO: Occidente / El Colombiano / DaviPlata — https://www.elcolombiano.com | https://www.daviplata.com]` | Obligatorio para cualquier flujo de anticipo y pago de suscripción SaaS en Colombia. |
| **Bre-B (Pagos Inmediatos Interoperables BanRep)** | Operativo desde el **6 de octubre de 2025**. Al cierre de 2026 supera **36M de usuarios**, **116M de llaves** y **>240 entidades** interconectadas 24/7, con alta concentración de pagos `<$50.000 COP` vía llave o QR. | `[VERIFICADO: Banco de la República / El Colombiano — https://www.banrep.gov.co | https://www.elcolombiano.com]` | **Game-changer absoluto para anticipos y checkout:** permite pagar señas de `$20k–$100k COP` en segundos desde cualquier banco o billetera sin tarjeta de crédito. |
| **PSE (ACH Colombia)** | Puente líder de débito bancario online en **>35.000 comercios electrónicos**. | `[VERIFICADO: PSE / Símbolo Interactivo — https://www.pse.com.co]` | Esencial para tickets altos (balayage, paquetes, membresías) y cobro de suscripciones SaaS. |
| **Tarjetas (Débito y Crédito)** | Débito **6,8%** y Crédito **2,3%** como instrumento principal en valor. | `[VERIFICADO: BanRep EPBMIP — https://colombiafintech.co]` | Baja penetración relativa frente a EE.UU./Europa: exigir tarjeta de crédito para guardar *card-on-file* (como Booksy/Fresha/Vagaro) **bloquea a la mayoría del mercado colombiano**. |

* **Alerta de seguridad comercial (Fraude de comprobantes falsos):** En Colombia se han masificado aplicaciones apócrifas que falsifican pantallas de transferencia exitosa de Nequi y DaviPlata `[VERIFICADO: Semana — https://www.semana.com]`. Una pasarela integrada con confirmación por *webhook* (o QR dinámico con conciliación automática) resuelve un dolor real y agudo en la recepción del salón.

### 3.3 Inasistencias (*No-Shows*) y Psicología del Anticipo

* **Magnitud del problema:** Sin automatización, la tasa de inasistencias en salones de belleza oscila entre **15% y 40%** a nivel industria, situándose típicamente entre **15% y 25%** en salones colombianos/LatAm que agendan por cuaderno o WhatsApp manual `[VERIFICADO: SoyTecca / Citalvo — https://citalvo.com]`.
* **Impacto de recordatorios interactivos por WhatsApp:** Enviar confirmación inmediata + recordatorio automático 24h y 2h antes con botones de *Confirmar / Reprogramar / Cancelar* reduce los *no-shows* al rango de **5%–12%** `[VERIFICADO: Citalvo / CitaUno — https://citalvo.com]`.
* **Fricción ante anticipos (20%–50%):** El consumidor colombiano desconfía de transferir dinero por adelantado a comercios desconocidos o sin política clara de reembolso/reprogramación, y el dueño del salón teme perder clientes frente a competidores que no piden seña `[VERIFICADO: ConMotivo / CitaNovaPro — https://conmotivo.com]`. La práctica ganadora verificada no es exigir anticipo universal en el día 1, sino aplicar **reglas condicionales inteligentes**: (a) anticipo del **20%–50%** solo en servicios de alta duración/costo (`>90 min` o `>$150.000 COP`, ej. balayage, extensiones, keratinas), (b) horarios pico (sábados), y (c) clientes marcados automáticamente como reincidentes en inasistencia.

---

## 4. Benchmark Competitivo Verificado

Se auditaron **11 plataformas reales** al 29 de noviembre de 2026: los 7 referentes obligatorios (**AgendaPro, Citalia, Fresha, Booksy, Vagaro, Treatwell, GlossGenius**) más 4 competidores determinantes en Colombia/LatAm (**WeiBook, Bewe, Reservo, Beunik**), con referencia adicional a emergentes locales (**Koibox, Gestabiz, Jeloda**). Todas las equivalencias se calculan a **TRM `$3.498,46 COP/USD`** y **`$3.850 COP/EUR`**.

> **Hallazgos de verificación clave frente a supuestos desactualizados:**
> 1. **Citalia (`citalia.co`) SÍ EXISTE:** Es una plataforma colombiana desarrollada en Bogotá (*Soluciones Citalia S.A.S.*) orientada a pequeños negocios y profesionales independientes desde `$9.999 COP/mes`, pero **no procesa pagos de clientes ni emite facturación DIAN** `[VERIFICADO: Citalia — https://citalia.co]`.
> 2. **Fresha YA NO ES GRATUITA:** Abandonó su histórico modelo de suscripción $0 y ahora cobra planes pagos mensuales por miembro del equipo (`US$19,95` independiente / `US$14,95` por profesional) además de su comisión del **20%** por cliente nuevo de marketplace y cargos por mensajes excedentes `[VERIFICADO: Fresha — https://www.fresha.com]`.

### 4.1 Comparativa de Precios, Modelo Comercial y Costo Real Mensual (Escenario Estudio 5 Profesionales)

Para evitar comparaciones engañosas de precios "desde", se calcula el **Costo Total Mensual Estimado ($CTM_5$)** para un **salón mediano típico en Colombia de 5 profesionales** que requiere: agenda + CRM + POS/comisiones + **300 mensajes WhatsApp/mes** + **Facturación Electrónica DIAN** (cuando exista):

$$CTM_5 = P_{\text{base}}(5) + C_{\text{WhatsApp}}(300) + C_{\text{DIAN}} + C_{\text{IA (opcional)}}$$

| Competidor | Presencia Real Colombia | Planes y Precios Actuales (Moneda Original) | Equivalencia COP (TRM `$3.498,46` / EUR `$3.850`) | Costos Ocultos / Comisiones / Add-ons | $CTM_5$ Estimado Salón 5 Prof. (COP/mes) |
|---|---|---|---|---|---|
| **AgendaPro** `[VERIFICADO: https://agendapro.com]` | **Alta** *(líder histórico LatAm en estética/salones)* | Individual `$29.900`; Básico `$99.000`; Premium `$150.000`; Pro `$510.000` **COP/mes** *(escala por prof.)* | `$29.900 – $510.000 COP` | Solo 50 WA incluidos; +50 WA = `$10.000 COP`; **DIAN = `+$90.000 COP/mes`**; IA Marketing (Charly/Julia) = `+$228.000 COP/mes`. | **`$290.000 COP`** *(Premium + 250 WA + DIAN)* · **`$518.000 COP`** *(con IA)* `[ESTIMADO: fórmula suma add-ons verificados]` |
| **WeiBook** `[VERIFICADO: https://weibook.co]` | **Alta** *(hecho en Colombia, crecimiento fuerte)* | HomeStudio `US$15` (`$12` trim.); Basic (2–3) `US$18`; **Ultra (≤10) `US$39`**; **Unlimited `US$99`** /mes | `$52.477`; `$62.972`; **`$136.440`**; **`$346.348 COP`** | Ultra incluye POS, comisiones y **DIAN sin cobro extra**. Módulos Flex (Wanda AI marketing, reseñas, historias) incluidos en Unlimited o como add-on. | **`$136.440 COP`** *(Ultra con DIAN)* · **`$346.348 COP`** *(Unlimited con IA Flex)* `[VERIFICADO precios base]` |
| **Citalia** `[VERIFICADO: https://citalia.co]` | **Media** *(Bogotá, micro/barrio/indep.)* | Individual `$9.999 COP/mes`; Equipos (Pro/Plus) `~$19.900 COP/prof/mes`; 0% comisión reserva. | `$9.999` (1 prof) · `~$99.500` (5 prof) | **No procesa pagos** de clientes finales ni emite **DIAN** (el salón debe pagar Siigo/Alegra aparte: `+$40k–$90k`). | **`~$99.500 COP`** *(solo agenda/WA/caja interna, sin DIAN ni pasarela)* `[ESTIMADO: 5 × $19.900]` |
| **Bewe** `[VERIFICADO: https://bewe.ai | https://pabau.com]` | **Alta** *(Colombia/LatAm/España)* | Starter (1 prof, sin WA) `US$29`; **Growth (≤5 prof, con WA+IA) `US$59`**; Pro (ilimitado) `US$89` /mes | `$101.455`; **`$206.409`**; `$311.363 COP` | Starter no trae WhatsApp. **DIAN no verificada nativa por defecto** (habitualmente requiere puente contable externo). | **`$206.409 COP`** *(Growth con IA Linda, sin DIAN nativa confirmada)* `[VERIFICADO precio base]` |
| **Fresha** `[VERIFICADO: https://www.fresha.com]` | **Media-Alta** *(uso fuerte en Bogotá/Medellín)* | Independent `US$19,95/mes`; **Team `US$14,95/prof/mes`**; Enterprise (>20) a medida. | `$69.794` (1 prof) · **`$261.510`** (5 prof) | **20% comisión** 1.ª cita nuevo cliente marketplace (mín. `~US$6 ≈ $20.991 COP`); tarjetas `2,2%–3,3% + fijo`; >50 WA/SMS medidos; add-ons insights/retención. **Sin DIAN.** | **`$261.510+ COP`** *(+ comisiones marketplace 20% + mensajes extra; sin DIAN)* `[ESTIMADO: 5 × US$14,95]` |
| **Booksy (Biz)** `[VERIFICADO: https://booksy.com | https://koalendar.com]` | **Media** *(fuerte en barberías urbanas)* | Base (1 prof) `US$29,99/mes` + **`US$20/prof adicional/mes`** (plan único *all-inclusive*). | `$104.919` (1 prof) · **`$384.796`** (5 prof) | **Boost: hasta 30%** comisión 1.ª cita nuevo cliente (incluso tráfico IG si pasa por enlace Booksy con Boost activo). **Sin API WA bidireccional ni DIAN.** | **`$384.796+ COP`** *(+ Boost hasta 30%; sin DIAN)* `[ESTIMADO: US$29,99 + 4×US$20]` |
| **Reservo** `[VERIFICADO: https://reservo.cl]` | **Media-Alta** *(muy fuerte en clínicas estéticas/salud)* | Base desde `~$90.000 COP` / `US$30` (1 prof); escala por profesionales y sedes `[BRECHA: tarifa exacta 5 prof por cotización]`. | Desde `$90.000 – $104.954 COP` (1 prof) | WA add-on: 200 msgs `$40k`, 500 msgs `$80k`, 1.000 msgs `$120k`. DIAN + RIPS (vía BTW): 100 docs `$50k`, 300 docs `$120k`. | **`$300.000–$450.000+ COP`** *(base estimada + 500 WA `$80k` + 300 DIAN `$120k`)* `[ESTIMADO]` |
| **Beunik PRO** `[VERIFICADO: https://beunik.co]` | **Media-Alta** *(barberías y nail spas Colombia)* | Suscripción mensual flexible en COP sin permanencia + app marketplace *Beunik Reservas*. | `[BRECHA: tabla pública exacta no publicada en web; cotización por sillas]` | Opera ecosistema híbrido (marketplace + gestión). DIAN no confirmada nativa por defecto. | `[BRECHA: validar mediante cotización misteriosa en Fase 2]` |
| **Vagaro** `[VERIFICADO: https://www.vagaro.com | https://pabau.com]` | **Marginal** *(accesible web, foco EE.UU./UK/CA)* | Base (1 prof) `US$23,99–$25/mes` + `US$10/prof adicional`. | `$83.928` (1 prof) · `$223.866` (5 prof) | Add-ons `US$10–$40/mes` c/u (MySite, formularios, SMS marketing); pagos EE.UU. `2,29%–2,6% + fijo`. **Sin WA nativo ni DIAN.** | **`$223.866–$360.000+ COP`** *(sin localización Colombia/DIAN)* `[ESTIMADO]` |
| **Treatwell** `[VERIFICADO: https://www.treatwell.com]` | **Nula** *(solo 13–15 países de Europa/UK)* | Treatwell Pro `~€35/mes` (ej. Países Bajos) + marketplace. | `~$134.750 COP/mes` | **25%–35% (+IVA)** comisión 1.ª cita nuevo cliente marketplace + `~2%` prepago online recurrente. | **N/A en Colombia** *(referente global de riesgos de marketplace).* |
| **GlossGenius** `[VERIFICADO: https://glossgenius.com]` | **Nula** *(restringido estrictamente a EE.UU.)* | Standard `US$24` (`$28` mes); **Gold (≤9 prof) `US$48`** (`$56` mes); Platinum (10+) `US$148` (`$168` mes). | `$83.963`; **`$167.926`**; `$517.772 COP` (anual) | Procesamiento EE.UU. plano `2,4% + US$0,15`. No soporta bancos, impuestos ni WhatsApp Colombia. | **N/A en Colombia** *(referente global de UX premium + AI Growth Analyst).* |

> **Otros jugadores locales emergentes verificados en Colombia (referencia de piso de precios):** **Gestabiz** (gratis 1 prof; `$89.900–$159.900 COP/mes` con WA y DIAN), **Jeloda** (desde `$55.000 COP/mes` con comisiones, inventario y DIAN), **ControlAgenda** (desde `$54.900 COP/mes`), **Reservi** (desde `$37.000 COP/mes` + `$90.000` DIAN), y **Koibox** (España/LatAm: Free €0; €15–€55/mes ≈ `$57.750–$211.750 COP`) `[VERIFICADO: Gestabiz / Jeloda / Koibox — https://gestabiz.com | https://jeloda.com | https://koibox.cloud]`.

### 4.2 Matriz Comparativa Funcional Completa (17 Dimensiones)

*Convenciones:* **✅ Nativo completo** · **🟡 Parcial / Add-on pago / Limitado** · **❌ No disponible / No nativo** · **❓ `[BRECHA]` no verificable públicamente**.

| Dimensión Evaluada | AgendaPro | WeiBook | Citalia | Bewe | Fresha | Booksy | Reservo | Beunik | Vagaro | Treatwell | GlossGenius |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **1. Presencia real Colombia** | ✅ Alta | ✅ Alta (Local) | ✅ Media (Bogotá) | ✅ Alta | ✅ Media-Alta | 🟡 Media (Barber) | ✅ Media-Alta | ✅ Media-Alta (Local) | ❌ Marginal | ❌ Solo Europa | ❌ Solo EE.UU. |
| **2. Modelo de cobro** | Suscripción COP + Add-ons | Suscripción USD (plan por rango prof.) | Suscripción COP baja por prof. | Suscripción USD por rango prof. | Suscripción/prof + **20% Mkt** + fees | Suscripción/prof + **≤30% Boost** | Suscripción + paquetes WA/DIAN | Suscripción COP + Marketplace | Suscripción/prof + Add-ons | Suscripción + **25–35% Mkt** | Suscripción plana por banda + 2,4% |
| **3. Agenda multirrecurso (cabinas/sillas/equipos)** | ✅ Sí (`time_resource`) | ✅ Sí (cabinas/estaciones) | 🟡 Básica (por prof.) | 🟡 Config. avanzada | ✅ Sí (salas/equipos) | ✅ Sí (recursos) | ✅ Sí (box/cabinas) | 🟡 Por prof./silla | ✅ Sí (recursos) | ✅ Sí | ✅ Sí (Gold+) |
| **4. Servicios combinados (secuencial / paralelo / *processing time*)** | 🟡 Enlazado secuencial | 🟡 Paquetes/combos | ❌ Agenda simple | 🟡 Citas múltiples | ✅ Bundles + paralelo + *gap opt.* | ✅ **Líder:** *Combo* + *Processing Time* + paralelo | 🟡 Paquetes sesiones | 🟡 Combos básicos | ✅ Hasta 6 servicios + *Gap Time* | 🟡 Combos | 🟡 Combos |
| **5. Anticipos / pagos online locales Colombia** | ✅ Sí (pasarelas locales) | ✅ Sí (Colombia) | ❌ No procesa pagos | ✅ Sí (pasarelas) | 🟡 Tarjeta internacional (sin Bre-B/PSE nativo verif.) | 🟡 Tarjeta (baja adop. CO) | ✅ Sí | 🟡 Enfoque caja local | ❌ Solo EE.UU. | ❌ Europa | ❌ Solo EE.UU. |
| **6. POS e inventario (retail + insumos)** | ✅ Sí (Básico+) | ✅ Sí (Ultra+) | 🟡 Caja/gastos; inv. en Plus | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí |
| **7. Liquidación comisiones profesionales** | ✅ Sí (Básico+) | ✅ Sí (Ultra+) | ✅ Sí (Pro/Plus + arriendo silla) | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | 🟡 Básica | ✅ Sí (Platinum+) |
| **8. CRM y fidelización (puntos, membresías, giftcards)** | ✅ Sí (giftcards en Premium+) | ✅ Sí (*WeiBook VIP* Wallet) | 🟡 Historial básico | ✅ Sí (campañas/CRM) | ✅ Sí (membresías/paquetes) | ✅ Sí | ✅ Sí (puntos/giftcards) | 🟡 Reputación/reseñas | ✅ Sí (membresías) | 🟡 Enfoque marketplace | ✅ Sí (membresías/reviews) |
| **9. WhatsApp oficial (API) vs. links** | 🟡 API (solo 50 incl., luego `$200/msg`) | ✅ API integrada (Basic+/Wanda) | ✅ Recordatorios WA interactivos | 🟡 API (desde Growth US$59) | 🟡 WA/SMS medido tras 50/mes | ❌ Solo link + SMS/Push | 🟡 API por paquetes (`$200/msg`) | ✅ Recordatorios WA + link/QR | ❌ Solo SMS (WA vía Zapier) | ❌ App/SMS/Voz | ❌ Solo SMS (WA vía terceros) |
| **10. IA real hoy (qué hace)** | 🟡 *Charly/Julia* marketing/reservas (add-on `$228k`) | ✅ **Wanda AI** reservas 24/7 WA + campañas | 🟡 Soporte/redacción WA (Claude) | ✅ **Linda AI** agente omnicanal 24/7 (WA/IG/Web) | 🟡 *AI Concierge* + marketing (add-on) | 🟡 *AI Receptionist* + smart reminders | ❌ Sin agente IA destacado `❓` | ❌ Sin agente IA destacado `❓` | ✅ *Vera AI* recepcionista web/SMS | ✅ *Voice AI* llamadas (Twilio) | ✅ **AI Growth Analyst** (BI conversacional) + *Reception* |
| **11. Prueba virtual / AR (uñas, cabello, cejas, pestañas)** | **❌ No** | **❌ No** | **❌ No** | **❌ No** | **❌ No** | **❌ No** | **❌ No** | **❌ No** | **❌ No** | **❌ No** | **❌ No** |
| **12. Multisucursal** | ✅ Sí (Pro) | ✅ Sí (Unlimited) | 🟡 Limitada `[BRECHA]` | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí |
| **13. Multivertical configurable (UX especializada por vertical)** | 🟡 Catálogo genérico (fuerte clínica/estética) | 🟡 Catálogo único multi-rubro | ❌ Plantilla genérica | 🟡 Catálogo multi-rubro | 🟡 Categorías marketplace | 🟡 Fuerte barber/beauty | 🟡 Fuerte médico/estético | 🟡 Barber/nail/salón | 🟡 Multi-rubro fitness/beauty | 🟡 Categorías | 🟡 Fuerte *beauty solo/boutique* |
| **14. Facturación electrónica / POS DIAN** | 🟡 Add-on `+$90.000 COP/mes` | **✅ Incluida desde Ultra (US$39)** | **❌ No** | 🟡 No nativa por defecto (vía contable) | **❌ No** | **❌ No** | 🟡 Add-on BTW (`$50k–$300k` + RIPS) | 🟡 No confirmada nativa `❓` | **❌ No** | **❌ No** | **❌ No** |
| **15. Portal web cliente sin instalar app** | ✅ Sí | ✅ Sí | ✅ Sí (`citalia.co/...`) | ✅ Sí | ✅ Sí (empuja app marketplace) | 🟡 Web + fuerte empuje app | ✅ Sí | 🟡 Link/QR + app Beunik | ✅ Sí (MySite add-on) | 🟡 Web + app | ✅ Sí (destacada UX) |
| **16. Marketplace B2C integrado** | ❌ No | ❌ No | ❌ No | ❌ No | ✅ Sí (20% fee) | ✅ Sí (≤30% Boost) | ❌ No | ✅ Sí (comunidad) | ✅ Sí | ✅ Sí (25–35% fee) | ❌ No (marca propia) |
| **17. Idioma / Soporte local COP** | ✅ Español / COP | ✅ Colombia / USD-COP | ✅ Bogotá / COP | ✅ Español / USD | 🟡 Español / COP-USD | 🟡 Español / USD | ✅ Español / COP | ✅ Colombia / COP | ❌ Inglés / USD | ❌ Europa | ❌ Inglés / USD |

---

## 5. Tendencias Clave de la Industria (2025–2026)

1. **Prueba Virtual (VTO) y Beauty Tech Generativa — del retail cosmético al salón:**
   * Los referentes mundiales son **Perfect Corp. (YouCam AI/AR SDK & REST API)** (líder en maquillaje, cejas, pestañas, coloración capilar, análisis facial de piel y módulos generativos con modelo de pago por créditos/unidades) `[VERIFICADO: Perfect Corp — https://www.perfectcorp.com]`, **Banuba (Face AR / Hand Tracking SDK)** (tracking en dispositivo iOS/Android/Web/Flutter, incluyendo extensión y esmaltado virtual de uñas vía tracking de dedos) `[VERIFICADO: Banuba / GlamAR — https://www.banuba.com | https://glamar.io]`, **ModiFace** (propiedad de L'Oréal, cerrado a ecosistema enterprise) y **PulpoAR** (plugins e-commerce).
   * **Oportunidad y alerta técnica:** Mientras los SDKs enterprise cuestan desde `US$49–$350/mes` en widgets básicos hasta `US$319–$1.599+/mes` o contratos anuales por MAU `[VERIFICADO: AI-Beauty Tech / Banuba — https://ai-beauty.tech]`, **ningún SaaS de gestión de salones** ha cerrado el ciclo *"la clienta sube su foto / prueba 3 estilos de uñas o cejas → aprueba un diseño → la reserva queda creada automáticamente con el código de servicio, duración exacta, insumos requeridos y foto de referencia adjunta en el celular del profesional"*.
2. **IA Agéntica en Agendamiento, Recepción y Analítica Conversacional:**
   * El mercado ya superó los chatbots de menús numéricos ("presione 1 para citas"). Referentes reales como **Linda (Bewe)**, **Wanda AI (WeiBook)**, **GlossGenius AI Growth Analyst** (consultas en lenguaje natural sobre ingresos, retención y clientes VIP) y **Treatwell Voice AI** demuestran que la IA en belleza se está estandarizando en tres frentes: (a) recepción 24/7 en WhatsApp/IG que consulta disponibilidad real y agenda, (b) llenado automático de huecos por cancelación vía listas de espera inteligentes, y (c) analítica conversacional para dueños no técnicos `[VERIFICADO: Bewe / WeiBook / GlossGenius — https://bewe.ai | https://weibook.co | https://glossgenius.com]`.
3. **Social Commerce Conversacional (Instagram/TikTok → WhatsApp):**
   * Con **>91%** de penetración de WhatsApp y **83%–86%** de Instagram en Colombia, más la política de Meta que ofrece **72 horas gratuitas en conversaciones originadas en *Click-to-WhatsApp Ads*** `[VERIFICADO: Meta / DataReportal — https://developers.facebook.com | https://datareportal.com]`, el embudo dominante de adquisición en salones colombianos ya no es SEO tradicional sino *Reel viral → anuncio Click-to-WhatsApp → asesoría IA visual → reserva con anticipo instantáneo*.
4. **Membresías Recurrentes y Paquetes "Beauty 360":**
   * Ante la presión de costos fijos y el salto del SMMLV 2026, cadenas y estudios líderes están migrando de ingresos transaccionales volátiles a **membresías mensuales de mantenimiento** (ej. 2 cortes + 2 barbas/mes en barberías; 2 semipermanentes + 1 perfilado de cejas/mes en nail bars) y paquetes integrados que elevan el ticket por visita `[VERIFICADO: Gastuki / Enlace Comercial — https://gastuki.ai]`.
5. **Profesionalización y Franquiciamiento de Nail Bars y Barberías Premium en Colombia:**
   * El sector cuenta con casos probados de industrialización y expansión internacional nacidos en Colombia: **Super Wow** (nail spa con alta densidad de sedes, app propia y expansión a México), **Magic Nails** (inversiones de `$100M–$400M COP` por local en zonas premium) y **Grupo Fígaro** (nacido en Pereira, con decenas de sedes, academia propia *Figaro Academy* y expansión a EE.UU.) `[VERIFICADO: Forbes / Las2Orillas / Super Wow — https://forbes.co | https://superwow.com.co]`. Esta profesionalización eleva el estándar de exigencia hacia software serio con analítica, trazabilidad y marca blanca.

---

## 6. Análisis de Oportunidades y White Space (Auditoría Red-Team)

### 🔴 Brechas Críticas del Mercado y Supuestos sin Respaldo que Deben Corregirse

1. **Supuesto erróneo de "mercado sin competidores con IA por WhatsApp":** En 2026, **Bewe (Linda AI)** y **WeiBook (Wanda AI)** ya operan agentes conversacionales de reserva por WhatsApp en Colombia, y **AgendaPro** ofrece *Charly/Julia*. Construir "un chatbot de WhatsApp más" NO constituye ventaja defendible por sí solo.
2. **Desconexión entre pagos globales y realidad colombiana:** Fresha, Booksy y Vagaro siguen diseñados sobre tarjetas de crédito (apenas **2,3%** como medio principal en Colombia), mientras que las alternativas locales baratas (Citalia) no procesan pagos ni validan transferencias, dejando al salón vulnerable a *no-shows* y estafas de comprobantes falsos.
3. **Brecha crítica en Facturación/POS Electrónico DIAN:** Con excepción de **WeiBook** (incluida en Ultra US$39) y emergentes pequeños (Jeloda/Gestabiz), los jugadores líderes cobran la DIAN como un impuesto extra punitivo (`+$90.000 COP/mes` en AgendaPro; `$50k–$300k/mes` en Reservo) o simplemente no la soportan (Fresha, Booksy, Citalia, Bewe por defecto).
4. **Inexistencia de UX verdaderamente especializada por vertical:** Todos los competidores en Colombia tratan una cita de balayage (3,5 horas con etapas químicas y *processing time*), una de uñas con diseño artístico (referencia visual + estación manicure/pedicure) y una de cejas/pestañas (ficha de curvatura/pigmento + mantenimiento a 18 días) como el mismo formulario plano de "Servicio + Duración + Profesional".

### 🟡 Duplicidades, Riesgos y Modos de Falla (*Trade-Offs*)

* **Trade-off de Prueba Virtual (AR tiempo real vs. IA generativa sobre foto):** Implementar AR 3D en vivo para 4 verticales (uñas + cabello + cejas + pestañas) mediante SDKs de terceros (Perfect Corp/Banuba) puede generar costos fijos prohibitivos en etapa temprana y fallar en celulares Android gama media/baja comunes en Colombia. Por el contrario, una **IA generativa localizada por foto (inpainting / edición guiada con catálogo real del salón)** reduce barreras de dispositivo y funciona incluso vía WhatsApp, pero introduce **latencia (5–15s)** y riesgo de **alucinación estética** (prometer un resultado que el profesional no puede replicar físicamente).
* **Trade-off de Precio vs. Margen:** Si BEAUTY INTELLIGENCE compite por precio con Citalia (`$9.999 COP`) o WeiBook Basic (`$62.972 COP`), no podrá financiar costos de inferencia IA, soporte de onboarding ni adquisición B2B (CAC).

### 🚀 White Space Defendible de BEAUTY INTELLIGENCE

El verdadero *white space* en Colombia está en la **intersección de 5 capacidades que HOY ningún competidor combina**:

1. **Conversión Visual-a-Reserva (*Visual-to-Booking Loop*):** Primer SaaS en Colombia donde la prueba virtual IA (catálogo de estilos reales realizables por el salón) no es un juguete desconectado, sino el detonante que calcula automáticamente la **duración real, el precio exacto, el profesional habilitado, los insumos** y adjunta el diseño aprobado a la cita.
2. **Motor Nativo de Servicios Combinados Multi-Especialidad + *Processing Time*:** Superar la brecha entre Booksy (que tiene *processing time* y combos paralelos pero no tiene WhatsApp API ni DIAN ni pagos locales) y WeiBook/AgendaPro (localizados en Colombia pero con agendamiento paralelo/por etapas limitado).
3. **Anticipos Sin Fricción sobre Bre-B / QR Dinámico + Antifraude:** Integración nativa con rieles colombianos de bajo costo (**Bre-B / QR 1% / Nequi / PSE**) con conciliación automática por *webhook* para erradicar pantallazos falsos y reducir *no-shows* del 20% al <8%.
4. **WhatsApp Business API Transparente y Nativa (sin sobreprecio 70x):** Aprovechar el costo real de Meta Colombia (`$2,80 COP` *Utility*) para incluir recordatorios interactivos generosos desde planes iniciales y convertir WhatsApp en el CRM operativo completo (confirmación, reprogramación, envío de diseño IA, cobranza de anticipo y reactivación automática según ciclo de la vertical: día 16 en uñas, día 20 en barbería, día 45 en color).
5. **Economía Operativa Localizada 360° (Comisiones + Arriendo de Silla + Puente DIAN):** Diseñado explícitamente para la realidad colombiana post-SMMLV 2026: liquidación automática neta de insumos, control de arriendo de silla y emisión POS Electrónico DIAN (vía integración API con Proveedor Tecnológico autorizado, sin construir un ERP contable desde cero).

### ⛔ Batallas que NO Conviene Pelear

| Batalla a Evitar | Por qué es una Trampa Estratégica | Alternativa Ganadora |
|---|---|---|
| **1. Construir un Marketplace B2C abierto desde Día 1** *(tipo Fresha / Treatwell / Beunik)* | Requiere capital masivo para resolver el problema *chicken-and-egg* en cada ciudad; además, los salones consolidados **odian** pagar comisiones del 20%–35% sobre clientes que ya los siguen en Instagram. | **Modelo *Brand-First* (tipo GlossGenius/Shopify):** darle a cada negocio su propio portal web móvil sin app + embudo Instagram/TikTok/Google Maps → WhatsApp → Reserva con **0% comisión por reserva**. |
| **2. Guerra de precios en el segmento micro/informal (`<$40.000 COP/mes`)** | Citalia (`$9.999`) y herramientas gratuitas dominan el autoempleo informal, donde el *churn* mensual supera el 10%–15% y no hay presupuesto para IA ni pagos digitales. | Concentrar adquisición en estudios con **≥2 profesionales** y facturación mensual `>$8M–$15M COP`, donde `$120k–$300k COP/mes` representa `<1,5%–2%` de los ingresos. |
| **3. Desarrollar motor propio de Facturación Electrónica DIAN / Contabilidad** | Certificarse como Proveedor Tecnológico ante la DIAN exige alta inversión legal, infraestructura de firma XML UBL 2.1 y mantenimiento normativo continuo (Resoluciones DIAN/RIPS). | **Integración API *white-label* o nativa** con operadores colombianos existentes (Alegra, Siigo, Factus, Dataico, BTW) ofreciendo emisión de POS Electrónico en 1 clic desde la caja de BEAUTY INTELLIGENCE. |
| **4. Competir en Clínicas Médicas Estéticas (CIIU 8692 / RIPS) en Fase 1** | Reservo y AgendaPro tienen años de ventaja en odontogramas, historias clínicas normadas por Resolución 1995/1999 y reportes RIPS de MinSalud. | Limitar `Skin Studio` en etapas iniciales a **cosmetología y estética facial no invasiva (CIIU 9602)**, difiriendo cumplimiento médico 8692 a Fase 3+. |

---

## 7. Disposición a Pagar (WTP) y Plan de Validación de Mercado

### 7.1 Bandas de Referencia Verificadas vs. Hipótesis de WTP por Segmento

Anclados en los precios reales verificados en Colombia (`$9.999 COP` Citalia → `$136.440 COP` WeiBook Ultra → `$206.409 COP` Bewe Growth → `$261.510 COP` Fresha 5 prof. → `$290.000–$518.000 COP` AgendaPro 5 prof. con DIAN/IA), se formulan las siguientes hipótesis iniciales de disposición a pagar (**todas requieren validación empírica antes de fijar tarifas definitivas**, conforme a la Sección 14 del Brief):

| Segmento / Plan Conceptual | Rango de Referencia Competidores (5 sillas o equivalente) | Hipótesis WTP Mensual en COP *(sin IVA)* | Propuesta de Estructura de Monetización Sugerida |
|---|---|---|---|
| **Plan Individual (1 prof. — solo *self-serve* en fases futuras)** | `$9.999` (Citalia) – `$69.794` (Fresha) | **`$49.000 – $69.000 COP/mes`** `[HIPÓTESIS: validar con entrevistas + Van Westendorp]` | Suscripción base + 1 vertical + 150 WA *Utility* + cuota mínima créditos IA (ej. 30 renders/mes). |
| **Plan Estudio Boutique (2–4 prof.)** | `$62.972` (WeiBook Basic) – `$150.000` (AgendaPro) | **`$119.000 – $159.000 COP/mes`** `[HIPÓTESIS: validar con Van Westendorp / Gabor-Granger]` | Hasta 4 prof., hasta 2 verticales activas, agenda combinada, 500 WA *Utility*, pasarela anticipos (Bre-B/Wompi), comisiones, 100 créditos IA/mes. |
| **Plan Negocio / Salón Mediano (5–12 prof.)** | `$136.440` (WeiBook Ultra) – `$290.000` (AgendaPro+DIAN) – `$384.796` (Booksy 5 prof.) | **`$219.000 – $299.000 COP/mes`** `[HIPÓTESIS: validar con Van Westendorp / Gabor-Granger]` | Hasta 12 prof., multivertical completo, **puente POS DIAN incluido**, 1.000 WA *Utility*, agente WA IA, membresías/CRM avanzado, 300 créditos IA/mes. |
| **Plan Multisucursal / Cadena (2+ sedes, 12+ prof.)** | `$346.348` (WeiBook Unlimited) – `$510.000+` (AgendaPro Pro) | **`$189.000 – $249.000 COP/sede/mes`** *(mín. 2 sedes, o desde `$399.000 COP` base)* `[HIPÓTESIS: validar con B2B discovery]` | Panel corporativo consolidado, CRM cross-sede, IA Business Director, BI ejecutivo, SLA prioritario, APIs/webhooks. |
| **Add-ons por Consumo Transparente** | AgendaPro WA `$200/msg`; IA `$228k/mes` | **Recargas IA:** paquetes desde `$29.000 COP` (150 créditos) · **WA Marketing:** passthrough Meta + margen moderado (`~$75–$90 COP/msg`) `[HIPÓTESIS: validar con Finanzas y clientes]` | Garantiza **expansión de NRR (*Net Revenue Retention*)** alineada al valor generado sin castigar al cliente por agregar sillas o confirmar citas. |

> **Ancla psicológica de ROI para ventas en Colombia:** En un estudio con ticket promedio de `$80.000 COP`, evitar apenas **3 *no-shows* al mes** (`$240.000 COP`) o lograr **4 ventas cruzadas adicionales** gracias a la prueba virtual y combos (`$240.000+ COP`) cubre al **100%** el Plan Negocio (`~$249.000 COP/mes`), entregando un ROI percibido $>2\text{x}$ desde el primer mes `[ESTIMADO: aritmética unitaria sobre tickets verificados]`.

### 7.2 Plan Concreto de Validación de Mercado Pre-Pricing (6 Semanas)

Antes de escribir código de facturación SaaS o publicar tarifas definitivas, se propone ejecutar este protocolo determinístico de validación en **Bogotá y Medellín**:

1. **Fase V1 — Entrevistas Cualitativas Profundas (*Problem & Solution Discovery*, Semanas 1–2):**
   * **Muestra:** `n = 40` dueños/administradores reales (20 en Bogotá, 20 en Medellín): 15 estudios boutique Nail/Brow/Lash (2–4 puestos), 15 salones medianos multiespecialidad/Hair (4–12 puestos), 5 barberías premium y 5 centros de estética/cadenas.
   * **Protocolo:** Entrevista semiestructurada de 30 min (sin mostrar precio ni pitch al inicio): auditar software actual y gasto real mensual (incluyendo contabilidad DIAN y WhatsApp), tasa real de *no-show*, método actual de cobro de anticipos, fricción con comisiones/SMMLV 2026 y reacción en vivo ante un prototipo Figma clickable de *Visual-to-Booking* + agenda combinada.
2. **Fase V2 — Estudio Cuantitativo de Pricing (Semanas 3–4):**
   * **Muestra:** `n ≥ 200` establecimientos válidos (estratificados por tamaño y vertical; error muestral aproximado $\pm 6{,}9\%$ al 95% de confianza). Canales: pauta Meta dirigida a administradores de páginas de salones en Colombia + bases de cámaras de comercio/asociaciones + red de escuelas/distribuidores de insumos de belleza.
   * **Metodologías obligatorias:**
     * **Van Westendorp Price Sensitivity Meter (PSM):** 4 preguntas canónicas (*demasiado barato / ganga / caro pero lo pensaría / demasiado caro*) para hallar el rango aceptable de precios y el *Optimal Price Point (OPP)* por segmento.
     * **Gabor-Granger:** Medición de probabilidad de compra en 5 puntos discretos de precio para modelar la curva de elasticidad e ingreso esperado ($E[R] = P \times \text{Probabilidad}(P)$).
     * **MaxDiff (Best-Worst Scaling):** Jerarquizar qué funcionalidades realmente mueven el WTP (ej. WhatsApp automatizado vs. Prueba Virtual IA vs. POS DIAN vs. Anticipos Bre-B vs. Liquidación de comisiones).
3. **Fase V3 — *Smoke Test* y Preventa con Compromiso Real (Semanas 5–6):**
   * Landing page móvil en español colombiano + campaña *Click-to-WhatsApp* (`$3–$5M COP` de presupuesto de prueba) en Bogotá y Medellín ofreciendo programa **Fundadores Piloto** (3 meses al 50% de descuento + onboarding asistido), midiendo: CTR, tasa de agendamiento de demo, y **cartas de intención firmadas o pago simbólico reembolsable** (`$50.000 COP` de reserva de cupo).
4. **Criterios Cuantitativos Go / No-Go (Gate de Aprobación del Gerente):**

| Métrica de Validación | Umbral `🟢 GO` | Umbral `🟡 PIVOTAR` | Umbral `🔴 NO-GO / REDISEÑAR` |
|---|---|---|---|
| **Dolor validado (entrevistas V1)** | ≥70% reporta *no-show* >15% o caos de WhatsApp/comisiones como top-3 dolor | 50%–69% | <50% |
| **WTP Óptimo (Van Westendorp V2 — Estudio 4–12 prof.)** | OPP ≥ `$180.000 COP/mes` | `$120.000 – $179.999 COP/mes` | <`$120.000 COP/mes` *(no sostiene CAC + IA)* |
| **Atributo IA Visual en MaxDiff (V2)** | Top-3 generador de diferenciación o eleva WTP ≥15% | Interés moderado (neutral en WTP) | Percibido como "gimmick" (<10% interés) *(mover IA visual a add-on opcional)* |
| **Compromiso Piloto Real (V3)** | **≥15 salones pagando preventa** o firmando piloto vinculante + CAC de lead calificado ≤ `$150.000 COP` | 8–14 salones (ajustar mensaje/canal) | <8 salones tras 200+ leads cualificados |

---

## 8. Recomendación de Beachhead y Debate Crítico al Brief (Protocolo de Debate)

En estricto cumplimiento de la **Sección 16 (Protocolo de Debate)** del Brief v2.0 y respetando íntegramente las 10 Decisiones Estratégicas aprobadas, este Director presenta un **cuestionamiento fundamentado** sobre una tensión operativa crítica en el alcance inicial:

### 8.1 Contradicción Detectada en el Brief v2.0

El Brief define simultáneamente:
* **Decisión 9:** *"Lanzamiento: MVP integral"* y **Sección 3:** 6 especialidades iniciales (*Nail, Brow, Hair, Lash, Skin, Barber*),
* **Sección 12:** 6 motores de IA (*AI Nail, AI Hair, AI Brow, AI Lash, AI Beauty Advisor, AI Business Director*),
* **Sección 11:** Motor de reservas inteligente con ejecución paralela y secuencial multirrecurso,
* **Regla 17:** *"No ocultar errores funcionales detrás de interfaces bonitas"*, *"No presentar prototipos como productos terminados"* y *"No diseñar interfaces genéricas para todos los verticales"* (UX/UI).

**Diagnóstico Red-Team:** Intentar lanzar comercialmente **las 6 verticales + los 4 diseñadores visuales de IA a la vez en el MVP** genera **4 riesgos fatales de mercado y ejecución**:
1. **Dilución de calidad visual (efecto "juguete"):** La física de renderizado de uñas (segmentación de lecho ungueal en mano), cabello (simulación 3D de corte/balayage por textura y volumen), cejas y pestañas son problemas de visión por computador radicalmente distintos. Lanzar 4 diseñadores mediocres destruye la credibilidad de marca ante estilistas exigentes.
2. **Desenfoque de Go-To-Market (CAC inflado):** Un mensaje publicitario que dice *"software para barberías, spas faciales, nail bars y peluquerías"* compite en el mismo ruido genérico de AgendaPro/WeiBook/Fresha y dispara el CAC.
3. **Trampa regulatoria en `Skin Studio`:** Entrar desde el día 1 en estética facial atrae centros médicos (CIIU 8692) que exigen historias clínicas legales y **RIPS** desde el primer mes, desviando la ingeniería del núcleo de belleza.
4. **Tiempo al mercado (*Time-to-Market*) excesivo:** Construir 6 UX especializadas + 6 agentes IA antes del primer cliente real expone al proyecto a 9–14 meses de desarrollo sin ingresos ni retroalimentación real de campo.

### 8.2 Solución Superior: Arquitectura Multivertical Lista + Despliegue Comercial por Olas (Beachhead)

Proponemos **disociar la arquitectura técnica del lanzamiento comercial** (cumpliendo al 100% las Decisiones 4, 5, 9 y 10 del Brief):

* **En Arquitectura (Día 1 — Sin concesiones):** `CAPA 1 (BEAUTY CORE)` y `CAPA 2 (VERTICAL ENGINE)` se construyen **100% multiempresa, multisucursal y multivertical desde el MVP**, mediante metadatos configurables de verticales, atributos, recursos y reglas de agenda paralela/secuencial, probados mecánicamente con al menos 2–3 verticales activas en simultáneo.
* **En Mercado / Piloto Comercial (Secuencia por Olas):**

| Ola Comercial | Segmento Objetivo (ICP) | Verticales Prioritarias | Geografía | Justificación Cuantitativa y Estratégica |
|---|---|---|---|---|
| **Ola 1 — Beachhead (Meses 1–6 Piloto y Lanzamiento)** | **Estudios Boutique (2–4 puestos) y Salones Especializados Medianos (4–12 puestos)** en zonas de estrato 4–6 | **Tríada `Nail Studio + Brow Studio + Lash Studio`** *(Beauty Studios Integrales)* | **Bogotá** (Chapinero, Usaquén, Chicó, Cedritos) y **Medellín** (El Poblado, Laureles, Envigado) | 1) **Recurrencia máxima:** 14–21 días (3x más ciclos de prueba/retención que Hair). 2) **Sinergia real de combos paralelos/secuenciales:** es habitual hacer manicure + pedicure + cejas/pestañas en una misma visita (valida el motor inteligente de reservas con ticket combinado `$120k–$250k COP`). 3) **Mayor viabilidad de IA visual en Fase 1:** diseño de uñas y simulación de cejas/pestañas sobre foto tienen menor complejidad geométrica y mayor tasa de acierto percibido que simulación de cortes/balayage 3D. 4) **Cero fricción regulatoria RIPS.** |
| **Ola 2 — Expansión de Volumen y Ticket Alto (Meses 7–12)** | Salones de peluquería medianos (5–15 puestos) y **Barberías Premium** (4–12 sillas) | **`Hair Studio` + `Barber Studio`** | Bogotá, Medellín + expansión a **Cali** | Captura los tickets más altos (`$250k–$800k COP` en coloración/balayage, donde los anticipos Bre-B/Wompi y el *processing time* brillan) y el boom de membresías recurrentes en barberías premium. Permite madurar *AI Hair Designer* con datos reales y presupuesto validado. |
| **Ola 3 — Expansión Integral y Cadenas (Mes 13+)** | Centros de estética no invasiva (CIIU 9602), Spas y Cadenas Multisucursal / Franquicias | **`Skin Studio`** + nuevas verticales (Depilación láser, Maquillaje, Bronceo) | Nacional (**Barranquilla, Bucaramanga, Eje Cafetero**) + preparación **México / Chile / Perú** | Demuestra en mercado real la promesa de la Decisión 10 (*agregar verticales sin reconstruir el núcleo*) y entra a cuentas multisucursal con producto probado y casos de éxito locales. |

---

## 9. Riesgos de Mercado y Modos de Falla

| ID | Riesgo de Mercado | Probabilidad | Impacto | Evidencia / Disparador | Mitigación Concreta |
|---|---|---|---|---|---|
| **RM-01** | **Guerra de precios y contraataque de WeiBook / Bewe** | Alta | Alto | WeiBook ya incluye DIAN en US$39 (`~$136k COP`) y Wanda AI en US$99; Bewe opera Linda AI en US$59. | No competir por ser el calendario más barato; diferenciar en **conversión incremental (Visual-to-Booking IA + combos paralelos + Bre-B antifraude)** y demostrar ROI medible en el dashboard del dueño. |
| **RM-02** | **Choque de costos variables de IA visual y WhatsApp Marketing contra ARPU colombiano** | Alta | Crítico | ARPU sostenible en Colombia (`$120k–$280k COP ≈ US$34–$80`) es 3x–4x menor que en EE.UU., pero las APIs de IA generativa/AR cobran en USD. | Arquitectura híbrida con cuotas estrictas de créditos IA por plan, caché semántico de catálogos, modelos eficientes de *inpainting* (evaluados por Director de IA) y *passthrough* transparente de WhatsApp Marketing. |
| **RM-03** | **Resistencia cultural a anticipos online en servicios medianos** | Media-Alta | Medio | Alta cultura de efectivo (**65,7%** transacciones BanRep) y temor de dueños a perder clientes por pedir seña. | Anticipos configurables por regla inteligente (solo tickets >`$120k`, >90 min, sábados o reincidentes) y pago en 2 toques vía **Bre-B / Nequi / QR** sin pedir tarjeta de crédito. |
| **RM-04** | **Alto *churn* por baja disciplina operativa y rotación de estilistas** | Alta | Alto | Alta rotación de personal en salones y baja madurez administrativa en microempresas. | Onboarding guiado ("*White-glove* en 48h": migración de catálogo y agenda), experiencia móvil ultra-simple para el profesional (ver su agenda y sus comisiones diarias en tiempo real genera adopción *bottom-up*). |
| **RM-05** | **Fricción por ausencia de Facturación / POS Electrónico DIAN desde el lanzamiento** | Media-Alta | Alto | Obligatoriedad legal vigente desde 2024 para contribuyentes formales y Régimen Simple; WeiBook ya lo incluye. | Integrar vía API un Proveedor Tecnológico DIAN colombiano desde la fase de lanzamiento comercial para el Plan Negocio (evitando desarrollo propio). |
| **RM-06** | **Rechazo o sanción por privacidad biométrica en IA visual (Ley 1581/2012)** | Media | Alto | Subida de selfies/rostros de clientas para simular cejas/pestañas/cabello constituye tratamiento de imagen/datos sensibles. | Consentimiento explícito granular en el flujo web/WhatsApp, procesamiento efímero con borrado automático configurable (ej. 24h) y prohibición contractual de usar fotos de clientes para reentrenar modelos públicos. |

---

## 10. Brechas de Información (`[BRECHA]`)

En estricto apego al rigor científico, las siguientes cifras **no están disponibles en fuentes públicas abiertas verificables** y deberán cerrarse en las Semanas 1–4 del Plan de Validación antes de aprobar el modelo financiero definitivo (Sección 14):

1. **`[BRECHA-01]` Stock exacto de establecimientos formales activos y renovados en RUES (CIIU 9602) desagregado por ciudad y tamaño (2026):** Las cifras públicas solo confirman >261.000 unidades totales (formales + informales) y >6.800 nuevas matrículas periódicas. *Acción:* Solicitar/adquirir base estructurada CIIU 9602 en Cámaras de Comercio de Bogotá, Medellín y Cali (o portal Datos Abiertos) para dimensionar el SOM exacto por localidad y construir lista de prospección B2B.
2. **`[BRECHA-02]` Desagregación exacta del CENU 2024 para CIIU 9602 y para el Eje Cafetero:** Los resultados preliminares públicos del DANE reportan agregados sectoriales (servicios 32,3%) y totales departamentales principales. *Acción:* Monitorear publicación de microdatos finales CENU DANE.
3. **`[BRECHA-03]` Tarifario completo de Beunik PRO y cotización de Reservo para 5–10 profesionales:** Ambos manejan cotización privada/comercial por sede o sillas. *Acción:* Ejecutar *mystery shopping* documentado (solicitar 2 demos comerciales reales como estudio de 5 sillas en Bogotá).
4. **`[BRECHA-04]` Tarifas comerciales exactas de pasarelas/agregadores para cobro de Bre-B P2M vía API con *webhook* en Colombia:** Aunque Bre-B opera masivamente desde octubre 2025, los fees comerciales B2B dependen de cada entidad/agregador (Wompi, Bold, ePayco, Redeban/Credibanco). *Acción:* Solicitar propuesta técnica y tarifaria directa con Wompi y al menos 2 agregadores más (coordinado con Director de Integraciones).
5. **`[BRECHA-05]` Curvas empíricas de WTP, CAC real en Meta Ads Colombia y retención/churn del sector local:** Toda cifra de WTP de la Sección 7 es hipótesis de trabajo hasta completar las encuestas Van Westendorp / Gabor-Granger (`n ≥ 200`) y el *Smoke Test* de preventa.

---

## 11. Fuentes Verificadas (Corte: 29 de noviembre de 2026)

### A. Organismos Oficiales, Macroeconomía y Regulación Colombia
1. **Superintendencia Financiera de Colombia** — Certificación oficial TRM vigente 28–30 nov 2026 (`$3.498,46 COP/USD`): `https://www.superfinanciera.gov.co` | Referencia prensa económica: `https://www.larepublica.co`
2. **Banco de la República de Colombia** — Sistema de Pagos Inmediatos **Bre-B** (lanzamiento 6 oct 2025, >36M usuarios, >116M llaves, >240 entidades) y Encuesta EPBMIP sobre instrumentos de pago (efectivo 65,7% tx / 64,8% valor; transferencias 26,1%): `https://www.banrep.gov.co` | Síntesis sectorial: `https://colombiafintech.co` | `https://www.elcolombiano.com`
3. **DANE (Departamento Administrativo Nacional de Estadística)** — Censo Económico Nacional Urbano (CENU 2024: 2.005.613 UE urbanas; servicios 32,3%; distribución Bogotá/Antioquia/Valle/Santander/Atlántico), EMICRON e IMIE (>87% informalidad multidimensional micronegocios): `https://www.dane.gov.co` | Cobertura económica: `https://www.valoraanalitik.com` | `https://forbes.co` | `https://www.semana.com`
4. **Confecámaras & RUES** — Dinámica empresarial y Registro Único Empresarial y Social (CIIU 9602 *Peluquería y otros tratamientos de belleza*): `https://www.confecamaras.org.co` | `https://www.rues.org.co`
5. **DIAN (Dirección de Impuestos y Aduanas Nacionales)** — Documento Equivalente Electrónico POS (Resoluciones 000165 de 2023 y 000008 de 2024, obligatoriedad 2024–2026, eliminación tope 5 UVT, CUDE/QR): `https://www.dian.gov.co` | Análisis técnico: `https://siemprealdia.co` | `https://incp.org.co`
6. **SMMLV 2026 Colombia** — Decretos 1469 y 1470 de 2025 (`$1.750.905 COP` + `$249.095 COP` auxilio transporte): `https://actualicese.com` | `https://www.alcaldiabogota.gov.co`

### B. Gremios, Industria de Belleza, Consumo Digital y Pagos Colombia
7. **ANDI (Cámara de la Industria Cosmética y de Aseo)** — Cifras de ventas sectoriales (US$6.861M total; US$3.565M belleza y cuidado personal, +8,6%; exportaciones US$1.104M; gasto per cápita `$530.000 COP`): `https://www.andi.com.co` | `https://investincolombia.com.co` | `https://forbes.co`
8. **DataReportal & MinTIC** — *Digital Colombia 2025/2026* (población, internet 77,8%–80,9%, WhatsApp >91%–92%, Instagram 83%–86%, TikTok ~74%): `https://datareportal.com` | `https://www.mintic.gov.co`
9. **Ecosistema de Pagos y Tarifas Locales** — Wompi (`2,65% + $700 + IVA`; QR `1% + IVA`): `https://wompi.com` | PSE (>35.000 comercios): `https://www.pse.com.co` | DaviPlata: `https://www.daviplata.com`
10. **Precios Locales de Servicios, Cadenas y No-Show** — Glami Colombia (precios uñas): `https://glami.co` | Mia Secret Colombia (pestañas): `https://miasecretcolombia.com` | La Barbería Bogotá: `https://labarberiabogota.com` | Super Wow: `https://superwow.com.co` | Citalvo (tasas *no-show*): `https://citalvo.com` | Paridad EUR/COP: `https://wise.com`

### C. Competidores Auditados y Plataformas Tecnológicas
11. **AgendaPro** (planes COP, DIAN add-on, WhatsApp, Charly/Julia IA): `https://agendapro.com`
12. **Citalia** (Soluciones Citalia S.A.S., Bogotá, planes COP, WhatsApp, exclusión pagos/DIAN): `https://citalia.co`
13. **WeiBook** (planes USD HomeStudio/Basic/Ultra/Unlimited, Wanda AI, DIAN incluida): `https://weibook.co`
14. **Bewe** (planes Starter/Growth/Pro, asistente IA Linda): `https://bewe.ai`
15. **Fresha** (transición a suscripción paga Independent/Team, 20% marketplace, pagos, *bundles*): `https://www.fresha.com`
16. **Booksy** (Booksy Biz pricing, Boost ≤30%, *Combo Services*, *Processing Time*): `https://booksy.com`
17. **Reservo** (planes base Colombia, paquetes WhatsApp, DIAN + RIPS vía BTW): `https://reservo.cl`
18. **Beunik PRO** (marketplace + gestión Colombia, recordatorios WhatsApp, comisiones): `https://beunik.co`
19. **Vagaro** (pricing USD, *Service Bundles*, *Gap Processing Time*, *Vera AI*): `https://www.vagaro.com`
20. **Treatwell** (operación exclusiva Europa/UK, comisión 25%–35%, Voice AI): `https://www.treatwell.com`
21. **GlossGenius** (operación exclusiva EE.UU., planes Standard/Gold/Platinum, AI Growth Analyst): `https://glossgenius.com`
22. **Competidores locales complementarios:** Gestabiz (`https://gestabiz.com`), Jeloda (`https://jeloda.com`), Koibox (`https://koibox.cloud`).
23. **Meta WhatsApp Business Platform** (tarifas por mensaje entregado Colombia `+57`: Utility `US$0,0008`, Marketing `US$0,0125`, 72h gratis Click-to-WhatsApp): `https://developers.facebook.com`
24. **Proveedores Beauty AR / Virtual Try-On:** Perfect Corp. YouCam SDK/API (`https://www.perfectcorp.com`), Banuba Face/Hand AR SDK (`https://www.banuba.com`), GlamAR (`https://glamar.io`).

---
*Firmado en modo solo lectura y auditoría determinística — Director de Investigación de Mercado (`D01_Investigacion_Mercado`), 2026-11-29.*
