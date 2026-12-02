# DICTAMEN D03 — INTEGRACIONES, WHATSAPP BUSINESS PLATFORM, PAGOS Y CONECTIVIDAD EXTERNA (BEAUTY INTELLIGENCE)

---

## Ficha de Dictamen

| Campo | Valor |
|---|---|
| **ID del Dictamen** | `D03_Integraciones_WhatsApp_Pagos` |
| **Proyecto** | BEAUTY INTELLIGENCE — SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Mercado inicial / Moneda** | Colombia (`COP`, zona horaria `America/Bogota`) — arquitectura preparada para expansión LATAM |
| **Director Responsable** | Director de Integración de Sistemas y Automatización (`Director_Integracion_RPA`) |
| **Nivel SDD / Estado** | **N0 — Descubrimiento / Diseño Documental** (Nivel objetivo en construcción: **N3 — Producción Crítica**, por manejo de dinero, PII y conectores oficiales) |
| **Fecha** | 2026-11-29 |
| **TRM de referencia** | `$3.500 COP/USD` (anclada a TRM oficial vigente `$3.498,46 COP/USD` `[VERIFICADO: Superfinanciera/BanRep vía wilkinsonpc.com.co — https://www.wilkinsonpc.com.co]`) |
| **Estado de certificación** | 🟡 **Propuesta Técnica para Debate de Comité y Aprobación del Gerente** (prohibida auto-certificación; contratos ejecutables `SPEC.md`, `CONTRATOS/` y `verificar.py` aún `NO EXISTE`) |
| **Fuentes internas leídas** | `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md` (Secciones 4 Capa 5, 7 y 13), `ESTADO_ACTUAL.md` |

---

## Resumen Ejecutivo

BEAUTY INTELLIGENCE requiere una Capa 5 de integraciones construida bajo arquitectura **API-first, oficial, multi-tenant y estrictamente asíncrona** (Transactional Outbox + colas + DLQ + idempotencia), evitando a toda costa bots frágiles, conectores no oficiales de WhatsApp o intermediación de fondos de terceros.

Cuatro hallazgos verificados condicionan directamente la arquitectura y la economía unitaria en Colombia:

1. **Reforma de precios de WhatsApp (vigente desde el 1 de octubre de 2026):** Meta cobra por **mensaje entregado** (`$0,0125 USD` Marketing; `$0,0008 USD` Utility/Auth), eliminó la gratuidad de plantillas Utility dentro de la ventana de 24 horas y limitó los mensajes Service gratuitos a **1.000/mes por número** (`$0,0008 USD` después). Conectar directamente a **Meta Cloud API como Tech Provider con Embedded Signup + Coexistence** (soportado en Colombia) ahorra sobrecargos de BSP como Twilio (`+$0,005/msg`, +625% sobre Utility) y permite al salón conservar su app móvil WhatsApp Business sin perder historial ni reputación.
2. **Restricción de Meta a IA de propósito general (2025–2026):** Meta prohíbe chatbots LLM abiertos, pero permite explícitamente agentes acotados al negocio (reservas, catálogo, asesoría de servicios) con escalamiento humano y sin entrenamiento cruzado entre tenants.
3. **Flujo de fondos sin riesgo SARLAFT/tributario:** Para anticipos de clientes (**Flujo A**), recomendamos firmemente el modelo **Cuenta Propia del Negocio (BYO Gateway)** arrancando con **Wompi (Bancolombia)** —incluyendo **QR Bre-B (1% + IVA)** tras el despegue masivo de Bre-B (+36M usuarios)— evitando que BEAUTY INTELLIGENCE recaude fondos de terceros. Para suscripciones SaaS (**Flujo B**), BEAUTY INTELLIGENCE usa su propia cuenta Wompi con tokenización recurrente.
4. **DIAN diferido para salones en MVP:** BEAUTY INTELLIGENCE debe automatizar su **propia** facturación electrónica SaaS desde el Día 1 (vía **Alanube** o **Matias API**), pero diferir el POS Electrónico DIAN de los salones a **Fase 2 (Add-on)**.

---

## Tabla Resumen de Costos Unitarios Verificados (WhatsApp, Pagos, Correo y SMS en COP)

> **Convención cambiaria:** Conversión calculada a **TRM de referencia `$3.500 COP/USD`** (TRM oficial verificada `$3.498,46 COP/USD`). Donde Meta factura directamente en COP locales, se indica la tasa reportada en ratecard local (`~5%` de spread cambiario Meta). Todas las comisiones de pasarelas en Colombia incluyen **IVA del 19% aplicado exclusivamente sobre la comisión** (`Comisión × 1,19`).

| Canal / Servicio | Concepto / Modalidad | Tarifa Base | Costo Unitario COP (incl. IVA en pasarelas) | Evidencia |
|---|---|---:|---:|---|
| **WhatsApp Cloud API (Meta directo)** | Marketing (plantilla entregada, CO `+57`) | `$0,0125 USD` | `$43,75 COP` (Meta COP: `~$46,02`) | `[VERIFICADO: Meta Pricing Oct 2026 — https://developers.facebook.com/docs/whatsapp/pricing ; https://chatsales.app]` |
| **WhatsApp Cloud API (Meta directo)** | Utility (fuera o dentro de ventana 24 h) | `$0,0008 USD` | `$2,80 COP` (Meta COP: `~$2,95`) | `[VERIFICADO: Meta Pricing Oct 2026 — https://developers.facebook.com/docs/whatsapp/pricing ; https://calypso.so]` |
| **WhatsApp Cloud API (Meta directo)** | Authentication (OTP) | `$0,0008 USD` | `$2,80 COP` (Meta COP: `~$2,95`) | `[VERIFICADO: Meta Pricing Oct 2026 — https://developers.facebook.com/docs/whatsapp/pricing]` |
| **WhatsApp Cloud API (Meta directo)** | Service (respuestas libres en ventana 24 h, msgs 1–1.000/mes/número) | `$0,0000 USD` | `$0 COP` | `[VERIFICADO: Meta Pricing Oct 2026 — https://developers.facebook.com/docs/whatsapp/pricing ; https://kommo.com]` |
| **WhatsApp Cloud API (Meta directo)** | Service (msgs 1.001+/mes/número, por burbuja saliente) | `$0,0008 USD` | `$2,80 COP` (Meta COP: `~$2,95`) | `[VERIFICADO: Meta Pricing Oct 2026 — https://developers.facebook.com/docs/whatsapp/pricing ; https://twilio.com]` |
| **WhatsApp Cloud API (Meta directo)** | Entrada gratuita Click-to-WhatsApp Ads (ventana 72 h) | `$0,0000 USD` | `$0 COP` | `[VERIFICADO: Meta Pricing — https://business.whatsapp.com]` |
| **Sobrecosto BSP (ej. Twilio)** | Markup adicional sobre Meta (entrante y saliente) | `+$0,0050 USD` | `+$17,50 COP` (+625% sobre Utility) | `[VERIFICADO: https://open.cx ; https://green-api.com]` |
| **Wompi (Bancolombia)** | Tarjetas / PSE / Nequi / DaviPlata / Link (Plan Avanzado) | `2,65% + $700 + IVA` | Anticipo `$30k`: **`$1.779`** (5,93%) · Ticket `$80k`: **`$3.356`** (4,19%) | `[VERIFICADO: https://wompi.com ; cálculo exacto IVA 19%]` |
| **Wompi (Bancolombia)** | Código QR / QR Bre-B interoperable | `1,00% + IVA` | Anticipo `$30k`: **`$357`** (1,19%) · Ticket `$80k`: **`$952`** (1,19%) | `[VERIFICADO: https://wompi.com ; cálculo exacto IVA 19%]` |
| **Mercado Pago CO** | Inmediato (0 días) / 7 días / 14 días | `3,29% / 2,99% / 2,79% + $800 + IVA` | Ticket `$80k`: **`$4.084`** (0d) / **`$3.608`** (14d) | `[VERIFICADO: https://kytcode.lat ; https://www.mercadopago.com.co]` |
| **ePayco (Davivienda/Davipay)** | Estándar tarjetas / PSE / DaviPlata | `~2,64% + $690 + IVA` | Anticipo `$30k`: **`$1.764`** (5,88%) · Ticket `$80k`: **`$3.334`** (4,17%) | `[VERIFICADO: https://guiadesoftware.com ; https://orbitlabco.com]` |
| **Bold CO** | Tarjetas nac. (`2,99%`) / PSE-QR (`2,89%`) | `% + $900 + IVA` | Ticket `$80k`: **`$3.917`** (tarjeta) / **`$3.822`** (PSE/QR) | `[VERIFICADO: https://bold.co]` |
| **PayU CO** | Tarjetas / PSE estándar | `3,29% + $300 + IVA` | Anticipo `$30k`: **`$1.532`** (5,11%) · Ticket `$80k`: **`$3.489`** (4,36%) | `[VERIFICADO: https://webmarketerpro.com ; https://orbitlabco.com]` |
| **Correo electrónico (Resend Pro)** | Transaccional (`$20/mes` por 50k correos; 3k gratis/mes) | `$0,40 USD / 1.000` | `$1,40 COP` por correo | `[VERIFICADO: https://resend.com ; https://coss.com]` |
| **Correo electrónico (Amazon SES)** | Transaccional (Essentials / À la carte) | `$0,10–$0,16 USD / 1.000` | `$0,35–$0,56 COP` por correo | `[VERIFICADO: https://aws.amazon.com]` |
| **SMS Fallback Colombia** | Twilio (`$0,0592`) / AWS SNS (`~$0,051–$0,07`) / Infobip (`~$0,0052–$0,04+`) | `$0,0052–$0,07 USD` | `$18–$245 COP` (Twilio: **`$207 COP`** = **74×** Utility WA) | `[VERIFICADO: https://twilio.com ; https://aws.amazon.com ; https://tellwing.com]` |

---

## 1. WhatsApp Business Platform (Meta)

### 1.1 Cloud API Directa de Meta vs. Business Solution Providers (BSP)

Meta descontinuó la antigua On-Premises API; toda arquitectura nueva opera sobre **Meta Cloud API** `[VERIFICADO: https://broadnet.me ; https://developers.facebook.com]`. Para BEAUTY INTELLIGENCE, la decisión clave no es "si usar Cloud API", sino **si conectarse directamente como Meta Tech Provider o pagar un intermediario (BSP)**.

| Criterio | Meta Cloud API Directa (Tech Provider) | Twilio | 360dialog | Gupshup / Infobip | YCloud |
|---|---|---|---|---|---|
| **Sobrecargo por mensaje** | **`$0 USD`** (tarifa pura Meta) `[VERIFICADO: https://walytic.com]` | `+$0,005 USD/msg` (entrante y saliente) `[VERIFICADO: https://open.cx ; https://green-api.com]` | `$0 USD` (pass-through) `[VERIFICADO: https://open.cx]` | `~$0,001 USD` o tarifas empaquetadas enterprise `[VERIFICADO: https://mark360.ai ; https://open.cx]` | Bajo/pass-through competitivo `[VERIFICADO: búsqueda mercado 2026]` |
| **Cuota fija por número/salón** | **`$0/mes`** `[VERIFICADO: https://wapi101.com]` | `$0` base (pago por uso) | **`€49–€500+/mes`** por número `[VERIFICADO: https://open.cx]` | Mínimos contractuales enterprise | Suscripción baja por plan |
| **Impacto en SaaS con 500 salones** | **Escalable sin erosión de margen** | Destruye el margen (`+$17,50 COP/msg` incluso en entrantes!) | Inviable (`≥ €24.500/mes` fijos solo por números!) | Fricción comercial y lock-in | Dependencia de tercero en el Core |
| **Embedded Signup + Coexistence** | **Nativo y controlado por BEAUTY INTELLIGENCE** `[VERIFICADO: https://developers.facebook.com]` | Soportado con capa propia | Soportado | Soportado | Soportado |
| **Soporte y tiempo de alta** | Requiere aprobación App Review + Tech Provider (2–6 semanas) `[ESTIMADO: experiencia Meta App Review]` | Arranque en 1 día; soporte pagado | Soporte SLA dedicado | Soporte SLA enterprise | Self-serve rápido |

