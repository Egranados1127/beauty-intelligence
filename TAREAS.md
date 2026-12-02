# TAREAS.md — DESGLOSE TRAZABLE SDD (`BEAUTY INTELLIGENCE` N3)

**Fuente Única de Verdad:** [`SPEC.md`](./SPEC.md) · **Contratos:** [`CONTRATOS/`](./CONTRATOS/) · **Verificador:** [`verificar.py`](./verificar.py)  
**Regla de Trazabilidad:** Ningún commit de construcción (Fase 4+) se ejecuta sin referenciar un `[TASK-XX]` vinculado a un `[REQ-XX]` y un criterio en `verificar.py`.

---

## Pistas Paralelas Pre-Construcción (Fase 1 & Fase 2)
| ID | Requisito / Gate | Tarea Concreta | Responsable | Entregable / Criterio Done |
|---|---|---|---|---|
| **TASK-00A** | Gate 1 IA | Ejecutar los 4 PoCs Visuales IA (`$2.260 USD`, 4 sem.) en hardware Android gama media CO (`Nail`, `Hair Color`, `Brow`, `Lash`). | IA + UX/UI | MOS `>= 4.0–4.2`, $\Delta E_{00} \le 3.0/4.5$, `0%` artefacto ocular (`Lash HD` condicionado). |
| **TASK-00B** | Legal / WTP | Contratar revisión jurídica Ley 1581/711/2300 + EIP SIC (`$12M COP`), lab 3 teléfonos CO (`$3,5M`) y validación WTP (`n=40 + n>=200`). | Seguridad + Mercado + UX | EIP firmada, DPA listo, reporte WTP y 3 dispositivos físicos operativos. |
| **TASK-00C** | Ruta Externa | Radicar **Meta Tech Provider + App Review** (Coexistence), solicitar **Azure OpenAI MAM (`ContentLogging: false`)** y acuerdo **Alanube/Matias** FEV SaaS. | Integraciones + Seguridad | Radicado Meta aprobado, MAM ZDR activo en `East US 2`, credenciales sandbox Alanube. |

---

## Fase 4 & Fase 5: `Beauty Core` + `Vertical Engine` (Paralelo sobre Gate SDD-0)
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-01** | `REQ-01` | `core_iam` / SQL | Implementar migración Alembic inicial (`001_schemas_and_rls.sql`) con 9 schemas y roles `beauty_migrator`, `beauty_app_rw`, `beauty_bi_ro`. | `SEC-MVP-01`, `SEC-MVP-02` | `done` |
| **TASK-02** | `REQ-01` | `shared_kernel` | Implementar `AtomicUnitOfWork` con `set_config('app.tenant_id', ..., true)` y `TenantConnectionRouter` compatible PgBouncer `:6432` (`statement_cache_size=0`). | `SEC-MVP-03`, `SRE-MVP-06` | `done` |
| **TASK-03** | `REQ-01` | `core_iam` | Implementar CRUD multiempresa/multisede/profesionales multi-sede y PEP retornando `404` RFC 9457 ante fugas cross-tenant. | `SEC-MVP-01`, `test_rfc9457` | `done` |
| **TASK-04** | `REQ-02` | `shared_kernel` | Implementar `Puentes` (`contract/` Ports), `MoneyCOP` (`NUMERIC(19,4)` + `ROUND_HALF_EVEN` + Largest Remainder) y `ColombiaCalendarService`. | `test_boundaries`, `test_money_cop` | `done` |
| **TASK-05** | `REQ-02` | `integration_ops` | Implementar `OutboxRelay` (`SELECT ... FOR UPDATE SKIP LOCKED`, CloudEvents 1.0, W3C `traceparent`) y `TenantRedisClient` con `CACHE_TTL_S=0`. | `SRE-MVP-02`, `test_redis_kill_switch` | `done` |
| **TASK-06** | `REQ-03` | `vertical_engine` | Implementar cargador y validador `JSON Schema Draft 2020-12` para `VerticalManifest` + tabla `vertical_manifests`. | `test_vertical_manifests` | `done` |
| **TASK-07** | `REQ-03` | `vertical_engine` | Implementar `vertical_activations` por sucursal + Feature Flags por Ola (`OLA_1_MVP`, `OLA_2_FLAG`, `OLA_3_FLAG`). | `test_extensibility_7th` | `done` |
| **TASK-08** | `REQ-03` | `catalog_core` | Implementar `service_definitions` con validación dinámica de `attributes_json` contra el manifiesto activo y referencias HEX/$L^*a^*b^*$. | `test_vertical_manifests` | `done` |
| **TASK-09** | `REQ-03` | `core_iam`/`verticals` | Implementar gestión de habilidades `professional_skills` y compatibilidad de recursos `resource_stations`. | `test_vertical_manifests` | `done` |
| **TASK-10** | `REQ-04` | `vertical_engine`/`crm` | Implementar disclaimer bloqueante `SKIN_STUDIO`, `additionalProperties: false` y filtro determinístico DLP `skin_studio_dlp_blocklist.json` (`422`). | `SEC-MVP-08` | `done` |

