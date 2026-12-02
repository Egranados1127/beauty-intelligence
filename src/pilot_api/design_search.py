"""Buscador + Alimentador IA 100% In-App de Diseños por Vertical (v3.0).
Incluye:
- Catálogo curado nutrido (24 estilos editoriales en Uñas + 8-10 por cada vertical).
- Galería persistente alimentada por IA generativa (POST /designs/generate-ai usando fal-ai/flux/schnell).
- Búsqueda web paralela Openverse + Wikimedia Commons con proxy anti-SSRF.
- Importación segura de enlaces https:// (anti-SSRF IPv4/IPv6 + strip EXIF).
"""
from __future__ import annotations

import base64
import io
import ipaddress
import json
import os
import socket
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple
from uuid import uuid4

from src.shared_kernel.domain.exceptions import CrossTenantAccessError, ValidationError

try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None  # type: ignore

_VERIFIED_IMAGE_URLS: Set[str] = set()
_SEARCH_CACHE: Dict[Tuple[str, str], Tuple[float, List[Dict[str, Any]]]] = {}
_CACHE_TTL_SECONDS = 300
_AI_DESIGNS_PATH = Path(__file__).resolve().parents[2] / "data" / "ai_generated_designs.json"

VERTICAL_SEARCH_META: Dict[str, Dict[str, Any]] = {
    "NAIL_STUDIO": {
        "default_query": "manicure nail art polish",
        "wiki_query": "manicure nail polish",
        "label": "Uñas & Nail Art",
        "quick_tags": ["Todos", "Francés", "Glazed", "Aura", "Vino", "Cat-Eye", "Oro", "Mármol", "Coquette", "Nude", "Chrome"],
        "ai_prompt_base": "close-up luxury nail salon manicure macro photography on real female hand, clean cuticles, editorial natural lighting",
    },
    "BROW_STUDIO": {
        "default_query": "eyebrow shaping makeup brow",
        "wiki_query": "eyebrow makeup woman",
        "label": "Cejas & Visagismo",
        "quick_tags": ["Todos", "Laminado", "Henna", "Natural", "Microshading", "Definida", "Orgánica"],
        "ai_prompt_base": "close-up macro beauty portrait focusing on sculpted natural eyebrows, clean realistic skin texture, soft studio light",
    },
    "LASH_STUDIO": {
        "default_query": "eyelashes mascara beauty eye",
        "wiki_query": "eyelashes eye close up",
        "label": "Pestañas & Lifting",
        "quick_tags": ["Todos", "Lifting", "Híbridas", "Wet", "Volumen", "Foxy", "Café"],
        "ai_prompt_base": "close-up macro beauty portrait focusing on realistic curly eyelash extensions, natural skin pores, soft studio light",
    },
    "HAIR_STUDIO": {
        "default_query": "hairstyle balayage hair color",
        "wiki_query": "balayage hair color",
        "label": "Cabello & Color",
        "quick_tags": ["Todos", "Balayage", "Rubio", "Avellana", "Cobrizo", "Chocolate", "Perla", "Negro"],
        "ai_prompt_base": "editorial beauty salon hair color photography, glossy healthy hair waves, natural portrait lighting",
    },
    "BARBER_STUDIO": {
        "default_query": "barber haircut fade beard",
        "wiki_query": "haircut barber beard",
        "label": "Barbería & Barba",
        "quick_tags": ["Todos", "Mid Fade", "Taper", "High Fade", "Mullet", "Barba"],
        "ai_prompt_base": "editorial barbershop portrait showing crisp modern men fade haircut and sharp sculpted beard, studio lighting",
    },
    "SKIN_STUDIO": {
        "default_query": "facial skincare spa glow",
        "wiki_query": "facial spa treatment",
        "label": "Cuidado Facial",
        "quick_tags": ["Todos", "Glass Glow", "Hidratación", "Porcelana", "Detox"],
        "ai_prompt_base": "radiant skincare glass glow cosmetic spa portrait, hydrated clean skin, soft warm editorial light",
    },
}