**Recomendación firme:** **Meta Cloud API Directa registrando a BEAUTY INTELLIGENCE como Meta Tech Provider oficial.** Pagar `€49/mes/número` en 360dialog haría inviable el plan Independiente, y pagar `+$0,005/msg` en Twilio multiplicaría por **7,25×** el costo de cada mensaje Utility/Service en Colombia. Un BSP solo tendría sentido como *plan de contingencia temporal* durante un piloto cerrado si el proceso de Tech Provider se retrasara más de 4 semanas `[HIPÓTESIS: validar tiempo real de aprobación Tech Provider en el Meta Business Portfolio de la empresa constituida]`.

---

### 1.2 Arquitectura Multiempresa SaaS: Tech Provider + Embedded Signup + Coexistence vs. Número Compartido

| Dimensión | Opción A (RECOMENDADA): Tech Provider + Embedded Signup (+ Coexistence) | Opción B (DESCARTADA): Número Compartido de BEAUTY INTELLIGENCE |
|---|---|---|
| **Identidad ante el cliente final** | Cada salón usa **su propio número `+57`**, nombre, logo y perfil de empresa. El cliente habla con *"Nail Studio Rosales"*, no con un bot genérico. | Todos los salones comparten el número *"BEAUTY INTELLIGENCE"*. Confusión de marca; imposible distinguir qué salón escribe si la clienta va a dos negocios. |
| **Aislamiento de reputación y bloqueos** | **Aislamiento total (Blast Radius = 1 tenant).** Si el Salón X hace spam y Meta baja su calidad a Rojo o lo suspende, los otros 499 salones siguen operando intactos. | **Riesgo existencial (Blast Radius = 100%).** Un solo salón abusivo puede degradar la calidad del número global y paralizar las citas de todo el ecosistema SaaS. |
| **Coexistence con WhatsApp Business App** | **Soportado oficialmente en Colombia (`+57`)** `[VERIFICADO: https://mensajes.co ; https://respond.io]`. La estilista o recepcionista sigue respondiendo manualmente desde su celular mientras BEAUTY INTELLIGENCE automatiza citas, recordatorios e IA en el **mismo número**. | Imposible. Obliga al salón a mantener dos números paralelos (uno manual y otro de notificaciones), rompiendo el hilo conversacional. |
| **Tiers y límites de mensajería** | Cada negocio tiene su propio **Meta Business Portfolio** con pool independiente (`250 → 2.000 → 10.000 → 100.000 → Ilimitado` usuarios únicos/24 h) `[VERIFICADO: https://developers.facebook.com ; https://wati.io]`. | Un solo pool compartido donde una campaña grande de una cadena puede agotar el límite diario de los demás salones. |
| **Facturación Meta** | El salón vincula **su propia tarjeta/método de pago en Meta** (cero intermediación financiera ni riesgo de cartera morosa para BEAUTY INTELLIGENCE) O bien BEAUTY INTELLIGENCE usa Credit Line corporativa si decide re-facturar `[VERIFICADO: https://developers.facebook.com]`. | BEAUTY INTELLIGENCE paga toda la factura Meta y debe conciliar y re-facturar el consumo a cada cliente. |
| **Fricción de onboarding** | Media: flujo OAuth popup *Embedded Signup* (~10 min) + verificación comercial opcional para subir de 250 a 2.000/día. | Cero fricción inicial (pero trampa mortal en escala). |

#### Reglas técnicas obligatorias de **WhatsApp Business App Coexistence** (Colombia)
Para el mercado colombiano de belleza, **Coexistence es una ventaja competitiva decisiva**: el 90%+ de las manicuristas, barberías y salones medianos ya operan su relación con clientes en WhatsApp Business App y rechazarían perder la app en su celular `[HIPÓTESIS: validar porcentaje exacto con Director de Investigación de Mercado]`. Sin embargo, impone 5 reglas arquitectónicas no negociables:

1. **Requisitos de elegibilidad:** El número `+57` debe estar activo y con historial previo en la app móvil oficial WhatsApp Business (números vírgenes recién comprados suelen fallar las validaciones automáticas de elegibilidad de Meta) `[VERIFICADO: https://clientify.com ; https://usewhapi.com]`.
2. **Regla de actividad periódica (7–14 días):** El negocio debe abrir la app móvil de WhatsApp Business periódicamente (documentación reciente señala hasta **14 días**, con recomendación operativa conservadora de **cada 7 días**) o Meta desconecta el puente API por seguridad `[VERIFICADO: https://respond.io ; https://clientify.com]`. BEAUTY INTELLIGENCE debe emitir alertas proactivas al administrador si pasan 5 días sin detectar actividad móvil (`smb_message_echoes`).
3. **Consumo obligatorio de `smb_message_echoes`:** Cuando la recepcionista responde desde el celular, Meta emite el webhook `smb_message_echoes` `[VERIFICADO: https://developers.facebook.com]`. Si el backend no procesa este evento, el CRM perderá el contexto de las respuestas humanas y el agente de IA podría responder en paralelo sobre un chat que ya tomó un humano (**regla Poka-Yoke: detectar un echo humano pausa el bot en ese hilo por X minutos**).
4. **Límites técnicos en Coexistence:** Throughput máximo en API de **20 mensajes/segundo (MPS)**; sincronización inicial opcional de hasta **6 meses (180 días)** de chats 1-a-1 (no grupos); listas de difusión móviles pasan a solo lectura; mensajes temporales y *View Once* quedan restringidos `[VERIFICADO: https://dualhook.com ; https://mensajes.co ; https://waiaconnect.com]`. Para cadenas con campañas masivas (>10.000 envíos en pico), recomendar migración a número puro Cloud API (sin Coexistence).
5. **Verificación Comercial de Meta y Tiers (`Portfolio-Level`):** Meta calcula los límites diarios de mensajes iniciados por el negocio a nivel de **Business Portfolio** (`250` sin verificar → `2.000` al completar Meta Business Verification con RUT/Cámara de Comercio exacta carácter por carácter, o al entregar 2.000 plantillas de alta calidad en 30 días → escalamiento automático `10.000 → 100.000 → Ilimitado` manteniendo calidad Media/Alta y ≥50% uso en 7 días) `[VERIFICADO: https://developers.facebook.com ; https://nonito.io ; https://aisensy.com]`. Un salón independiente (90 citas/mes) ni siquiera requiere verificación comercial inmediata para operar bajo el límite de 250 usuarios únicos/día, acelerando el *time-to-value* en MVP.

---

### 1.3 Reforma de Precios Meta para Colombia (Vigente desde el 1 de octubre de 2026)

El modelo histórico de "ventanas de conversación de 24 horas" y "Service gratuito ilimitado" **quedó obsoleto**. Desde el **1 de octubre de 2026**, rigen las siguientes reglas oficiales para destinatarios `+57` (Colombia) `[VERIFICADO: https://developers.facebook.com/docs/whatsapp/pricing ; https://trujotechnologies.com ; https://twilio.com ; https://kommo.com]`:

1. **Facturación estricta por mensaje entregado** (no por conversación). Los mensajes **entrantes** enviados por el cliente son siempre **100% gratuitos**.
2. **Fin de la gratuidad de Utility dentro de ventana 24 h:** Las plantillas **Utility** enviadas incluso dentro de una ventana abierta de atención al cliente de 24 horas **ahora se cobran** a `$0,0008 USD` (`~$2,80–$2,95 COP`) `[VERIFICADO: https://twilio.com ; https://usewhapi.com]`.
3. **Tope mensual en mensajes Service (respuestas libres en 24 h):** Cada número recibe **1.000 mensajes Service gratuitos al mes** (sin acumulación al mes siguiente). A partir del mensaje **1.001**, cada **burbuja saliente** enviada por API o agente IA cuesta **`$0,0008 USD`** `[VERIFICADO: https://kommo.com ; https://gradezilla.org]`.
   - *Nota crítica de diseño:* Las respuestas escritas manualmente desde el teléfono en modo **Coexistence** siguen siendo gratuitas `[VERIFICADO: https://360dialog.com]`, mientras que las enviadas por API cuentan contra el cupo de 1.000 y luego pagan por burbuja. **Prohibido diseñar chatbots "charlatanes" que dividan una respuesta en 4 burbujas cortas**, ya que cuadruplica la factura de Meta `[VERIFICADO: https://trujotechnologies.com]`.
4. **Ventana gratuita por Click-to-WhatsApp Ads (Free Entry Point):** Cuando un cliente inicia el chat desde un anuncio de Facebook/Instagram *Click-to-WhatsApp* o botón CTA de página, se abre una ventana gratuita (72 horas estándar, extensible en ciertos formatos publicitarios) sin cargos por mensaje `[VERIFICADO: https://business.whatsapp.com ; https://gradezilla.org]`.
5. **Descuentos por volumen (solo Utility y Authentication):** A nivel de Business Portfolio: `1–100k` tarifa lista (`$0,0008`); `100k–1M` (-5%); `1M–4,5M` (-10%); hasta `-25%` en `30M+`. Marketing y Service **no** tienen descuentos por volumen `[VERIFICADO: https://calypso.so ; https://manycontacts.com]`.
6. **Cobro directo al negocio vs. Re-facturación por BEAUTY INTELLIGENCE:**
   - **Recomendación MVP (y por defecto):** El negocio vincula su propia tarjeta (crédito o débito habilitada para compras internacionales/COP en Meta Billing Hub) durante Embedded Signup `[VERIFICADO: https://trujotechnologies.com ; https://chatsales.app]`. Meta exige método de pago válido incluso para operar post-cuota gratuita; sin tarjeta, bloquea entregas. Ventaja: BEAUTY INTELLIGENCE **no financia capital de trabajo, no asume riesgo de impago de campañas masivas ni se expone a que Meta le cobre IVA/FX por consumo ajeno**.
   - **Opción Fase 2 (solo Cadenas / Enterprise o salones sin tarjeta):** Modelo prepago de "Bolsa de Mensajes" usando línea de crédito Meta de BEAUTY INTELLIGENCE con saldo en prepago estricto (corte automático al llegar a `$0`).

---

### 1.4 Capacidades Técnicas: WhatsApp Flows, Multimedia IA, Webhooks, Opt-in y Límites de Frecuencia

* **WhatsApp Flows (reserva nativa dentro del chat):** Permite desplegar formularios nativos multipantalla (selección de sede → especialidad → servicio → profesional → fecha/hora) directamente dentro de WhatsApp sin sacar al cliente al navegador `[VERIFICADO: https://thearchitecturedeepdive.blog]`. Soporta modo **endpoint-backed** (Meta consulta en tiempo real nuestro backend con payloads cifrados RSA-OAEP + AES-GCM para mostrar horarios reales disponibles). Ideal para **Fase 2**; en MVP el flujo híbrido (mensaje interactivo con botones/listas + enlace profundo al portal web mobile-first para selección visual de IA y pago de anticipo) reduce riesgo y tiempo de salida.
* **Envío de imágenes (renders de AI Nail/Hair/Brow/Lash Designer):** Cloud API soporta envío nativo de imágenes (`image/jpeg`, `image/png`, hasta 5 MB) vía Media Upload API o URL firmada temporal (SAS Token en Azure Blob Storage con TTL corto). Se recomienda enviar como mensaje interactivo con botón CTA ("Reservar este diseño") dentro de la ventana de 24 h (Service) o como cabecera de imagen en plantilla Utility/Marketing.
* **Seguridad de Webhooks (`X-Hub-Signature-256`):** Cada `POST` de Meta trae el header `X-Hub-Signature-256` (`sha256=<HMAC-SHA256 del raw body usando App Secret>`). El gateway de ingesta DEBE validar sobre los **bytes crudos sin parsear** usando comparación en tiempo constante (`hmac.compare_digest`), encolar y devolver `HTTP 200 OK` en `<50 ms` `[VERIFICADO: https://thearchitecturedeepdive.blog ; https://splashifypro.com]`. *(Nota: Meta exige `HTTP 200` estricto para marcar entrega exitosa del webhook, a diferencia de otros proveedores que aceptan `202` — documentar esta excepción en `SPEC.md`).*
* **Opt-in / Opt-out (Meta + Ley 1581 de 2012 Colombia):** El opt-in para Marketing debe ser explícito, auditable (timestamp, canal, texto aceptado, IP/teléfono) y separado del consentimiento transaccional. Toda plantilla de Marketing debe incluir botón rápido **"No recibir promos" (STOP)** que actualice en <1 segundo la bandera `marketing_opt_in = false` en CRM para evitar reportes de spam que destruyan el *Quality Rating*.
* **Per-User Marketing Template Limits (Error `131049`):** Meta limita dinámicamente cuántas plantillas de Marketing puede recibir cada usuario final según su tasa de lectura e inbox no leído; al excederlo devuelve error `131049` `[VERIFICADO: https://developers.facebook.com ; https://whatflow.io]`. Regla obligatoria: ante error `131049`, **NO reintentar inmediatamente** (esperar mínimo 24–48 h o descartar de esa campaña) para no penalizar la reputación del WABA. Las respuestas dentro de una ventana de 24 h abierta por el usuario están exentas de este tope.

