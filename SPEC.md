# ESPECIFICACIÓN TÉCNICA Y DE NEGOCIO (SPEC.md) — BEAUTY INTELLIGENCE

**Proyecto:** BEAUTY INTELLIGENCE — Ecosistema SaaS Multiempresa, Multisucursal y Multivertical de Belleza  
**Nivel de Rigor:** `N3: Producción Crítica` (Dinero, pagos, datos personales/biométricos Colombia, alta concurrencia)  
**Versión de la Spec:** `3.3.0`  
**Fecha:** `2026-12-02`  
**Arquitecto SDD Responsable:** `Director_Arquitecto_Especificaciones` (Consolidado tras aprobación ejecutiva del Documento Maestro v2.0)  
**Mercado Inicial:** Colombia (`COP`, `America/Bogota`, `TRM Ref. $3.498,46 COP/USD`)  
**Lanzador Oficial (Entry-Point First):** `03_Despliegue/iniciar_beauty_intelligence.bat` *(objetivo de Fase 7; Gate 0 verifica contratos previos a construcción)*

---

## 1. Metadatos, Stack Rectificado y Clasificación de Alcance

### 1.1 Stack Tecnológico Unificado (`ADR-01`, `ADR-12`, `ADR-14`)
* **Backend Core, Vertical Engine y Adaptadores:** `Python 3.12` + `FastAPI` + `SQLAlchemy 2.0` (`asyncpg` con `statement_cache_size=0`) + `Pydantic v2` + `OR-Tools` / `scipy`.
* **Servicio AI Engine Desacoplado (`CAPA 3`):** `Python 3.12` + `FastAPI` + `LangGraph` + `LiteLLM` + `ONNX` / `SAM 2` / `OpenCV` + `DeepEval` / `colorex` CIE $L^*a^*b^*$.
* **Frontend & Edge AI (`CAPA 4`):** `React 19 + TypeScript + Vite 6 + Tailwind CSS + Vaul + Framer Motion + Lucide + Zustand + @mediapipe/tasks-vision` (`HandLandmarker`, `FaceLandmarker`, `ImageSegmenter` capilar en `apps/web/public/mediapipe/`), compilado a `apps/web/dist/` sirviendo **100% de las rutas UI (`/`, `/app`, `/s/{slug}`, `/admin`, `/s/{slug}/admin`)** desde **FastAPI `:8000`** con *code-splitting* (`React.lazy` para `/` y `/admin`) y eliminación de HTML/JS legacy. Contratos sincronizados vía `OpenAPI 3.1` + `openapi-typescript`.
* **Datos & Persistencia (`CAPA 5`):** `PostgreSQL 17` (`FORCE ROW LEVEL SECURITY` + `pgvector` + `btree_gist`) detrás de `PgBouncer` en puerto `6432` (**Transaction Mode**), `Redis 7` (particionado `bi:{env}:t:{tenant_id}:*` + Kill-Switch `CACHE_TTL_S=0`), `Azure Service Bus`, `Azure Blob Storage` (`CMK` privado `beauty-private-tryon` + WORM 5 años), `dbt Core` + `DuckDB`.
* **Cloud & Identidad:** `Azure East US 2` (Primaria) + `South Central US` (DR PITR) — rampa **Azure Container Apps (`minReplicas >= 1` síncronos, PG Flexible `D2ds_v5`) $\rightarrow$ Azure AKS (`120–150` salones o `>12k–15k` renders GPU/mes)**; `Microsoft Entra ID` (Superadmin FIDO2) + `OAuth 2.1 + PKCE (S256)` (`EdDSA`/`RS256` vía JWKS).

### 1.2 Alcance Activo vs. Feature Flags (`DEC-SDD-05`)
* **MVP Integral (Día 1 Técnico + Ola 1 Comercial):** Los **6 `Vertical Manifests`** (`Nail`, `Brow`, `Lash`, `Hair`, `Barber`, `Skin`) se modelan, versionan y certifican en `CONTRATOS/` y `verificar.py` desde el Día 1. La activación comercial **Ola 1** enfoca GTM en **`Nail + Brow + Lash` Studio**, **`Wallet + Referidos antifraude + Paquetes simples`**, **`AI Nail / AI Brow / AI Hair Color` (`On-Device` + HD $\Delta E_{00}$)** (`AI Lash HD` sujeto a PoC 4), `AI Advisor`, `AI Director v1`, `WhatsApp Cloud API + Coexistence` (`BYO Meta Card`, 1 burbuja/turno), `Wompi BYO + QR Bre-B 1%+IVA` (SAQ A Pure Redirect), `FEV SaaS propia` (`Alanube/Matias`) y `Comprobante Interno No Fiscal + CSV`.
* **Feature Flags Controlados (Ola 2 / Ola 3):** `Hair + Barber` GTM + `Membresías/GiftCards` + `Add-on POS DIAN Salones ($49.9k/mes)` + `WA Marketing Masivo` (**BLOQUEADO en código hasta integrar RNE CRC — `VETO-07`**) + `AI Hair Cut Beta` (`U3`) $\rightarrow$ Ola 2 (M7–M12); `Skin Studio` (CIIU 9602 + DLP `VETO-06`) + `Qwen-Image-Edit AKS GPU Spot` + `Lakehouse ADLS/Power BI` + `Silo Enterprise` $\rightarrow$ Ola 3 (M13+).
* **Fuera de Alcance Taxativo:** Marketplace B2C con comisión `20%–30%`, Medicina Estética (`CIIU 8692`), Historia Clínica / RIPS (`Res. 3100/1995`), Nómina Electrónica PILA, agregación de fondos de terceros (`SARLAFT`), Text-to-SQL libre (`VETO-14`).

---

## 2. Bounded Contexts, 11 Schemas PostgreSQL y Reglas de Frontera