def _svg_nail_editorial_card(bg_hex: str, accent_hex: str, pattern: str) -> str:
    """Miniatura editorial detallada de uña esculpida sobre piel cálida."""
    defs = (
        f'<defs>'
        f'<linearGradient id="skin" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#F7EFE9"/><stop offset="100%" stop-color="#E7D1C2"/></linearGradient>'
        f'<linearGradient id="nailBase" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="{bg_hex}"/><stop offset="100%" stop-color="{accent_hex if pattern == "OMBRE" else bg_hex}"/>'
        f'</linearGradient>'
        f'<radialGradient id="aura" cx="50%" cy="48%" r="44%">'
        f'<stop offset="0%" stop-color="{accent_hex}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{bg_hex}" stop-opacity="0.0"/></radialGradient>'
        f'<linearGradient id="cyl" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#000" stop-opacity="0.18"/>'
        f'<stop offset="30%" stop-color="#FFF" stop-opacity="0.14"/>'
        f'<stop offset="75%" stop-color="#000" stop-opacity="0.02"/>'
        f'<stop offset="100%" stop-color="#000" stop-opacity="0.22"/></linearGradient>'
        f'<clipPath id="nailClip">'
        f'<path d="M58 168 C54 115, 58 34, 100 28 C142 34, 146 115, 142 168 Q100 182 58 168 Z"/>'
        f'</clipPath>'
        f'</defs>'
    )
    overlay = ""
    if pattern == "FRENCH":
        overlay = f'<path d="M46 58 Q100 76 154 58 L154 20 L46 20 Z" fill="{accent_hex}" opacity="0.96"/>'
    elif pattern == "AURA":
        overlay = '<rect x="46" y="20" width="108" height="170" fill="url(#aura)"/>'
    elif pattern == "MARBLE":
        overlay = (
            f'<path d="M62 155 Q98 112 135 55 M70 68 Q105 110 130 155 M82 160 Q112 96 142 78" '
            f'stroke="{accent_hex}" stroke-width="3" stroke-linecap="round" fill="none" opacity="0.72"/>'
        )
    elif pattern == "FOIL":
        overlay = (
            f'<circle cx="118" cy="64" r="6" fill="{accent_hex}" opacity="0.88"/>'
            f'<circle cx="88" cy="112" r="4" fill="{accent_hex}" opacity="0.78"/>'
            f'<path d="M104 82 L120 76 L114 92 Z" fill="{accent_hex}" opacity="0.85"/>'
        )
    elif pattern == "CATEYE":
        overlay = (
            f'<ellipse cx="102" cy="96" rx="18" ry="52" transform="rotate(-18 102 96)" '
            f'fill="{accent_hex}" opacity="0.52"/>'
        )
    elif pattern == "COQUETTE":
        overlay = (
            f'<path d="M84 95 C72 85, 72 108, 84 99 L100 97 L116 108 C128 108, 128 85, 116 95 Z" fill="{accent_hex}" opacity="0.92"/>'
            f'<circle cx="100" cy="97" r="4" fill="{accent_hex}"/>'
        )
    elif pattern == "CHROME":
        overlay = (
            f'<linearGradient id="chr" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="#FFF" stop-opacity="0.55"/><stop offset="50%" stop-color="{accent_hex}" stop-opacity="0.35"/><stop offset="100%" stop-color="#000" stop-opacity="0.15"/>'
            f'</linearGradient><rect x="46" y="20" width="108" height="170" fill="url(#chr)"/>'
        )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'{defs}'
        f'<rect width="200" height="200" fill="url(#skin)"/>'
        f'<path d="M46 200 L48 82 C48 36, 152 36, 152 82 L154 200 Z" fill="#DFB89E"/>'
        f'<g clip-path="url(#nailClip)">'
        f'<rect x="46" y="20" width="108" height="172" fill="url(#nailBase)"/>'
        f'{overlay}'
        f'<rect x="46" y="20" width="108" height="172" fill="url(#cyl)"/>'
        f'<path d="M74 148 Q72 95 86 52" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" fill="none" opacity="0.54"/>'
        f'<circle cx="89" cy="43" r="3" fill="#FFFFFF" opacity="0.68"/>'
        f'</g></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _svg_swatch_card(vertical: str, bg_hex: str, accent_hex: str, pattern: str) -> str:
    if vertical == "NAIL_STUDIO":
        return _svg_nail_editorial_card(bg_hex, accent_hex, pattern)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{bg_hex}"/><stop offset="100%" stop-color="{accent_hex}"/>'
        f'</linearGradient></defs>'
        f'<rect width="200" height="200" fill="url(#g)"/>'
        f'<ellipse cx="75" cy="70" rx="52" ry="30" fill="#FFFFFF" opacity="0.22"/>'
        f'</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


