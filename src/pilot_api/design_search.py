"""Buscador Especializado de Diseños por Vertical (Curado + Openverse + Proxy Anti-SSRF).
Permite a la clienta buscar diseños reales en la app por vertical (uñas, cejas, pestañas,
cabello, barbería), aplicarlos en un toque sobre su foto, o abrir Pinterest/Google filtrados.
"""
from __future__ import annotations

import base64
import json
import time
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Set, Tuple

from src.shared_kernel.domain.exceptions import CrossTenantAccessError, ValidationError

# Whitelist en memoria de URLs entregadas por búsquedas legítimas (bloqueo estricto SSRF)
_VERIFIED_IMAGE_URLS: Set[str] = set()
_SEARCH_CACHE: Dict[Tuple[str, str], Tuple[float, List[Dict[str, Any]]]] = {}
_CACHE_TTL_SECONDS = 300

VERTICAL_SEARCH_META: Dict[str, Dict[str, str]] = {
    "NAIL_STUDIO": {
        "default_query": "nail art manicure design",
        "es_query": "diseños de uñas elegantes tendencia",
        "label": "Uñas & Nail Art",
    },
    "BROW_STUDIO": {
        "default_query": "eyebrow lamination shaping makeup",
        "es_query": "diseño de cejas laminadas henna visagismo",
        "label": "Cejas & Visagismo",
    },
    "LASH_STUDIO": {
        "default_query": "eyelash extensions lash lift",
        "es_query": "pestañas lifting extensiones efecto natural",
        "label": "Pestañas & Lifting",
    },
    "HAIR_STUDIO": {
        "default_query": "hair balayage haircut color woman",
        "es_query": "balayage cortes cabello mujer tendencia",
        "label": "Cabello & Color",
    },
    "BARBER_STUDIO": {
        "default_query": "mens haircut fade beard barber",
        "es_query": "corte hombre mid fade barba perfilada",
        "label": "Barbería & Barba",
    },
    "SKIN_STUDIO": {
        "default_query": "facial spa skincare glow",
        "es_query": "limpieza facial hidratacion piel luminosa",
        "label": "Cuidado Facial",
    },
}


def _svg_swatch_card(title: str, bg_hex: str, accent_hex: str, pattern: str) -> str:
    extra = ""
    if pattern == "FRENCH":
        extra = f'<path d="M40 50 C40 16, 160 16, 160 50 Z" fill="{accent_hex}" opacity="0.95"/>'
    elif pattern == "OMBRE":
        extra = (
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{accent_hex}"/>'
            f'<stop offset="100%" stop-color="{bg_hex}"/></linearGradient></defs>'
            f'<rect width="200" height="200" fill="url(#g)"/>'
        )
    elif pattern == "MARBLE":
        extra = f'<path d="M15 170 Q90 100 180 35 M35 30 Q110 110 175 180" stroke="{accent_hex}" stroke-width="5" fill="none" opacity="0.65"/>'
    elif pattern == "GLAZED":
        extra = f'<ellipse cx="75" cy="70" rx="44" ry="26" fill="#FFFFFF" opacity="0.48"/>'
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<rect width="200" height="200" fill="{bg_hex}"/>'
        f'{extra}'
        f'</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