---

## Fase 6: Motor Inteligente de Reservas y Comisiones (`booking_ops` + `finance_saas`)
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-11** | `REQ-05` | `booking_ops` | Implementar modelo `appointments` $\rightarrow$ `appointment_items` $\rightarrow$ `appointment_stages` $\rightarrow$ `appointment_stage_allocations` con `EXCLUDE USING gist`. | `OPS-MVP-03` | `done` |
| **TASK-12** | `REQ-05` | `booking_ops` | Implementar algoritmo determinístico de disponibilidad multi-recurso (`Lavacabezas`, `Lámpara UV`) y factor $\alpha_p$ sin alterar `processing_gap_time`. | `OPS-MVP-01`, `OPS-MVP-09`, `OPS-MVP-10` | `done` |
| **TASK-13** | `REQ-05` | `booking_ops` | Implementar resolvedor DAG combinado paralelo/secuencial (ej. *Corte+Color+Cejas+Uñas*, fusión SMED lavado, `HARD_MUTEX`) y `LeanScore(t)`. | `OPS-MVP-02` | `done` |
| **TASK-14** | `REQ-05` | `booking_ops` | Implementar máquina de estados completa incluyendo `PENDING_TECH_VALIDATION` con `validation_expires_at` y `HOLD` dinámico (`30m` normal / `15m` vie-sáb). | `OPS-MVP-03`, `DEC-OPS-01` | `done` |
| **TASK-15** | `REQ-05` | `booking_ops` | Exponer endpoint `/booking/availability` y `/booking/appointments` (`p95 < 150 ms`) sin llamadas a LLM ni queries N+1. | `OPS-MVP-10` | `done` |
| **TASK-16** | `REQ-06` | `booking_ops` | Implementar candado Poka-Yoke de bioseguridad (`Res. 2827/2006`, `422` si `cleanup_buffer_min = 0` en Nail/Lash/Skin/Barber). | `OPS-MVP-07` | `done` |
| **TASK-17** | `REQ-06` | `booking_ops`/`finance` | Implementar reglas de anticipo (`>= $120k` / `> 90m` / `score < 55`), retracto automático 5 días hábiles `Ley 1480 Art. 47` y job conciliador previo a expirar holds. | `OPS-MVP-04`, `OPS-MVP-05` | `done` |
| **TASK-18** | `REQ-06` | `booking_ops` | Implementar `Smart Waitlist` reactiva por oleadas de máximo 3 mensajes `Utility` filtrados por duración factible. | `OPS-MVP-06` | `done` |
| **TASK-19** | `REQ-07` | `finance_saas` | Implementar los 3 esquemas de comisiones Colombia (`SALARY_PLUS_GOAL`, `PCT_NET_SUPPLIES`, `CHAIR_RENTAL`), propinas exentas e inmutabilidad `COMPLETED`. | `OPS-MVP-08` | `done` |

---