---

### 1.5 Política Vigente de Meta sobre Chatbots e IA en WhatsApp Business API (2025–2026)

Meta introdujo la cláusula **"AI Providers"** en los *WhatsApp Business Solution Terms* (anunciada a finales de 2025 y en vigor durante 2026), prohibiendo el uso de la API para distribuir **asistentes de IA de propósito general** donde el LLM es el producto primario (salvo excepciones regulatorias en Espacio Económico Europeo y Brasil) `[VERIFICADO: https://learnmind.ai ; https://visitoai.com ; https://omago.ai]`.

**Impacto directo en BEAUTY INTELLIGENCE — Qué SÍ y qué NO podemos hacer:**
* ✅ **EXPLICITAMENTE PERMITIDO:** Agentes de IA **orientados a tareas del negocio** (`AI Beauty Advisor` y asistente de citas) que consultan exclusivamente el catálogo del salón, disponibilidad real, precios, políticas de cancelación, gestión de reservas/reprogramaciones y recomendaciones de servicios de belleza del establecimiento `[VERIFICADO: https://aliyun.com ; https://claria-co.com]`.
* ❌ **PROHIBIDO (Riesgo de bloqueo de App Meta):** Permitir que el usuario use el chat del salón como un "ChatGPT abierto" para preguntar temas ajenos al negocio (tareas escolares, noticias, recetas, código) o promocionar un número de BEAUTY INTELLIGENCE como "chatbot de IA general".
* **Guardrails obligatorios en Capa 3 + Capa 5:**
  1. **System Prompt y Router estricto fuera de dominio:** Rechazar cortésmente cualquier consulta fuera del dominio belleza/reservas del tenant.
  2. **Botón/comando permanente de escalamiento humano ("Hablar con una persona")** visible y operativo `[VERIFICADO: https://heymark.ai ; https://claria-co.com]`.
  3. **Cero entrenamiento cruzado:** Prohibido usar transcripciones de WhatsApp de un salón para reentrenar modelos compartidos que beneficien a otros tenants `[VERIFICADO: https://visitoai.com]`.
  4. **Claridad sobre *Meta Business Agent*:** Meta lanzó facturación por tokens para su propio *Meta Business Agent* nativo (julio–agosto 2026) `[VERIFICADO: https://gradezilla.org]`. BEAUTY INTELLIGENCE **NO** debe depender del Meta Business Agent propietario; debe operar con su propio motor multi-proveedor (Capa 3) enviando respuestas estándar vía Cloud API (aprovechando los 1.000 mensajes Service gratuitos/mes/número y evitando lock-in).

---

## 2. Matriz de Casos de Uso y Plantillas de WhatsApp (Los 10 del Brief)

> **Base de cálculo:** Tarifas oficiales Meta Colombia vigentes desde el 1 de octubre de 2026 (`Utility = $0,0008 USD = $2,80 COP`; `Marketing = $0,0125 USD = $43,75 COP`; `Service = $0` en los primeros 1.000 msgs/mes/número y `$0,0008 USD = $2,80 COP` desde el msg 1.001, a TRM `$3.500 COP/USD`). `[VERIFICADO: https://developers.facebook.com/docs/whatsapp/pricing]` + `[ESTIMADO: conversión TRM $3.500]`

| # | Caso de Uso (Brief Secc. 13) | Disparador (Evento de Dominio) | Categoría Meta | Ventana 24 h (CSW) | ¿Requiere Opt-in Explícito? | Costo Unitario (USD) | Costo Unitario (COP) | Nota Operativa / Anti-Bloqueo |
|---|---|---|---|---|---|---:|---:|---|
| **1** | **Confirmaciones** (reserva creada + comprobante de anticipo) | `booking.confirmed` / `payment.approved` | **Utility** (o Service si reservó chateando en ese instante) | Aplica fuera o dentro de 24 h (si es plantilla Utility, **siempre se cobra** desde Oct 2026) | Transaccional (aceptado al reservar) | `$0,0008` (o `$0` si Service ≤1k) | `$2,80` (o `$0`) | Si el cliente acaba de escribir en WhatsApp, enviar confirmación como respuesta libre Service en 1 sola burbuja (gratis dentro de los 1.000/mes). |
| **2** | **Recordatorios** (24 h antes y 2 h antes de la cita) | `scheduler.reminder_24h_due` / `scheduler.reminder_2h_due` | **Utility** (con botones rápidos: *Confirmar / Reprogramar*) | Generalmente **fuera** de 24 h (iniciado por negocio) | Transaccional | `$0,0008` | `$2,80` | **Cero lenguaje promocional** en el texto; si incluyes "y lleva 10% en esmalte", Meta reclasifica la plantilla a **Marketing** (15,6× más cara). |
| **3** | **Reservas** (agendamiento conversacional o vía Flow) | `whatsapp.message_received` (intención reserva) | **Service** (dentro de 24 h; o Flow interactivo) | **Dentro** de 24 h (iniciado por cliente) | Implícito por inicio de chat | `$0` (≤1k/mes) / `$0,0008` (>1k) por burbuja | `$0` / `$2,80` por burbuja | Consolidar respuesta en 1 burbuja con listas/botones interactivos o enlace al portal web (max 3–4 turnos por reserva). |
| **4** | **Reprogramaciones** (iniciada por cliente o por salón) | `booking.rescheduled` | **Utility** (si notifica salón fuera de 24 h) / **Service** (si la pide el cliente en chat) | Fuera de 24 h (salón) / Dentro de 24 h (cliente) | Transaccional | `$0,0008` (Utility) / `$0`–`$0,0008` (Service) | `$2,80` (o `$0`) | Al hacer clic en botón *Reprogramar* del recordatorio, se abre ventana CSW de 24 h donde el bot gestiona el nuevo horario. |
| **5** | **Cancelaciones** (por cliente, no-show o política de reembolso) | `booking.cancelled` / `payment.refunded` | **Utility** | Fuera o dentro de 24 h | Transaccional | `$0,0008` | `$2,80` | Informar explícitamente estado del anticipo (reembolsado, convertido en saldo a favor o retenido según política aceptada). |
| **6** | **Envío de diseños IA** (renders Nail/Hair/Brow/Lash Designer) | `ai_design.generated` / `ai_design.approved_by_pro` | **Service** (si el cliente interactuó en <24 h) o **Utility** (si el profesional valida >24 h después) | Ideal **dentro** de 24 h; si >24 h, plantilla Utility con header `image` | Transaccional (solicitado por cliente) | `$0`–`$0,0008` (Service) / `$0,0008` (Utility) | `$0`–`$2,80` | Usar URL firmada Azure Blob con expiración 24 h + botón CTA *"Agendar este diseño"*. Cero copy promocional si se usa Utility. |
| **7** | **Promociones** (ofertas puntuales, horas valle, combos multivertical) | `campaign.promo_triggered` | **Marketing** | **Fuera** de 24 h | **SÍ — Opt-in Marketing explícito obligatorio** (Ley 1581 + Meta) | `$0,0125` | `$43,75` (`~$46` Meta COP) | Sujeto a *Per-User Marketing Limits* (error `131049`). Incluir botón *"Dejar de recibir promos"* obligatorio. |
| **8** | **Campañas autorizadas** (lanzamientos, cumpleaños, referidos, temporada) | `campaign.batch_dispatched` | **Marketing** | **Fuera** de 24 h | **SÍ — Opt-in Marketing explícito obligatorio** | `$0,0125` | `$43,75` (`~$46` Meta COP) | Segmentar por historial/vertical en CRM (Capa 5); limitar frecuencia por cliente (máx. 2–4 campañas/mes) para proteger Quality Rating. |
| **9** | **Atención automatizada** (FAQs precios, ubicación, preparación, AI Beauty Advisor) | `whatsapp.message_received` | **Service** | **Dentro** de 24 h (iniciado por cliente) | Implícito por inicio de chat | `$0` (≤1k/mes) / `$0,0008` (>1k) por burbuja | `$0` / `$2,80` por burbuja | Cumplir política Meta AI Providers: respuestas acotadas al salón + botón de transferencia a humano + pausa automática si llega `smb_message_echoes`. |
| **10** | **Recuperación de clientes** (win-back 30/60/90 días sin visita o carrito/diseño abandonado) | `crm.client_inactive_threshold_reached` / `booking.abandoned_2h` | **Marketing** (Meta clasifica recuperación y carrito abandonado como Marketing) | **Fuera** de 24 h | **SÍ — Opt-in Marketing explícito obligatorio** | `$0,0125` | `$43,75` (`~$46` Meta COP) | **Advertencia:** Intentar camuflar un recordatorio de "hace 45 días no te haces las uñas" como Utility provoca rechazo o reclasificación automática de Meta y degradación de calidad. |

---

## 3. Pasarelas de Pago y Flujo de Fondos (Colombia)

Es obligatorio separar dos flujos financieros con naturaleza técnica, legal y contable completamente distinta:
* **Flujo A (B2C — Cliente Final → Salón):** Anticipos de citas, pago completo de servicios/paquetes y propinas.
* **Flujo B (B2B — Salón → BEAUTY INTELLIGENCE):** Suscripción mensual/anual del SaaS, módulos adicionales y paquetes de créditos de IA.

### 3.1 Comparativa de Pasarelas y Medios de Pago Locales en Colombia (2026)

| Pasarela / Red | Comisión Estándar (+ IVA 19% s/comisión) | Costo Total en Anticipo `$30.000` | Costo Total en Ticket `$80.000` | Medios Locales Clave | Links de Pago API | Tokenización / Recurrencia | Split Marketplace Nativo | Desembolso | Evidencia |
|---|---|---|---|---|---|---|---|---|---|
| **Wompi (Bancolombia)** | `2,65% + $700` (estándar) · **`1,00%` (QR/Bre-B)** | **`$1.779`** (5,93%) · QR: **`$357`** (1,19%) | **`$3.356`** (4,19%) · QR: **`$952`** (1,19%) | Tarjetas, PSE, **Nequi**, Botón Bancolombia, DaviPlata, Corresponsales, **QR Bre-B**, SU+Pay | Sí (`$1.500–$2,5M`) | Sí (`payment_sources` + `recurrent: true`) | **No** (cuenta única del comercio) | Día hábil siguiente (Bancolombia/Nequi) | `[VERIFICADO: https://wompi.com ; https://docs.wompi.co]` |
| **Mercado Pago CO** | `3,29%` (0 d) / `2,99%` (7 d) / `2,79%` (14 d) `+ $800` | `$2.127` (7,09%, 0 d) | `$4.084` (0 d) / `$3.608` (14 d) | Tarjetas, PSE, efectivo, saldo MP | Sí (Checkout Pro / API) | Sí (Suscripciones / Preapproval) | **Sí (Split 1:1 vía OAuth)** | Inmediato en cuenta MP (24–48 h a banco) | `[VERIFICADO: https://www.mercadopago.com.co ; https://kytcode.lat]` |
| **ePayco (Davivienda)** | `~2,64% + $690` (según plan) | `$1.764` (5,88%) | `$3.334` (4,17%) | Tarjetas, PSE, **DaviPlata**, Nequi, Efecty | Sí | Sí | Limitado / bajo contrato | Día hábil siguiente | `[VERIFICADO: https://guiadesoftware.com ; https://orbitlabco.com]` |
| **Bold CO** | `2,99%` tarj. / `2,89%` PSE-QR `+ $900` | `$2.138` (7,13%) | `$3.917` (tarj.) / `$3.822` (PSE) | Tarjetas (incl. DCC int.), PSE, QR, **datáfonos POS físicos** | Sí (API pagos en línea) | Limitada (foco links/POS) `[BRECHA: validar COF SaaS con Bold]` | No | Al instante o día siguiente (incl. fines de semana) | `[VERIFICADO: https://bold.co]` |
| **PayU CO** | `3,29% + $300` | **`$1.532`** (5,11%) | `$3.489` (4,36%) | Tarjetas nac./int., PSE, efectivo | Sí | Sí (PayU Recurring) | Solo enterprise | Por solicitud a banco | `[VERIFICADO: https://webmarketerpro.com ; https://kytcode.lat]` |

