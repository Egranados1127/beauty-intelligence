# DICTAMEN D07 — ARQUITECTURA DE EXPERIENCIA DE USUARIO (UX/UI), DESIGN SYSTEM Y ESPECIALIZACIÓN POR VERTICAL: BEAUTY INTELLIGENCE

| Campo | Valor |
|---|---|
| **Código de Dictamen** | `D07_Experiencia_Usuario_UX` |
| **Proyecto** | BEAUTY INTELLIGENCE — Ecosistema SaaS multimódulo, multiempresa, multisucursal y multivertical |
| **Mercado Inicial** | Colombia (COP, `America/Bogota`, red 4G, Android gama media) |
| **Rol Emisor** | Director de Frontend y Experiencia de Usuario (`Director_Frontend_UX`) |
| **Fecha de Emisión** | 2026-11-29 |
| **Modo de Ejecución** | Solo Lectura (Fase N0 — Documento Maestro, Sección 11; cero archivos creados/modificados en disco) |
| **Fuentes Auditadas** | `00_Fuentes/BRIEF_BEAUTY_INTELLIGENCE_v2.0.md`, `ESTADO_ACTUAL.md`, `D01_Investigacion_Mercado.md`, `D02_Beauty_AI_Engine.md`, `D04_Seguridad_Cumplimiento.md` |
| **Estado del Dictamen** | 🟡 **PROPUESTA ARQUITECTÓNICA UX/UI PARA COMITÉ (FASE N0)** *(Sujeta a cierre de `DEC-UX-01`..`05`, prototipado validado en Android gama media y certificación mecánica futura en `verificar.py`)* |

---

## Resumen Ejecutivo

El mercado colombiano de servicios de belleza (CIIU 9602) no fracasa por falta de talento estético, sino por **fricción operativa y cognitiva en tres puntos de quiebre**: (1) clientas que descubren trabajos en Instagram/TikTok y abandonan al ser obligadas a descargar una app, crear contraseña o enviar pantallazos manuales de transferencia; (2) profesionales en piso de salón que operan de pie, con guantes, humedad o iluminación variable y terminan volviendo al cuaderno si el software exige demasiados toques; y (3) plataformas competidoras que fuerzan un formulario genérico único (*"Servicio + Duración + Profesional"*) para realidades incompatibles como un *balayage* de 3,5 horas con etapas químicas, un *nail art* dependiente del catálogo físico de esmaltes o una limpieza facial cosmética regulada por la Ley 711 de 2001.

Este dictamen diseña la **Capa 4 (`EXPERIENCE ENGINE`)** de BEAUTY INTELLIGENCE bajo tres decisiones de ingeniería UX no negociables:

1. **Anti-Genérico por Arquitectura Declarativa (`VerticalExperienceManifest`):** Cada especialidad activa (`Nail`, `Brow`, `Hair`, `Lash`, `Skin`, `Barber`) inyecta dinámicamente su propio tema de tokens, vocabulario, reglas de encuadre/tiempo y micro-flujos especializados desde el `VERTICAL ENGINE`, cargados bajo demanda (*code-splitting* por vertical) sin duplicar el núcleo transaccional.
2. **Distribución Dual sin Fricción:** **Web instantánea SSR/Mobile-First (`< 150 KB` JS inicial, `LCP < 2.0 s` en 4G)** compartible por enlace desde Instagram, TikTok o WhatsApp para el **Cliente Final** (cero instalación de app, cero registro previo obligatorio), frente a una **PWA instalable y resiliente Offline-First** (`Service Worker` + `IndexedDB` + *optimistic UI*) para **Profesionales y Administradores**.
3. **Privacidad, Pagos Locales y Seguridad Traducidas a Ergonomía:** Los 14 vetos de `D04` y las restricciones FinOps de `D02` se resuelven dentro de la interfaz: embudo **On-Device primero (`$0` cloud)** antes del Render HD, consentimientos biométricos facultativos desmarcados por defecto, checkout transparente en **COP** con **Bre-B QR / Nequi / PSE** sin exigir tarjeta de crédito (Ley 1480), ficha cosmética cerrada en **Skin Studio** (`VETO-06`), gate horario **Ley 2300** en campañas y protocolo **Break-Glass** visible con revocación en un toque (`VETO-10`).

---

## 1. Beauty Design System y Arquitectura de W3C Design Tokens

### 1.1 Arquitectura de 3 Capas (W3C Design Tokens Format — DTCG)

Para garantizar consistencia estructural en todo el ecosistema mientras cada negocio proyecta su identidad (*Brand Kit*) y cada vertical despliega su ergonomía específica, queda prohibido usar valores hexadecimales o píxeles mágicos en componentes. Todo estilo responde a un grafo de tokens en formato **W3C Design Tokens** compilado a CSS Custom Properties en espacio perceptual **OKLCH**:

| Capa de Token | Responsabilidad | Ejemplos Normativos | Mecanismo de Gobernanza |
|---|---|---|---|
| **Capa 1: Primitivos** | Escala perceptual base del sistema (`OKLCH`), ritmos espaciales (`4px` grid), escalas tipográficas fluidas (`clamp()`), radios y elevaciones. | `--bi-neutral-50: oklch(98.5% 0.004 80);`<br>`--bi-space-3: 0.75rem;`<br>`--bi-space-12: 3rem;` (`48px`) | Inmutables por tenant. Garantizan uniformidad de densidad, ritmo visual y legibilidad en pantallas de `360px` a `1440px`. |
| **Capa 2: Semánticos** | Intención funcional y accesibilidad independiente de la marca (superficies, textos, estados, foco y alertas de cumplimiento). | `--surface-canvas`, `--surface-card`, `--text-primary`, `--status-critical-bg`, `--status-critical-text`, `--focus-ring`, `--touch-target-floor: 2.75rem;` (`44px`) | Contraste validado por contrato: texto normal **$\ge 4.5:1$**, texto grande/controles **$\ge 3.0:1$**, acciones de piso de salón **$\ge 7.0:1$ (AAA)** en alertas críticas. |
| **Capa 3: Vertical & Tenant Brand Kit** | Especialización visual por vertical activa (`data-vertical`) + personalización controlada del salón (`tenant_theme`). | `--vertical-accent`, `--vertical-badge-bg`, `--vertical-timeline-step`, `--brand-primary`, `--brand-on-primary`, `--brand-logo-url` | Sobrescribe únicamente tokens de acento, tipografía de display y vocabulario de etiquetas. Incluye **auto-corrección de luminancia en OKLCH**. |

#### Guardrail Determinístico de Brand Kit (*Safe White-Label*)
En Colombia es común que un *Nail Bar* o *Lash Studio* tenga como color corporativo un rosa pastel o dorado claro. Si la UI aplica ese color directamente como fondo de un botón con texto blanco, destruye la legibilidad. El compilador de tema del `EXPERIENCE ENGINE` calcula en cliente/servidor la luminancia relativa $L$ en OKLCH del `--brand-primary` elegido por el Administrador y ajusta automáticamente `--brand-on-primary` (blanco `#FFFFFF` o carbón `oklch(18% 0.01 60)`) o oscurece la variante `--brand-action-hover` para garantizar matemáticamente contraste **$\ge 4.5:1$** en todo botón primario.

### 1.2 Matriz de Adaptación Semántica por Vertical

La Capa 3 transforma el lenguaje visual, los indicadores de tarjeta y la iconografía sin bifurcar el código del núcleo:

| Vertical (`vertical_code`) | Tono Visual y Acento Base Sugerido (Fallback) | Vocabulario de Dominio en UI | Unidad de Recurso Primaria | Indicador Crítico en Tarjeta de Servicio |
|---|---|---|---|---|
| `nail_studio` | Terracota / Coral Editorial (`oklch(62% 0.16 25)`) | *Diseño, Estructura, Esmaltado, Mantenimiento, Retiro* | Mesa Manicure / Silla Pedicure | Forma + Largo + Acabado + Chip de Color HEX/$L^*a^*b^*$ |
| `brow_studio` | Bronce / Cacao Neutro (`oklch(48% 0.09 55)`) | *Visagismo, Perfilado, Laminado, Henna, Retoque* | Camilla / Silla Visagismo | Simetría áurea + Tono de pigmento + Ciclo (días) |
| `hair_studio` | Champagne / Ciruela Profunda (`oklch(42% 0.14 330)`) | *Diagnóstico, Aplicación, Exposición Química, Lavado* | Silla Estilista + Lavacabezas | **Tiempo Total vs. Tiempo en Silla vs. Processing Time** |
| `lash_studio` | Ciruela / Seda Grafito (`oklch(38% 0.08 290)`) | *Set Nuevo, Retoque, Curvatura, Efecto, Retiro* | Camilla Lash + Lámpara | Curvatura (`C/CC/D`) + Efecto + Checklist Cuidados |
| `skin_studio` | Salvia / Agua Mineral (`oklch(52% 0.08 165)`) | *Protocolo Cosmético, Cabina, Rutina, Cuidado* | Cabina + Aparatología Cosmética | Etiqueta **"No Clínico"** + Necesidad Cosmética |
| `barber_studio` | Grafito / Ámbar Urbano (`oklch(24% 0.02 250)` + `oklch(68% 0.15 70)`) | *Corte, Barba, Ritual, Turno Rápido, Membresía* | Silla Barbero | Tiempo en silla (`25–45 min`) + Badge **Membresía** |

### 1.3 Los 5 Estados Obligatorios de Todo Componente con Datos

Conforme al estándar de ingeniería frontend, **ninguna vista puede renderizar pantallas en blanco, spinners genéricos infinitos o errores técnicos crudos**. Toda pantalla o tarjeta conectada a API implementa explícitamente:

1. **Idle:** Estado inicial antes de interacción o captura (ej. guía visual de cómo posicionar la mano o rostro antes de abrir cámara).
2. **Loading (Skeleton de Geometría Exacta):** Marcadores con `aspect-ratio` y alturas fijas iguales al dato real (`CLS < 0.05`). En renders HD de IA (`5–12 s`), se reemplaza el spinner pasivo por progreso por etapas (*"1/3 Protegiendo privacidad y limpiando imagen → 2/3 Aplicando tono exacto del salón → 3/3 Calibrando luz natural"*).
3. **Success:** Datos cargados con retroalimentación inmediata (`INP < 150 ms` mediante actualización optimista con rollback si falla la red).
4. **Empty State Accionable:** Nunca un cuadro vacío; ofrece un CTA útil (ej. en agenda sin cupos ese día: *"Sin espacios el sábado — Ver primer horario disponible del domingo o activar alerta de lista de espera por WhatsApp"*).
5. **Error State Recuperable:** Mensaje humano en español colombiano, preservación de lo ya ingresado por el usuario y botón explícito de **"Reintentar"** o vía alterna (ej. *"Falló la cámara en vivo → Subir foto desde galería"* o *"Error al verificar pago → Consultar estado nuevamente / Pagar por Bre-B QR"*).

### 1.4 Estándares Verificables de Accesibilidad (WCAG 2.2 AA) y Distribución

| Criterio | Portal Web Cliente (Sin App) | App Profesional (PWA Móvil) | Consola Admin & Superadmin (Desktop/Tablet) |
|---|---|---|---|
| **Instalación** | **Cero instalación obligatoria** (link directo IG/WhatsApp/Maps). | **PWA Instalable** (ícono en pantalla de inicio + *Offline-First*). | Web Responsive + **PWA Desktop/Tablet** para recepción y caja POS. |
| **Targets Táctiles (SC 2.5.8)** | **$\ge 44 \times 44\text{ px}$** en todo botón, chip de horario y selector visual. | **$\ge 48 \times 48\text{ px}$** (uso con guantes, humedad o de pie) con **$\ge 8\text{ px}$** de separación en botones destructivos (*Poka-Yoke*). | $\ge 36 \times 36\text{ px}$ en controles densos de grilla desktop; $\ge 44 \times 44\text{ px}$ en tablet táctil de recepción. |
| **Contraste Lumínico** | $\ge 4.5:1$ texto normal; $\ge 3.0:1$ controles/iconos. | $\ge 4.5:1$ general y **$\ge 7.0:1$ (AAA)** en estados críticos (alertas de diseño IA, falta de consentimiento, bloqueo horario). | $\ge 4.5:1$ en tablas financieras, logs de auditoría y alertas Ley 2300 / Break-Glass. |
| **Core Web Vitals (p75 4G CO)** | `LCP < 2.0 s`, `INP < 150 ms`, `CLS < 0.05`. | `LCP < 1.8 s` (shell cacheado en SW), `INP < 120 ms`, `CLS < 0.03`. | `LCP < 2.2 s`, `INP < 150 ms`, `CLS < 0.05` (tablas virtualizadas). |
| **Semántica y Teclado** | `<button>`, `<dialog>.showModal()`, `aria-live="polite"` en slots y estado de pago. | Navegación en una mano (*thumb zone*), gestos nunca obligatorios (siempre hay botón explícito). | Atajos de teclado en agenda/caja, foco visible (`focus-visible:ring-2`) y orden tab lógico. |

---

## 2. Arquitectura de Componentes Especializados por Vertical (Anti-Genérico)

### 2.1 Cómo `EXPERIENCE ENGINE` Orquesta UI Especializada Sin Acoplar el Núcleo

En lugar de construir 6 aplicaciones separadas ni un formulario único rígido, `CAPA 4 (EXPERIENCE ENGINE)` implementa un **Motor Dirigido por Manifiesto (*Manifest-Driven UI Registry*)**. Cuando el cliente o profesional entra a un servicio perteneciente a una vertical, el backend entrega el `VerticalExperienceManifest` proveniente de `CAPA 2 (VERTICAL ENGINE)`:

```typescript
// Contrato conceptual entre Capa 2 (Vertical Engine) y Capa 4 (Experience Engine)
interface VerticalExperienceManifest {
  vertical_code: 'nail' | 'brow' | 'hair' | 'lash' | 'skin' | 'barber';
  theme_tokens: Record<string, string>;
  booking_flow_mode: 'visual_configurator' | 'clinical_safe_intake' | 'express_3tap';
  step_components: Array<
    | 'NailShapeLengthSelector' | 'SalonPolishPalette' | 'NailTryOnCanvas'
    | 'BrowFramingGuide' | 'BrowGoldenRatioPreview' | 'BiometricConsentGate'
    | 'HairCurrentVsTargetForm' | 'HairTimeBreakdownBar' | 'HairBleachWarning'
    | 'LashCurlEffectSelector' | 'LashCareChecklist'
    | 'SkinNonClinicalIntake' | 'SkinCosmeticNeedPicker'
    | 'BarberExpress3Tap' | 'BarberMembershipCard' | 'BarberLiveQueueBadge'
  >;
  requires_time_breakdown: boolean; // True en Hair Studio (processing time)
  ai_capabilities_enabled: string[];
}
```