## Fase 9: Pagos SAQ A, DIAN SaaS y WhatsApp Cloud API (`CAPA 5`)
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-20** | `REQ-08` | `payment_dian_adapters` | Implementar adaptador Wompi BYO (`Pure Redirect SAQ A` + `expiration_time = hold - 60s`) y generador server-side QR Bre-B. | `SEC-MVP-14` | `done` |
| **TASK-21** | `REQ-08` | `integration_webhooks` | Implementar webhook Wompi (`< 50 ms`, checksum SHA-256 `compare_digest` raw body, idempotencia) + reconciliador cada 5 min. | `SEC-MVP-09`, `OPS-MVP-04` | `done` |
| **TASK-22** | `REQ-08` | `payment_dian_adapters` | Implementar Flujo B SaaS (cobro suscripciones + recargas IA) y emisión automática FEV SaaS UBL 2.1 propia vía Alanube/Matias. | `test_dian_saas_fev` | `done` |
| **TASK-23** | `REQ-09` | `messaging_compliance` | Implementar onboarding Embedded Signup (`BYO Meta Card`), adaptador Meta Cloud API (`20 MPS`) y consolidación estricta **1 burbuja/turno**. | `test_wa_1_bubble` | `done` |
| **TASK-24** | `REQ-09` | `integration_webhooks` | Implementar webhook Meta (`X-Hub-Signature-256` raw body) + detección `smb_message_echoes` para pausar bot y monitor regla 7–14d Coexistence. | `SEC-MVP-09` | `done` |
| **TASK-25** | `REQ-09` | `messaging_compliance` | Implementar `Ley2300ComplianceGate` (`America/Bogota`, `ColombiaCalendarService`, `"STOP"` `<1s`, **bloqueo duro campañas Marketing sin RNE CRC**). | `SEC-MVP-07` | `done` |
| **TASK-26** | `REQ-09` | `messaging_compliance` | Implementar adaptadores Resend (Email transaccional), Web Push PWA Pro y hard-cap SMS emergencia (`1/4/12` mes). | `test_wa_golden` | `done` |

---

## Fase 8: `Beauty AI Engine` & `analytics_gold` (`CAPA 3` + BI)
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-27** | `REQ-10` | `ai_privacy_gateway` | Implementar ingestión segura con strip 100% tags EXIF/GPS, contenedor privado `CMK` TTL `15m/24h/72h` y emisión SAS `<= 10 min` al abrir portal. | `SEC-MVP-05`, `SEC-MVP-06` | `done` |
| **TASK-28** | `REQ-10` | `ai_privacy_gateway` | Implementar `consent_records` anónimo/autenticado (5 checkboxes desmarcados) sin bloquear reserva sin IA, + enrutador LiteLLM exclusivo ZDR/MAM. | `SEC-MVP-04` | `done` |
| **TASK-29** | `REQ-10` | `ai_privacy_gateway` | Implementar `ai_credit_ledger` doble entrada (`HOLD/COMMIT/ROLLBACK`), cuotas `25/100/220/450` + hard-cap Redis `2` anon Turnstile + `3` OTP. | `test_ai_credit_rollback` | `done` |
| **TASK-30** | `REQ-10` | `ai_visual_studio` | Implementar pipeline cloud `SAM 2` + `FLUX/Vertex` con post-calibración CIE $L^*a^*b^*$ ($\Delta E_{00}$) y QA ArcFace (`<= 0` artefacto ocular Lash). | `test_lab_delta_e` | `done` |
| **TASK-31** | `REQ-10` | `ai_content_ml` | Implementar generación de contenido comercial SVG determinístico y scoring Bayesiano de re-reserva por ciclo biológico vertical. | `test_vertical_manifests` | `done` |
| **TASK-32** | `REQ-11` | `ai_conversational` | Implementar `AI Beauty Advisor` (Hybrid RAG `pgvector` + `FORCE RLS` + BM25 + `bge-reranker-v2-m3`) sin parámetro `tenant_id` en tool LLM. | `test_rag_rls` | `done` |
| **TASK-33** | `REQ-11` | `ai_conversational` | Implementar `WhatsApp AI Agent` en LangGraph con firewall anti-prompt-injection y enlace a `BookingCommandPort`. | `test_wa_golden` | `done` |
| **TASK-34** | `REQ-11` | `analytics_gold` | Implementar modelos `dbt Core` incrementales (`K1..K11`) manteniendo `FORCE RLS` (cero `CREATE OR REPLACE`) y Balance Check `< 0.01 COP`. | `test_bi_gold_balance` | `done` |
| **TASK-35** | `REQ-11` | `ai_conversational` | Implementar `AI Business Director` sobre Capa Semántica con nodo verificador numérico `0,00%` error (**cero Text-to-SQL**). | `SEC-MVP-13` | `done` |