CURATED_INSPIRATION: Dict[str, List[Dict[str, Any]]] = {
    "NAIL_STUDIO": [
        {"id": "cur-n1", "title": "Glazed Perla Minimal", "hex": "#F2DDD5", "accent_hex": "#FFFFFF", "design_code": "GLAZED_PERLA", "shape": "ALMENDRA", "pattern": "CHROME", "tags": ["glazed", "perla", "nude"]},
        {"id": "cur-n2", "title": "Micro-Francés Dorado", "hex": "#F4E5DF", "accent_hex": "#D4AF37", "design_code": "MICRO_FRANCES", "shape": "ALMENDRA", "pattern": "FRENCH", "tags": ["frances", "oro", "dorado"]},
        {"id": "cur-n3", "title": "Francés Clásico Limpio", "hex": "#F5DCE0", "accent_hex": "#FFFFFF", "design_code": "FRANCES_CLASICO", "shape": "NATURAL", "pattern": "FRENCH", "tags": ["frances", "natural", "blanco"]},
        {"id": "cur-n4", "title": "Baby Boomer Rosado", "hex": "#E8AFC0", "accent_hex": "#FFF9FA", "design_code": "BABY_BOOMER", "shape": "COFFIN", "pattern": "OMBRE", "tags": ["aura", "baby boomer", "rosa"]},
        {"id": "cur-n5", "title": "Efecto Aura Cuarzo", "hex": "#F0CFD8", "accent_hex": "#B8296B", "design_code": "AURA_OMBRE", "shape": "ALMENDRA", "pattern": "AURA", "tags": ["aura", "ombre", "rosa"]},
        {"id": "cur-n6", "title": "Vino Borgoña Velvet", "hex": "#6E1423", "accent_hex": "#C44D65", "design_code": "LISO_GLOSS", "shape": "NATURAL", "pattern": "CHROME", "tags": ["vino", "rojo", "liso"]},
        {"id": "cur-n7", "title": "Cat-Eye Esmeralda", "hex": "#1B5E4A", "accent_hex": "#7AE6C1", "design_code": "CAT_EYE", "shape": "ALMENDRA", "pattern": "CATEYE", "tags": ["cat-eye", "verde", "esmeralda"]},
        {"id": "cur-n8", "title": "Hoja de Oro Terracota", "hex": "#B55D43", "accent_hex": "#E8C364", "design_code": "DETALLE_ORO", "shape": "COFFIN", "pattern": "FOIL", "tags": ["oro", "terracota"]},
        {"id": "cur-n9", "title": "Mármol Milky Suave", "hex": "#F7F1EB", "accent_hex": "#B58A73", "design_code": "MINIMAL_ART", "shape": "CUADRADA", "pattern": "MARBLE", "tags": ["nude", "marmol", "milky"]},
        {"id": "cur-n10", "title": "Rojo Carmesí Brillante", "hex": "#9E1B32", "accent_hex": "#E86DA4", "design_code": "LISO_GLOSS", "shape": "NATURAL", "pattern": "CHROME", "tags": ["vino", "rojo", "clasico"]},
        {"id": "cur-n11", "title": "Coquette Lazos Perla", "hex": "#F6DCE2", "accent_hex": "#C81D4E", "design_code": "MINIMAL_ART", "shape": "ALMENDRA", "pattern": "COQUETTE", "tags": ["coquette", "rosa", "lazos"]},
        {"id": "cur-n12", "title": "Chrome Espejo Plata", "hex": "#CBD5E1", "accent_hex": "#FFFFFF", "design_code": "GLAZED_PERLA", "shape": "COFFIN", "pattern": "CHROME", "tags": ["chrome", "plata", "espejo"]},
        {"id": "cur-n13", "title": "Francés Negro Filo", "hex": "#F2D8DC", "accent_hex": "#1C1917", "design_code": "MICRO_FRANCES", "shape": "CUADRADA", "pattern": "FRENCH", "tags": ["frances", "negro", "minimal"]},
        {"id": "cur-n14", "title": "Aura Lavanda Pastel", "hex": "#DDD6FE", "accent_hex": "#7C3AED", "design_code": "AURA_OMBRE", "shape": "ALMENDRA", "pattern": "AURA", "tags": ["aura", "lavanda", "pastel"]},
        {"id": "cur-n15", "title": "Cat-Eye Ciruela Noche", "hex": "#4B1E46", "accent_hex": "#F0ABFC", "design_code": "CAT_EYE", "shape": "ALMENDRA", "pattern": "CATEYE", "tags": ["cat-eye", "ciruela", "oscuro"]},
        {"id": "cur-n16", "title": "Flores Secas Encapsuladas", "hex": "#F8EBE4", "accent_hex": "#E11D48", "design_code": "DETALLE_ORO", "shape": "NATURAL", "pattern": "FOIL", "tags": ["flores", "nude", "encapsulado"]},
        {"id": "cur-n17", "title": "Azul Bruma Glazed", "hex": "#BFD7ED", "accent_hex": "#FFFFFF", "design_code": "GLAZED_PERLA", "shape": "ALMENDRA", "pattern": "CHROME", "tags": ["glazed", "azul", "pastel"]},
        {"id": "cur-n18", "title": "Chocolate Espresso Gloss", "hex": "#4A2E20", "accent_hex": "#8B5E4B", "design_code": "LISO_GLOSS", "shape": "CUADRADA", "pattern": "CHROME", "tags": ["nude", "cafe", "chocolate"]},
        {"id": "cur-n19", "title": "Francés Rojo Pasión", "hex": "#F7E6E6", "accent_hex": "#C81D25", "design_code": "MICRO_FRANCES", "shape": "ALMENDRA", "pattern": "FRENCH", "tags": ["frances", "rojo"]},
        {"id": "cur-n20", "title": "Mármol Verde Jade + Oro", "hex": "#D1E8DF", "accent_hex": "#D4AF37", "design_code": "MINIMAL_ART", "shape": "COFFIN", "pattern": "MARBLE", "tags": ["marmol", "oro", "verde"]},
        {"id": "cur-n21", "title": "Nude Champagne Leche", "hex": "#E3C9B7", "accent_hex": "#FFF9F5", "design_code": "LISO_GLOSS", "shape": "NATURAL", "pattern": "OMBRE", "tags": ["nude", "champagne"]},
        {"id": "cur-n22", "title": "Coral Verano Sunset", "hex": "#E65F5C", "accent_hex": "#FCD34D", "design_code": "AURA_OMBRE", "shape": "ALMENDRA", "pattern": "AURA", "tags": ["aura", "coral", "rojo"]},
        {"id": "cur-n23", "title": "Negro Obsidiana Mate + Oro", "hex": "#1C1917", "accent_hex": "#E5C158", "design_code": "DETALLE_ORO", "shape": "COFFIN", "pattern": "FOIL", "tags": ["oro", "negro"]},
        {"id": "cur-n24", "title": "Menta Pistacho Glazed", "hex": "#B8D8BA", "accent_hex": "#FFFFFF", "design_code": "GLAZED_PERLA", "shape": "NATURAL", "pattern": "CHROME", "tags": ["glazed", "menta", "pastel"]},
    ],
    "BROW_STUDIO": [
        {"id": "cur-b1", "title": "Laminado Pluma Orgánico", "hex": "#5C4233", "accent_hex": "#8B6C58", "design_code": "LAMINADO", "shape": "NATURAL", "pattern": "GLAZED", "tags": ["laminado", "natural", "organica"]},
        {"id": "cur-b2", "title": "Henna Castaño Soft", "hex": "#6A4B3A", "accent_hex": "#A17F6B", "design_code": "HENNA", "shape": "SUAVE", "pattern": "OMBRE", "tags": ["henna", "castano"]},
        {"id": "cur-b3", "title": "Microshading Definido", "hex": "#3E2B22", "accent_hex": "#6B4F41", "design_code": "HIBRIDO", "shape": "ARQUEADA", "pattern": "OMBRE", "tags": ["microshading", "definida"]},
        {"id": "cur-b4", "title": "Hilo Orgánico Limpio", "hex": "#7B5E48", "accent_hex": "#A88D77", "design_code": "DEPILACION_HILO", "shape": "NATURAL", "pattern": "GLAZED", "tags": ["natural"]},
        {"id": "cur-b5", "title": "Laminado + Tinte Chocolate", "hex": "#4D3326", "accent_hex": "#7D5540", "design_code": "HIBRIDO", "shape": "SUAVE", "pattern": "OMBRE", "tags": ["laminado", "henna"]},
        {"id": "cur-b6", "title": "Cejas Rectas Koreanas", "hex": "#5C493E", "accent_hex": "#8F7A66", "design_code": "HENNA", "shape": "RECTA", "pattern": "GLAZED", "tags": ["natural", "henna"]},
    ],
    "LASH_STUDIO": [
        {"id": "cur-l1", "title": "Lifting Curva C Natural", "hex": "#1C1817", "accent_hex": "#57534E", "design_code": "NATURAL", "shape": "C", "pattern": "GLAZED", "tags": ["lifting", "natural"]},
        {"id": "cur-l2", "title": "Efecto Wet Estilizado", "hex": "#151212", "accent_hex": "#3F3838", "design_code": "WET", "shape": "CC", "pattern": "GLAZED", "tags": ["wet", "foxy"]},
        {"id": "cur-l3", "title": "Híbridas Café Espresso", "hex": "#4A352A", "accent_hex": "#7D5D4B", "design_code": "HIBRIDA", "shape": "C", "pattern": "OMBRE", "tags": ["hibridas", "cafe"]},
        {"id": "cur-l4", "title": "Volumen Ligero Seda", "hex": "#181414", "accent_hex": "#4B3F42", "design_code": "VOLUMEN", "shape": "D", "pattern": "GLAZED", "tags": ["volumen"]},
        {"id": "cur-l5", "title": "Foxy Eye Curva L", "hex": "#1F1A18", "accent_hex": "#57534E", "design_code": "CAT_EYE", "shape": "L", "pattern": "OMBRE", "tags": ["foxy"]},
        {"id": "cur-l6", "title": "Clásicas 1:1 Negro Carbón", "hex": "#111111", "accent_hex": "#44403C", "design_code": "CLASICA", "shape": "C", "pattern": "GLAZED", "tags": ["natural", "lifting"]},
    ],
    "HAIR_STUDIO": [
        {"id": "cur-h1", "title": "Balayage Miel Dorado", "hex": "#C89B5B", "accent_hex": "#EAD1A7", "design_code": "BALAYAGE", "shape": "MEDIO", "pattern": "OMBRE", "tags": ["balayage", "rubio"]},
        {"id": "cur-h2", "title": "Rubio Beige Perla", "hex": "#D8C7AE", "accent_hex": "#F1E8D8", "design_code": "BABYLIGHTS", "shape": "MEDIO", "pattern": "GLAZED", "tags": ["rubio", "perla"]},
        {"id": "cur-h3", "title": "Castaño Avellana Gloss", "hex": "#7A5238", "accent_hex": "#B58969", "design_code": "BANO_COLOR", "shape": "MEDIO", "pattern": "GLAZED", "tags": ["avellana"]},
        {"id": "cur-h4", "title": "Cobrizo Terracota", "hex": "#B55233", "accent_hex": "#DF825F", "design_code": "TINTE_GLOBAL", "shape": "MEDIO", "pattern": "OMBRE", "tags": ["cobrizo"]},
        {"id": "cur-h5", "title": "Chocolate Espresso", "hex": "#3F261A", "accent_hex": "#6E4A36", "design_code": "BANO_COLOR", "shape": "MEDIO", "pattern": "GLAZED", "tags": ["chocolate"]},
        {"id": "cur-h6", "title": "Caramelo Toffee Babylights", "hex": "#A96E42", "accent_hex": "#D9A477", "design_code": "BABYLIGHTS", "shape": "MEDIO", "pattern": "OMBRE", "tags": ["balayage", "avellana"]},
        {"id": "cur-h7", "title": "Negro Azabache Espejo", "hex": "#161416", "accent_hex": "#3F3F46", "design_code": "BANO_COLOR", "shape": "MEDIO", "pattern": "GLAZED", "tags": ["negro"]},
    ],
    "BARBER_STUDIO": [
        {"id": "cur-bar1", "title": "Mid Fade + Barba Perfilada", "hex": "#2F2A28", "accent_hex": "#78716C", "design_code": "MID_FADE", "shape": "MID_FADE", "pattern": "OMBRE", "tags": ["mid fade", "barba"]},
        {"id": "cur-bar2", "title": "Low Taper Limpio", "hex": "#44403C", "accent_hex": "#A8A29E", "design_code": "TAPER_FADE", "shape": "TAPER_FADE", "pattern": "GLAZED", "tags": ["taper"]},
        {"id": "cur-bar3", "title": "High Skin Fade Texturizado", "hex": "#1C1917", "accent_hex": "#57534E", "design_code": "HIGH_FADE", "shape": "HIGH_FADE", "pattern": "OMBRE", "tags": ["high fade"]},
        {"id": "cur-bar4", "title": "Modern Mullet + Fade", "hex": "#292524", "accent_hex": "#6C635E", "design_code": "MULLET", "shape": "MULLET", "pattern": "OMBRE", "tags": ["mullet"]},
        {"id": "cur-bar5", "title": "Buzz Cut + Barba Degradada", "hex": "#332E2C", "accent_hex": "#78716C", "design_code": "BUZZ_CUT", "shape": "BUZZ_CUT", "pattern": "GLAZED", "tags": ["barba"]},
    ],
    "SKIN_STUDIO": [
        {"id": "cur-s1", "title": "Ritual Piel Glass Glow", "hex": "#F5E4DA", "accent_hex": "#FFFFFF", "design_code": "LIMPIEZA_COSMETICA", "shape": "MIXTA", "pattern": "GLAZED", "tags": ["glass glow"]},
        {"id": "cur-s2", "title": "Velo Colágeno Porcelana", "hex": "#F0D5CE", "accent_hex": "#FFF9F6", "design_code": "HIDRATACION", "shape": "SECA", "pattern": "OMBRE", "tags": ["hidratacion", "porcelana"]},
        {"id": "cur-s3", "title": "Detox Poros Luminoso", "hex": "#E7DDD6", "accent_hex": "#FFFFFF", "design_code": "LIMPIEZA_COSMETICA", "shape": "GRASA", "pattern": "GLAZED", "tags": ["detox"]},
    ],
}