El sistema prohíbe microservicios prematuros (`ADR-01`) y `JOIN` SQL cruzados entre bounded contexts (`test_boundaries.py`). La base de datos se segrega en **11 schemas lógicos gobernados por `FORCE ROW LEVEL SECURITY`** (`CONTRATOS/sql/001_schemas_and_rls.sql`):

1. `core_iam`: Empresas (`tenants`), sedes (`branches`), dominios públicos (`tenant_domains`), usuarios/membresías, `professionals`, `professional_branch_assignments` y `support_access_grants` (*Break-Glass*).
2. `verticals`: `vertical_manifests` (catálogo maestro de plataforma), `vertical_activations`, `professional_skills`, `service_definitions` y `service_stages`.
3. `booking_ops`: `resource_stations`, `availability_blocks`, `appointments`, `appointment_items`, `appointment_stages`, **`appointment_stage_allocations`** (donde viven las exclusiones `EXCLUDE USING gist` con `is_active_lock = true`), y `waitlist_entries`.
4. `finance_saas`: `payment_transactions` (Flujo A BYO y Flujo B SaaS, cero PAN/CVV), `commission_rules`, `commission_ledger` (3 esquemas Colombia), `saas_subscriptions`, `saas_invoices` y `salon_wallets`.
5. `crm_growth`: `clients` (unificado por `tenant_id`, aislado inter-tenant), `client_vertical_profiles` (metadata no biométrica), `service_packages`, `referral_links` y `arco_requests`.
6. `ai_engine`: `ai_credit_ledger` (doble entrada `GRANT | HOLD | COMMIT | ROLLBACK`), `tryon_sessions` (TTL efímero `15m/24h/72h`) y `rag_documents` (`vector(1536)` + `tsvector` con `FORCE RLS`).
7. `integration_ops`: `outbox_events` (`CloudEvents 1.0`), `idempotency_keys`, `inbound_webhook_events`, `tenant_provider_credentials` (AES-256-GCM + Key Vault KEK) y `compliance_ley2300_state`.
8. `audit_compliance`: Tablas estrictamente **inmutables (`INSERT/SELECT` únicamente, trigger SQL `42501` anti `UPDATE/DELETE`)**: `consent_records` (`client_id NULLABLE` + `subject_session_hash` con `CHECK`) y `audit_events` (*hash chain* SHA-256).
9. `analytics_bronze`, `analytics_silver`, `analytics_gold`: Capas Medallion de `dbt Core` (`K1..K11` en `CONTRATOS/bi/semantic_catalog.yaml`), todas protegidas explícitamente con `FORCE ROW LEVEL SECURITY` y prohibición de `CREATE OR REPLACE TABLE` destructivo.

**Librerías Compartidas Obligatorias en `shared_kernel/`:**
* **`MoneyCOP`:** Almacenamiento `NUMERIC(19,4)`, cálculo exacto decimal, redondeo `ROUND_HALF_EVEN` al peso entero (`0` decimales) para pasarela (`× 100` centavos Wompi) y prorrateo por *Largest Remainder* asignado al último ítem en combos/comisiones.
* **`ColombiaCalendarService`:** Calendario determinístico oficial Colombia (Ley 51/1983 Emiliani + Semana Santa 2025–2030) consumido por Ley 2300, Ley 1480 Art. 47, SLA ARCO y `dim_date_co`.

---

## 3. Casos de Uso y Criterios de Aceptación (Dado / Cuando / Entonces)

### `CU-01`: Aislamiento Multi-Tenant Fail-Closed bajo PgBouncer
* **Dado que** existen dos empresas (`Tenant A` y `Tenant B`) en PostgreSQL 17 detrás de PgBouncer (`:6432` Transaction Mode) y el rol `beauty_app_rw` carece de `BYPASSRLS` y `DELETE`.
* **Cuando** llegan 50 peticiones concurrentes intercalando JWTs de `Tenant A` y `Tenant B`, o se ejecuta una consulta omitiendo `set_config('app.tenant_id', ..., true)` en `AtomicUnitOfWork`.
* **Entonces** cada transacción ve únicamente filas de su `tenant_id`, cualquier consulta sin contexto retorna `0` filas / rechaza escritura (*fail-closed*), `PgBouncer` no mezcla sesiones ni falla por `prepared statement` (`statement_cache_size=0`), y cualquier intento cross-tenant de UUID ajeno retorna HTTP `404 Not Found` en formato **RFC 9457**.

### `CU-02`: Onboarding Bloqueante de Negocio y Verticales
* **Dado que** un Propietario registra una nueva empresa (`Tenant`) y desea activar su operación comercial en Colombia.
* **Cuando** intenta publicar su portal público `/{slug}` sin aceptar el DPA Ley 1581, sin configurar medios de pago/horarios o activando `SKIN_STUDIO` sin aceptar el disclaimer legal de CIIU 9602 no invasivo.
* **Entonces** el sistema bloquea la publicación (`422 Unprocessable Entity` RFC 9457) indicando exactamente el requisito faltante (Poka-Yoke), y solo al completar DPA + Meta Embedded Signup (tarjeta propia o configuración sandbox) + Wompi BYO marca el tenant como `ACTIVE`.

### `CU-03`: Reserva Simple y Combinada Multi-Etapa (`Corte + Color + Cejas + Uñas`)
* **Dado que** una sucursal tiene estilistas, especialistas, 2 `Lavacabezas` compartidos y el manifiesto de `Hair`, `Brow` y `Nail` activos con regla `UV_GEL_WATER_SAFE = false`.
* **Cuando** una clienta solicita **Coloración (`40m aplica + 45m gap + 20m lavado`), Corte (`40m`), Diseño de Cejas (`25m`) y Manicure Semipermanente (`50m`)** el sábado a las `09:00 AM`.
* **Entonces** el motor descompone en `ServiceStage`: libera al estilista `E1` en `09:40–10:25`, inserta **Cejas (`25m`)** dentro del `processing_gap_time` químico de `45m`, fusiona el lavado (`SMED -15m`) asegurando cupo en 1 de los 2 `Lavacabezas` a las `10:25`, bloquea por DAG ubicar **Manicure (`50m`)** antes del lavado/corte (`T+11:30–12:20`), reduce el tiempo de visita de `250m` a **`<= 205m`** (`200m` neto) y responde disponibilidad en `p95 < 150 ms`.