---

## Fase 7: `Experience Engine` (`apps/web` Next.js 16) + Seguridad + SRE (`Fases 4–10`)
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-36** | `REQ-12` | `experience_web` | Configurar Next.js 16 + `openapi-typescript` + tokens W3C OKLCH 3 capas + auto-contraste WCAG 2.2 AA (`Brand Kit`) y 5 estados por vista. | `test_openapi_ts_sync`, `test_axe_wcag22` | `done` |
| **TASK-37** | `REQ-12` | `experience_web` | Implementar Portal Público `/{slug}` Zero-App (`< 150 KB` First Load JS), `InAppBrowserGuard` (IG/TikTok) y `<input capture="user">`. | `test_4g_150kb`, `test_webview_guard` | `done` |
| **TASK-38** | `REQ-12` | `experience_web` | Implementar motor declarativo de widgets por vertical (`Nail`, `Brow`, `Lash`, `Hair`, `Barber`, `Skin`) y Checkout híbrido Bre-B SSE + Wompi Redirect. | `test_e2e_dom_ids` | `done` |
| **TASK-39** | `REQ-12` | `experience_web` | Implementar Edge AI On-Device (`MediaPipe` + `onnxruntime-web <= 8 MB` INT8 lazy en Web Worker + `Photo-First` `<=3GB RAM` + CSP `'wasm-unsafe-eval'`). | `test_4g_150kb` | `done` |
| **TASK-40** | `REQ-12` | `experience_web` | Implementar PWA Profesional *Thumb-Zone* (`>=48x48px`), `IndexedDB` offline-first, botón `"+15m"` y bandeja `PENDING_TECH_VALIDATION`. | `test_axe_wcag22` | `done` |
| **TASK-41** | `REQ-12` | `experience_web` | Implementar Consola Admin (2 tarjetas Devengado vs Caja, Comprobante Interno + CSV sin botón DIAN muerto) y Backoffice Superadmin Break-Glass. | `test_e2e_dom_ids` | `done` |
| **TASK-42** | `REQ-13` | `core_iam` | Integrar OAuth 2.1 + PKCE (`S256`) con Microsoft Entra External ID + Entra ID Workforce (FIDO2 Superadmin). | `SEC-MVP-12` | `done` |
| **TASK-43** | `REQ-13` | `core_iam`/`audit` | Implementar protocolo *Break-Glass* (`<=4h`, MFA step-up, claim `act`, revocación `<5s` Redis) y auditoría WORM *hash chain* SHA-256 + WORM Blob 5a. | `SEC-MVP-10`, `SEC-MVP-11` | `done` |
| **TASK-44** | `REQ-13` | `crm_growth` | Implementar Perfil 360° unificado intra-tenant (`0` biometría), RFM ciclo biológico, Wallet, Referidos antifraude y Paquetes simples. | `test_arco_sla_anonymizer` | `done` |
| **TASK-45** | `REQ-13` | `crm_growth` | Implementar bandeja ARCO (`10/15` días hábiles, `"RECLAMO EN TRAMITE"`, función `beauty_anonymizer` `SECURITY DEFINER`). | `test_arco_sla_anonymizer` | `done` |
| **TASK-46** | `REQ-14` | `infra` / `observability` | Implementar Terraform `East US 2` + DR `South Central US` (ACA `min>=1`, `D2ds_v5`, Service Bus 5 colas, Key Vault Workload Identity, Docker UID 1001). | `SRE-MVP-05`, `SRE-MVP-07` | `done` |
| **TASK-47** | `REQ-14` | `observability` | Instrumentar OpenTelemetry W3C `traceparent` + PII Scrubber cero fugas + `/health` & `/ready` + Circuit Breakers + `tail-based sampling`. | `SRE-MVP-01..04`, `SEC-MVP-15` | `done` |
| **TASK-48** | `REQ-14` | `03_Despliegue` + `qa` | Construir lanzador real `03_Despliegue/iniciar_beauty_intelligence.bat`, completar todos los `--stage` de `verificar.py` y ejecutar Gate 2/3 PITR GameDay. | `SRE-MVP-07`, `SRE-MVP-08` | `done` |