def _load_ai_designs_store() -> Dict[str, List[Dict[str, Any]]]:
    if not _AI_DESIGNS_PATH.exists():
        return {}
    try:
        return json.loads(_AI_DESIGNS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_ai_designs_store(data: Dict[str, List[Dict[str, Any]]]) -> None:
    _AI_DESIGNS_PATH.parent.mkdir(parents=True, exist_ok=True)
    _AI_DESIGNS_PATH.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def _extract_palette_from_pil(rgb: "Image.Image") -> List[str]:
    small = rgb.resize((36, 36))
    buckets: List[Tuple[int, int, int]] = []
    for r, g, b in small.getdata():
        if max(r, g, b) < 28 or min(r, g, b) > 240:
            continue
        buckets.append((r, g, b))
    if not buckets:
        return ["#8B2635", "#D4A373", "#F2DDD5"]
    quant = small.quantize(colors=3).convert("RGB")
    colors_seen = sorted(set(quant.getdata()), key=lambda c: -(max(c) - min(c)))
    return [f"#{r:02X}{g:02X}{b:02X}" for r, g, b in colors_seen[:3]] or ["#8B2635", "#D4A373", "#F2DDD5"]


def _query_openverse(search_term: str, page_size: int = 10) -> List[Dict[str, Any]]:
    url = f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(search_term)}&page_size={page_size}&mature=false"
    items: List[Dict[str, Any]] = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BeautyIntelligence/3.0"})
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for r in data.get("results", []):
            thumb = (r.get("thumbnail") or r.get("url") or "").strip()
            if not thumb.startswith("https://"):
                continue
            _VERIFIED_IMAGE_URLS.add(thumb)
            items.append({
                "id": f"ov-{str(r.get('id', ''))[:12]}",
                "title": (r.get("title") or "Inspiración web").strip()[:60],
                "image_url": thumb,
                "proxy_url": f"/api/v1/public/designs/image-proxy?url={urllib.parse.quote(thumb, safe='')}",
                "source": "Openverse",
            })
    except Exception:
        return []
    return items