### `CU-04`: Concurrencia Extrema Anti-Doble-Reserva (`TH-09` / `OPS-MVP-03`)
* **Dado que** queda exactamente 1 profesional o 1 `Lavacabezas` libre en una franja horaria determinada.
* **Cuando** 50 peticiones simultáneas (portal web + WhatsApp AI Agent + PWA) intentan reservar esa misma franja.
* **Entonces** la restricción física `EXCLUDE USING gist` sobre `booking_ops.appointment_stage_allocations` (`WHERE is_active_lock = true`) garantiza exactamente **`1` reserva `201 Created`** (`HOLD_PENDING_PAYMENT`) y **`49` rechazos `409 Conflict` RFC 9457**, con `0` solapamientos y evento `Outbox` emitido solo en la transacción ganadora.

### `CU-05`: Poka-Yoke Datos Incompletos, Bioseguridad (`Res. 2827`) y DLP `SKIN STUDIO` (`VETO-06`)
* **Dado que** un Administrador crea o edita un servicio o registra notas en el perfil de un cliente.
* **Cuando** intenta guardar un servicio de `Nail`, `Lash`, `Skin` o `Barber` con `cleanup_buffer_min = 0`, un `Vertical Manifest` inválido contra Draft 2020-12, o un texto en `SKIN STUDIO` que contenga términos de `CONTRATOS/compliance/skin_studio_dlp_blocklist.json` (ej. *"bótox"*, *"ácido hialurónico inyectable"*, *"historia clínica"*, *"diagnóstico"*).
* **Entonces** el backend rechaza la operación determinísticamente con HTTP **`422 Unprocessable Entity`** señalando el campo y la regla infringida, sin almacenar ni una sola palabra clínica en BD.

### `CU-06`: Checkout SAQ A (`QR Bre-B` + `Wompi Pure Redirect`) y Reconciliación de Hold Expirado
* **Dado que** una reserva supera el umbral de anticipo (`>= $120.000 COP` o `> 90 min` o `reliability_score < 55`) y entra a `HOLD_PENDING_PAYMENT` (`30 min` normal / `15 min` pico vie-sáb, `Wompi expiration_time = hold_expires_at - 60s`).
* **Cuando** la clienta paga mediante QR Bre-B generado *server-side* o es redirigida a Wompi Hosted Checkout (`0` PAN/CVV en nuestro DOM), o cuando el job expirador corre sobre un `HOLD` vencido cuyo pago acaba de aprobarse en Wompi.
* **Entonces** el webhook validado por HMAC SHA-256 sobre *raw body* responde `< 50 ms`, concilia el pago vía Outbox promoviendo la cita a `CONFIRMED`, y el job expirador **consulta obligatoriamente a Wompi antes de expirar**, promoviendo a `CONFIRMED` si la pasarela reporta `APPROVED` (`OPS-MVP-04`).

### `CU-07`: Cancelación, Retracto Legal `Ley 1480 Art. 47` y Flujo `PENDING_TECH_VALIDATION`
* **Dado que** una clienta pagó anticipo en línea hace `< 5` días hábiles (`ColombiaCalendarService`) y la cita no ha iniciado (`CHECKED_IN` falso), O cuando la clienta adjunta un diseño complejo de `Nail Art` / coloración extrema que requiere validación del profesional.
* **Cuando** solicita retracto dentro de los 5 días hábiles previos al inicio, O cuando envía solicitud con diseño complejo IA.
* **Entonces** en el Caso 1 el sistema habilita devolución `100%` sin penalidad (`within_retracto = true`); fuera de ventana aplica reprogramación o saldo a Wallet; y en el Caso 2 la cita entra a `PENDING_TECH_VALIDATION` con lock GIST acotado (`validation_expires_at <= 2 h` laborales), notificando por PWA/WhatsApp al profesional para aprobar o proponer ajuste.

### `CU-08`: Smart Waitlist por Oleadas y `Compliance Gate` Ley 2300 / RNE (`VETO-07`)
* **Dado que** se libera una cita de `60 min` en un salón y existen 6 clientes en lista de espera (4 requieren `<= 60 min`, 2 requieren `90 min`).
* **Cuando** el worker procesa `slot.freed.v1` y el `Compliance Gate` evalúa horario y opt-in/RNE.
* **Entonces** solo los 4 clientes factibles califican, la primera oleada despacha máximo **3 mensajes `Utility`** en bloques de 15 min, y cualquier intento de despacho promocional fuera de `L–V 7am–7pm` / `Sáb 8am–3pm`, en domingo/festivo `ColombiaCalendarService`, tras `"STOP"` (`< 1 s`) o **con campaña `Marketing` sin conector RNE CRC operativo** es **bloqueado mecánicamente en backend**.