---

## Fase 11: Evolución Mobile-First v2.1 (Framework React/Vite + MediaPipe Edge + Registro Previo 100% In-App)
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-49** | `REQ-15` | `SPEC.md` + `TAREAS.md` | Formalizar Delta `SPEC.md` v2.1 (`CU-15`, `CU-16`, stack Vite/React/MediaPipe bajo `:8000`). | `STATIC-01..04` | `done` |
| **TASK-50** | `REQ-15` | `pilot_api` | Implementar endpoints de Registro Previo (`/clients/register`, `/session`, `/me`), Mis Citas in-app, aprobación/rechazo de ajustes, reprogramación, mensajes internos y ARCO (`404` PEP + `422` DLP). | `VERIFY-V21-01..03` | `done` |
| **TASK-51** | `REQ-15` | `experience_web` + `ai_engine` | Instalar `Vite + React 19 + Tailwind + Vaul + Framer Motion + Lucide + Zustand + @mediapipe/tasks-vision` y construir Web Worker con `HandLandmarker` + `FaceLandmarker` + `ImageSegmenter` y doble buffer `rAF` 60fps (`<= 960 px`). | `VERIFY-V21-04` | `done` |
| **TASK-52** | `REQ-15` | `experience_web` + `entrypoint` | Construir App Mobile-First (`Estudio`, `Agendar`, `Mis Citas`, `Perfil`, `Registro Previo`, 0 salidas `wa.me`), sincronizar Admin (chat/ajustes) y servir `apps/web/dist/` desde FastAPI `:8000`. | `VERIFY-V21-04..05` | `done` |
| **TASK-53** | `REQ-15` | `qa` + `verificar.py` | Ejecutar `tsc --noEmit`, `vite build`, `pytest` y Playwright móvil `360x800` (`0` overflow horizontal, `>= 44/48px` targets, detección mano real). | `VERIFY-V21-01..05` | `done` |

---

## Fase 12: Experiencia Fotorealista v2.2 (`U1` Blending + Buscador "Busca tu Diseño" + `U2 /tryon-hd` + Unificación SPA `/` y `/admin`)
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-54** | `REQ-16` | `SPEC.md` + `mediapipe` | Formalizar `SPEC.md` v2.2 (`CU-17/18`, `REQ-16/17`) y descargar `hair_segmenter.tflite` local. | `STATIC-01..04` | `done` |
| **TASK-55** | `REQ-16` | `pilot_api` + `ai_engine` | Implementar `GET /designs/search`, proxy seguro de imágenes sin SSRF y `POST /tryon-hd` (`EXIF=0`, `ZDR=true`, cupos `2+3` y `AICreditLedger`, router Gemini/OpenAI/FLUX + fallback seguro). | `VERIFY-V22-01..04` | `done` |
| **TASK-56** | `REQ-16` | `experience_web` | Mejorar `visionEngine.ts` (`U1` blending realista en piel, cero borde punteado en export, textura web mapeada a uñas, `ImageSegmenter` capilar real) y botón `Busca tu diseño` en Studio simplificado. | `VERIFY-V22-05` | `done` |
| **TASK-57** | `REQ-17` | `experience_web` + `entrypoint` | Migrar `/` (`PortalLauncher`) y `/admin` (`AdminApp` lazy) a React/Tailwind 2026, unificar `entrypoint.py` en `apps/web/dist/` y retirar HTML/JS legacy. | `VERIFY-V22-05..06` | `done` |
| **TASK-58** | `REQ-17` | `qa` + `docker` | Certificar `verificar.py` (`static/contracts/unit`), Playwright `360x800` (`/`, `/s/deicy-yuliana`, `/admin`), `docker build` + push a GitHub/Render. | `VERIFY-V22-01..06` | `done` |

---