def _query_wikimedia(search_term: str, limit: int = 8) -> List[Dict[str, Any]]:
    qs = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": search_term,
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|mime|thumburl",
        "iiurlwidth": "480",
        "format": "json",
    })
    url = f"https://commons.wikimedia.org/w/api.php?{qs}"
    items: List[Dict[str, Any]] = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BeautyIntelligence/3.0"})
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = (data.get("query") or {}).get("pages") or {}
        for pid, page in pages.items():
            info_list = page.get("imageinfo") or []
            if not info_list:
                continue
            info = info_list[0]
            mime = str(info.get("mime") or "")
            if mime not in ("image/jpeg", "image/png", "image/webp"):
                continue
            thumb = (info.get("thumburl") or info.get("url") or "").strip()
            if not thumb.startswith("https://"):
                continue
            _VERIFIED_IMAGE_URLS.add(thumb)
            clean_title = str(page.get("title") or "Diseño").replace("File:", "").rsplit(".", 1)[0][:60]
            items.append({
                "id": f"wm-{pid}",
                "title": clean_title,
                "image_url": thumb,
                "proxy_url": f"/api/v1/public/designs/image-proxy?url={urllib.parse.quote(thumb, safe='')}",
                "source": "Wikimedia",
            })
    except Exception:
        return []
    return items


