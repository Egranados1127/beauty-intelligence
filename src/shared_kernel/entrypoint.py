"""Punto de Entrada ASGI Principal (FastAPI) para BEAUTY INTELLIGENCE (SaaS Multi-Tenant).
Fuente Única de Verdad: SPEC.md (TASK-36..48, SRE-MVP-01..04).
"""
from __future__ import annotations

import html
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from src.pilot_api.router import router as pilot_api_router
from src.pilot_api.store import get_saas_store
from src.shared_kernel.domain.exceptions import CrossTenantAccessError, ProblemDetails
from src.shared_kernel.infrastructure.observability.telemetry import SystemProbes, TraceContextHelper

app = FastAPI(
    title="Beauty Intelligence SaaS API",
    version="2.0.0",
    description="Plataforma SaaS white-label, multivertical y multisucursal para estudios de belleza en Colombia.",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

probes = SystemProbes()
WEB_DIR = Path(__file__).resolve().parents[2] / "apps" / "web"
DIST_DIR = WEB_DIR / "dist"
PUBLIC_DIR = WEB_DIR / "public"

if (DIST_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(DIST_DIR / "assets")), name="dist_assets")
if PUBLIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(PUBLIC_DIR)), name="static")

app.include_router(pilot_api_router)


@app.middleware("http")
async def traceparent_middleware(request: Request, call_next):
    traceparent = request.headers.get("traceparent") or TraceContextHelper.generate_traceparent()
    response = await call_next(request)
    response.headers["traceparent"] = traceparent
    # Evitar desincronización HTML nuevo vs JS/CSS viejo en caché del navegador/PWA
    path = request.url.path
    if path == "/" or path == "/sw.js" or path.startswith(("/static/", "/s/", "/admin", "/app")):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response


@app.exception_handler(ProblemDetails)
async def problem_details_handler(request: Request, exc: ProblemDetails):
    return JSONResponse(
        status_code=exc.status,
        content=exc.to_dict(),
        headers={"Content-Type": "application/problem+json"},
    )


@app.get("/health", tags=["Observabilidad"])
async def liveness_probe():
    """Liveness probe: verifica que el proceso esté vivo."""
    return probes.liveness()


@app.get("/ready", tags=["Observabilidad"])
async def readiness_probe():
    """Readiness probe: verifica conectividad con dependencias críticas."""
    code, data = probes.readiness()
    return JSONResponse(status_code=code, content=data)


@app.get("/sw.js", tags=["PWA"])
async def service_worker():
    """Service Worker ligero PWA v2: limpia caches viejos y evita desincronizacion de JS/CSS."""
    sw_code = """
self.addEventListener('install', (event) => { self.skipWaiting(); });
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});
self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  event.respondWith(fetch(event.request));
});
""".strip()
    return Response(content=sw_code, media_type="application/javascript")


@app.get("/s/{slug}/manifest.webmanifest", tags=["PWA"])
async def tenant_manifest(slug: str):
    """Manifiesto PWA dinámico white-label por salón (nombre, colores e ícono propios)."""
    store = get_saas_store()
    tenant = store.get_tenant_or_404(slug)
    manifest = {
        "name": tenant["brand_name"],
        "short_name": tenant["brand_name"][:18],
        "description": tenant["slogan"],
        "start_url": f"/s/{tenant['slug']}",
        "scope": f"/s/{tenant['slug']}",
        "display": "standalone",
        "background_color": tenant["theme"]["bg_color"],
        "theme_color": tenant["theme"]["primary_color"],
        "lang": "es-CO",
        "icons": [
            {
                "src": f"/s/{tenant['slug']}/icon.svg",
                "sizes": "any",
                "type": "image/svg+xml",
                "purpose": "any maskable",
            }
        ],
    }
    return JSONResponse(content=manifest, media_type="application/manifest+json")