## Fase 13: Precisión Anatómica, Cámara Fullscreen Auto-Captura y Buscador 100% In-App v2.3
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-59** | `REQ-18` | `experience_web` | Implementar `StudioCameraOverlay.tsx` en pantalla completa (`100dvh`), silueta guía por vertical (mano 5 dedos / óvalo facial) y detección MediaPipe en vivo con auto-captura al estabilizar encuadre. | `VERIFY-V23-01` | `done` |
| **TASK-60** | `REQ-19` | `pilot_api` | Rediseñar `design_search.py` + `POST /api/v1/public/designs/import-url` anti-SSRF (Openverse + Wikimedia + 10+ tarjetas SVG fotorrealistas/vertical, sin redirecciones externas que saquen al usuario). | `VERIFY-V23-02` | `done` |
| **TASK-61** | `REQ-19` | `experience_web` | Calibrar `visionEngine.ts`: cutícula real (`0.45 * distalLen`), ancho/largo proporcional por falange, polígono completo de ceja 10 puntos, pestañas finas proporcionales al ojo y shader de salón sin distorsionar fotos. | `VERIFY-V23-03` | `done` |
| **TASK-62** | `REQ-19` | `experience_web` + `pilot_api` | Exponer Largo/Tamaño y Forma directo bajo el lienzo, proteger `U1` ante fallback sin clave en `/tryon-hd` (`hd_cloud_enabled`), y mejorar `_photometric_server_fallback` YCbCr. | `VERIFY-V23-04` | `done` |
| **TASK-63** | `REQ-18`, `REQ-19` | `qa` + `docker` | Certificar `verificar.py` (`static/contracts/unit`), Playwright `360x800`, `docker build` y push a GitHub/Render. | `VERIFY-V23-01..05` | `done` |

---

## Fase 14: Multi-Proveedor Nano Banana / OpenRouter / OpenAI, Aislamiento Mano vs Rostro y Estabilización Auto-Captura v2.4
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-64** | `REQ-20` | `pilot_api` | Implementar adaptadores ZDR en `hd_tryon.py` para `FAL_KEY` (`fal-ai/nano-banana-pro/edit`), `OPENROUTER_API_KEY` (`google/gemini-3.1-flash-image`), `OPENAI_API_KEY` (`gpt-image-1`) y `GEMINI_API_KEY`, exponiendo `hd_cloud_enabled` para cualquiera activo. | `VERIFY-V24-01` | `done` |
| **TASK-65** | `REQ-20` | `experience_web` | Aislar fotos por grupo anatómico (`hand` para Uñas vs `face` para Cejas/Pestañas/Cabello) en `store.ts` y `StudioTab.tsx` evitando que la mano quede quemada al cambiar de pestaña. | `VERIFY-V24-02` | `done` |
| **TASK-66** | `REQ-20` | `experience_web` | Calibrar auto-captura en `visionEngine.ts` + `StudioCameraOverlay.tsx`: warmup `1.5s`, límites estrictos de silueta, verificación de quietud entre frames y conteo sostenido de 4 lecturas (`~1.4s`). | `VERIFY-V24-03` | `done` |
| **TASK-67** | `REQ-20` | `qa` + `docker` | Certificar `verificar.py` (`static/contracts/unit`), `vite build`, Playwright `360x800`, `docker build` y push a GitHub/Render. | `VERIFY-V24-01..04` | `done` |

---