Cada componente especializado vive en su propio *chunk* dinámico (`lazy(() => import(...))`): una barbería **jamás descarga el JavaScript del selector de curvatura de pestañas ni de la paleta de esmaltes**, protegiendo el presupuesto de rendimiento móvil.

### 2.2 Diseño Especializado de las 6 Verticales

#### 1. NAIL STUDIO — Configurador Táctil Visual + Catálogo Real Calibrado
* **Problema que resuelve:** En Colombia, una clienta no sabe explicar por texto si quiere *Soft Gel almendra medio con francés minimalista* y el salón pierde 15 minutos en silla decidiendo tono o descubre tarde que el diseño requiere +45 minutos.
* **Componentes especializados:**
  1. **`NailShapeLengthSelector`:** Matriz visual táctil (`48x48px`) con siluetas vectoriales reales de **5 formas** (*Cuadrada, Almendra, Coffin/Bailarina, Stiletto, Redonda*) y **4 largos** (*Natural/Corto, Medio, Largo, XL*), mostrando en tiempo real cómo cambia el **ajuste de duración (`+15/+30 min`) y precio en COP** respecto al servicio base.
  2. **`SalonPolishPalette`:** Selector de esmaltes conectado al inventario real del salón (marcas locales como Masglo, Vogue, OPI, Gelish). Cada chip renderiza su color calibrado en $L^*a^*b^*$ + etiqueta de acabado (`Gloss`, `Mate`, `Shimmer`, `Translúcido`) y estado de stock real en sucursal.
  3. **`NailReferenceGallery` & `NailTryOnCanvas`:** Galería de trabajos reales del salón filtrable por técnica + **Prueba Virtual de Mano** (primero On-Device `MediaPipe Hand` 21 keypoints con cambio instantáneo de color `$0` costo; luego botón opcional **"Ver diseño HD en tu mano"**).
  4. **Botón `"Solicitar validación a tu manicurista"`:** Empaqueta el render generado (o imagen de referencia de galería) + forma + largo + tono HEX/SKU en la pre-reserva y marca la cita como `PENDING_TECH_VALIDATION` para que la manicurista confirme antes de la visita si requiere más tiempo o insumos especiales.

#### 2. BROW STUDIO — Visagismo Áureo + Privacidad Biométrica Explícita
* **Problema que resuelve:** Fotos tomadas en mal ángulo o con gafas deforman la simetría de cejas, y procesar un rostro activa la normativa estricta de dato biométrico sensible (`VETO-03` y `D02` Secc. 5.1).
* **Componentes especializados:**
  1. **`BiometricConsentGate` (Previo a cámara/subida):** Tarjeta clara, **desmarcada por defecto**, con lenguaje llano: *"Tu foto es opcional: puedes reservar sin usar el probador virtual. Si autorizas, la usaremos solo para mostrarte estilos de cejas y se borrará automáticamente en 15 minutos (o la guardaremos para tu especialista solo si tú lo eliges)"*, incluyendo declaración explícita de mayoría de edad (`>= 18 años` según `D04` Secc. 1.2).
  2. **`BrowFramingGuide`:** Overlay translúcido en cámara con 3 validaciones instantáneas en cliente (sin enviar imagen aún): (a) detección de inclinación frontal (`pitch/roll < 8°`), (b) verificación de iluminación mínima y (c) aviso visual *"Retira gafas y despeja el flequillo de tu frente"*.
  3. **`BrowGoldenRatioPreview`:** Trazado visual on-device de los 3 puntos de proporción áurea sobre los **478 landmarks** de MediaPipe (inicio, punto alto de arco, cola) + selector de técnica (*Perfilado con hilo/cera, Laminado, Henna, Diseño híbrido*) y tonos de pigmento calibrados ($\Delta E_{00} \le 3.5$).

#### 3. HAIR STUDIO — Transparencia Química, Tiempo en Silla y Valoración Previa
* **Problema que resuelve:** Un *balayage* o corrección de color dura 3–5 horas, tiene tiempos de exposición química (*processing time*) donde el colorista atiende a otra persona o se libera el lavacabezas, y genera conflictos graves si la clienta cree que un cabello negro tinturado pasa a rubio platino en una sesión sin valoración previa.
* **Componentes especializados:**
  1. **`HairCurrentVsTargetForm`:** Selector visual en 2 columnas (*Tu cabello hoy* vs. *Resultado que buscas*): Largo actual (*corto/hombros/espalda media/largo*), Densidad (*baja/media/alta*), Textura (`1A–4C`) e Historial químico reciente (*virgen / tinte oscuro / keratina / decoloración previa*).
  2. **`HairColorSimulator`:** En MVP, **simulador de coloración On-Device + Foto HD** (conectado a carta de tintes real del salón). *Nota arquitectónica alineada a `D02`:* **AI Hair Cut** complejo no se expone en MVP para evitar expectativas irreales en texturas rizadas/afro; solo se habilita en Fase 2 con etiqueta `"Beta orientativa"`.
  3. **`HairTimeBreakdownBar`:** Barra visual segmentada que explica con claridad la arquitectura de la cita:
     * `[00:00 – 00:45] Diagnóstico y aplicación en silla (45 min)`
     * `[00:45 – 01:45] Tiempo de exposición química / Procesamiento (60 min)` *(tooltip amigable: "Durante este tiempo actúa el producto")*
     * `[01:45 – 02:30] Lavado, matiz y finalización (45 min)`
     * **Resumen:** *Duración total de tu visita: 2h 30m*.
  4. **`HairBleachWarning`:** Alerta automática determinística cuando el salto de altura de tono (`nivel actual` $\rightarrow$ `nivel objetivo`) $\ge 4$ niveles o hay keratina/tinte negro previo: muestra banner informativo *"Requiere valoración técnica presencial o por WhatsApp antes de confirmar decoloración completa"* y ofrece agendar **cita gratuita/descontable de diagnóstico de 15 min** o enviar foto al colorista.

#### 4. LASH STUDIO — Parametría Técnica de Mirada + Checklist Pre/Post Cita
* **Problema que resuelve:** Las clientas llegan a su cita de pestañas con rímel resistente al agua (quitando 20 min de limpieza al turno) o sin entender la diferencia visual entre curvatura `C` vs. `D` o efecto *Cat-Eye* vs. *Doll-Eye*.
* **Componentes especializados:**
  1. **`LashCurlEffectSelector`:** Selector ilustrado interactivo (sin depender obligatoriamente de foto facial) con diagramas comparativos de: **Técnica** (*Lifting, Clásica 1:1, Híbrida, Volumen Ruso*), **Curvatura** (`J`, `B`, `C`, `CC`, `D`, `L`) y **Efecto/Mapa** (*Natural, Doll-Eye, Cat-Eye, Fox-Eye*). Si el PoC 4 supera el umbral `0%` de artefacto ocular (`D02`), activa el botón opcional de preview sobre foto periocular.
  2. **`LashCareChecklist`:** Acordeón/tarjeta obligatoria de confirmación rápida antes de cerrar reserva: *"Para que tus pestañas duren más: llega sin rímel ni aceites en ojos · evita lentes de contacto durante la sesión · recuerda que no podrás mojarlas en las primeras 24h"*. Se reenvía automáticamente en el recordatorio WhatsApp 24h antes.