#### Análisis de Medios Locales Estratégicos: Nequi, DaviPlata, PSE y **Bre-B**

1. **Bre-B (Banco de la República) — El fenómeno estructural de Colombia en 2026:**
   - Entró en operación en **octubre de 2025** y ya superó **36 millones de usuarios registrados**, **116 millones de llaves**, **1.700 millones de transferencias** y ~**245 entidades conectadas** `[VERIFICADO: https://www.banrep.gov.co]`.
   - **Dato crítico para belleza:** El **62% de las transferencias son menores a `$50.000 COP`** (rango exacto de un anticipo de uñas/barbería) y el **37% ocurre vía QR**, con acreditación **<20 segundos 24/7** y conciliación unívoca `[VERIFICADO: https://www.banrep.gov.co ; https://mono.la ; https://mouvlatam.com]`.
   - **Cómo integrarlo:** BEAUTY INTELLIGENCE **no** se conecta directamente al Banco de la República; se conecta mediante **PSPs/entidades participantes** (ej. **Wompi QR Bre-B** al `1% + IVA`, APIs de llaves dinámicas de PSPs locales o conciliación vía webhook bancario/fintech). Además, Wompi ya ofrece API de dispersiones Bre-B (`GET /v2/breb/keys/resolve/{keyValue}`) `[VERIFICADO: https://docs.wompi.co ; https://paymentsway.co]`.
   - **Impacto económico:** Reducir la comisión de un anticipo de `$30.000 COP` del **5,93% (`$1.779`)** en tarjeta/PSE tradicional al **1,19% (`$357`)** en QR Bre-B significa un ahorro de **80%** en fricción financiera para los salones.
2. **Nequi y DaviPlata (integración directa vs. vía pasarela):**
   - Integrarse directamente a **Nequi Conecta** (`API Push/QR`) o **DaviPlata API Market** exige que *cada comercio* firme contratos individuales con la entidad financiera, pase KYC y gestione certificados digitales independientes `[VERIFICADO: https://www.nequi.com.co ; https://www.daviplata.com]`.
   - **Decisión arquitectónica:** Consumir Nequi, DaviPlata y PSE **a través de Wompi** (MVP) y **Mercado Pago / ePayco** (Fase 2), donde ya están empaquetados bajo una sola integración API y una sola afiliación del salón.

---

### 3.2 Modelo de Flujo de Fondos: Cuenta Propia del Negocio (BYO Gateway) vs. Split/Agregador

Este es uno de los debates más peligrosos de un SaaS con pagos en Colombia. Comparamos ambos modelos:

| Dimensión | Opción 1 (RECOMENDADA): Cuenta Propia del Negocio (BYO Gateway / Conexión Directa del Tenant) | Opción 2 (DESCARTADA EN MVP): Agregador / Recaudo Centralizado por BEAUTY INTELLIGENCE | Opción 3 (OPCIONAL FASE 2): Marketplace Split Nativo (ej. Mercado Pago OAuth Split) |
|---|---|---|---|
| **Trayectoria del dinero (Flujo A)** | Cliente → Pasarela del Salón (Wompi del salón) → Cuenta bancaria del Salón (**BEAUTY INTELLIGENCE nunca toca el dinero**). | Cliente → Cuenta pasarela de BEAUTY INTELLIGENCE → Dispersión posterior a cada Salón. | Cliente → Pasarela (Mercado Pago) divide atómicamente: 99% al *seller* y X% a plataforma (si existiera fee). |
| **Exposición SARLAFT y Superfinanciera** | **Mínima.** El KYC, monitoreo transaccional y debida diligencia SARLAFT recaen íntegramente en la pasarela vigilada (Wompi/Bancolombia) `[VERIFICADO: https://wompi.com]`. | **Crítica.** BEAUTY INTELLIGENCE actúa de facto como recaudador de terceros / sub-adquirente informal; alto escrutinio bancario, bloqueo de cuentas por movimientos atípicos y exigencia de oficial de cumplimiento SAGRILAFT/SARLAFT. | **Baja-Media.** La pasarela hace KYC al seller vía OAuth, pero requiere arquitectura legal de mandato/intermediación. |
| **Impacto Tributario (Decreto 1625/2016)** | **Limpio.** Las retenciones (ReteFuente 1,5% tarjetas, ReteIVA, ReteICA) y certificados tributarios quedan a nombre del **NIT/Cédula del salón** `[VERIFICADO: Decreto 1625 de 2016]`. Los ingresos de BEAUTY INTELLIGENCE son 100% sus suscripciones SaaS. | **Tóxico.** Las retenciones de la pasarela se practican al NIT de BEAUTY INTELLIGENCE; obliga a contabilidad estricta de "ingresos recibidos para terceros", conciliación de GMF (4×1000) al dispersar y alto riesgo de glosa DIAN. | Limpio en impuestos de venta (se retiene a cada seller), pero BEAUTY INTELLIGENCE debe facturar comisión por cada transacción si cobra *take-rate*. |
| **Contracargos (Chargebacks) y Fraude** | **Asumidos por el salón** (titular de la relación comercial con su cliente). | **Asumidos por BEAUTY INTELLIGENCE** (si ya dispersó al salón y llega un contracargo 60 días después, BEAUTY INTELLIGENCE pierde el dinero). | Asumidos por el seller (con responsabilidad solidaria parcial si la plataforma media disputas). |
| **Fricción de onboarding del salón** | Media: el salón abre/conecta su cuenta Wompi (RUT + cuenta Bancolombia o Nequi; ~1–3 días) `[VERIFICADO: https://andres-dev.com]` y pega llaves (o OAuth en MP). | Cero fricción técnica inicial (pero pasivo legal/financiero inaceptable). | Baja-Media: OAuth en 3 clics si el salón ya usa Mercado Pago. |

**Recomendación Firme (Flujo A y Flujo B):**
* **Flujo A (Anticipos de clientes finales):** **Modelo Cuenta Propia del Negocio (BYO Gateway)**. El patrón arquitectónico en Capa 5 será un **Puerto de Pagos agnóstico (`PaymentGatewayPort`)** con adaptador **Wompi** en MVP (soporte inmediato a Nequi, PSE, Bancolombia, tarjetas, DaviPlata y QR Bre-B) y adaptadores **Mercado Pago** y **Bold** en Fase 2 (para salones que prefieran no abrir cuenta Bancolombia/Nequi o ya tengan datáfonos Bold). **Prohibido** que BEAUTY INTELLIGENCE recaude anticipos de salones en sus propias cuentas bancarias.
* **Modo Cero Fricción para Independientes sin pasarela (Día 1):** Permitir opcionalmente el modo **"Anticipo asistido por llave Bre-B / Nequi manual"** donde el sistema muestra la llave Bre-B del salón, el cliente envía el comprobante por WhatsApp y la estilista aprueba en 1 clic (confirmación manual, $0 comisión, sin integración bancaria), sirviendo de puente hasta que el salón active su Wompi automático.
* **Flujo B (Suscripción SaaS a BEAUTY INTELLIGENCE):** Cuenta corporativa propia de **Wompi** con `POST /v1/payment_sources` + `recurrent: true` (COF/MIT para cobro automático mensual en tarjeta) `[VERIFICADO: https://docs.wompi.co]` complementado con **Link de pago automático por WhatsApp/Email (PSE/Nequi/Bre-B)** 5 días antes del vencimiento para el alto porcentaje de salones colombianos sin tarjeta de crédito empresarial `[HIPÓTESIS: validar % de salones bancarizados sin tarjeta de crédito con Investigación de Mercado]`.

---

### 3.3 Mecánica Transaccional: Links por WhatsApp, Reembolsos, Webhooks Idempotentes y Conciliación

1. **Links de pago por WhatsApp:** Al generar un anticipo, el backend crea una transacción/link de un solo uso con expiración configurable (ej. **30 minutos**, alineado con el *hold* temporal del slot en el Motor de Reservas) y firma de integridad `SHA-256(Referencia + MontoEnCentavos + Moneda + SecretoIntegridad)` `[VERIFICADO: https://docs.wompi.co]`, evitando alteraciones en cliente.
2. **Anulaciones y Reembolsos por Cancelación:**
   - Wompi diferencia **Anulación (`VOIDED`)** (solo tarjetas antes de cierre de lote) y **Reembolso** (devolución posterior vía API, sujeto a medio de pago) `[VERIFICADO: https://docs.wompi.co]`.
   - **Limitación real en Colombia (PSE / Nequi / Efectivo):** Los reembolsos automáticos por API en PSE o corresponsales son lentos o restringidos según entidad `[HIPÓTESIS: validar matriz exacta de reembolso por medio de pago en sandbox de Wompi]`. Por tanto, el **flujo predeterminado recomendado para cancelaciones dentro de política es "Saldo a favor / Bono de reprogramación en el salón"** (instantáneo, cero fricción bancaria, retiene el ingreso del salón), dejando el reembolso monetario como acción explícita trazada en auditoría.
3. **Webhooks Idempotentes:** Wompi envía eventos `transaction.updated` firmados con `SHA-256` (`signature.properties` + `timestamp` + `Secreto de Eventos` comparado contra `X-Event-Checksum`), exigiendo `HTTP 200` y reintentando 3 veces en 24 h (`30 min`, `3 h`, `24 h`) `[VERIFICADO: https://docs.wompi.co]`. Nuestra capa de ingesta registra `UNIQUE(tenant_id, provider, external_event_id)` antes de despachar a la cola; si el webhook llega duplicado, responde `200 OK` sin re-ejecutar efectos secundarios.
4. **Conciliación Automática (Job de Reconciliación Poka-Yoke):** Dado que un webhook puede perderse por caída de red y el monto neto depositado al salón difiere del monto bruto (comisión + IVA + ReteFuente/ReteICA del Decreto 1625), un worker nocturno + un reconciliador de pagos pendientes (`PENDING > 15 min`) consulta `GET /v1/transactions/{id}` contra la pasarela y actualiza el libro auxiliar del salón separando explícitamente: `monto_bruto`, `comision_pasarela`, `iva_comision`, `retenciones_estimadas` y `neto_esperado`.

---

## 4. Facturación Electrónica DIAN (Colombia)

Debemos separar tajantemente dos responsabilidades fiscales distintas bajo la normativa colombiana vigente:

### 4.1 Obligación (A): Facturación Electrónica de BEAUTY INTELLIGENCE (Suscripciones SaaS)
* **Marco legal:** Como persona jurídica prestadora de software (SaaS) en Colombia, BEAUTY INTELLIGENCE está **OBLIGADA desde su primera venta** a expedir **Factura Electrónica de Venta (FEV)** validada previamente por la DIAN (XML UBL 2.1 + firma XAdES-BES + CUFE) por cada suscripción mensual, add-on o paquete de créditos de IA cobrado a los negocios `[VERIFICADO: https://www.dian.gov.co]`.
* **Alcance MVP:** **SÍ va en el MVP (automatizada desde Día 1 en Flujo B).** Al aprobarse el webhook de cobro de suscripción SaaS, un evento en cola dispara la emisión automática de la FEV ante un proveedor API y adjunta el PDF/XML al correo y portal del administrador del salón.

### 4.2 Obligación (B): Facturación Electrónica / Documento Equivalente POS de los Negocios de Belleza
* **Quiénes están obligados hoy:**
  - **No obligados:** Personas naturales no responsables de IVA con ingresos brutos anuales `< 3.500 UVT` (UVT 2025 `$49.799`; UVT 2026 `$52.374` → tope `~$183,3 millones COP/año` o `~$15,3 millones/mes`) y sin venta habitual de productos gravados `[VERIFICADO: https://miturno.app ; https://siigo.com]`. Una gran porción de profesionales independientes y microsalones en Colombia cae aquí.
  - **Obligados:** Personas jurídicas (S.A.S.), contribuyentes en **Régimen Simple de Tributación (RST)**, negocios con ingresos `> 3.500 UVT` o salones que vendan retail cosmético gravado con IVA 19% (shampoos, tintes, tratamientos) `[VERIFICADO: https://posmobile.app ; https://libregestion.com]`.