### `CU-09`: Prueba Virtual IA (`On-Device` $\rightarrow$ Render HD $L^*a^*b^*$) con Privacidad Biométrica (`VETO-03/04/05`)
* **Dado que** una visitante ingresa al portal `/{slug}/probar-ia` (incluyendo desde WebView de Instagram/TikTok vía `InAppBrowserGuard`).
* **Cuando** realiza pruebas instantáneas `On-Device` (`$0`) y luego solicita un Render HD del catálogo del salón (`U2`).
* **Entonces** puede completar una reserva **sin usar IA** (`VETO-03`), las 5 casillas de consentimiento biométrico inician desmarcadas y aceptan registro anónimo previo a OTP en `consent_records` (`subject_session_hash`), el gateway elimina **100% de tags EXIF/GPS**, enruta solo a proveedores con `ContentLogging: false` (ZDR/MAM), aplica hard-caps Redis (`2` anónimos Turnstile + `3` OTP; cuota `25/100/220/450` del salón con `HOLD` y `ROLLBACK` automático ante fallos), calibra color $\Delta E_{00}$ ($\le 3.0$ uña/ceja, $\le 4.5$ cabello), guarda en `beauty-private-tryon` con TTL `15m/24h/72h` emitiendo SAS **`<= 10 min`** únicamente al abrirse en portal autenticado, y persiste **`0` fotos biométricas** en el Perfil 360° tras expirar el TTL.

### `CU-10`: Bot WhatsApp IA (1 Burbuja/Turno), Audio y Coexistence (`smb_message_echoes`)
* **Dado que** un salón conecta su número vía Meta Embedded Signup con Coexistence activo.
* **Cuando** una clienta escribe o envía una nota de voz consultando disponibilidad o precios, o cuando el estilista responde manualmente desde el celular físico del salón (`smb_message_echoes`).
* **Entonces** el agente LangGraph valida prompts contra *prompt injection*, consulta únicamente `CatalogQueryPort` y `AvailabilityQueryPort`, responde consolidado en **máximo 1 burbuja por turno** (`Service 24h`), y al detectar un `smb_message_echo` **pausa automáticamente el bot en ese hilo** (cooldown configurable) sin pisar al humano.

### `CU-11`: `AI Business Director` sobre Capa Semántica Única (`VETO-14` + Balance Gold)
* **Dado que** el Propietario consulta ventas netas, ocupación o margen de su negocio al `AI Business Director` o abre su panel BI (`dbt analytics_gold`).
* **Cuando** el agente responde preguntas ejecutivas o genera el reporte semanal.
* **Entonces** **jamás genera SQL libre** (**VETO-14**): invoca herramientas de solo lectura sobre `CONTRATOS/bi/semantic_catalog.yaml` (`K1..K11`) filtradas por JWT + `FORCE RLS`, separa explícitamente `Ingreso Neto Operativo Devengado (K1)` vs. `Recaudo Caja (K2)` (excluyendo propinas/anticipos de `K1`), logra **`0,00%` de desviación numérica** frente al JSON semántico y cumple `|analytics_gold - bronze| < 0.01 COP`.

### `CU-12`: Liquidación de los 3 Esquemas de Comisiones Colombia + Cierre Diario Inmutable
* **Dado que** un salón tiene profesionales bajo los 3 esquemas reales en Colombia (Salario+Meta, `% Neto` tras descuento de insumos, Arriendo fijo de silla) y recibe propinas en citas `COMPLETED`.
* **Cuando** se ejecuta el cierre diario de caja y el Administrador cambia posteriormente un `%` de comisión para el mes siguiente.
* **Entonces** los cálculos usan `MoneyCOP` (`ROUND_HALF_EVEN`), las propinas permanecen `100%` íntegras sin comisión, los registros `COMPLETED` ya liquidados en `commission_ledger` **son inmutables ante cambios retroactivos de regla**, y el MVP emite **"Comprobante Interno No Fiscal + Export CSV Contador"** (sin botones muertos de POS DIAN).

### `CU-13`: Bandeja ARCO Colombia (`Ley 1581`) y Anonimización Auditada
* **Dado que** una clienta radica una consulta o reclamo de actualización/supresión de datos en el Centro ARCO o por WhatsApp/Email.
* **Cuando** transcurren los días hábiles contados por `ColombiaCalendarService`.
* **Entonces** el flujo genera alertas automáticas antes de vencer los **10 días hábiles (consulta)** y **15 días hábiles (reclamo)**, marca automáticamente `"RECLAMO EN TRÁMITE"` dentro de los 2 días hábiles cuando aplica, y ejecuta `beauty_anonymizer` (`SECURITY DEFINER`) conservando los libros tributarios contables anonimizados sin borrar registros de auditoría ni financieros.

### `CU-14`: Protocolo *Break-Glass* de Superadministrador y Auditoría WORM (`VETO-10/11`)
* **Dado que** un Superadministrador (`PLATFORM_SYSTEM_UUID`) necesita investigar un incidente reportado por un salón.
* **Cuando** intenta consultar datos operativos de `Tenant A` sin grant, o cuando recibe un `support_access_grant` temporal del Propietario.
* **Entonces** por defecto recibe `0` filas (`RLS` sobre `PLATFORM_SYSTEM_UUID`); con autorización explícita (`<= 4 horas`, `read_only`) + MFA step-up obtiene JWT con claim `act` (RFC 8693), cada lectura queda en `audit_compliance.audit_events` (*hash chain* SHA-256 bloqueado ante `UPDATE/DELETE` con SQLSTATE `42501`), y el Propietario puede revocar el acceso en **`< 5 segundos`**.

### `CU-15`: Registro Previo de Clienta y Entrada Única desde Link WhatsApp (`WhatsApp Zero-Redirect`)
* **Dado que** una clienta recibe por WhatsApp únicamente el enlace `/s/{slug}` (única interacción externa vía WhatsApp).
* **Cuando** abre el portal en su celular (`360px`) y realiza su Registro Previo (`full_name`, `phone_e164`, `client_pin` de 4 dígitos, `accept_ley1581 = true` obligatorio, `marketing_opt_in = false` por defecto) o reingresa con su celular y PIN / código de cita, pudiendo omitir por completo la cámara/prueba IA (`VETO-03`).
* **Entonces** el backend crea/actualiza su perfil intra-tenant (`0` biometría facial almacenada, `VETO-09`), registra su consentimiento Ley 1581 en `consent_records` y emite `client_session_token` (`X-Client-Token`) recordado en la app; si `accept_ley1581` es `false` bloquea determinísticamente con **HTTP `422` RFC 9457**.