#### 5. SKIN STUDIO — Ficha Cosmética Estructurada No-Clínica (Blindaje `VETO-06`)
* **Problema que resuelve:** Cumplir estrictamente la frontera entre cosmetología/estética ornamental (CIIU 9602, Ley 711 de 2001) y medicina estética / Historia Clínica (Res. 3100/2019 y Res. 1995/1999), eliminando el riesgo de `VETO-06` desde la interfaz.
* **Componentes especializados:**
  1. **`SkinCosmeticNeedPicker`:** Selector visual de objetivos exclusivamente cosméticos y no invasivos (*Hidratación profunda, Limpieza facial cosmética, Control de brillo/oleosidad, Luminosidad, Masaje facial relajante*). Cero términos clínicos o patológicos.
  2. **`SkinNonClinicalIntake`:** Ficha cosmética estructurada 100% por listas cerradas (*radio buttons* y *chips*):
     * Tipo de piel percibido: `Normal | Seca | Mixta | Grasa`
     * Sensibilidad cosmética declarada: `Ninguna conocida | Sensibilidad a fragancias | Sensibilidad a exfoliantes cosméticos`
     * Preferencia de textura/rutina actual: `Gel | Crema ligera | Bálsamo`
     * Campo opcional `"Preferencias de comodidad en cabina"` acotado a **`<= 300` caracteres** con banner fijo superior de alto contraste: **`"Uso exclusivamente cosmético. NO ingreses diagnósticos médicos, enfermedades, alergias farmacológicas ni medicamentos."`**
     * **Filtro DLP preventivo en tiempo real (en cliente y reforzado en backend):** Si el usuario escribe palabras restringidas (`botox`, `ácido hialurónico inyectable`, `melasma`, `isotretinoína`, `diagnóstico`, `paciente`, `receta`), el borde cambia a alerta y bloquea el guardado explicando que ese requerimiento debe valorarlo un profesional de salud habilitado fuera de la plataforma.

#### 6. BARBER STUDIO — Reserva Express 3 Toques (< 30 s) + Cola & Membresías
* **Problema que resuelve:** El cliente de barbería premium busca velocidad extrema (reservar en menos de 30 segundos desde un semáforo o historia de IG), saber si hay silla disponible ya (*walk-in queue*) y usar su membresía mensual sin fricciones.
* **Componentes especializados:**
  1. **`BarberExpress3Tap`:** Patrón de embudo comprimido en **3 pantallas/toques sin scroll largo**:
     * *Toque 1:* Elegir servicio o combo popular (*Corte + Barba*, *Corte Clásico*, *Ritual Toalla Caliente*) con precio COP y duración (`30–45 min`).
     * *Toque 2:* Elegir barbero (o botón destacado **"El primero disponible ahora"**) + píldoras de hora del día actual/mañana (`Hoy 4:30 p.m.`, `Hoy 5:15 p.m.`).
     * *Toque 3:* Número WhatsApp (si es nuevo, OTP rápido solo al confirmar) + botón único **"Confirmar turno"**.
  2. **`BarberMembershipCard`:** Si el cliente tiene membresía activa, sustituye automáticamente el módulo de pago de anticipo por una tarjeta de saldo claro: **`"Membresía Club Mensual Activa · Te quedan 2 cortes y 1 barba este mes · Total a pagar hoy: $0 COP"`**.
  3. **`BarberLiveQueueBadge`:** Indicador en tiempo real del estado de sillas en sucursal (*"2 barberos disponibles · Espera estimada: ~15 min"*), permitiendo reservar turno próximo en el acto.

---

## 3. Experiencia del Cliente (Portal Web Compartible por Link + WhatsApp)

### 3.1 Arquitectura de Información y Principio *Zero-App-Install*

Cada empresa recibe una URL propia compartible en biografía de Instagram, perfil de TikTok, Google Maps y respuestas de WhatsApp (`https://reserva.beautyintelligence.co/{tenant_slug}` o subdominio personalizado en planes superiores). El diseño cumple la Regla de Oro: **el cliente navega, explora, prueba IA y arma su carrito de reserva SIN crear cuenta ni descargar app**; la autenticación ligera (*OTP de 6 dígitos por WhatsApp o Magic Link*, conforme a `D04` Secc. 4.1) se solicita únicamente al momento de **confirmar la reserva / desbloquear renders HD adicionales**.

#### Mapa de Navegación del Portal Cliente (`360px` Mobile-First)
* **Cabecera Branded (Sticky Compacta, `56px`):** Logo del salón + Nombre + Selector de Sucursal (si es multisede) + Botón acceso rápido a **"Mis Citas / Cuenta"**.
* **Cuerpo Principal (Tabs / Rutas limpias):**
  1. **Inicio / Descubrir (`/{slug}`):** Portada con valor diferencial del salón, verticales activas en píldoras navegables (*Uñas, Cejas, Pestañas...*), servicios estrella, promociones vigentes y ubicación en Google Maps + botón directo a WhatsApp del negocio.
  2. **Catálogo Especializado (`/{slug}/servicios`):** Tarjetas adaptadas por vertical (Sección 2), precio total en **COP impuestos incluidos** (Ley 1480 Art. 26), duración real, opción de favorito (`❤️`) y botón **"Probar con IA"** (si la vertical lo soporta).
  3. **Estudio Visual IA (`/{slug}/probar-ia`):** Flujo *Visual-to-Booking* con compuerta On-Device (`$0`) $\rightarrow$ Render HD opcional $\rightarrow$ conversión directa a servicio pre-configurado.
  4. **Armador de Visita Combinada & Agenda (`/{slug}/reservar`):** Orquestador visual de múltiples servicios en una misma visita + selección de profesional/preferencia + franja horaria real.
  5. **Checkout Transparente (`/{slug}/pagar`):** Desglose legal Ley 1480 + Bre-B QR / Nequi / PSE / Tarjeta (vía pasarela PCI DSS SAQ A).
  6. **Mi Espacio (`/{slug}/mi-cuenta`):** Citas próximas (reprogramar/cancelar con 1 clic según política), historial multivertical, diseños guardados, favoritos, membresías, **centro granular de consentimientos** y **solicitudes ARCO / Habeas Data**.

### 3.2 Flujo Completo de Servicios Combinados (Paralelo vs. Secuencial)

Para resolver el escenario maestro del Brief (*"Una clienta reserva corte, coloración, cejas y uñas en una misma visita"*), el Motor de Reservas (`D06`) entrega opciones de agenda clasificadas y la UI las traduce en una **Línea de Tiempo Humana de Visita** (jamás una lista técnica confusa):

* **Modo Recomendado — "Visita Optimizada (Paralelo + Procesamiento)":**
  * `10:00 – 10:45` | **Aplicación Coloración** *(Estilista: Camila · Silla 2)*
  * `10:45 – 11:30` | **Tiempo de exposición de color + Manicure Semipermanente en paralelo** *(Manicurista: Laura · Mesa 1 — ¡Ahorras 45 min!)*
  * `11:30 – 12:15` | **Lavado, Matiz y Corte** *(Estilista: Camila · Lavacabezas 1)*
  * `12:15 – 12:45` | **Diseño de Cejas** *(Especialista: Sofía · Silla Visagismo)*
  * **Chip resumen:** *"4 servicios · Duración total optimizada: **2h 45m** (ahorras 60 min frente a agenda separada)"*.
* **Modo Alternativo — "Visita Secuencial Relajada":** Ordenado uno tras otro si la clienta prefiere no combinar atenciones simultáneas.

### 3.3 Flujo de Checkout, Anticipo Local (Bre-B / Nequi / PSE) y Cumplimiento Legal