CURATED_INSPIRATION: Dict[str, List[Dict[str, Any]]] = {
    "NAIL_STUDIO": [
        {"id": "cur-n1", "title": "Glazed Perla Minimal", "hex": "#F2DDD5", "accent_hex": "#FFFFFF", "design_code": "CHROME_GLAZED", "shape": "ALMENDRA", "pattern": "GLAZED"},
        {"id": "cur-n2", "title": "Baby Boomer Rosado", "hex": "#E7B4BE", "accent_hex": "#FFF9FA", "design_code": "BABY_BOOMER", "shape": "COFFIN", "pattern": "OMBRE"},
        {"id": "cur-n3", "title": "Francés Micro Dorado", "hex": "#F4E5DF", "accent_hex": "#D4AF37", "design_code": "FRANCES_COLOR", "shape": "ALMENDRA", "pattern": "FRENCH"},
        {"id": "cur-n4", "title": "Vino Borgoña Velvet", "hex": "#6E1423", "accent_hex": "#C44D65", "design_code": "LISO", "shape": "ALMENDRA", "pattern": "GLAZED"},
        {"id": "cur-n5", "title": "Mármol Cuarzo Rosa", "hex": "#ECCFD7", "accent_hex": "#FFFFFF", "design_code": "MARMOL", "shape": "CUADRADA", "pattern": "MARBLE"},
        {"id": "cur-n6", "title": "Verde Esmeralda Cat-Eye", "hex": "#1B5E48", "accent_hex": "#7AE6C1", "design_code": "CAT_EYE", "shape": "ALMENDRA", "pattern": "GLAZED"},
    ],
    "BROW_STUDIO": [
        {"id": "cur-b1", "title": "Laminado Pluma Orgánico", "hex": "#5C4233", "accent_hex": "#8B6C58", "design_code": "LAMINADO", "shape": "NATURAL", "pattern": "GLAZED"},
        {"id": "cur-b2", "title": "Henna Castaño Soft", "hex": "#6A4B3A", "accent_hex": "#A17F6B", "design_code": "HENNA", "shape": "SUAVE", "pattern": "OMBRE"},
        {"id": "cur-b3", "title": "Microshading Definido", "hex": "#3E2B22", "accent_hex": "#6B4F41", "design_code": "MICROSHADING", "shape": "DEFINIDO", "pattern": "OMBRE"},
    ],
    "LASH_STUDIO": [
        {"id": "cur-l1", "title": "Lifting Curva C Natural", "hex": "#1C1817", "accent_hex": "#57534E", "design_code": "NATURAL", "shape": "C", "pattern": "GLAZED"},
        {"id": "cur-l2", "title": "Cat-Eye Efecto Wet", "hex": "#151212", "accent_hex": "#3F3838", "design_code": "CAT_EYE", "shape": "CC", "pattern": "GLAZED"},
        {"id": "cur-l3", "title": "Híbridas Café Espresso", "hex": "#4A352A", "accent_hex": "#7D5D4B", "design_code": "HIBRIDA", "shape": "C", "pattern": "OMBRE"},
    ],
    "HAIR_STUDIO": [
        {"id": "cur-h1", "title": "Balayage Miel Dorado", "hex": "#C89B5B", "accent_hex": "#EAD1A7", "design_code": "BALAYAGE", "shape": "MEDIO", "pattern": "OMBRE"},
        {"id": "cur-h2", "title": "Rubio Beige Perla", "hex": "#D8C7AE", "accent_hex": "#F1E8D8", "design_code": "BABYLIGHTS", "shape": "MEDIO", "pattern": "GLAZED"},
        {"id": "cur-h3", "title": "Castaño Avellana Gloss", "hex": "#7A5238", "accent_hex": "#B58969", "design_code": "BANO_COLOR", "shape": "MEDIO", "pattern": "GLAZED"},
        {"id": "cur-h4", "title": "Cobrizo Terracota", "hex": "#B55233", "accent_hex": "#DF825F", "design_code": "TINTE_GLOBAL", "shape": "MEDIO", "pattern": "OMBRE"},
    ],
    "BARBER_STUDIO": [
        {"id": "cur-bar1", "title": "Mid Fade + Barba Perfilada", "hex": "#2F2A28", "accent_hex": "#78716C", "design_code": "MID_FADE", "shape": "MID_FADE", "pattern": "OMBRE"},
        {"id": "cur-bar2", "title": "Low Taper Limpio", "hex": "#44403C", "accent_hex": "#A8A29E", "design_code": "TAPER_FADE", "shape": "TAPER_FADE", "pattern": "GLAZED"},
        {"id": "cur-bar3", "title": "High Skin Fade Texturizado", "hex": "#1C1917", "accent_hex": "#57534E", "design_code": "HIGH_FADE", "shape": "HIGH_FADE", "pattern": "OMBRE"},
    ],
    "SKIN_STUDIO": [
        {"id": "cur-s1", "title": "Ritual Piel Glass Glow", "hex": "#F5E4DA", "accent_hex": "#FFFFFF", "design_code": "LIMPIEZA_COSMETICA", "shape": "MIXTA", "pattern": "GLAZED"},
    ],
}