### `CU-16`: Flujo Integral In-App "Mis Citas, Validación de Diseño, Reprogramación y ARCO"
* **Dado que** una clienta autenticada en `/s/{slug}` tiene citas agendadas (incluyendo `PENDING_TECH_VALIDATION`, propuesta de ajuste `+15m`/precio o `CONFIRMED`).
* **Cuando** navega dentro de la misma app a **"Mis Citas"** o **"Perfil"** para revisar el estado de su diseño en vivo, aprobar o rechazar un ajuste técnico, reprogramar horario (`409 Conflict` anti-doble reserva), escribir en el hilo interno con la estilista o radicar una solicitud ARCO Ley 1581 (`10/15` días hábiles vía `ColombiaCalendarService`).
* **Entonces** **100% de la interacción ocurre dentro de la app** (`0` redirecciones a `wa.me` tras entrar al link), los mensajes y preferencias de `SKIN_STUDIO` pasan por `SkinStudioDLPFilter` (**HTTP `422` `VETO-06`**), y cualquier acceso cross-tenant o cross-client retorna **HTTP `404 Not Found` RFC 9457 (`VETO-01`)**.

### `CU-17`: Buscador "Busca tu Diseño", Transferencia Visual `U1` y Render Fotorealista `U2 (/tryon-hd)`
* **Dado que** la clienta está en el Estudio Visual con su foto propia o modelo y abre **`Busca tu diseño`** (o sube una imagen descargada de internet).
* **Cuando** selecciona un diseño real de su vertical (`NAIL`, `BROW`, `LASH`, `HAIR`, `BARBER`), aplica capa `U1` (blending fotográfico en piel sin borde punteado exportado + paleta/textura mapeada a anclas MediaPipe + `ImageSegmenter` capilar) o solicita **`Vista Fotorealista IA`** (`POST /api/v1/public/tenants/{slug}/tryon-hd`).
* **Entonces** `U1` opera al instante a `$0` sin bloquear la cita (`VETO-03`); `U2 /tryon-hd` exige los 3 consentimientos (`403` si faltan), valida vertical soportada (`422`), limpia `100%` EXIF/GPS (`EXIF=0`), registra `ZDR=true` en `consent_records`, aplica cupo público `2+3` (`429`) y cuota del salón `25/100/220/450` (`402`), y ejecuta `ROLLBACK` automático (`0` créditos cobrados) con fallback fotométrico seguro si aún no hay clave Cloud configurada o si falla el proveedor.

### `CU-18`: Unificación SPA Editorial (`/`, `/s/{slug}`, `/admin`) y Bundle Único Docker
* **Dado que** cualquier usuario o administrador accede a `/`, `/s/{slug}`, `/admin` o `/s/{slug}/admin` desde móvil `360px` o escritorio.
* **Cuando** FastAPI sirve la aplicación compilada desde `apps/web/dist/index.html`.
* **Entonces** todas las rutas usan el Design System editorial Tailwind moderno (`0` HTML/JS legacy, `0` overflow horizontal en `360×800`, `0` errores JS) con compilación multi-stage verificada en `Dockerfile`.

### `CU-23`: Flujo Unificado 1-Disparo IA en 5 Verticales (`Uñas, Cejas, Pestañas, Cabello, Barbería`), Fix Plantillas SVG y Cupo 3 / 15 Días
* **Dado que** una usuaria accede a cualquiera de las **5 verticales visuales** (`NAIL_STUDIO`, `BROW_STUDIO`, `LASH_STUDIO`, `HAIR_STUDIO`, `BARBER_STUDIO`).
* **Cuando** 1) toma o sube su foto (aislamiento `hand` vs `face`), 2) configura libremente su **plantilla/diseño profesional + forma/arco/curvatura/corte + tamaño/largo + color/tono** a costo `\$0` sin consumir IA, y 3) oprime **`Aplicar con IA ✨`** (ya sea usando plantilla curada SVG o foto real de inspiración).
* **Entonces** el backend `/tryon-hd` soporta referencias SVG sin fallar en `ImagePrivacySanitizer`, inyecta la ficha estructurada (`design_code`, `target_hex`, `accent_hex`, `shape`, `length`, `technique`, `curl`, `cut_style`, `beard_style`) al prompt específico por vertical sobre la foto real preservada, aplica el cupo estricto de **máximo `3` pruebas IA por usuario en ventana móvil de `15` días** (`429` al 4to intento, `0` descuento si falla o no hay clave), y todas las verticales exponen plantillas visuales especializadas (`12+` por vertical) con botón **`Alimentar con IA`**.

### `CU-24`: Aislamiento Estudio Fondo Blanco (`BiRefNet + Smart Crop`), `Uñas Manos / Pies` y Separación Estricta de 3 Roles (`Cliente / Dueño / Superadmin Adamo`)
* **Dado que** interactúan tres actores completamente separados en la plataforma: **Clienta** (`/s/{slug}`), **Dueño del Local** (`/s/{slug}/admin`) y **Superadmin de Plataforma "Adamo"** (`/` y `/superadmin`), y la clienta captura o sube una foto en `Uñas (Manos o Pies)`, `Cejas`, `Pestañas`, `Cabello` o `Barbería`.
* **Cuando** 1) la clienta sube o toma foto y se ejecuta `POST /api/v1/public/designs/isolate-studio-backdrop` (`Smart Subject Crop` + `fal-ai/birefnet/v2` ZDR o vignette estudio fallback), 2) selecciona dentro de `Uñas` la sub-sección **`Manos (Manicure)`** o **`Pies (Pedicure)`** con sus propias plantillas y foto aislada, o 3) un actor entra por su portal respectivo.
* **Entonces** la imagen que ve la clienta y la que recibe el profesional en Agenda muestra **únicamente el sujeto limpio sobre fondo blanco editorial (`#FAFAFA`)** sin objetos laterales; **`Pies`** posee sus propios estilos curados (`12+`), formas/largos y prompt pedicure; la vista **Clienta** (`/s/{slug}`) carece de enlaces o UI de administración; el **Dueño** (`/s/{slug}/admin`) se autentica con su **PIN del salón** (`X-Admin-Token`) y ve exclusivamente su propio local (cero lista `all_tenants`, cero creación de locales); y únicamente **Adamo** (`X-Superadmin-Token`) gestiona todos los locales, crea salones y audita en modo pruebas.