1. **Transparencia Ley 1480 (Antes de pagar):** Bloque visible no oculto en enlaces diminutos que muestra: (a) Razón social, NIT, dirección física de la sucursal y canal PQRS (Art. 50); (b) Precio total en **COP** impuestos incluidos y valor exacto del anticipo vs. saldo restante a pagar en el salón (Art. 26); (c) Reglas claras de **reprogramación, cancelación y derecho de retracto** (Art. 47) con checkbox de aceptación explícita.
2. **Medios de Pago Locales sin Tarjeta Obligatoria:** Siguiendo `D01` (tarjetas solo ~9% combinado en Colombia; Bre-B >36M usuarios; Nequi/DaviPlata >54M registros), el checkout prioriza en orden visual:
   * **1.° Bre-B (Llave / QR Inmediato Interoperable):** Muestra QR dinámico + llave alfanumérica copiable en 1 toque para pagar desde cualquier banco/billetera en segundos, con escucha por *polling/SSE* de confirmación automática vía *webhook* (erradica envío de pantallazos falsos).
   * **2.° Nequi Push / PSE (Wompi Hosted Checkout — SAQ A):** Redirección limpia a la pasarela PCI Nivel 1 (`VETO-08`) con estado en tiempo real al regresar. *Nunca* se capturan dígitos de tarjeta ni CVV en formularios propios.
   * **3.° Tarjeta Débito / Crédito (Opcional dentro de pasarela hospedada):** Disponible sin ser requisito bloqueante.
3. **Resiliencia ante cierre o recarga:** Si la clienta cierra el navegador durante el pago en Nequi/PSE, el slot queda reservado temporalmente (*hold* configurable de 10–15 min) y recibe un enlace de recuperación por WhatsApp para retomar el checkout o confirmar si el webhook ya aprobó el pago.

### 3.4 Consentimientos Granulares y Centro de Privacidad ARCO

Conforme a `LEG-02`, `LEG-04` y `VETO-03` de `D04`:
* **5 interruptores independientes (todos OFF/desmarcados por defecto salvo el servicio base contractual):**
  1. Tratamiento base para gestionar citas y recordatorios transaccionales *(necesario para agendar)*.
  2. Uso de fotografía para prueba virtual IA *(**facultativo**; etiquetado: "Opcional — no afecta tu reserva"; borrado en 15 min)*.
  3. Guardar diseño resultante en mi perfil para que el profesional lo revise antes de la cita *(opcional, 90 días)*.
  4. Autorizar uso de foto de resultado terminado en portafolio público/redes del salón *(opcional, revocable en 1 clic)*.
  5. Recibir promociones y recordatorios de mantenimiento por WhatsApp / Email *(opcional, sujeto a Ley 2300 y `"STOP"`)*.
* **Portal ARCO en `"Mi Espacio"`:** Botones directos para *Descargar mis datos (JSON/PDF)*, *Corregir datos*, *Revocar consentimiento de fotos/marketing* y *Solicitar supresión de cuenta/fotos*. Cuando existe una petición activa, muestra el badge legal **`"RECLAMO EN TRÁMITE"`** y cuenta regresiva informativa (10/15 días hábiles).

### 3.5 Diagrama End-to-End del Viaje del Cliente

```mermaid
flowchart LR
    A["Link en IG / TikTok / WhatsApp<br/>(Cero app · LCP < 2.0s)"] --> B["Portal Branded del Salon<br/>(Explora Verticales y Precios COP)"]
    B --> C{"Usa Prueba IA Visual?"}
    C -- "No (Opcional - Ley 1581)" --> F["Configurador de Servicio<br/>por Vertical"]
    C -- "Si: Consentimiento Facultativo<br/>(Desmarcado por defecto)" --> D["Embudo IA On-Device ($0)<br/>MediaPipe + Lab Catalogo"]
    D --> E{"Quiere Render HD?<br/>(Turnstile + WhatsApp OTP)"}
    E -- "Solo Preview Rapido" --> F
    E -- "Si (Render HD Async 5-10s<br/>+ Opcion Validar Profesional)" --> F
    F --> G["Armador Visita Combinada<br/>(Orquestacion Paralela / Secuencial)"]
    G --> H["Revision Ley 1480 +<br/>Anticipo Condicional"]
    H --> I{"Regla exige anticipo?"}
    I -- "No / Membresia Activa" --> K["Confirmacion Instantanea<br/>+ Mensaje WhatsApp Utility"]
    I -- "Si (Ej. >$120k / >90min)" --> J["Checkout SAQ A: Bre-B QR /<br/>Nequi / PSE (Sin Tarjeta Oblig.)"]
    J -- "Webhook HMAC Verificado" --> K
    K --> L["Cita Agendada + Link 1-Toque<br/>Reprogramar / Cancelar / ARCO"]
```

---

## 4. Experiencia del Profesional (Mobile-First / PWA de Piso de Salón)

El profesional (manicurista, estilista, brow/lash artist, barbero, esteticista) es el usuario que usa la plataforma **8 a 10 horas al día**, muchas veces de pie, con guantes de nitrilo o manos húmedas. Si su app falla o es lenta, la adopción del SaaS fracasa (*churn* por sabotaje operativo en piso).

### 4.1 Ergonomía Física y Arquitectura de Navegación (Una Mano / *Thumb Zone*)

* **Barra de Navegación Inferior (4 destinos máximos, `56px` alto, targets $\ge 48 \times 48\text{ px}$):**
  1. **`Hoy` (Agenda Operativa):** Vista principal al abrir la PWA.
  2. **`Validar` (Bandeja Diseños IA):** Con contador numérico (*badge*) de diseños pendientes por aprobar.
  3. **`Clientes` (Fichas & Portafolio):** Buscador rápido por nombre o últimos 4 dígitos del celular.
  4. **`Mis Ingresos` (Comisiones & Metas):** Transparencia diaria y mensual en COP.
* **Soporte Offline-First:** La agenda del día y las fichas básicas de citas confirmadas se sincronizan en `IndexedDB`. Si el salón sufre un micro-corte de Wi-Fi, el profesional puede ver su siguiente cita, marcar *Check-In / Trabajo Terminado* y la PWA encola la mutación con `Background Sync API`.

### 4.2 Flujos Críticos del Profesional

1. **Agenda Inteligente del Día (`Hoy`):**
   * Bloques codificados visualmente diferenciando **Tiempo Activo** (color sólido vertical) de **Processing Time** (banda rayada sutil donde la silla/profesional queda libre para otra tarea breve o descanso).
   * Botón grande de **Check-In ("Llegó el cliente")** y **Finalizar Servicio** (genera evidencia horaria clave contra reversiones de pago Ley 1480 Art. 51).
   * Acciones rápidas de **Bloqueo de Descanso / Almuerzo** en 2 toques y consulta de **Servicios Autorizados** (solo ve las especialidades y servicios para los que tiene certificación/habilitación en la sucursal).
2. **Bandeja de Validación de Diseños IA (`Validar`):**
   * Cuando una clienta usó *"Solicitar validación a tu manicurista/colorista"*, el profesional recibe notificación push PWA / WhatsApp y ve en pantalla dividida: **Foto/Render IA aprobado por la clienta + Insumos/Tono SKU + Tiempo base estimado**.
   * **3 acciones claras (`48px` alto):**
     * **`Aprobar tal cual` (1 toque):** Confirma la cita sin cambios.
     * **`Ajustar tiempo / precio`:** Selector rápido (`+15/+30/+45 min` o cambio a técnica real viable) + nota breve predefinida; dispara automáticamente plantilla WhatsApp de aprobación al cliente antes de confirmar cambios.
     * **`Sugerir alternativa`:** Permite adjuntar foto del portafolio real o pedir cita de diagnóstico previo (ej. en decoloraciones de alto riesgo).