## Fase 15: Estudio 100% AI-First v3.0 (Foto Original + Zoom, Enfoque Laplaciano, Alimentador IA de Diseños y Nano Banana 2-Etapas)
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-68** | `REQ-21` | `pilot_api` | Nutrir catálogo curado a 24+ diseños en Uñas y 8+ por vertical, e implementar `POST /api/v1/public/designs/generate-ai` (`fal-ai/flux/schnell` + persistencia en librería del estudio). | `VERIFY-V30-01` | `done` |
| **TASK-69** | `REQ-21` | `pilot_api` | Actualizar `hd_tryon.py` a pipeline 2-etapas (`openrouter/router/vision` extrae descripción exacta de referencia + `fal-ai/nano-banana-pro/edit` sobre **solo la foto del cliente** con `aspect_ratio` bloqueado). | `VERIFY-V30-02` | `done` |
| **TASK-70** | `REQ-21` | `experience_web` | Reconstruir `StudioCameraOverlay.tsx` + `visionEngine.ts`: visor profesional con esquinas limpias (sin silueta fea), medidor de nitidez Laplaciano + quietud y auto-captura al enfocar bien. | `VERIFY-V30-03` | `done` |
| **TASK-71** | `REQ-21` | `experience_web` | Reconstruir `StudioTab.tsx` + `DesignFinderSheet.tsx`: preservar relación de aspecto exacta de la foto original, eliminar overlays/stickers 2D sobre fotos reales, agregar zoom táctil `1x/2x/3x` y botón `Alimentar con IA`. | `VERIFY-V30-04` | `done` |
| **TASK-72** | `REQ-21` | `qa` + `docker` | Certificar `verificar.py` (`static/contracts/unit`), `vite build`, Playwright `360x800`, `docker build` y push a GitHub/Render. | `VERIFY-V30-01..05` | `done` |

---

## Fase 16: Flujo Unificado 5 Verticales AI-First, Fix Plantillas SVG y Cupo 3 / 15 Días v3.1
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-73** | `REQ-22` | `SPEC` + `CONTRATOS` | Alinear `SPEC.md` `v3.1.0`, `CONTRATOS/verticals/{lash,barber}_studio.v1.json` (`hd_cloud_supported: true`), `beauty_intelligence_v1.yaml` (5 verticales HD) y `plan_quotas_finops.json` (`3 pruebas / 15 días`). | `CONTR-OAPI-HD-SYNC`, `CONTR-FINOPS-AI` | `done` |
| **TASK-74** | `REQ-22` | `ai_engine` + `pilot_api` | Implementar `PublicTryOnAntiAbuseGate` de ventana móvil `15 días` (máx `3` pruebas/usuario), fix SVG curado en `hd_tryon.py` (`data:image/svg+xml` sin fallo Pillow + ficha completa), y prompts IA especializados para `LASH_STUDIO` y `BARBER_STUDIO`. | `VERIFY-V31-01..02` | `done` |
| **TASK-75** | `REQ-22` | `pilot_api` | Nutrir `design_search.py` y `studio_catalog.py` con `12+` plantillas profesionales e ilustraciones SVG anatómicas reales por cada vertical (`Cejas`, `Pestañas`, `Cabello`, `Barbería` con `cuts`, `beards`, `tones`) + endpoint/estado de cupo restante `X/3`. | `VERIFY-V31-03` | `done` |
| **TASK-76** | `REQ-22` | `experience_web` | Unificar `StudioTab.tsx` y `DesignFinderSheet.tsx` para las 5 verticales (`Foto/Cámara + Plantilla + Pills inline de Forma/Tamaño/Técnica/Barba + Color + 1 clic Aplicar con IA ✨` + badge cupo `X/3 (15d)`). | `VERIFY-V31-04` | `done` |
| **TASK-77** | `REQ-22` | `qa` + `docker` | Certificar `verificar.py` (`static/contracts/unit`), `vite build`, Playwright `360x800` 5 verticales, `docker build` y push a GitHub/Render. | `VERIFY-V31-05` | `done` |

---