* **Documento Equivalente Electrónico POS:** Regulado por la **Resolución DIAN 000165 de 2023** y **Resolución 000008 de 2024**. Todos los plazos de implementación vencieron en 2024; emitir tiquetes POS de papel sin transmisión DIAN conlleva multas (hasta ~950 UVT) y **cierre temporal del establecimiento (3+ días)** `[VERIFICADO: https://www.dian.gov.co ; https://www.alegra.com]`. El POS electrónico **no tiene límite de 5 UVT** (puede emitirse por cualquier valor), pero **el cliente siempre tiene derecho a exigir FEV** en lugar de POS electrónico `[VERIFICADO: https://posdata.so ; https://tinpos.com.co]`.

### 4.3 Evaluación de Proveedores Tecnológicos / APIs DIAN para SaaS Multiempresa

| Proveedor | Enfoque | Fortalezas para SaaS Multiempresa | Modelo de Precios | Evidencia |
|---|---|---|---|---|
| **Alanube** | **API-first multi-país LATAM** (CO, RD, CR, PA) | Diseñada para ISVs/SaaS; sin ERP pesado encima; SDKs Python/Node; webhooks firmados HMAC para estado CUFE; alineada a expansión internacional del Brief. | Cotización B2B por volumen / multi-NIT (no tabla pública fija). | `[VERIFICADO: https://alanube.co ; https://apiparafacturar.com]` |
| **Matias API** | **API REST Colombia para software propio** | Planes explícitos por NIT y desarrolladores; **incluye certificado digital** en paquetes; cubre FEV, POS electrónico, notas crédito, documento soporte y nómina. | Entrada desde ~**`$196.000 COP/año`** por NIT en volumen base; costo por documento cae a `$20–$50 COP` en paquetes altos. | `[VERIFICADO: https://matias-api.com]` |
| **Facture S.A.S.** | **Proveedor Tecnológico autorizado DIAN** | Alta solidez regulatoria como PT oficial DIAN; API REST/SOAP para XML, firma XAdES-BES y CUFE. | Cotización empresarial por bolsas de documentos / NIT. | `[VERIFICADO: https://www.dian.gov.co ; https://facturapi.com.co]` |
| **Alegra API / Siigo API** | **ERP Contable en la nube con API** | Útil como **conector opcional de exportación** para salones medianos/cadenas que **ya pagan** Alegra o Siigo con su contador. | Requiere licencia PyME/Enterprise + cotización API; no rentable como motor embebido para micro-tenants. | `[VERIFICADO: https://www.alegra.com ; https://gravamenex.com]` |

### 4.4 Recomendación Firme DIAN (MVP vs. Fase 2)
1. **MVP — Facturación propia de BEAUTY INTELLIGENCE (Flujo B):** Integrar **Alanube** (si priorizamos arquitectura multi-país LATAM desde el arranque) o **Matias API** (si priorizamos menor costo fijo inicial en Colombia desde ~`$196.000 COP/año` con certificado incluido) `[ESTIMADO: pendiente cotización formal de Alanube vs. Matias API]`.
2. **MVP — Salones de belleza (Flujo A): NO incluir emisión DIAN / POS Electrónico nativo en el MVP.**
   - *Fundamento de ingeniería y negocio:* Habilitar facturación DIAN multi-NIT implica gestionar resoluciones de numeración por sucursal, renovación anual de certificados digitales por cada NIT, separación tributaria de servicios vs. retail con IVA 19%, notas crédito/débito, contingencia DIAN tipo 3 y 4, y soporte contable de primer nivel. Meter eso en el MVP retrasaría 6–10 semanas el lanzamiento y desviaría foco de los diferenciadores reales (Agenda Multivertical + IA Visual + WhatsApp).
   - *Mitigación legal en MVP:* Todo comprobante de reserva/anticipo emitido por BEAUTY INTELLIGENCE llevará leyenda explícita: *"Comprobante interno de reserva/anticipo — NO constituye Factura Electrónica de Venta ni Documento Equivalente POS ante la DIAN"*, más un botón de exportación CSV diario para el contador del salón.
3. **Fase 2 — Módulo Add-on Comercial "POS & Facturación Electrónica Colombia":** Ofrecerlo como módulo pago adicional (monetización directa alineada al Brief Secc. 14) mediante dos vías: (i) motor embebido vía **Alanube / Matias API** (multi-NIT) para salones que no tienen software contable, y (ii) **conector bidireccional hacia Alegra y Siigo** para cadenas que ya los usan.

---

## 5. Correo Electrónico, Web Push y SMS Fallback

### 5.1 Proveedores de Correo Transaccional

| Proveedor | Tier Gratuito | Costo Efectivo (~50k–100k correos/mes) | Costo Adicional / Riesgo Clave | Veredicto | Evidencia |
|---|---|---|---|---|---|
| **Resend** | 3.000/mes (100/día) | `$20/mes` (50k = **`$0,40/1k`**) · `$90/mes` (100k) | Overage `$0,90/1k`; DX superior (React Email, webhooks claros, DKIM/SPF rápido). | **Ganador MVP** | `[VERIFICADO: https://resend.com ; https://coss.com]` |
| **Amazon SES** | Ninguno permanente (Essentials default) | **`$0,10/1k`** (à la carte) / **`$0,16/1k`** (Essentials) | `$0,12/GB` adjuntos; mayor carga operativa (warm-up, gestión de bounces/reputación). | **Ganador Escala (>150k/mes)** | `[VERIFICADO: https://aws.amazon.com ; https://emailsoftwareinsights.com]` |
| **Postmark** | 100/mes (solo pruebas) | `$15/mes` (10k = `$1,50/1k`) · `~$55–$60/mes` (50k) | Máxima entregabilidad, pero 3,7× más caro que Resend y 10× más que SES. | Opcional solo para OTP/facturación crítica | `[VERIFICADO: https://emailsoftwareinsights.com ; https://reachkit.ai]` |
| **SendGrid (Twilio)** | Eliminado (solo trial 60 días) | `$19,95/mes` (50k = `$0,40/1k`) · `$34,95/mes` (100k) | Historial de IPs compartidas degradadas en Essentials; Pro sube a `$89,95/mes`. | Descartado frente a Resend/SES | `[VERIFICADO: https://pingram.io ; https://coss.com]` |
| **Azure Comm. Services (ACS) Email** | Pago por uso | `$0,25/1k` + `$0,00012/MB` (`~$0,27/1k`) | **ALERTA CRÍTICA: Microsoft anunció el retiro de ACS Email standalone para el 30 de septiembre de 2028.** | **DESCARTADO** por obsolescencia anunciada | `[VERIFICADO: https://azure.microsoft.com ; https://groundmail.dev]` |

* **Estrategia:** Implementar un adaptador detrás de la interfaz `EmailPort` iniciando con **Resend** en MVP (`$0–$20 USD/mes`) y migrando sin tocar código de negocio a **Amazon SES** cuando el volumen global supere `150.000 correos/mes` (usando dominio dedicado `notificaciones.beautyintelligence.co` con SPF, DKIM y DMARC `p=quarantine/reject` desde el Día 1).

### 5.2 Web Push (PWA) — Utilidad Real y Limitación Crítica en iOS
* **Costo:** **`$0`** (estándar abierto W3C `Push API` + `Notifications API` + `Service Workers` + llaves VAPID).
* **Limitación verificada en iOS:** Apple soporta Web Push desde **iOS/iPadOS 16.4**, **ÚNICAMENTE si el usuario añade manualmente la PWA a la Pantalla de Inicio ("Add to Home Screen")** desde Safari `[VERIFICADO: https://developer.apple.com ; https://mobiloud.com ; https://saga.com.np]`. En una pestaña normal de Safari móvil, Web Push **NO existe**.
* **Decisión arquitectónica:**
  - ✅ **USAR Web Push** para **Profesionales y Administradores** (que sí instalan la PWA del negocio en su celular para gestionar su agenda diaria: alerta instantánea de nueva cita, cancelación de último minuto o solicitud de validación de diseño IA del Brief Secc. 8).
  - ❌ **NO depender de Web Push para Clientes Finales** (contradice el Brief Secc. 7: *"sin obligar al cliente a instalar una aplicación"*). Para el cliente final en Colombia, el canal primario es **WhatsApp** y el canal secundario es **Email**.

### 5.3 SMS Fallback en Colombia
* **Costos verificados en Colombia (`+57`):**
  - **Twilio:** `~$0,0592 USD/segmento` (`~$207 COP` por 160 chars GSM-7; **70 chars** si incluye tildes no-GSM o emojis — ¡cuidado con duplicar segmentos!) `[VERIFICADO: https://tellwing.com ; https://epictexting.app]`.
  - **AWS SNS / End User Messaging:** `~$0,051–$0,07+ USD/segmento` (`~$178–$245 COP`) `[VERIFICADO: https://aws.amazon.com]`.
  - **Infobip:** Rango `~$0,0052` (tarifa base de lista) a `$0,04+ USD` según operador (Claro/Movistar/Tigo) y enrutamiento directo `[VERIFICADO: https://stackingo.com ; https://tellwing.com]`.
* **Regla financiera:** Un SMS vía Twilio/AWS cuesta **64× a 74× más** que una plantilla Utility de WhatsApp (`$2,80 COP`). Por ello, el SMS **nunca** se usará para recordatorios masivos ni marketing; se reserva exclusivamente como **fallback de último recurso** para: (1) OTP de recuperación de acceso si el usuario no tiene WhatsApp, o (2) aviso de cancelación de emergencia cuando Meta devuelve error de número sin cuenta WhatsApp (`131026`), sujeto a cuota mensual máxima por tenant.

---

## 6. Otras Integraciones del Ecosistema

### 6.1 Sincronización Bidireccional de Calendarios (Google Calendar y Microsoft Outlook)
* **Google Calendar API:**
  - **Hallazgo de cumplimiento crítico:** Ningún scope de Google Calendar es *Restricted*; tanto `calendar.readonly` como `calendar.events` son clasificados por Google como **Sensitive** `[VERIFICADO: https://developers.google.com ; https://agenticfabriq.com]`. **Consecuencia:** **NO exige auditoría anual CASA Tier 2 / AL1** (ahorrando `$499–$3.000 USD/año` en laboratorios App Defense Alliance) **SIEMPRE Y CUANDO** la app OAuth de BEAUTY INTELLIGENCE **nunca** solicite scopes restringidos de Gmail o Drive `[VERIFICADO: https://deepstrike.io ; https://secusy.ai]`.
  - Sí requiere **Google OAuth App Verification** (revisión de marca + video YouTube de uso + política de privacidad; plazo típico **3–10 días**) antes de pasar de 100 usuarios de prueba `[VERIFICADO: https://developers.google.com]`.
  - **Sincronización bidireccional técnica:** Usar *Push Notifications* (`events.watch`) con renovación automática del canal antes de su expiración + `syncToken` incremental. Regla de negocio: los eventos externos personales del profesional bloquean disponibilidad como *Busy* (sin importar títulos privados al salón — privacidad por diseño), y las citas de BEAUTY INTELLIGENCE se reflejan como eventos en el calendario personal.
* **Microsoft Outlook / Office 365:** Vía **Microsoft Graph API** (`Calendars.ReadWrite` + *Graph Change Notifications* vía webhook con renovación de suscripción). Prioridad menor que Google Calendar en el segmento belleza Colombia (donde Google domina ampliamente entre estilistas independientes).

### 6.2 Botones de Reserva en Instagram / Facebook y Reserve with Google (Google Business Profile)
* **Instagram / Facebook "Book Now" (Botón de acción nativo):** Exige que BEAUTY INTELLIGENCE sea aprobado como **Meta Approved Scheduling Partner** (lista cerrada de socios globales como Fresha, Booksy, Square, GlossGenius) `[VERIFICADO: https://leadresponse.co]`. **No es alcanzable en MVP sin tracción demostrada.**
  - *Alternativa ganadora en MVP:* Entregar a cada salón una **URL limpia compartible** (`reserva.beautyintelligence.co/nombre-salon` o dominio propio), micro-página *Link-in-Bio* optimizada para Instagram/TikTok, stickers de enlace en Stories y soporte nativo a **Click-to-WhatsApp Ads** (aprovechando la ventana gratuita de 72 h de Meta).