3. **Ficha del Cliente Multivertical y Registro de Trabajo + Portafolio Seguro:**
   * Muestra historial transversal en el negocio (ej. *"Clienta frecuente de Nail Studio y Brow Studio; último tinte hace 42 días"*). En **Skin Studio**, solo muestra la **Ficha Cosmética Estructurada** (`VETO-06`).
   * **Subida Rápida a Portafolio con Compuerta Legal Automática:** Al tocar *"Registrar foto de trabajo terminado"*, la app consulta automáticamente el flag `portfolio_image_opt_in` del cliente:
     * Si está en `true`: permite subir la foto (comprimida en Web Worker a WebP y limpiada de EXIF en backend) al portafolio público del profesional.
     * Si está en `false`: **bloquea la publicación pública por defecto** y ofrece (a) guardar solo foto de respaldo interno de fórmula sin rostro (si aplica) o (b) generar un **QR rápido en pantalla** para que la clienta escanee y otorgue consentimiento de portafolio en 10 segundos.
4. **Liquidación Transparente de Comisiones (`Mis Ingresos`):**
   * Accesible con refuerzo de sesión/MFA (conforme a `D04` Secc. 4.1).
   * Muestra de forma auditable: **Ganado hoy ($ COP)**, **Acumulado quincena/mes**, y el desglose exacto según el esquema contratado (`D01` Hallazgo 5): *(Valor servicio − Descuento de insumos parametrizado) × % Comisión − Deducción por arriendo de silla si aplica*. Reduce drásticamente las fricciones semanales entre estilistas y dueños.

---

## 5. Experiencia del Propietario / Administrador (Desktop + Tablet/Mobile)

El Administrador necesita dos modos ergonómicos: **Modo Operación Rápida (Tablet/Móvil en recepción o en movimiento)** para caja/agenda/turnos y **Modo Dirección Estratégica (Desktop)** para configuración, finanzas, campañas y analítica.

### 5.1 Arquitectura de Navegación (Sidebar Colapsable Desktop / Drawer Tablet)

1. **`Inicio` (Pulso del Negocio & `AI Business Director`):** Ventas del día/mes en COP, tasa de ocupación por silla/cabina, *no-shows* evitados, alertas operativas y panel conversacional del `AI Business Director` (con disclaimer de cifras verificadas contra Capa Semántica Determinista, cero texto libre inventado).
2. **`Agenda & Recepción`:** Vista multi-profesional / multi-recurso (sillas, lavacabezas, cabinas), *drag-and-drop* en desktop, registro de *walk-ins* y estado de anticipos en tiempo real (Bre-B/Wompi).
3. **`Caja & POS DIAN`:** Cierre de servicio, suma de productos retail, cobro mixto (anticipo ya conciliado + saldo efectivo/datáfono/QR) y botón **"Emitir Tirilla/Factura Electrónica DIAN"** (muestra CUDE + QR y envío automático al correo/WhatsApp del cliente).
4. **`Catálogo & Verticales`:** Activación de verticales, constructor de servicios especializado por vertical y reglas condicionales de anticipo.
5. **`Equipo & Comisiones`:** Profesionales, habilidades por vertical, horarios, liquidación masiva de comisiones/arriendo de silla y revocación instantánea de acceso al desvincular personal.
6. **`Clientes, Campañas & ARCO`:** CRM segmentado, lanzador de campañas con **Gate Legal Ley 2300** y bandeja de derechos ARCO.
7. **`Consumo IA & Integraciones`:** Monitor financiero de IA en COP/créditos, WhatsApp Cloud API, Wompi/Bre-B, Proveedor DIAN.
8. **`Configuración, Privacidad & Soporte`:** Sucursales, Brand Kit, DPA firmado, auditoría inmutable y **Código Temporal *Break-Glass***.

### 5.2 Flujos Clave de Administración y Cumplimiento

#### A. Onboarding Guiado Bloqueante (Primer Día en < 30 Minutos)
El asistente paso a paso impide publicar el portal al público hasta cerrar los requisitos legales mínimos (`LEG-01`, `LEG-03`, `VETO-06`):
* **Paso 1 — Datos Legales y Firma Electrónica del DPA:** Razón social, NIT, dirección de sucursal, correo PQRS y firma electrónica con hash SHA-256 del **Contrato de Transmisión de Datos Personales** (Art. 2.2.2.25.5.2 Decreto 1074).
* **Paso 2 — Activación de Verticales:** Checkboxes por especialidad. Si activa **`Skin Studio`**, se abre un `<dialog>` bloqueante obligatorio declarando que la plataforma **no es Historia Clínica Electrónica (HCE)** ni sustituye habilitación Res. 3100/2019 (`LEG-09`).
* **Paso 3 — Conexión Estratégica (WhatsApp + Pagos):** Flujo oficial **Embedded Signup de Meta** en popup guiado + credenciales verificadas de **Wompi / Bre-B** (probadas con ping en vivo) + enlace de prueba del Proveedor Tecnológico DIAN.
* **Paso 4 — Brand Kit & Publicación de Aviso de Privacidad:** Subida de logo, selección de color (con validación en vivo de contraste WCAG AA) y generación automática de la plantilla de Aviso de Privacidad del Tenant.

#### B. Constructor de Servicios y Reglas Condicionales de Anticipo
* Al crear un servicio, la interfaz adapta sus campos según la vertical elegida (ej. en `Hair Studio` exige desglose de *Tiempo de aplicación + Processing time + Finalización* y tipo de recurso requerido; en `Skin Studio` bloquea términos invasivos mediante validación en tiempo real).
* **Constructor visual de Reglas de Anticipo (`D01` Secc. 3.3):** Switches simples sin código para que el dueño no pierda clientes por fricción innecesaria: *"Pedir 30% de anticipo solo cuando: [✓] Servicio > $120.000 COP  [✓] Duración > 90 min  [✓] Día sábado  [✓] Cliente con ≥ 1 inasistencia previa"*.

#### C. Campañas Comerciales con Gate Legal Ley 2300 (Preview en Vivo)
* Antes de programar una campaña WhatsApp/SMS/Email (ej. recuperación de clientas de Nail Studio en día 18), la pantalla muestra un **Simulador de Cumplimiento Ley 2300**:
  * **Audiencia filtrada automáticamente:** *142 elegibles → -19 sin opt-in → -6 en lista RNE (CRC) → -12 contactadas esta semana = **105 destinatarios legales***.
  * **Selector de Ventana Horaria (`America/Bogota`):** Bloquea físicamente en el *date-picker* domingos, festivos nacionales colombianos y horas fuera de **L–V 07:00–19:00 / Sáb 08:00–15:00** (`VETO-07`). Si una campaña se programa cerca del cierre (ej. 18:55), advierte que los mensajes residuales se pausarán automáticamente hasta el siguiente horario hábil.
  * **Costo Estimado Transparente:** Muestra en COP el costo exacto de plantilla *Marketing* Meta antes de aprobar el envío (`HITL`).