## Fase 17: Fondo Blanco Estudio (`BiRefNet + Smart Crop`), `Uñas Manos/Pies` y Separación 3 Roles (`Cliente / Dueño / Adamo`) v3.2
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-78** | `REQ-23` | `SPEC` + `CONTRATOS` | Formalizar `SPEC.md` `v3.2.0` (`CU-24`, `REQ-23`) y actualizar `nail_studio.v1.json` con `nail_zone` (`MANOS` / `PIES`). | `CONTR-VERT-NAIL_STUDIO` | `done` |
| **TASK-79** | `REQ-23` | `pilot_api` | Implementar `POST /api/v1/public/designs/isolate-studio-backdrop` (strip EXIF + `fal-ai/birefnet/v2` + fondo blanco estudio `#FAFAFA` y recorte limpio centrado, con fallback determinístico offline). | `VERIFY-V32-01` | `done` |
| **TASK-80** | `REQ-23` | `pilot_api` | Añadir sección **`Pies (Pedicure)`** en `studio_catalog.py`, `design_search.py` (`_svg_foot_editorial_card` + `12` diseños pedicure + `zone=PIES`) y prompt especializado pedicure en `hd_tryon.py`. | `VERIFY-V32-02` | `done` |
| **TASK-81** | `REQ-23` | `pilot_api` (`router/store`) | Separación estricta RBAC 3 roles: `POST /superadmin/auth` (`X-Superadmin-Token`), bloqueo de `/tenants` sin Superadmin, bloqueo de `/admin/tenants/{slug}/*` sin `X-Admin-Token` válido del salón (o Superadmin), omisión de `all_tenants` para Dueño y endpoint de cambio de PIN del local. | `VERIFY-V32-03..04` | `done` |
| **TASK-82** | `REQ-23` | `experience_web` | Actualizar `visionEngine.ts`, `StudioTab.tsx`, `BookingTab.tsx`, `DesignFinderSheet.tsx` (`Manos/Pies` + fondo blanco limpio + snapshot limpio a Admin), aislar `AdminApp.tsx` (PIN dueño, cero switcher/creación para dueño) y gatear `PortalLauncher.tsx` como consola Superadmin (`Adamo`). | `VERIFY-V32-05` | `done` |
| **TASK-83** | `REQ-23` | `qa` + `docker` | Certificar `verificar.py`, Playwright `360x800` (Cliente aislado / Dueño aislado / Adamo Superadmin + Uñas Manos/Pies), `docker build` y push a GitHub/Render. | `VERIFY-V32-06` | `done` |

---

## Fase 18: Editor de Calendario del Dueño, Disponibilidad Inteligente y Acuerdos In-App v3.3
| Task ID | Req. | Módulo / Schema | Descripción Atómica | Test ID en `verificar.py` | Estado |
|---|---|---|---|---|---|
| **TASK-84** | `REQ-24` | `SPEC` + `TAREAS` | Formalizar `SPEC.md` `v3.3.0` (`CU-25`, `REQ-24`) para editor calendario, franjas inteligentes y negociación de horarios In-App. | `STATIC-01..04` | `done` |
| **TASK-85** | `REQ-24` | `pilot_api` (`store`) | Añadir `calendar_overrides` por fecha (cerrar/abrir día, horario del día, bloques manuales por franja), cálculo estricto con `total_work + cleanup_buffer` sin huecos imposibles, filtro de hora actual para hoy y `smart_suggestions` (`recommended_slot` + próximos días). | `VERIFY-V33-01` | `done` |
| **TASK-86** | `REQ-24` | `pilot_api` (`store/router`) | Añadir edición de servicios (`PUT /admin/tenants/{slug}/services/{id}`), gestión de calendario (`GET/PUT /admin/tenants/{slug}/calendar`) y motor de **Acuerdos de Horario** (`/schedule-requests` + chat + confirmación directa de cita). | `VERIFY-V33-02..03` | `done` |
| **TASK-87** | `REQ-24` | `experience_web` (`AdminApp`) | Construir pestaña **Calendario** en `AdminApp` (grilla interactiva de franjas para habilitar/deshabilitar espacios en 1 toque, abrir/cerrar día, editar tiempos de servicio y responder/confirmar acuerdos de horario). | `VERIFY-V33-04` | `done` |
| **TASK-88** | `REQ-24` | `experience_web` (`BookingTab/AppointmentsTab`) | Mostrar **Sugerencia Inteligente de Espacio** en `BookingTab` + modal/flujo In-App **"Hablar con el salón para acordar horario"** y seguimiento en vivo dentro de `AppointmentsTab`. | `VERIFY-V33-04` | `done` |
| **TASK-89** | `REQ-24` | `qa` + `docker` | Agregar pruebas unitarias (hueco `14:30` bloqueado con cita `15:00`, bloqueos dueño, sugerencias y acuerdo In-App) + Playwright `360x800` + `verificar.py` + `docker build` + push a Render. | `VERIFY-V33-05` | `done` |