@app.get("/s/{slug}/icon.svg", tags=["PWA"])
async def tenant_icon_svg(slug: str):
    """Ícono SVG dinámico del salón para instalación PWA en celular."""
    store = get_saas_store()
    tenant = store.get_tenant_or_404(slug)
    bg = html.escape(tenant["theme"]["primary_color"])
    accent = html.escape(tenant["theme"]["accent_color"])
    mono = html.escape(tenant.get("monogram", "BI")[:2].upper())
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <rect width="512" height="512" rx="112" fill="{bg}"/>
  <rect x="28" y="28" width="456" height="456" rx="90" fill="none" stroke="{accent}" stroke-width="8" opacity="0.5"/>
  <text x="256" y="315" text-anchor="middle" font-family="Georgia, serif" font-size="210" font-weight="700" fill="#FFFFFF">{mono}</text>
</svg>"""
    return Response(content=svg, media_type="image/svg+xml")


def _render_spa_html_for_slug(slug: str, route_mode: str = "client") -> HTMLResponse:
    store = get_saas_store()
    try:
        tenant = store.get_tenant_or_404(slug)
    except CrossTenantAccessError:
        return HTMLResponse(
            content="<h1>Salón no encontrado</h1><p>Verifica el enlace compartido por WhatsApp o <a href='/'>vuelve al inicio</a>.</p>",
            status_code=404,
        )

    dist_index = DIST_DIR / "index.html"
    if not dist_index.exists():
        return HTMLResponse("<h1>Beauty Intelligence</h1><p>Ejecuta vite build en apps/web.</p>", status_code=503)

    raw = dist_index.read_text(encoding="utf-8")
    if route_mode == "portal":
        safe_title = "Beauty Intelligence · Plataforma Multi-Salón"
        safe_desc = "Crea tu salón white-label y comparte tu enlace directo por WhatsApp."
    elif route_mode == "admin":
        safe_title = html.escape(f"{tenant['brand_name']} · Panel de Administración")
        safe_desc = html.escape(tenant["slogan"] or "Centro de Control del Salón")
    else:
        safe_title = html.escape(f"{tenant['brand_name']} · Reserva tu Cita")
        safe_desc = html.escape(tenant["slogan"] or f"Agenda tu cita en {tenant['brand_name']}")

    safe_slug = html.escape(tenant["slug"])
    safe_theme = html.escape(tenant["theme"]["primary_color"])

    rendered = (
        raw.replace("__TENANT_SLUG__", safe_slug)
        .replace("__ROUTE_MODE__", html.escape(route_mode))
        .replace("__OG_TITLE__", safe_title)
        .replace("__OG_DESC__", safe_desc)
        .replace("__THEME_COLOR__", safe_theme)
    )
    return HTMLResponse(content=rendered)


@app.get("/", response_class=HTMLResponse, tags=["Experiencia Web"])
async def serve_entry_portal():
    """Portal Plataforma Superadmin (Adamo) en React/Tailwind."""
    return _render_spa_html_for_slug("default", route_mode="portal")


@app.get("/superadmin", response_class=HTMLResponse, tags=["Administración"])
async def serve_superadmin_portal():
    """Acceso directo a Consola Superadmin Adamo."""
    return _render_spa_html_for_slug("default", route_mode="portal")


@app.get("/s/{slug}", response_class=HTMLResponse, tags=["Experiencia Web"])
async def serve_client_app(slug: str):
    """Link directo de WhatsApp (App Zero-Install PWA) personalizado con marca y logo del salón."""
    return _render_spa_html_for_slug(slug, route_mode="client")


@app.get("/app", response_class=HTMLResponse, tags=["Experiencia Web"])
async def serve_default_client_app():
    """Acceso rápido al salón principal en vista clienta."""
    return _render_spa_html_for_slug("default", route_mode="client")


@app.get("/admin", response_class=HTMLResponse, tags=["Administración"])
async def serve_admin_portal():
    """Centro de Control del Salón en React/Tailwind."""
    return _render_spa_html_for_slug("default", route_mode="admin")


@app.get("/s/{slug}/admin", response_class=HTMLResponse, tags=["Administración"])
async def serve_tenant_admin_portal(slug: str):
    """Centro de Control apuntando directamente al salón indicado."""
    return _render_spa_html_for_slug(slug, route_mode="admin")