* **Reserve with Google (Google Business Profile / Actions Center):**
  - **Verificación Colombia:** **Colombia (`CO`) SÍ es país oficialmente soportado** por *Google Actions Center* para la vertical de Belleza y Bienestar (tanto *Reservations End-to-End* como *Appointments Redirect*) `[VERIFICADO: https://developers.google.com/actions-center ; https://booxi.com]`.
  - **Requisitos de Partner:** Un salón individual no puede conectarse solo; BEAUTY INTELLIGENCE debe postular al *Actions Center Interest Form*, ser aprobado por Google, habilitar feeds SFTP / API de disponibilidad en tiempo real, cumplir SLAs de latencia/tasa de error y mapear exactamente cada sucursal verificada en Google Business Profile `[VERIFICADO: https://developers.google.com/actions-center]`.
  - *Estrategia:* En **MVP**, guiar al salón en el onboarding para pegar su enlace directo de reserva en el campo gratuito **"Enlace de reservas / Citas"** de su Google Business Profile. En **Fase 2–3** (al superar 100–200 negocios activos con ubicaciones verificadas), postular oficialmente a **Reserve with Google Partner** como gran palanca de adquisición orgánica.

### 6.3 Google Maps / Places API (Nuevo Modelo de Precios sin Crédito Global de `$200`)
* Desde la reforma de Google Maps Platform, **ya no existe el crédito mensual unificado de `$200 USD`**; ahora cada SKU tiene su propio tope gratuito mensual (`Essentials`: **10.000 gratis/mes**, ej. Autocomplete `$2,83/1k` tras cuota; `Pro`: **5.000 gratis/mes**, Place Details `$17/1k`; `Enterprise`: **1.000 gratis/mes**, `$20–$35/1k`) `[VERIFICADO: https://developers.google.com ; https://basedonb.com ; https://apis.io]`.
* **Regla Poka-Yoke anti-sobrecostos:** Enviar siempre un **`FieldMask` mínimo** (solo `id,displayName,formattedAddress,location` — nivel Essentials/Pro) y **Session Tokens** en Autocomplete; solicitar un solo campo *Enterprise* (como `nationalPhoneNumber` o `rating`) escala el 100% de la llamada a tarifa Enterprise (`$20–$40/1k`) `[VERIFICADO: https://thinkpeak.ai]`. Guardar latitud/longitud y dirección en base de datos al crear la sucursal (caché persistente; nunca re-consultar Places en cada carga del portal del cliente).

### 6.4 Webhooks Salientes + API Pública (Fase 2 / Cadenas Multisucursal)
Para cadenas multisucursal que requieran conectar su ERP, BI corporativo (Power BI) o automatizaciones en **n8n/Zapier**:
* Exponer API REST OpenAPI 3.1 autenticada por **API Keys con scope por tenant y rotación** + **Webhooks salientes** para eventos de dominio (`booking.created`, `booking.completed`, `payment.approved`, `client.created`) firmados con `HMAC-SHA256` + `timestamp` anti-replay + política de 5 reintentos con backoff exponencial + DLQ visible en el panel de Administrador.
* **Rol exacto de n8n (Doctrina `skill-rpa-integration`):** **Prohibido usar n8n para reemplazar la Capa 5 transaccional (WhatsApp, Wompi, Outbox, Agenda)**; el núcleo debe residir en código modular tipado (FastAPI/Python en AKS, con pruebas automatizadas en `verificar.py`). n8n (en Queue Mode con Redis) solo aporta valor opcional en **Fase 2/3** como capa externa de automatización *no-core* (alertas internas a Slack/Teams del equipo comercial de BEAUTY INTELLIGENCE, integraciones a la medida para cuentas Enterprise o RPA Playwright de migración inicial de clientes desde software legado que no exporta CSV).

---

## 7. Arquitectura de Integración (Capa 5 — Data & Integration Engine)

### 7.1 Patrones Obligatorios y Stack Recomendado (Alineado a AKS / Azure / Modular Monolith)

Siguiendo la doctrina de no introducir microservicios prematuros (Brief Secc. 17) y nuestras reglas de resiliencia transaccional (`skill-rpa-integration`):

1. **Transactional Outbox Pattern (Consistencia Atómica DB ↔ Eventos):** Cuando BEAUTY CORE confirma una cita o registra un pago en PostgreSQL, inserta el evento (`event_id`, `tenant_id`, `aggregate_id`, `event_type`, `payload`, `idempotency_key`, `status='PENDING'`) en la tabla `outbox_events` **dentro de la misma transacción ACID**. Un relay worker (polling eficiente con `FOR UPDATE SKIP LOCKED` o CDC) publica hacia el broker de colas y marca `PUBLISHED`. Garantiza cero pérdida de eventos si el broker falla un segundo después del commit.
2. **Broker de Colas y DLQ:**
   - **Opción preferida en ecosistema Azure/AKS:** **Azure Service Bus (Standard/Premium)** — soporte nativo de *Dead Letter Queue (DLQ)* por cola, *duplicate detection* nativo por `MessageId`, sesiones FIFO por `tenant_id` o `conversation_id`, reintentos automáticos y cero mantenimiento de broker.
   - **Alternativa cloud-agnostic (menor costo en MVP inicial):** **Redis + BullMQ** (si stack TS/Node) o **Redis + Celery/Dramatiq / RabbitMQ** (si stack Python FastAPI en AKS), configurando explícitamente colas separadas por prioridad: `q.payments.critical`, `q.whatsapp.transactional`, `q.whatsapp.ai_inbound`, `q.whatsapp.marketing_bulk`, `q.notifications.email_push`, cada una con su respectiva `*.dlq`.
   - **Política de reintentos y DLQ:** Backoff exponencial con jitter (`10s → 60s → 5min → 30min → 2h`, máx. 5 intentos para errores `5xx`/`429`/timeout). Errores permanentes (`4xx` de negocio o `131049` marketing cap) van **directo a DLQ / estado terminal** sin agotar reintentos ni bloquear la cola.
3. **Resolución Multi-Tenant Segura de Webhooks Entrantes:**
   - **WhatsApp (Meta):** Un único endpoint público `POST /webhooks/meta/whatsapp`. Valida `X-Hub-Signature-256` con el App Secret de BEAUTY INTELLIGENCE → extrae `metadata.phone_number_id` y `entry[].id` (`waba_id`) → resuelve `tenant_id` y `branch_id` desde tabla indexada (con caché Redis) → encola con `tenant_id` inyectado y responde `HTTP 200 OK` en `<50 ms`. Jamás confía en datos suministrados por cliente para elegir tenant.
   - **Wompi / Pasarelas (BYO Gateway):** Ruta parametrizada con identificador opaco no predecible `POST /webhooks/payments/wompi/{webhook_endpoint_token}` (UUIDv4/ULID por tenant). El receptor resuelve el tenant por el token de ruta, recupera su `wompi_events_secret` desde **Azure Key Vault** (con caché cifrada en memoria TTL 5 min), valida `X-Event-Checksum` (SHA-256) y valida que la referencia de transacción pertenezca al mismo `tenant_id` (**doble candado contra cross-tenant injection**).
4. **Idempotencia Estricta en Ambos Sentidos:**
   - **Entrante:** Tabla `inbound_webhook_events` con `UNIQUE(provider, external_event_id)`. Un reenvío de Meta o Wompi se absorbe de forma idempotente sin duplicar citas ni confirmaciones.
   - **Saliente:** Cada acción hacia WhatsApp o Wompi porta `idempotency_key` determinista (ej. `wa:reminder_24h:{booking_id}:{version}`). Los workers verifican si esa clave ya fue entregada antes de disparar la petición HTTP saliente (con timeouts explícitos: `connect=3s`, `read=10s` y *Circuit Breaker* por proveedor externo).
5. **Rate Limiting y Aislamiento de Tráfico por Tenant (*Noisy Neighbor Protection*):**
   - Token Bucket en Redis por `phone_number_id` (respetando **20 MPS** en Coexistence y hasta 80 MPS en Cloud API pura) y colas dedicadas para separar tráfico **Marketing** de tráfico **Transaccional** (una campaña de 5.000 mensajes de la Cadena C **nunca** retrasa la confirmación de cita del Salón A).
6. **Gestión de Secretos por Tenant (Zero Secrets in DB Plaintext):**
   - Todas las credenciales de integración por negocio (`meta_system_user_token` / `waba_access_token`, `wompi_private_key`, `wompi_integrity_secret`, `wompi_events_secret`, tokens OAuth refresh de Google Calendar, llaves Alanube/Matias) se cifran con **Envelope Encryption (AES-256-GCM)** usando Master Keys (KEK) custodiadas en **Azure Key Vault** con Managed Identity en AKS y rotación periódica (o almacenamiento directo como secretos por tenant en Key Vault en Fase 1 mientras haya <1.000 tenants).
7. **Observabilidad Transaccional:**
   - Estándar **OpenTelemetry (W3C Trace Context)**: cada webhook o evento de dominio genera un `trace_id` propagado a través de Outbox → Cola → Worker → API externa → Logs estructurados JSON (`tenant_id`, `provider`, `external_id`, `latency_ms`, `http_status`, `retry_count`).
   - Tablero SRE + Alertas automáticas: profundidad de DLQ `> 0` en `q.payments.critical`, tasa de error `> 2%` hacia Graph API/Wompi, caída de Quality Rating WABA (`GREEN → YELLOW/RED`) o expiración próxima de Coexistence (>5 días sin `smb_message_echoes`).

---

### 7.2 Diagrama de Secuencia — Reserva con Anticipo por WhatsApp → Pago Aprobado → Confirmación y Recordatorio

```mermaid
sequenceDiagram
    autonumber
    actor Cliente as "Cliente Final (WhatsApp)"
    participant Meta as "Meta Cloud API"
    participant GW as "Webhook Gateway (Capa 5)"
    participant Queue as "Cola Asíncrona + DLQ"
    participant Core as "BEAUTY CORE + Motor Reservas"
    participant DB as "PostgreSQL + Outbox"
    participant Wompi as "Wompi (Cuenta Propia Salón)"
    participant Sched as "Worker Recordatorios"

    Cliente->>Meta: "Quiero cita de manicure mañana 3pm"
    Meta->>GW: POST /webhooks/meta/whatsapp (X-Hub-Signature-256)
    GW->>GW: Validar HMAC-SHA256 + resolver tenant por phone_number_id + dedup wamid
    GW->>Queue: Encolar evento whatsapp.inbound (trace_id)
    GW-->>Meta: HTTP 200 OK (<50 ms)

    Queue->>Core: Consumir mensaje + consultar disponibilidad real
    Core->>DB: Crear reserva PENDING_PAYMENT (hold 30 min) + Outbox
    Core->>Wompi: POST crear link de pago anticipo (Firma SHA-256 + idempotency_key)
    Wompi-->>Core: 201 Created (checkout_url / QR Bre-B)
    Core->>Queue: Encolar respuesta Service (1 sola burbuja con link + monto)
    Queue->>Meta: POST /{phone_number_id}/messages (timeout 10s)
    Meta-->>Cliente: "Tu cupo queda reservado 30 min. Paga tu anticipo aquí: [Link/QR]"

    Cliente->>Wompi: Paga anticipo (Nequi / PSE / QR Bre-B / Tarjeta)
    Wompi->>GW: POST /webhooks/payments/wompi/{tenant_token} (transaction.updated)
    GW->>GW: Validar SHA-256 X-Event-Checksum (Key Vault) + dedup event_id
    GW->>Queue: Encolar payment.approved en q.payments.critical
    GW-->>Wompi: HTTP 200 OK (<50 ms)

    Queue->>Core: Procesar payment.approved (idempotente)
    Core->>DB: TX ACID: Reserva -> CONFIRMED + Libro Auxiliar + Outbox(booking.confirmed) + Programar Jobs 24h/2h
    DB-->>Queue: Outbox Relay publica booking.confirmed

    Queue->>Meta: POST /{phone_number_id}/messages (Confirmación Utility/Service)
    Meta-->>Cliente: "Cita confirmada para mañana 3:00 pm + comprobante interno"

    Note over Sched,Cliente: 24 horas antes de la cita (o 2 horas antes)
    Sched->>DB: Leer citas CONFIRMED con recordatorio pendiente
    Sched->>Queue: Encolar plantilla Utility (idempotency_key: reminder_24h:booking_id)
    Queue->>Meta: POST /{phone_number_id}/messages (Template Utility + botones Confirmar/Reprogramar)
    alt Entrega exitosa
        Meta-->>Cliente: "Recordatorio: te esperamos mañana a las 3:00 pm"
    else Fallo transitorio 5xx/429
        Queue->>Queue: Reintento backoff exponencial (máx. 5) -> DLQ + Alerta Ops
    end
```

---

## 8. Costos Mensuales Estimados por Arquetipo (Insumo para el Director Financiero)