### `CU-25`: Editor de Calendario del Dueño, Disponibilidad Inteligente por Duración Real y Negociación In-App de Horarios
* **Dado que** los servicios tienen tiempos asegurados (`work_duration_min` + `cleanup_buffer_min` + extras del diseño) y el **Dueño del Local** configura su calendario día a día desde `/s/{slug}/admin`.
* **Cuando** 1) la dueña abre/cierra días o habilita/deshabilita franjas específicas en la grilla horaria (`PUT /admin/tenants/{slug}/calendar`) o ajusta duraciones de servicio (`PUT /admin/tenants/{slug}/services/{id}`), 2) una clienta consulta horarios en un día donde una cita o bloqueo cercano deja un hueco menor al tiempo total del servicio (ej. cita/bloqueo a las `15:00` y consulta `14:30` con trabajo `> 30 min`), o 3) ningún horario sugerido le sirve y desea acordar otro espacio con la dueña.
* **Entonces** el motor de disponibilidad bloquea estrictamente cualquier franja donde el trabajo completo (`+ cleanup_buffer_min`) no quepa antes del siguiente bloqueo o cierre de turno, sugiere automáticamente los primeros espacios viables (`recommended_slot` y `next_days_suggestions` en otros días), y habilita dentro de la app un hilo de **Acuerdo de Horario** (`/schedule-requests`) para que clienta y dueña conversen en vivo y la dueña confirme la cita acordada directo a la agenda.

---

## 4. Contratos Técnicos, Vetos y Requisitos No Funcionales (RNF)

### 4.1 Carpeta Normativa `CONTRATOS/` (Fuente Única de Verdad)
Ningún desarrollador inventa nombres de campos, códigos de error ni atributos verticales:
* `CONTRATOS/openapi/beauty_intelligence_v1.yaml` + `ai_gateway_internal_v1.yaml` (OpenAPI 3.1, RFC 9457 `ProblemDetails`, `0` campos PAN/CVV).
* `CONTRATOS/verticals/vertical_manifest.schema.json` + 6 manifiestos (`nail`, `brow`, `lash`, `hair`, `barber`, `skin` v1).
* `CONTRATOS/sql/001_schemas_and_rls.sql` (9 schemas, `FORCE RLS`, GIST en `appointment_stage_allocations`, trigger `42501`, `consent_records` nullable).
* `CONTRATOS/events/asyncapi_cloudevents_v1.yaml` (`CloudEvents 1.0`, `tenantid`, `traceparent` W3C).
* `CONTRATOS/bi/semantic_catalog.yaml` (`K1..K11`, Balance Check `< 0.01 COP`).
* `CONTRATOS/compliance/` (`ley2300_colombia_rules.json`, `skin_studio_dlp_blocklist.json`, `arco_sla_rules.json`).

### 4.2 Requisitos No Funcionales Cuantitativos (SLOs / Calidad / Seguridad)
| Dimensión | Métrica Obligatoria (`verificar.py` / SRE) | Fuente |
|---|---|---|
| **Disponibilidad & Latencia Core** | SLO **`>= 99,9%`**, motor disponibilidad `p95 < 150 ms` (7 días × 12 prof.), webhooks Meta/Wompi `< 50 ms` | `D06`, `D12` |
| **Continuidad & Recuperación** | **`RPO <= 5 min`** (PITR continuo), **`RTO <= 30 min`** (simulacro mensual *GameDay* con `SEC-MVP-01/10`) | `D12 DEC-SRE-04` |
| **Rendimiento Móvil 4G (`360px`)** | Portal `/{slug}` *First Load JS* **`< 150 KB` gzip** (`<= 8 MB` lazy Edge AI), **`LCP < 2.0 s`**, **`INP < 150 ms`**, `CLS < 0.05` | `D07`, `D11` |
| **Accesibilidad & Ergonomía** | `0` violaciones `axe-core` WCAG 2.2 AA (`critical/serious`); PWA Pro `>= 48×48 px` *thumb-zone*; `0` IDs huérfanos DOM | `D07`, `D11` |
| **Seguridad & Aislamiento** | `100%` tablas con `FORCE RLS`; `0` secretos (`gitleaks`); `0` CVEs Críticos/Altos con fix; SAS `<= 10m`; EXIF = `0`; `0` PII en logs OTel | `D04`, `D12` |
| **Testing & Mutation Score** | Cobertura unit/int **`>= 85%`**; Mutation Testing (`mutmut`/`Stryker`) **`>= 80%`**; Balance BI `< 0.01 COP`; AI `Groundedness >= 0.92` | `D11`, `D08` |

---

## 5. Matriz de Trazabilidad Completa (`Brief → REQ → CU → ADR/Veto → Tareas → verificar.py`)