def _query_web_sources(openverse_q: str, wiki_q: str) -> List[Dict[str, Any]]:
    cache_key = (openverse_q.lower().strip(), wiki_q.lower().strip())
    cached = _SEARCH_CACHE.get(cache_key)
    if cached and (time.time() - cached[0]) < _CACHE_TTL_SECONDS:
        return cached[1]

    ov_items: List[Dict[str, Any]] = []
    wm_items: List[Dict[str, Any]] = []

    def _run_ov() -> None:
        ov_items.extend(_query_openverse(openverse_q, page_size=10))

    def _run_wm() -> None:
        wm_items.extend(_query_wikimedia(wiki_q, limit=8))

    t1 = threading.Thread(target=_run_ov, daemon=True)
    t2 = threading.Thread(target=_run_wm, daemon=True)
    t1.start()
    t2.start()
    deadline = time.monotonic() + 2.5
    t1.join(timeout=max(0.1, deadline - time.monotonic()))
    t2.join(timeout=max(0.1, deadline - time.monotonic()))

    merged: List[Dict[str, Any]] = []
    seen_urls: Set[str] = set()
    for item in ov_items + wm_items:
        u = item["image_url"]
        if u in seen_urls:
            continue
        seen_urls.add(u)
        merged.append(item)
    if merged:
        _SEARCH_CACHE[cache_key] = (time.time(), merged)
    return merged