> **Metodología (`[ESTIMADO]`):** Modelado sobre tarifas verificadas en Sección 1, 3 y 5 a **TRM `$3.500 COP/USD`**. **CRUCIAL PARA EL P&L DEL SAAS:** Separamos explícitamente (1) los costos que **asume directamente el negocio (tenant)** bajo nuestra arquitectura recomendada (Meta directo con tarjeta del salón + Wompi cuenta propia del salón) frente a (2) el **COGS real de integraciones que asume BEAUTY INTELLIGENCE** (comisión Wompi por cobrar su propia suscripción SaaS + correo transaccional + SMS fallback de plataforma). Se incluye además una columna de sensibilidad mostrando qué pasaría si BEAUTY INTELLIGENCE decidiera absorber WhatsApp dentro de la suscripción.

### Supuestos Operativos Base por Arquetipo

| Variable Mensual | Arquetipo 1: Independiente (1 prof., 1 sede) | Arquetipo 2: Salón Mediano (6 prof., 1 sede) | Arquetipo 3: Cadena Multisucursal (4 sedes, 28 prof.) |
|---|---:|---:|---:|
| Citas totales / mes | 90 | 650 | 3.200 |
| % Citas con anticipo digital / Valor anticipo | 30% (`27 tx`) · `$30.000` | 50% (`325 tx`) · `$35.000` | 60% (`1.920 tx`) · `$40.000` |
| Volumen anticipos procesados (GMV anticipos) | `$810.000 COP` | `$11.375.000 COP` | `$76.800.000 COP` |
| Mensajes WA **Utility** (conf. + 2 rec. + cambios) | 284 | 2.080 | 10.400 |
| Mensajes WA **Service** (bot + renders IA, burbujas) | 350 *(0 cobrados; ≤1k)* | 2.200 *(1.200 cobrados)* | 10.000 *(6.000 cobrados en 4 núm.)* |
| Mensajes WA **Marketing** (promos + recuperación) | 60 | 800 | 5.000 |
| Correos transaccionales / mes | 120 | 800 | 4.000 |
| SMS fallback emergencia / mes | 2 | 10 | 40 |
| Suscripción SaaS hipotética *(solo p/ cálculo fee Flujo B)* `[HIPÓTESIS: validar con Dir. Financiero]` | `$79.000 COP` | `$249.000 COP` | `$790.000 COP` |

### Tabla Comparativa de Costos Mensuales Estimados (COP y USD)

| Rubro de Costo | Quién Paga (Arq. Recomendada) | Independiente | Salón Mediano | Cadena Multisucursal |
|---|---|---:|---:|---:|
| **1. WhatsApp — Utility (`$2,80 COP`)** | Tenant (directo a Meta) | `$795 COP` (`$0,23 USD`) | `$5.824 COP` (`$1,66 USD`) | `$29.120 COP` (`$8,32 USD`) |
| **2. WhatsApp — Service (>1k gratis/núm.)** | Tenant (directo a Meta) | `$0 COP` (`$0,00 USD`) | `$3.360 COP` (`$0,96 USD`) | `$16.800 COP` (`$4,80 USD`) |
| **3. WhatsApp — Marketing (`$43,75 COP`)** | Tenant (directo a Meta) | `$2.625 COP` (`$0,75 USD`) | `$35.000 COP` (`$10,00 USD`) | `$218.750 COP` (`$62,50 USD`) |
| **Subtotal WhatsApp (Meta Cloud API Directa)** | **Tenant** | **`$3.420 COP`** (`$0,98 USD`) | **`$44.184 COP`** (`$12,62 USD`) | **`$264.670 COP`** (`$75,62 USD`) |
| *(Comparativo: Sobrecosto mensual si usáramos Twilio BSP)* | *Evitado* | *`+$12.145 COP` (`+$3,47`)* | *`+$88.900 COP` (`+$25,40`)* | *`+$444.500 COP` (`+$127,00`)* |
| **4. Pagos Flujo A — Anticipos (Wompi estándar 2,65%+$700+IVA)** | **Tenant** | `$48.033 COP` | `$629.525 COP` | `$4.021.248 COP` |
| *(Escenario optimizado Flujo A: 50% QR Bre-B 1%+IVA)* | *Tenant* | *`$28.836 COP`* | *`$382.399 COP`* | *`$2.467.584 COP`* *(o `$913.920` si 100% QR)* |
| **5. Pagos Flujo B — Cobro Suscripción SaaS (Wompi)** | **BEAUTY INTELLIGENCE (COGS)** | `$3.324 COP` | `$8.685 COP` | `$25.746 COP` *(o `~$0` vía transferencia corp.)* |
| **6. Correo Transaccional (Resend Pro `$1,40/msg`)** | **BEAUTY INTELLIGENCE (COGS)** | `$168 COP` (`$0,05 USD`) | `$1.120 COP` (`$0,32 USD`) | `$5.600 COP` (`$1,60 USD`) |
| **7. SMS Fallback (Twilio `$207 COP/seg.`)** | **BEAUTY INTELLIGENCE (COGS)** *(tope/plan)* | `$414 COP` (`$0,12 USD`) | `$2.072 COP` (`$0,59 USD`) | `$8.288 COP` (`$2,37 USD`) |
| **8. Facturación Electrónica propia SaaS (1 FEV/mes/tenant)** | **BEAUTY INTELLIGENCE (COGS)** | `~$100 COP` *(prorrateo)* | `~$100 COP` | `~$100 COP` |
| **TOTAL COGS INTEGRACIONES BEAUTY INTELLIGENCE (Arq. Recomendada)** | **BEAUTY INTELLIGENCE** | **`$4.006 COP/mes`** (`$1,14 USD`) | **`$11.977 COP/mes`** (`$3,42 USD`) | **`$39.734 COP/mes`** (`$11,35 USD`) |
| **TOTAL COGS SI BEAUTY INTELLIGENCE ABSORBIERA WA UTILITY+SERVICE** *(sin Marketing)* | *Escenario alternativo* | **`$4.801 COP/mes`** (`$1,37 USD`) | **`$21.161 COP/mes`** (`$6,05 USD`) | **`$85.654 COP/mes`** (`$24,47 USD`) |

**Conclusión Financiera Clave para el Director Financiero:**
1. Los mensajes transaccionales de WhatsApp (**Utility + Service**) son **extraordinariamente baratos en Colombia** (`$795 COP/mes` para un Independiente; `$9.184 COP/mes` para un Salón Mediano; `$45.920 COP/mes` para una Cadena de 4 sedes). Incluso si comercialmente se decidiera incluir los mensajes Utility/Service dentro del plan SaaS en el futuro, impactaría el margen bruto en menos del **1%–4%**.
2. El componente realmente volátil y costoso es **WhatsApp Marketing** (15,6× más caro por mensaje) y **comisiones de pasarela de anticipos** — razón por la cual **AMBOS deben quedar facturados directamente al tenant** (tarjeta en Meta + cuenta propia en Wompi) para blindar el margen bruto SaaS (`>80%` en capa de integraciones).

---

## 9. Debate Crítico (Protocolo Secc. 16) y Alcance del MVP de Integraciones

Como Director de Integraciones, aplico cero complacencia y dejo registrados **5 cuestionamientos técnicos formales** para el debate de Comité:

1. **Contra la tentación del "Número Compartido de WhatsApp para lanzar rápido":**
   - *Riesgo:* Algún integrante del comité podría proponer arrancar el MVP con un único número de BEAUTY INTELLIGENCE para evitar Embedded Signup.
   - *Posición firme:* **Rechazo técnico.** Crea un punto único de fallo reputacional (un salón haciendo spam tumba a todos los demás), rompe la confianza del cliente final que no reconoce la marca del salón, impide **Coexistence** (el mayor gancho comercial en Colombia) y convierte la migración posterior en un dolor traumático para cada cliente. Invertir 2–3 semanas en **Tech Provider + Embedded Signup** desde el MVP evita reconstruir después (Brief Secc. 20).
2. **Contra cobrar un "take-rate" centralizando dinero de los salones (Modelo Agregador):**
   - *Posición firme:* **Bloqueo arquitectónico y regulatorio.** En Colombia, intermediar dinero de terceros dispara SARLAFT, retenciones del Decreto 1625 al NIT equivocado, 4×1000 al dispersar y responsabilidad por contracargos. La monetización de BEAUTY INTELLIGENCE debe venir de **suscripción + módulos + créditos IA**, nunca tocando los anticipos de los salones.
3. **Contra chatbots "conversacionales por ráfagas" tras el 1 de octubre de 2026:**
   - *Interacción con Director de IA y UX:* Muchos diseños de agentes IA envían 3–5 mensajes cortos consecutivos ("¡Hola!", "Déjame revisar...", "Tengo disponible 3pm", "¿Te agendo?") para "parecer humanos". Desde octubre 2026 eso **cuadruplica el consumo del cupo de 1.000 Service y multiplica por 4 el costo excedente**. Exigimos como contrato SDD que el orquestador de IA **siempre consolide cada turno en 1 sola burbuja estructurada** con botones/listas interactivas.
4. **Contra meter Facturación Electrónica DIAN para salones en el MVP:**
   - *Posición firme:* Un solo proveedor de facturación mal calibrado o un error en certificado/resolución detiene la caja del salón y expone al negocio a cierre por la DIAN. Separar estrictamente: **DIAN propio del SaaS = MVP**; **DIAN POS de los salones = Add-on Fase 2**.
5. **Contra usar n8n/RPA como reemplazo del backend transaccional:**
   - *Posición firme:* Usar flujos visuales de n8n para recibir webhooks de Wompi o escribir reservas en PostgreSQL crea "esquizofrenia arquitectónica", rompe pruebas de contrato (`verificar.py`) y dificulta el aislamiento multi-tenant. Todo flujo transaccional de Capa 5 vive en **código versionado y tipado con Outbox + Azure Service Bus / Redis**.

### Matriz de Alcance: MVP vs. Fase 2 vs. Fase 3

| Integración / Capacidad | MVP Integral (Lanzamiento) | Fase 2 (Escalamiento Comercial) | Fase 3 (Enterprise / Expansión LATAM) |
|---|---|---|---|
| **WhatsApp Business Platform** | Meta Cloud API Directa (**Tech Provider + Embedded Signup + Coexistence**); casos de uso 1–6 y 9 (confirmaciones, recordatorios, reservas asistidas, reprogramación, cancelación, envío renders IA, atención IA acotada); webhooks `X-Hub-Signature-256` + `smb_message_echoes`. | **WhatsApp Flows** nativos (booking end-to-end dentro del chat); casos de uso 7, 8 y 10 (Motor de campañas Marketing opt-in + Win-back + control error `131049`); opción bolsa prepago para cuentas sin tarjeta. | Orquestación multicanal LATAM (+52 MX, +56 CL, +51 PE), catálogo WhatsApp Commerce para retail cosmético. |
| **Pagos Flujo A (Anticipos Salón)** | **Wompi (Cuenta Propia del Salón)**: Links de pago (tarjetas, PSE, Nequi, DaviPlata, **QR Bre-B**) + modo asistido manual llave Bre-B para independientes + webhooks idempotentes + conciliación automática. | Adaptadores **Mercado Pago** (incl. OAuth) y **Bold** (para salones con datáfono físico); API Bre-B de llaves dinámicas directas. | Adquirencia regional LATAM (Stripe MX, Mercado Pago regional, dLocal). |
| **Pagos Flujo B (Suscripción SaaS)** | **Wompi propio de BEAUTY INTELLIGENCE**: tokenización recurrente tarjetas (`payment_sources`) + dunning automático por WhatsApp/Email con link PSE/Nequi. | Facturación corporativa con débito automático / acuerdos anuales para cadenas. | Cobro multimoneda USD/MXN/CLP/PEN. |
| **Facturación Electrónica DIAN** | **Solo Flujo B (FEV propia de BEAUTY INTELLIGENCE)** vía Alanube o Matias API + comprobante interno no fiscal para salones + export CSV contable. | **Add-on pago "POS Electrónico DIAN"** para salones (multi-NIT vía Alanube/Matias) + conectores opcionales a **Alegra** y **Siigo**. | Localización fiscal LATAM (CFDI México, SII Chile, SUNAT Perú — apalancado en Alanube si se elige). |
| **Correo, Push y SMS** | **Resend** (transaccional) + **Web Push PWA** (solo profesionales/admin) + **SMS fallback** (solo OTP/emergencias críticas con tope). | Migración transparente a **Amazon SES** al superar 150k correos/mes. | Enrutamiento SMS multicarrier (Infobip/AWS) por país. |
| **Calendarios, Maps y Social** | **Link compartible + Link-in-Bio IG/FB + Booking URL manual en Google Business Profile** + **Google Maps/Places** (con `FieldMask` mínimo + caché) + **Google Calendar** bidireccional (OAuth Verification). | **Microsoft Outlook Calendar** (Graph API) + **Webhooks salientes + API pública** para cadenas + postulación a **Reserve with Google (Actions Center)**. | **Reserve with Google** en producción + postulación a **Instagram Book Now Partner** + conectores ERP/n8n Enterprise. |