| ID Req. | Requisito del Brief | Casos Uso | Módulo / Schema | ADR / Veto Vinculante | Tareas (`TAREAS.md`) | Criterios Mecánicos (`verificar.py`) |
|---|---|---|---|---|---|---|
| **REQ-01** | Aislamiento multiempresa en BD y backend | `CU-01` | `core_iam` / Todos | `ADR-02`, `VETO-01/02` | `TASK-01..03` | `SEC-MVP-01`, `SEC-MVP-02`, `SEC-MVP-03` |
| **REQ-02** | Fronteras hexagonales limpias y contract-first | `CU-01..14` | `shared_kernel` / Todos | `ADR-01`, `ADR-03`, `ADR-14` | `TASK-04..05` | `test_boundaries`, `test_openapi_ts_sync` |
| **REQ-03** | Activación 6 verticales sin reconstruir núcleo | `CU-02`, `CU-05` | `vertical_engine` / `verticals` | `ADR-06` | `TASK-06..09` | `test_vertical_manifests`, `test_extensibility_7th` |
| **REQ-04** | Blindaje no médico `SKIN STUDIO` (`Ley 711`) | `CU-02`, `CU-05` | `vertical_engine` + `crm_growth` | `ADR-05/06`, `VETO-06` | `TASK-10` | `SEC-MVP-08` (`422` DLP) |
| **REQ-05** | Reservas `ServiceStage`, combos DAG y GIST | `CU-03`, `CU-04` | `booking_ops` | `ADR-05`, `ADR-07` | `TASK-11..15` | `OPS-MVP-01/02/03/09/10` |
| **REQ-06** | Bioseguridad, Waitlist, anticipos y Ley 1480 | `CU-05..08` | `booking_ops` + `finance_saas` | `ADR-07`, `ADR-08` | `TASK-16..18` | `OPS-MVP-04/05/06/07`, `test_money_cop` |
| **REQ-07** | Liquidación 3 esquemas comisiones CO + cierre | `CU-12` | `finance_saas` | `ADR-04`, `ADR-05` | `TASK-19` | `OPS-MVP-08` |
| **REQ-08** | Wompi BYO, QR Bre-B SAQ A y FEV SaaS | `CU-06` | `payment_dian_adapters` | `ADR-08`, `VETO-08/09` | `TASK-20..22` | `SEC-MVP-09`, `SEC-MVP-14`, `test_dian_saas_fev` |
| **REQ-09** | WhatsApp Cloud API, Coexistence y Ley 2300/RNE | `CU-08`, `CU-10` | `messaging_compliance` | `ADR-09`, `VETO-07/09` | `TASK-23..26` | `SEC-MVP-07`, `test_wa_1_bubble`, `test_wa_golden` |
| **REQ-10** | Beauty AI Visual ($L^*a^*b^*$), ZDR, EXIF y créditos | `CU-09` | `ai_privacy_gateway` + `ai_visual_studio` | `ADR-10`, `VETO-03/04/05`, `VETO-FIN #1/2` | `TASK-27..31` | `SEC-MVP-04/05/06`, `test_ai_credit_rollback`, `test_lab_delta_e` |
| **REQ-11** | AI Advisor, AI Director y Capa Semántica (`K1..K11`) | `CU-11` | `ai_conversational` + `analytics_gold` | `ADR-05`, `ADR-10`, `VETO-14` | `TASK-32..35` | `SEC-MVP-13`, `test_rag_rls`, `test_bi_gold_balance` |
| **REQ-12** | Portal Zero-App `<150KB`, WebView Guard y PWA | `CU-03`, `CU-06`, `CU-09`, `CU-12` | `experience_web` | `ADR-14`, `VETO-03/06` | `TASK-36..41` | `test_axe_wcag22`, `test_4g_150kb`, `test_webview_guard` |
| **REQ-13** | IAM OAuth 2.1, Break-Glass, ARCO y WORM SHA-256 | `CU-13`, `CU-14` | `core_iam` + `audit_compliance` | `ADR-11`, `VETO-10/11/12` | `TASK-42..45` | `SEC-MVP-10/11/12`, `test_arco_sla_anonymizer` |
| **REQ-14** | DevSecOps, OTel Zero-PII, PITR `5m/30m` y Kill-Switch | `CU-01..14` | `infra` + `integration_ops` | `ADR-12`, `ADR-13`, `VETO-12/13` | `TASK-46..48` | `SEC-MVP-15`, `SRE-MVP-01..08` |
| **REQ-15** | Registro previo clienta, 100% In-App (`WhatsApp Zero-Redirect`), UX Mobile-First `360px` y MediaPipe Edge | `CU-15`, `CU-16` | `pilot_api` + `experience_web` | `VETO-01/03/06/09` | `TASK-49..53` | `VERIFY-V21-01..05` |
| **REQ-16** | Buscador de diseños por vertical, Render realista `U1` + Texture Transfer y Cloud HD `U2 /tryon-hd` ZDR | `CU-17` | `ai_engine` + `pilot_api` + `experience_web` | `VETO-03/04/05`, `FIN-01` | `TASK-54..56` | `VERIFY-V22-01..04` |
| **REQ-17** | Unificación SPA Editorial (`/`, `/s/{slug}`, `/admin`) y eliminación de vistas HTML/JS legacy | `CU-18` | `experience_web` + `entrypoint` + `Dockerfile` | `ADR-14` | `TASK-57..58` | `VERIFY-V22-05..06` |
| **REQ-18** | Cámara Fullscreen con silueta guía por vertical + auto-captura MediaPipe al estabilizar encuadre | `CU-19` | `experience_web` (`StudioCameraOverlay` + `visionEngine`) | `VETO-03`, `ADR-14` | `TASK-59` | `VERIFY-V23-01` |
| **REQ-19** | Calibración anatómica real `U1` (cutícula `0.45`, polígono cejas 10pts, pestañas proporcionales), selector visible de tamaño/forma, buscador `Busca tu diseño` 100% In-App (`/import-url` anti-SSRF) y protección anti-borrado en `/tryon-hd` | `CU-20` | `pilot_api` + `experience_web` | `VETO-03/04/05` | `TASK-60..63` | `VERIFY-V23-02..05` |
| **REQ-20** | Router Cloud Multi-Proveedor en `/tryon-hd` (`fal.ai` Nano Banana Pro, `OpenRouter` Gemini Image, `OpenAI` GPT Image y `Gemini` directo), separación estricta de foto mano vs rostro entre verticales y calibración real de quietud/silueta en auto-captura | `CU-21` | `pilot_api` + `experience_web` | `VETO-03/04/05`, `ADR-10` | `TASK-64..67` | `VERIFY-V24-01..04` |
| **REQ-21** | Estudio **100% AI-First** (`v3.0`): preservación exacta de proporción original + zoom detalle `1x–3x`, cero stickers 2D sobre fotos reales, cámara con enfoque Laplaciano nítido + auto-captura sin silueta rígida, buscador nutrido `24+` estilos + alimentador `POST /designs/generate-ai` (`fal-ai/flux/schnell`), y edición Cloud 2-etapas (`VLM` + `Nano Banana Pro` imagen única con `aspect_ratio` bloqueado) | `CU-22` | `pilot_api` + `experience_web` | `VETO-03/04/05`, `ADR-10` | `TASK-68..72` | `VERIFY-V30-01..05` |
| **REQ-22** | Flujo Unificado **Foto → Configurar Diseño/Forma/Tamaño/Color → 1 Disparo IA** en 5 verticales (`Uñas`, `Cejas`, `Pestañas`, `Cabello`, `Barbería`), plantillas profesionales con SVGs anatómicos por vertical sin ruptura Pillow, y cupo FinOps **3 pruebas IA / usuario / 15 días** | `CU-23` | `ai_engine` + `pilot_api` + `experience_web` + `CONTRATOS` | `VETO-03/04/05`, `FIN-01`, `ADR-10` | `TASK-73..77` | `VERIFY-V31-01..05` |
| **REQ-23** | **Fondo Blanco Estudio (`#FAFAFA`) + Smart Crop** (`isolate-studio-backdrop`), sub-secciones **`Uñas: Manos vs Pies`** con plantillas pedicure dedicadas, y **Aislamiento Estricto 3 Roles** (`Cliente /s/{slug}`, `Dueño /s/{slug}/admin` con `X-Admin-Token`, `Adamo /` con `X-Superadmin-Token`) | `CU-24` | `pilot_api` + `experience_web` + `CONTRATOS` | `VETO-01/03/05`, `ADR-10/11` | `TASK-78..83` | `VERIFY-V32-01..06` |
| **REQ-24** | **Editor de Calendario del Dueño** (`habilitar/deshabilitar franjas, días y editar duraciones`), cálculo estricto de huecos por duración + bioseguridad, **sugerencias inteligentes** y **Acuerdo de Horario In-App Cliente↔Dueña** (`/schedule-requests`) | `CU-25` | `booking_ops` + `pilot_api` + `experience_web` | `OPS-MVP-01/07`, `VETO-01/06`, `ADR-07` | `TASK-84..89` | `VERIFY-V33-01..05` |