def search_designs_for_vertical(vertical_code: str, query: str = "") -> Dict[str, Any]:
    v_upper = (vertical_code or "NAIL_STUDIO").upper()
    meta = VERTICAL_SEARCH_META.get(v_upper, VERTICAL_SEARCH_META["NAIL_STUDIO"])
    q_clean = query.strip()

    ai_store = _load_ai_designs_store()
    ai_generated = list(ai_store.get(v_upper, []))

    curated = []
    for item in CURATED_INSPIRATION.get(v_upper, CURATED_INSPIRATION["NAIL_STUDIO"]):
        curated.append({
            **item,
            "preview_url": _svg_swatch_card(v_upper, item["hex"], item["accent_hex"], item["pattern"]),
        })

    if q_clean and q_clean.lower() != "todos":
        ql = q_clean.lower()
        filtered_curated = [
            c
            for c in curated
            if ql in c["title"].lower()
            or ql in c["design_code"].lower()
            or any(ql in t for t in c.get("tags", []))
        ]
        if filtered_curated:
            curated = filtered_curated
        filtered_ai = [a for a in ai_generated if ql in str(a.get("title", "")).lower()]
        if filtered_ai:
            ai_generated = filtered_ai

    ov_q = f"{meta['default_query']} {q_clean}".strip() if (q_clean and q_clean.lower() != "todos") else meta["default_query"]
    wm_q = f"{meta['wiki_query']} {q_clean}".strip() if (q_clean and q_clean.lower() != "todos") else meta["wiki_query"]
    web_results = _query_web_sources(ov_q, wm_q)

    return {
        "vertical_code": v_upper,
        "vertical_label": meta["label"],
        "query": q_clean,
        "quick_tags": meta["quick_tags"],
        "ai_generated": ai_generated,
        "curated": curated,
        "web_results": web_results,
        "external_portals": [],
        "ai_feeder_enabled": bool(os.environ.get("FAL_KEY", "").strip()),
    }


def generate_ai_designs_for_vertical(
    vertical_code: str,
    theme: str = "",
    count: int = 4,
) -> Dict[str, Any]:
    """Alimenta la librería de diseños usando fal-ai/flux/schnell para crear tendencias nuevas en 1 toque."""
    v_upper = (vertical_code or "NAIL_STUDIO").upper()
    meta = VERTICAL_SEARCH_META.get(v_upper, VERTICAL_SEARCH_META["NAIL_STUDIO"])
    theme_clean = (theme or "").strip() or "luxury trendy editorial 2026"
    count = max(1, min(4, int(count)))

    fal_key = os.environ.get("FAL_KEY", "").strip()
    ai_store = _load_ai_designs_store()
    existing = ai_store.get(v_upper, [])

    if not fal_key:
        # Sin FAL_KEY: devolvemos sugerencias curadas nuevas marcadas para no romper flujo
        fallback_items = [
            {
                "id": f"ai-seed-{uuid4().hex[:6]}",
                "title": f"Tendencia Estudio · {c['title']}",
                "preview_url": _svg_swatch_card(v_upper, c["hex"], c["accent_hex"], c["pattern"]),
                "palette": [c["hex"], c["accent_hex"]],
                "primary_hex": c["hex"],
                "design_code": c["design_code"],
                "source": "curated-studio",
            }
            for c in CURATED_INSPIRATION.get(v_upper, CURATED_INSPIRATION["NAIL_STUDIO"])[:count]
        ]
        return {
            "vertical_code": v_upper,
            "provider": "curated-no-key",
            "generated": fallback_items,
            "ai_generated": existing,
        }

    prompt = (
        f"{meta['ai_prompt_base']}, inspired by '{theme_clean}', "
        f"ultra realistic salon portfolio shot, sharp focus, rich detail, no text, no watermark."
    )
    payload = {
        "prompt": prompt,
        "image_size": "square_hd",
        "num_images": count,
        "num_inference_steps": 4,
        "output_format": "jpeg",
    }
    req = urllib.request.Request(
        "https://fal.run/fal-ai/flux/schnell",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Key {fal_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25.0) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    created: List[Dict[str, Any]] = []
    for idx, img_info in enumerate(data.get("images") or []):
        img_url = str(img_info.get("url") or "").strip()
        if not img_url:
            continue
        if img_url.startswith("data:image/"):
            raw = base64.b64decode(img_url.split(",")[-1])
        else:
            img_req = urllib.request.Request(img_url, headers={"User-Agent": "BeautyIntelligence/3.0"})
            with urllib.request.urlopen(img_req, timeout=15.0) as r:
                raw = r.read(4 * 1024 * 1024)

        palette = ["#8B2635", "#D4A373", "#F2DDD5"]
        if Image is not None:
            with Image.open(io.BytesIO(raw)) as im:
                rgb = im.convert("RGB")
                rgb.thumbnail((420, 420))
                palette = _extract_palette_from_pil(rgb)
                out_buf = io.BytesIO()
                rgb.save(out_buf, format="JPEG", quality=86)
                raw = out_buf.getvalue()

        data_url = "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")
        label = theme_clean[:28].capitalize() if theme_clean != "luxury trendy editorial 2026" else "Tendencia IA"
        created.append({
            "id": f"ai-{uuid4().hex[:8]}",
            "title": f"{label} #{idx + 1}",
            "preview_url": data_url,
            "palette": palette,
            "primary_hex": palette[0],
            "source": "fal-flux-schnell",
        })

    if created:
        merged = (created + existing)[:32]
        ai_store[v_upper] = merged
        _save_ai_designs_store(ai_store)
        existing = merged

    return {
        "vertical_code": v_upper,
        "provider": "fal-flux-schnell",
        "generated": created,
        "ai_generated": existing,
    }