---

## 10. Matriz de Riesgos de Integración

| ID | Riesgo | Probabilidad | Impacto | Mitigación Técnica / Operativa | Dueño |
|---|---|---:|---:|---|---|
| **R-INT-01** | **Retraso en aprobación de Meta Tech Provider / App Review** retrasa el piloto MVP. | Media | Alto | Iniciar registro de entidad jurídica, verificación de Business Portfolio de BEAUTY INTELLIGENCE y envío de App Review en **Semana 1** (paralelo a diseño UX/BD). Mantener adaptador compatible con Meta Cloud API directa de prueba para los primeros 3–5 salones piloto. | Dir. Integraciones + Legal |
| **R-INT-02** | **Desconexión de Coexistence por inactividad móvil (Regla 7–14 días)** detiene silenciosamente los recordatorios de un salón. | Alta | Alto | Monitor automático del timestamp del último `smb_message_echoes` por tenant; alerta proactiva por email/Web Push al dueño al día 5 y día 10; detección de webhook de desconexión con guía de re-enlace en 2 clics. | Dir. Integraciones + SRE |
| **R-INT-03** | **Reclasificación de plantillas Utility → Marketing por Meta** multiplica el costo por 15,6×. | Media | Medio | Plantillas pre-aprobadas y bloqueadas por BEAUTY INTELLIGENCE para casos de uso transaccionales (el salón solo parametriza variables `{{1}}`, nunca texto libre promocional en Utility); alerta automática vía webhook `message_template_category_update`. | Dir. Integraciones + Producto |
| **R-INT-04** | **Suspensión por política Meta "AI Providers"** si el agente IA responde consultas fuera de dominio. | Baja-Media | Crítico | Guardrails determinísticos en Capa 3 (clasificador de intención acotado al salón), botón obligatorio de escalamiento humano, cero entrenamiento cruzado, y tests adversarios en Golden Set de `verificar.py`. | Dir. IA + Dir. Integraciones |
| **R-INT-05** | **Pago aprobado en Wompi pero webhook perdido o duplicado** genera doble reserva o cliente cobrado sin cita. | Media | Crítico | Clave de idempotencia única en ingesta + **Job de reconciliación cada 5 min** consultando estado real de transacciones `PENDING` en Wompi + expiración segura de *holds* solo tras consultar estado final en pasarela (nunca liberar slot sin verificar pago). | Dir. Integraciones + Dir. Operaciones |
| **R-INT-06** | **Reembolso solicitado en anticipo pagado por PSE/Nequi** falla o tarda días generando disputa. | Alta | Medio | Diseñar política de cancelación priorizando **reprogramación / saldo a favor automático** dentro del plazo permitido; registrar reembolso monetario en flujo trazado con SLA explícito según medio de pago. | Dir. Operaciones + Dir. Integraciones |
| **R-INT-07** | **Fuga o compromiso de credenciales de pasarela / WABA entre tenants**. | Baja | Crítico | Cifrado Envelope Encryption (AES-256-GCM) respaldado por **Azure Key Vault**, rutas de webhook con token opaco + doble validación firma + `tenant_id`, cero secretos en logs ni repositorios, rotación periódica. | Dir. Seguridad + Dir. Integraciones |
| **R-INT-08** | **Explosión de costos en Google Maps / WhatsApp Service por mal diseño frontend/bot**. | Media | Medio | `FieldMask` estricto + Session Tokens + caché persistente en Maps; restricción estricta de 1 burbuja por turno en bot WA; alertas presupuestarias por tenant y *rate limiting* en Redis. | Dir. Integraciones + Dir. Financiero |

---

## 11. Decisiones Pendientes (Para Aprobación del Gerente y Alineación de Comité)

1. **[DEC-INT-01 — Gerente + Dir. Financiero]:** Confirmar modelo de cobro de WhatsApp en MVP: **(A) Tarjeta del salón directo en Meta** (recomendado: cero riesgo financiero y máximo margen SaaS) vs. **(B) BEAUTY INTELLIGENCE absorbe Utility+Service** en planes superiores y solo pasa Marketing al salón.
2. **[DEC-INT-02 — Gerente + Legal + Dir. Financiero]:** Ratificar arquitectura **Cuenta Propia del Salón (BYO Gateway)** para anticipos (descartando cobrar *take-rate* sobre pagos de clientes finales y evitando exposición SARLAFT/Decreto 1625).
3. **[DEC-INT-03 — Gerente + Dir. Financiero]:** Aprobar la diferenciación DIAN: **automatizar FEV propia de BEAUTY INTELLIGENCE en MVP** (seleccionando entre **Alanube** por visión LATAM vs. **Matias API** por menor costo inicial en Colombia tras cotización formal) y **diferir POS Electrónico DIAN de salones a Add-on de Fase 2**.
4. **[DEC-INT-04 — Dir. Arquitectura + Dir. Integraciones]:** Definir broker de colas oficial de Capa 5 para MVP en AKS: **Azure Service Bus** (menor carga operativa, DLQ y deduplicación nativos) vs. **Redis + RabbitMQ/Celery/BullMQ** (portabilidad cloud).
5. **[DEC-INT-05 — Dir. Operaciones + Dir. Integraciones]:** Definir la ventana exacta de *hold* de slot esperando anticipo (propuesta: **30 minutos**) y la regla estándar de cancelación (saldo a favor vs. reembolso monetario en Wompi).
6. **[DEC-INT-06 — Dir. Seguridad + Dir. Integraciones]:** Confirmar que la aplicación OAuth de Google para BEAUTY INTELLIGENCE **nunca** solicitará scopes restringidos (Gmail/Drive) para evitar el costo y demora de auditoría anual CASA Tier 2 / AL1.
7. **[DEC-INT-07 — Dir. Producto + Dir. IA]:** Aprobar la regla contractual de **consolidación a 1 sola burbuja por turno** en el bot de WhatsApp (en respuesta a la reforma Meta de octubre 2026) y los *guardrails* estrictos de dominio para cumplimiento de la cláusula *AI Providers*.

---

## 12. Fuentes Verificadas

| # | Tema | Fuente / Entidad | URL de Referencia |
|---|---|---|---|
| 1 | Tarifas y reforma Meta WhatsApp (Oct 1, 2026) | Meta for Developers — WhatsApp Business Platform Pricing | `https://developers.facebook.com/docs/whatsapp/pricing` |
| 2 | Tarifas Colombia (`$0,0125` Mkt / `$0,0008` Util-Auth-Svc) y cop ratecard | ChatSales / Calypso / Trujo / Kommo / Twilio Docs | `https://chatsales.app` · `https://calypso.so` · `https://trujotechnologies.com` · `https://kommo.com` · `https://www.twilio.com` |
| 3 | Tech Provider, Embedded Signup y Coexistence en Colombia (`smb_message_echoes`, 20 MPS, regla 14 d) | Meta Docs / Respond.io / Mensajes.co / 360dialog | `https://developers.facebook.com` · `https://respond.io` · `https://mensajes.co` · `https://www.360dialog.com` |
| 4 | Portfolio-Level Messaging Limits y verificación comercial Meta | Meta Docs / WATI / Nonito / AiSensy | `https://developers.facebook.com` · `https://www.wati.io` · `https://nonito.io` · `https://aisensy.com` |
| 5 | Política Meta "AI Providers" (ban IA propósito general vs. bots de negocio) | LearnMind / VisitoAI / Omago / Claria | `https://learnmind.ai` · `https://visitoai.com` · `https://omago.ai` · `https://claria-co.com` |
| 6 | WhatsApp Flows, `X-Hub-Signature-256` y error `131049` (per-user limits) | Meta Docs / The Architecture Deep Dive / Whatflow | `https://developers.facebook.com` · `https://thearchitecturedeepdive.blog` · `https://whatflow.io` |
| 7 | Comparativa BSPs (Twilio `+$0,005`, 360dialog `€49–€500+`, Gupshup, Infobip) | Open.cx / Green-API / Infobip / Mark360 | `https://open.cx` · `https://green-api.com` · `https://www.infobip.com` · `https://mark360.ai` |
| 8 | TRM Oficial Colombia (`$3.498,46 COP/USD`) | Superfinanciera / Banco de la República (vía WilkinsonPC) | `https://www.wilkinsonpc.com.co` |
| 9 | Wompi Bancolombia (tarifas `2,65%+$700`, QR `1%`, APIs Bre-B, `payment_sources`, SHA-256, webhooks, voids) | Wompi Oficial / Wompi Developers Docs | `https://wompi.com` · `https://docs.wompi.co` · `https://api.payouts.wompi.co` |
| 10 | Mercado Pago Colombia (tarifas 0/7/14 d y Marketplace Split OAuth) | Mercado Pago Developers CO / Kytcode | `https://www.mercadopago.com.co` · `https://kytcode.lat` |
| 11 | ePayco (Davivienda/Davipay), Bold y PayU Colombia | Bold Oficial / OrbitLab / GuíaDeSoftware / WebMarketerPro | `https://bold.co` · `https://orbitlabco.com` · `https://guiadesoftware.com` · `https://webmarketerpro.com` |
| 12 | Bre-B Colombia (lanzamiento Oct 2025, >36M usuarios, 116M llaves, 62% <$50k, APIs PSP) | Banco de la República / Mono / MouvLatam / PaymentsWay | `https://www.banrep.gov.co` · `https://mono.la` · `https://mouvlatam.com` · `https://paymentsway.co` |
| 13 | Nequi Conecta y DaviPlata API Market | Nequi Oficial / DaviPlata Oficial | `https://www.nequi.com.co` · `https://www.daviplata.com` |
| 14 | DIAN Facturación Electrónica, POS Electrónico (Res. 000165/2023 y 000008/2024) y UVT (`$49.799`/`$52.374`) | DIAN / Alegra / Siigo / MiTurno / PosData | `https://www.dian.gov.co` · `https://www.alegra.com` · `https://www.siigo.com` · `https://miturno.app` · `https://posdata.so` |
| 15 | APIs DIAN (Alanube, Matias API, Facture, Alegra, Siigo) | Alanube / Matias API / FacturAPI / Gravamenex | `https://alanube.co` · `https://matias-api.com` · `https://facturapi.com.co` · `https://gravamenex.com` |
| 16 | Correo transaccional (SES, Resend, Postmark, SendGrid, retiro ACS Email Sep 2028) | AWS / Resend / Microsoft Azure / Groundmail / COSS | `https://aws.amazon.com` · `https://resend.com` · `https://azure.microsoft.com` · `https://groundmail.dev` · `https://coss.com` |
| 17 | SMS Colombia (Twilio `$0,0592`, AWS SNS, Infobip) | Twilio / AWS / Tellwing / Stackingo | `https://www.twilio.com` · `https://aws.amazon.com` · `https://tellwing.com` · `https://stackingo.com` |
| 18 | Web Push PWA en iOS Safari 16.4+ | Apple Developer / MobiLoud / Saga | `https://developer.apple.com` · `https://mobiloud.com` · `https://saga.com.np` |
| 19 | Google Calendar API (scopes Sensitive — sin CASA) y costos CASA AL1/Tier 2 | Google Developers / AgenticFabriq / Secusy / DeepStrike | `https://developers.google.com` · `https://agenticfabriq.com` · `https://secusy.ai` · `https://deepstrike.io` |
| 20 | Reserve with Google (`CO` soportado) e Instagram Book Now Partners | Google Actions Center / Booxi / LeadResponse | `https://developers.google.com/actions-center` · `https://booxi.com` · `https://leadresponse.co` |
| 21 | Google Maps / Places API (New) — cuotas gratuitas por SKU y FieldMask | Google Maps Platform / BasedOnB / ThinkPeak | `https://developers.google.com` · `https://basedonb.com` · `https://thinkpeak.ai` |