---

## 6. Registro de Firmas por Gate y Gobernanza SDD (`AGENTS.md`)

> **Cláusula de No Auto-Certificación:** Ningún Director ni el Coordinador pueden declarar aprobada una etapa de construcción o Gate QA sin ejecución real de `verificar.py` por `Director_Calidad_QA_Testing`.

| Rol del Comité | Dominio Firmado en `SPEC.md` | Estado Firma Gate SDD-0 |
|---|---|---|
| **`Gerente General (Usuario)`** | Aprobación Documento Maestro v2.0 y decisiones Secc. 18 (`"si vamos"`) | ✅ Aprobado (`2026-11-29`) |
| **`Director_Arquitecto_Especificaciones`** | Gobierno de `SPEC.md`, trazabilidad `REQ-01..14` y `CONTRATOS/` | 🟢 Cerrado Gate SDD-0 (`2026-11-29`) |
| **`Director_Backend_Architecture`** | Monolito Hexagonal, 9 Schemas `FORCE RLS`, Outbox, `MoneyCOP` | ✅ Alineado (`D05` + Acta) |
| **`Director_Seguridad_DevSecOps`** | 14 Vetos, Ley 1581/2300/711, SAQ A, ZDR/EXIF, Break-Glass, WORM | ✅ Alineado (`D04` + Acta) |
| **`Director_Optimizacion_Lean`** | `ServiceStage`, `appointment_stage_allocations` GIST, DAG, Comisiones | ✅ Alineado (`D06` + Acta) |
| **`Director_Frontend_UX`** | Tokens OKLCH, 6 UIs verticales, `<150KB`, `InAppBrowserGuard`, PWA | ✅ Alineado (`D07` + Acta) |
| **`Director_AI_MachineLearning`** | `U1–U9`, CIE $L^*a^*b^*$, `2+3` anti-abuso, Capa Semántica `AI Director` | ✅ Alineado (`D02` + Acta) |
| **`Director_Integracion_RPA`** | Meta Tech Provider/Coexistence, 1-burbuja, Wompi/Bre-B, FEV SaaS | ✅ Alineado (`D03` + Acta) |
| **`Director_Data_BI`** | Perfil 360° sin biometría, `dbt` + `analytics_gold` RLS, `K1..K11` | ✅ Alineado (`D08` + Acta) |
| **`Director_Financiero_Valor_Negocio`** | 6 Vetos Financieros, cuotas `25/100/220/450`, Self-Serve Starter | ✅ Alineado (`D09` + Acta) |
| **`Director_SRE_Disponibilidad`** | `East US 2`, `ACA->AKS`, PgBouncer `D2ds_v5`, OTel PII-free, PITR `5m/30m` | ✅ Alineado (`D12` + Acta) |
| **`Director_Calidad_QA_Testing`** | **Único Certificador Gate 0 / 1 / 2 / 3** vía `python verificar.py` | **🟢 Gate 0 APROBADA (`2026-11-29`: 5/5 static, 23/23 contracts)** |