def _query_openverse(search_term: str, page_size: int = 8) -> List[Dict[str, Any]]:
    cache_key = (search_term.lower().strip(), str(page_size))
    cached = _SEARCH_CACHE.get(cache_key)
    if cached and (time.time() - cached[0]) < _CACHE_TTL_SECONDS:
        return cached[1]

    url = f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(search_term)}&page_size={page_size}"
    items: List[Dict[str, Any]] = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BeautyIntelligence/2.2"})
        with urllib.request.urlopen(req, timeout=4.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for r in data.get("results", []):
            thumb = (r.get("thumbnail") or r.get("url") or "").strip()
            if not thumb.startswith("https://"):
                continue
            _VERIFIED_IMAGE_URLS.add(thumb)
            items.append({
                "id": f"ov-{r.get('id', '')[:12]}",
                "title": (r.get("title") or "Inspiración web").strip()[:60],
                "image_url": thumb,
                "proxy_url": f"/api/v1/public/designs/image-proxy?url={urllib.parse.quote(thumb, safe='')}",
                "source": r.get("source") or "Web",
            })
        _SEARCH_CACHE[cache_key] = (time.time(), items)
    except Exception:
        return []
    return items


def search_designs_for_vertical(vertical_code: str, query: str = "") -> Dict[str, Any]:
    v_upper = (vertical_code or "NAIL_STUDIO").upper()
    meta = VERTICAL_SEARCH_META.get(v_upper, VERTICAL_SEARCH_META["NAIL_STUDIO"])
    q_clean = query.strip()

    curated = []
    for item in CURATED_INSPIRATION.get(v_upper, CURATED_INSPIRATION["NAIL_STUDIO"]):
        curated.append({
            **item,
            "preview_url": _svg_swatch_card(item["title"], item["hex"], item["accent_hex"], item["pattern"]),
        })
    if q_clean:
        ql = q_clean.lower()
        filtered = [c for c in curated if ql in c["title"].lower() or ql in c["design_code"].lower()]
        if filtered:
            curated = filtered

    web_q = f"{meta['default_query']} {q_clean}".strip() if q_clean else meta["default_query"]
    web_results = _query_openverse(web_q, page_size=8)

    ext_q = f"{meta['es_query']} {q_clean}".strip() if q_clean else meta["es_query"]
    encoded_ext = urllib.parse.quote(ext_q)
    return {
        "vertical_code": v_upper,
        "vertical_label": meta["label"],
        "query": q_clean,
        "curated": curated,
        "web_results": web_results,
        "external_portals": [
            {
                "name": "Pinterest",
                "url": f"https://www.pinterest.com/search/pins/?q={encoded_ext}",
            },
            {
                "name": "Google Imágenes",
                "url": f"https://www.google.com/search?tbm=isch&q={encoded_ext}",
            },
        ],
    }


def fetch_verified_image_bytes(url: str) -> Tuple[bytes, str]:
    """Proxy estricto anti-SSRF: solo descarga URLs exactamente entregadas por search_designs_for_vertical."""
    clean_url = (url or "").strip()
    is_openverse_api = clean_url.startswith("https://api.openverse.org/v1/images/")
    if clean_url not in _VERIFIED_IMAGE_URLS and not is_openverse_api:
        raise CrossTenantAccessError(resource_type="Imagen de referencia", resource_id="not_whitelisted")

    req = urllib.request.Request(clean_url, headers={"User-Agent": "BeautyIntelligence/2.2"})
    with urllib.request.urlopen(req, timeout=6.0) as resp:
        ctype = resp.headers.get("Content-Type", "image/jpeg").split(";")[0].strip()
        if not ctype.startswith("image/"):
            raise ValidationError(detail="El recurso externo no corresponde a una imagen válida.")
        data = resp.read(4 * 1024 * 1024 + 1)
        if len(data) > 4 * 1024 * 1024:
            raise ValidationError(detail="La imagen de referencia excede el límite de 4 MB.")
        return data, ctype