#### D. Monitor de Consumo de IA en COP/Créditos y Protocolo *Break-Glass*
* **Tablero FinOps de IA (`D02` Secc. 4.3):** Barra de progreso clara: *Créditos incluidos usados (`210 / 350`) · Equivalente consumido en COP (`$30.857 COP` a TRM del día) · Desglose por vertical y retorno estimado (citas convertidas desde prueba virtual)*. Permite configurar alerta al `70% / 90%`, comportamiento al `100%` (*Degradar a On-Device gratuito* vs. *Auto-recarga con tope en COP*) y compra de paquetes *top-up*.
* **Autorización de Soporte *Break-Glass* (`VETO-10`):** En *Configuración → Soporte*, el Propietario puede tocar **"Generar código temporal de soporte"**, elegir alcance (`Solo lectura` por defecto) y duración (`2h` o `4h`). Mientras un ingeniero de plataforma está conectado, **toda pantalla del Administrador muestra un banner superior persistente en ámbar** (*"Soporte técnico autorizado activo — Expira en 01:42:10"*) con el botón rojo **`"Revocar acceso ahora"`** (`< 5 s`) y enlace directo al log inmutable de acciones realizadas.

---

## 6. Experiencia del Superadministrador (Backoffice Operativo SaaS)

Diseñada exclusivamente para el equipo interno de BEAUTY INTELLIGENCE bajo **Microsoft Entra ID Workforce + FIDO2/Passkey** (`D04` Secc. 4.1), con separación estricta entre **Plano de Control SaaS** (visible por defecto) y **Plano de Datos de Tenants** (bloqueado por defecto).

### 6.1 Módulos Principales del Backoffice

1. **Gestión de Tenants y Suscripciones:** Alta/suspensión de empresas, asignación de planes (*Estudio Boutique, Salón Mediano, Multisucursal, Enterprise Silo*), estado de facturación SaaS y emisión DIAN de la suscripción del propio SaaS.
2. **Catálogo Maestro de Verticales y Capacidades (`CAPA 2` Admin):** Editor visual versionado donde producto define nuevas especialidades sin desplegar código de núcleo: esquema de atributos JSON, recursos físicos compatibles, flags de `VerticalExperienceManifest` y mapeo a capacidades de `BEAUTY AI ENGINE`.
3. **Centro de Salud Global y Observabilidad (`CAPA 5`):**
   * **Salud de Webhooks & Colas:** Tasa de éxito/latencia de webhooks **Meta WhatsApp** y **Wompi/Bre-B**, y visor de **Dead Letter Queues (DLQ)** con acción de *re-drive* seguro sin exponer PII de clientes finales.
   * **Observabilidad IA Multi-Proveedor (LiteLLM + Langfuse):** Latencia p50/p95 y tasa de error por proveedor (`BFL FLUX`, `Vertex AI`, `Azure OpenAI`, `Modal L4`), estado de *circuit breakers*, consumo agregado por plan y margen bruto IA en USD/COP.
   * **Salud de Facturación DIAN:** Estado de colas de transmisión al Proveedor Tecnológico y rechazos XML/CUDE agregados por tenant.
4. **Auditoría Global de Plataforma:** Eventos de seguridad, alertas de intentos cross-tenant (`404`/RLS), fallos HMAC en webhooks, rechazos DLP en Skin Studio y cumplimiento de SLAs ARCO agregados (sin leer nombres ni fotos de clientes finales).
5. **Consola de Soporte *Break-Glass* Auditado (`VETO-10`):**
   * Por defecto, la ficha de un Tenant muestra únicamente métricas operativas anonimizadas y configuración técnica.
   * Para inspeccionar un error funcional en la cuenta de un cliente, el botón **"Iniciar sesión de soporte *Break-Glass*"** abre un flujo obligatorio de 3 campos: **ID de Ticket + Código temporal entregado por el Propietario + Confirmación MFA FIDO2**. Cualquier sesión queda grabada con reloj descendente visible y se corta instantáneamente si el Propietario revoca el permiso.

---

## 7. Rendimiento Móvil en Colombia, Accesibilidad y Flujos Críticos

### 7.1 Presupuesto Técnico Estricto para Android Gama Media y Redes 4G

Basado en el perfil real de dispositivos en Colombia (`Samsung Galaxy A-series`, `Xiaomi Redmi`, `Motorola G`, `4–6 GB RAM`, `ARM Mali / Adreno 6xx` bajo 4G variable descritos en `D02` Secc. 3.2):

| Métrica / Artefacto | Presupuesto Máximo Obligatorio | Estrategia de Implementación Frontend |
|---|---|---|
| **JS Inicial del Portal Cliente** | **`< 150 KB` gzipped** *(Shell + Reserva base)* | SSR / React Server Components (Next.js App Router) + hidratación parcial. Prohibido importar *barrel files* (`index.ts` gigantes) o librerías de gráficos en el portal público. |
| **LCP (p75 4G Colombia)** | **`< 2.0 segundos`** | Fuente web auto-hospedada (`WOFF2` subset español, `font-display: swap`), imagen hero en WebP/AVIF con `fetchPriority="high"` y tamaño explícito, cero cascadas de fetch cliente antes del primer pintado. |
| **INP (p75 Android Gama Media)** | **`< 150 milisegundos`** | Cero *Long Tasks* `> 50 ms`; uso de `useTransition`/`useDeferredValue` en filtros de catálogo y horarios; compresión de fotos y validación de encuadre ejecutadas en **Web Worker** fuera del hilo principal. |
| **CLS** | **`< 0.05`** | Reservar `aspect-ratio` en tarjetas de portafolio/paletas y geometría exacta en skeletons de horarios y slots de IA. |
| **Bundle ML On-Device** | **`<= 8 MB` (Lazy-loaded)** | Descargado **únicamente** cuando el usuario toca `"Probar con IA"` y acepta consentimiento; cacheado en `IndexedDB` / `Service Worker`. |
| **Subida de Foto para Render HD** | **`150–320 KB` (`< 0.8 s` en 4G)** | Redimensionado y compresión en cliente a **WebP calidad 85%, máx. `1024 px`** vía `OffscreenCanvas` en Web Worker (reduciendo subidas crudas de 5–8 MB). |
| **Estabilidad de Memoria (RAM)** | **Cero crashes por OOM** | Cascada explícita `navigator.gpu?.requestAdapter()` $\rightarrow$ `WASM-SIMD` $\rightarrow$ `Foto Fija Servidor`; llamado obligatorio a `.dispose()` de tensores y liberación de `MediaStream` de cámara en evento `visibilitychange` (cuando el cliente cambia a WhatsApp/Nequi). |

### 7.2 Pruebas Mecánicas Obligatorias de UX/Frontend en `verificar.py`

Para cumplir la Regla de No Auto-Certificación de `AGENTS.md` y habilitar la certificación futura por `Director_Calidad_QA_Testing`, el script `verificar.py` del proyecto deberá automatizar las siguientes compuertas de frontend:

1. **Integridad de Bundle y DOM:** Verificación de sintaxis JS/TS sin errores, cruce estático de que todo identificador crítico (`testid`/ID) consumido en flujos E2E exista en el DOM real servido.
2. **Playwright + `axe-core` (WCAG 2.2 AA):** Cero violaciones `critical` o `serious` en las 4 experiencias; verificación geométrica (`boundingBox`) de que botones primarios en la PWA Profesional miden **$\ge 48 \times 48\text{ px}$** y en Portal Cliente **$\ge 44 \times 44\text{ px}$**.
3. **Budget Check en Emulación 4G + Moto G (`360px` ancho):** Medición automatizada de `JS < 150 KB` en ruta pública `/{slug}`, `CLS < 0.05` y cero desbordamiento horizontal (`scrollWidth <= innerWidth`) a `360px`.
4. **Pruebas Funcionales de Cumplimiento en UI:**
   * Verificar que los 5 checkboxes de consentimiento inician desmarcados y que el flujo completo de reserva funciona con IA desactivada (`VETO-03`).
   * Verificar que `Skin Studio` bloquea en UI términos médicos prohibidos (`VETO-06`).
   * Verificar que el calendario de campañas bloquea selección de domingos/festivos y horas fuera de Ley 2300 (`VETO-07`).