def _validate_public_https_url(raw_url: str) -> str:
    clean = (raw_url or "").strip()
    parsed = urllib.parse.urlparse(clean)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValidationError(detail="Ingresa un enlace seguro que empiece por https://")
    host = parsed.hostname.lower().strip(".")
    if host in ("localhost", "127.0.0.1", "::1") or host.endswith((".local", ".internal", ".localhost")):
        raise CrossTenantAccessError(resource_type="URL externa", resource_id="blocked_host")

    try:
        infos = socket.getaddrinfo(host, None)
    except Exception:
        raise ValidationError(detail="No pudimos resolver el dominio de la imagen.")

    for _, _, _, _, sockaddr in infos:
        ip_str = sockaddr[0].split("%")[0]
        ip_obj = ipaddress.ip_address(ip_str)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            raise CrossTenantAccessError(resource_type="IP destino", resource_id="blocked_private_ip")
    return clean


def fetch_verified_image_bytes(url: str) -> Tuple[bytes, str]:
    clean_url = (url or "").strip()
    is_openverse_api = clean_url.startswith("https://api.openverse.org/v1/images/")
    if clean_url not in _VERIFIED_IMAGE_URLS and not is_openverse_api:
        raise CrossTenantAccessError(resource_type="Imagen de referencia", resource_id="not_whitelisted")

    req = urllib.request.Request(clean_url, headers={"User-Agent": "BeautyIntelligence/3.0"})
    with urllib.request.urlopen(req, timeout=6.0) as resp:
        ctype = resp.headers.get("Content-Type", "image/jpeg").split(";")[0].strip()
        if not ctype.startswith("image/"):
            raise ValidationError(detail="El recurso externo no corresponde a una imagen válida.")
        data = resp.read(4 * 1024 * 1024 + 1)
        if len(data) > 4 * 1024 * 1024:
            raise ValidationError(detail="La imagen de referencia excede el límite de 4 MB.")
        return data, ctype


def import_design_image_from_url(raw_url: str) -> Dict[str, Any]:
    clean_url = _validate_public_https_url(raw_url)
    req = urllib.request.Request(clean_url, headers={"User-Agent": "BeautyIntelligence/3.0"})
    with urllib.request.urlopen(req, timeout=6.0) as resp:
        ctype = resp.headers.get("Content-Type", "").split(";")[0].strip().lower()
        if not ctype.startswith("image/"):
            raise ValidationError(
                detail="Ese enlace no apunta directamente a una imagen (.jpg, .png o .webp). Usa 'Subir captura' si es una página."
            )
        raw_bytes = resp.read(4 * 1024 * 1024 + 1)
        if len(raw_bytes) > 4 * 1024 * 1024:
            raise ValidationError(detail="La imagen excede 4 MB.")

    palette = ["#8B2635", "#D4A373", "#F2DDD5"]
    if Image is not None:
        with Image.open(io.BytesIO(raw_bytes)) as im:
            rgb = ImageOps.exif_transpose(im).convert("RGB")
            rgb.thumbnail((512, 512))
            out_buf = io.BytesIO()
            rgb.save(out_buf, format="JPEG", quality=88)
            clean_bytes = out_buf.getvalue()
            palette = _extract_palette_from_pil(rgb)
    else:
        clean_bytes = raw_bytes

    data_url = "data:image/jpeg;base64," + base64.b64encode(clean_bytes).decode("ascii")
    return {
        "title": "Diseño importado",
        "data_url": data_url,
        "palette": palette,
        "primary_hex": palette[0],
    }