---

## 8. Debate Crítico y Decisiones Pendientes

En estricto cumplimiento de la **Sección 16 (Protocolo de Debate)** del Brief v2.0, este Director cuestiona sin complacencia los puntos de fricción real donde diseños optimistas suelen fallar en campo en Colombia y propone soluciones de ingeniería concretas.

### 8.1 Cuestionamiento #1: El "Cementerio de los Navegadores In-App" (Instagram, TikTok y WhatsApp)
* **El riesgo oculto:** Según `D01`, más del **83%–92%** del descubrimiento y conversación en Colombia ocurre en Instagram, TikTok y WhatsApp. Cuando una clienta toca el enlace del salón en la bio de Instagram o TikTok, **no se abre Chrome ni Safari**: se abre el *In-App WebView* de Meta/ByteDance. Históricamente, estos WebViews restringen o rompen el acceso a `getUserMedia` (cámara en vivo para prueba IA), deshabilitan WebGPU, pierden cookies/storage al volver de una pasarela bancaria (PSE/Nequi) o bloquean ventanas emergentes.
* **Propuesta superior obligatoria:**
  1. **Detector temprano de WebView (`InAppBrowserGuard`):** Si el usuario entra desde Instagram/TikTok WebView y toca **"Usar cámara en vivo"** o **"Pagar con PSE/Nequi"**, mostrar un modal nativo elegante en 1 toque: **"Para usar el probador con cámara y pagar sin interrupciones, ábrelo en tu navegador"** con botón directo (`intent://...#Intent;scheme=https;package=com.android.chrome;end` en Android y botón de *"Copiar enlace / Abrir en Safari"* con guía visual en iOS).
  2. **Plan B invisible dentro del mismo WebView:** Mantener funcional el selector `<input type="file" accept="image/*" capture="user">` (que invoca la cámara nativa del sistema operativo incluso dentro de WebViews donde `getUserMedia` falla) y **Pure Redirect** de pago con enlace de recuperación por WhatsApp.

### 8.2 Cuestionamiento #2: Latencia y Decepción en Android Gama Media (`360px` + 4G) con IA Visual
* **El riesgo oculto:** Prometer *"Prueba virtual en tiempo real"* en un Samsung A14/A24 o Redmi con ARM Mali sobre 4G en un salón con iluminación amarilla puede resultar en carga lenta (`> 8 MB` de modelos), congelamiento del teléfono o bordes defectuosos que desacrediten al salón antes de reservar.
* **Propuesta superior obligatoria:**
  1. **Regla *Photo-First* por defecto en móviles limitados:** Si `navigator.deviceMemory <= 3` o falla `WebGPU + WASM-SIMD`, la UI no muestra errores técnicos ni cámara lenta; abre directamente **Captura Guiada de Foto / Galería** optimizada (`< 320 KB` WebP), manteniendo la experiencia fluida.
  2. **Embudo On-Device $\rightarrow$ HD (`D02` Secc. 4.2) diseñado como valor percibido:** El usuario anónimo prueba colores/estilos rápidos al instante (`$0` cloud), y cuando elige su favorito toca **"Generar foto realista HD"** (protegido con Turnstile + verificación WhatsApp al superar 2 pruebas), convirtiendo el control anti-abuso (*Denial of Wallet*) en captura limpia de *lead* para el salón.

### 8.3 Cuestionamiento #3: Tensión entre "MVP Integral de 6 Verticales" y Profundidad UX Real
* **Diagnóstico:** Coincidiendo con `D01` (Secc. 8) y `D02` (Secc. 8), pretender diseñar, probar en campo y pulir **simultáneamente las 6 UX especializadas + 4 motores visuales de IA** para el Día 1 diluye la calidad artesanal que diferencia a BEAUTY INTELLIGENCE de un formulario genérico.
* **Postura de UX/UI:**
  * Construir el **`Experience Engine` basado en `VerticalExperienceManifest`** desde el Día 1 con las **6 verticales modeladas a nivel de arquitectura**, pero priorizar el pulido de campo, usabilidad en hardware Android real y PoCs visuales en **Ola 1 (`Nail Studio + Brow Studio + Lash Studio`)**, habilitando **Ola 2 (`Hair Studio` color + `Barber Studio`)** y **Ola 3 (`Skin Studio` no clínico)** de forma progresiva, y manteniendo **AI Hair Cut** diferido a Fase 2.

### 8.4 Decisiones Pendientes para Aprobación del Gerente General

| ID | Decisión UX/UI Pendiente | Opciones Evaluadas | Recomendación del Director UX/UI |
|---|---|---|---|
| **DEC-UX-01** | **Estrategia de apertura fuera de In-App WebViews (IG/TikTok)** | *(A)* Bloquear todo el portal en WebView pidiendo abrir Chrome; *(B)* Permitir navegación/reserva/galería dentro del WebView y activar *"Abrir en navegador seguro"* / cámara nativa OS solo al invocar Prueba IA en vivo o pago PSE. | **Opción B:** Cero rebote en el primer clic desde redes sociales (`LCP < 2.0 s`), manteniendo tasas altas de conversión. |
| **DEC-UX-02** | **Nivel de personalización del Brand Kit del Tenant** | *(A)* Libertad total de colores/fuentes CSS; *(B)* Personalización estructurada (Logo + Color Primario con auto-contraste OKLCH + 3 pares tipográficos curados). | **Opción B:** Protege accesibilidad WCAG 2.2 AA, evita interfaces rotas en `360px` y mantiene la estética editorial de marca blanca. |
| **DEC-UX-03** | **Política de edición en citas con diseño IA validado** | *(A)* Confirmación inmediata de la cita y el profesional ajusta después; *(B)* Pre-reserva sujeta a confirmación del profesional cuando el cliente solicita diseño complejo/coloración mayor, con SLA de respuesta y notificación WhatsApp. | **Opción B** para diseños complejos (`Nail Art` avanzado / cambios de color extremos); **Opción A** para servicios estándar/colores sólidos. |
| **DEC-UX-04** | **Umbral de captura WhatsApp en el Embudo IA del Portal Público** | *(A)* Pedir número WhatsApp antes de la 1.ª prueba IA; *(B)* Permitir On-Device `$0` libre + hasta 2 renders HD anónimos (con Turnstile) y pedir WhatsApp OTP del 3.º al 5.º render HD. | **Opción B** (alineada con `D02` `D-IA-03`): demuestra valor mágico al instante antes de pedir el dato de contacto. |
| **DEC-UX-05** | **Priorización de pruebas de campo UX en dispositivos reales** | *(A)* Validar solo en simuladores Desktop Chrome; *(B)* Laboratorio mínimo de 3 dispositivos físicos colombianos (`Samsung A-series` 4GB RAM, `Redmi Note` 4G y `iPhone SE/13`) dentro de WebViews reales de IG/WhatsApp antes del Piloto. | **Opción B:** Obligatoria antes de pasar de piloto a lanzamiento comercial. |

---
*Dictamen emitido por el `Director_Frontend_UX` en modo solo lectura (Fase N0). Cero archivos modificados en disco. Remitido al Coordinador para archivo en `02_Dictamenes/D07_Experiencia_Usuario_UX.md` e integración en la Sección 11 del Documento Maestro.*
