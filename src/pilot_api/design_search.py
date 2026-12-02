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
    from PIL import Image, ImageDraw, ImageFilter, ImageOps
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
    "NAIL_STUDIO_PIES": {
        "default_query": "pedicure toenails nail polish",
        "wiki_query": "pedicure toenails",
        "label": "Pies & Pedicure",
        "quick_tags": ["Todos", "Francés", "Milky", "Rojo", "Glazed", "Vino", "Nude", "Oro", "Coral"],
        "ai_prompt_base": "close-up luxury spa pedicure macro photography on clean female toes, spotless cuticles, soft warm studio lighting",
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
        "quick_tags": ["Todos", "Mid Fade", "Taper", "High Fade", "Crop", "Mullet", "Barba", "Buzz"],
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


def _svg_brow_editorial_card(bg_hex: str, accent_hex: str, pattern: str) -> str:
    """Ilustración macro editorial de ceja diseñada y mirada natural."""
    arch_y = "54" if pattern in ("ARCH", "HIBRIDO") else ("68" if pattern == "RECTA" else "60")
    hair_strokes = "".join(
        f'<path d="M{38 + i * 8} {86 - (i % 3) * 2} Q{42 + i * 8} {64 - int(arch_y) // 10 + (i // 4) * 2} {48 + i * 8} {58 + abs(7 - i) * 2}" '
        f'stroke="{bg_hex}" stroke-width="{2.4 if pattern == "FEATHER" else 1.8}" stroke-linecap="round" fill="none" opacity="0.92"/>'
        for i in range(16)
    )
    powder_fill = (
        f'<path d="M34 86 Q96 {arch_y} 168 78 Q126 68 88 {arch_y} Q56 68 34 86 Z" fill="url(#browOmbre)" opacity="0.72"/>'
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<defs>'
        f'<linearGradient id="skinB" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#F6EAE2"/><stop offset="100%" stop-color="#E3C4B0"/></linearGradient>'
        f'<linearGradient id="browOmbre" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{accent_hex}" stop-opacity="0.45"/><stop offset="60%" stop-color="{bg_hex}"/><stop offset="100%" stop-color="{bg_hex}"/></linearGradient>'
        f'</defs>'
        f'<rect width="200" height="200" fill="url(#skinB)"/>'
        f'<path d="M24 128 Q98 98 176 126 Q98 156 24 128 Z" fill="#FFFFFF" opacity="0.9"/>'
        f'<circle cx="100" cy="126" r="21" fill="#5D4234"/><circle cx="100" cy="126" r="10" fill="#1C1917"/>'
        f'<circle cx="107" cy="119" r="4" fill="#FFFFFF" opacity="0.85"/>'
        f'<path d="M24 126 Q98 96 176 125" stroke="#29221F" stroke-width="4" stroke-linecap="round" fill="none"/>'
        f'{powder_fill}{hair_strokes}'
        f'<path d="M36 92 Q98 76 168 85" stroke="#FFF9F5" stroke-width="2" fill="none" opacity="0.5"/>'
        f'</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _svg_lash_editorial_card(bg_hex: str, accent_hex: str, pattern: str) -> str:
    """Ilustración macro editorial de ojo y abanico de pestañas."""
    is_foxy = pattern in ("FOXY", "CAT_EYE")
    is_wet = pattern == "WET"
    count = 20 if not is_wet else 14
    lashes = []
    for i in range(count):
        t = i / max(1, count - 1)
        x0 = 32 + t * 136
        y0 = 112 - Math_sin_approx(t) * 26
        boost = (0.65 + t * 0.85) if is_foxy else (0.75 + Math_sin_approx(t) * 0.5)
        length = (46 if pattern == "VOLUMEN" else 38) * boost
        dx = (t - 0.35) * (34 if is_foxy else 22)
        sw = 2.6 if is_wet or pattern == "VOLUMEN" else 1.7
        lashes.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{x0 + dx * 0.45:.1f} {y0 - length * 0.6:.1f} {x0 + dx:.1f} {y0 - length:.1f}" '
            f'stroke="{bg_hex}" stroke-width="{sw}" stroke-linecap="round" fill="none" opacity="0.92"/>'
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<defs><linearGradient id="skinL" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#F7EDE6"/><stop offset="100%" stop-color="#E2C3AF"/></linearGradient></defs>'
        f'<rect width="200" height="200" fill="url(#skinL)"/>'
        f'<path d="M26 118 Q100 72 174 118 Q100 160 26 118 Z" fill="#FFFFFF" opacity="0.94"/>'
        f'<circle cx="100" cy="116" r="24" fill="#6B4C38"/><circle cx="100" cy="116" r="11" fill="#181516"/>'
        f'<circle cx="108" cy="108" r="4.5" fill="#FFFFFF" opacity="0.88"/>'
        f'{"".join(lashes)}'
        f'<path d="M28 118 Q100 76 172 117" stroke="{accent_hex}" stroke-width="3.5" stroke-linecap="round" fill="none"/>'
        f'</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def Math_sin_approx(t: float) -> float:
    return 4.0 * t * (1.0 - t)


def _svg_hair_editorial_card(bg_hex: str, accent_hex: str, pattern: str) -> str:
    """Ilustración editorial de melena con mechas/balayage y brillo seda."""
    ribbons = ""
    if pattern in ("BALAYAGE", "BABYLIGHTS", "OMBRE"):
        ribbons = (
            f'<path d="M62 84 C54 128, 70 162, 58 198" stroke="{accent_hex}" stroke-width="11" stroke-linecap="round" fill="none" opacity="0.85"/>'
            f'<path d="M138 84 C146 128, 130 162, 142 198" stroke="{accent_hex}" stroke-width="11" stroke-linecap="round" fill="none" opacity="0.85"/>'
            f'<path d="M84 96 C78 138, 92 170, 82 198" stroke="{accent_hex}" stroke-width="6" stroke-linecap="round" fill="none" opacity="0.68"/>'
            f'<path d="M118 96 C124 138, 110 170, 120 198" stroke="{accent_hex}" stroke-width="6" stroke-linecap="round" fill="none" opacity="0.68"/>'
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<defs>'
        f'<linearGradient id="bgH" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#FAF6F2"/><stop offset="100%" stop-color="#EDE3DA"/></linearGradient>'
        f'<linearGradient id="hairG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{bg_hex}"/><stop offset="100%" stop-color="{accent_hex if pattern == "OMBRE" else bg_hex}"/></linearGradient>'
        f'</defs>'
        f'<rect width="200" height="200" fill="url(#bgH)"/>'
        f'<path d="M36 200 C34 110, 48 26, 100 24 C152 26, 166 110, 164 200 Z" fill="url(#hairG)"/>'
        f'<ellipse cx="100" cy="112" rx="34" ry="44" fill="#EAC8B4"/>'
        f'<path d="M52 200 C50 112, 64 42, 100 38 C136 42, 150 112, 148 200 C138 148, 130 96, 100 84 C70 96, 62 148, 52 200 Z" fill="url(#hairG)"/>'
        f'{ribbons}'
        f'<path d="M54 78 Q100 58 146 78" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" fill="none" opacity="0.34"/>'
        f'</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _svg_barber_editorial_card(bg_hex: str, accent_hex: str, pattern: str) -> str:
    """Ilustración editorial de corte masculino (Fade/Taper/Crop/Mullet) y barba perfilada."""
    fade_y = "82" if "HIGH" in pattern else ("98" if "LOW" in pattern else "90")
    beard = (
        f'<path d="M68 122 L72 152 Q100 176 128 152 L132 122 Q126 144 100 148 Q74 144 68 122 Z" fill="{bg_hex}" opacity="0.9"/>'
        f'<path d="M84 138 Q100 132 116 138" stroke="{bg_hex}" stroke-width="5" stroke-linecap="round" fill="none"/>'
        if "SIN" not in pattern
        else ""
    )
    nape = (
        f'<path d="M62 104 L52 168 L74 168 L72 112 Z" fill="{bg_hex}"/>'
        if "MULLET" in pattern
        else ""
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<defs>'
        f'<linearGradient id="bgBar" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#F4F1ED"/><stop offset="100%" stop-color="#E4DDD6"/></linearGradient>'
        f'<linearGradient id="fadeG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{bg_hex}"/><stop offset="70%" stop-color="{accent_hex}"/><stop offset="100%" stop-color="#E5C5B2"/></linearGradient>'
        f'</defs>'
        f'<rect width="200" height="200" fill="url(#bgBar)"/>'
        f'{nape}'
        f'<path d="M78 152 L78 195 L122 195 L122 152 Z" fill="#DDB6A0"/>'
        f'<rect x="66" y="48" width="68" height="114" rx="34" fill="#E9C7B3"/>'
        f'<path d="M64 {fade_y} C64 42, 136 42, 136 {fade_y} L134 114 L66 114 Z" fill="url(#fadeG)"/>'
        f'<path d="M64 76 C66 30, 134 30, 136 76 C120 66, 80 66, 64 76 Z" fill="{bg_hex}"/>'
        f'{beard}'
        f'<path d="M70 58 Q100 44 130 58" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" fill="none" opacity="0.28"/>'
        f'</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _svg_foot_editorial_card(bg_hex: str, accent_hex: str, pattern: str) -> str:
    """Miniatura editorial detallada de pedicure limpio (dedo mayor + dedos vecinos)."""
    tip = (
        f'<path d="M58 64 Q100 72 142 64 L142 40 Q100 32 58 40 Z" fill="{accent_hex}" opacity="0.96"/>'
        if pattern == "FRENCH"
        else (
            f'<circle cx="118" cy="70" r="5" fill="{accent_hex}"/><circle cx="100" cy="64" r="3" fill="{accent_hex}"/>'
            if pattern == "FOIL"
            else (
                f'<rect x="52" y="34" width="96" height="84" fill="{accent_hex}" opacity="0.28"/>'
                if pattern == "CHROME"
                else ""
            )
        )
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<defs>'
        f'<linearGradient id="bgF" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#FAF7F4"/><stop offset="100%" stop-color="#EFE6DE"/></linearGradient>'
        f'<linearGradient id="pediBase" x1="0" y1="1" x2="0" y2="0"><stop offset="0%" stop-color="{bg_hex}"/><stop offset="100%" stop-color="{accent_hex if pattern == "OMBRE" else bg_hex}"/></linearGradient>'
        f'<clipPath id="bigToeNail"><rect x="58" y="42" width="84" height="62" rx="22"/></clipPath>'
        f'</defs>'
        f'<rect width="200" height="200" fill="url(#bgF)"/>'
        f'<path d="M40 200 L44 68 C44 22, 156 22, 156 68 L160 200 Z" fill="#E6C2AC"/>'
        f'<path d="M150 200 L152 104 C152 80, 190 80, 190 104 L192 200 Z" fill="#DFB69E"/>'
        f'<rect x="160" y="96" width="24" height="22" rx="8" fill="{bg_hex}" opacity="0.95"/>'
        f'<g clip-path="url(#bigToeNail)">'
        f'<rect x="56" y="40" width="88" height="66" fill="url(#pediBase)"/>'
        f'{tip}'
        f'<path d="M72 90 Q70 64 82 48" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" fill="none" opacity="0.55"/>'
        f'</g></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _svg_swatch_card(vertical: str, bg_hex: str, accent_hex: str, pattern: str) -> str:
    if vertical == "NAIL_STUDIO":
        return _svg_nail_editorial_card(bg_hex, accent_hex, pattern)
    if vertical == "NAIL_STUDIO_PIES":
        return _svg_foot_editorial_card(bg_hex, accent_hex, pattern)
    if vertical == "BROW_STUDIO":
        return _svg_brow_editorial_card(bg_hex, accent_hex, pattern)
    if vertical == "LASH_STUDIO":
        return _svg_lash_editorial_card(bg_hex, accent_hex, pattern)
    if vertical == "HAIR_STUDIO":
        return _svg_hair_editorial_card(bg_hex, accent_hex, pattern)
    if vertical == "BARBER_STUDIO":
        return _svg_barber_editorial_card(bg_hex, accent_hex, pattern)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{bg_hex}"/><stop offset="100%" stop-color="{accent_hex}"/>'
        f'</linearGradient></defs>'
        f'<rect width="200" height="200" fill="url(#g)"/>'
        f'<circle cx="100" cy="96" r="48" fill="#FFF8F4" opacity="0.55"/>'
        f'<ellipse cx="82" cy="76" rx="28" ry="16" fill="#FFFFFF" opacity="0.45"/>'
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
    "NAIL_STUDIO_PIES": [
        {"id": "cur-p1", "title": "Francés Blanco Clásico Pies", "hex": "#F5DCE0", "accent_hex": "#FFFFFF", "design_code": "FRANCES_CLASICO", "shape": "CUADRADA", "pattern": "FRENCH", "tags": ["frances", "blanco"]},
        {"id": "cur-p2", "title": "Milky Cloud Spa Limpio", "hex": "#F7F1EB", "accent_hex": "#FFFFFF", "design_code": "LISO_GLOSS", "shape": "CUADRADA", "pattern": "CHROME", "tags": ["milky", "nude"]},
        {"id": "cur-p3", "title": "Rojo Carmesí Verano", "hex": "#C81D25", "accent_hex": "#F25C66", "design_code": "LISO_GLOSS", "shape": "CUADRADA", "pattern": "CHROME", "tags": ["rojo", "coral"]},
        {"id": "cur-p4", "title": "Glazed Perla Pies", "hex": "#F2DDD5", "accent_hex": "#FFFFFF", "design_code": "GLAZED_PERLA", "shape": "NATURAL", "pattern": "CHROME", "tags": ["glazed", "milky"]},
        {"id": "cur-p5", "title": "Vino Borgoña Spa", "hex": "#6E1423", "accent_hex": "#A63446", "design_code": "LISO_GLOSS", "shape": "CUADRADA", "pattern": "CHROME", "tags": ["vino", "rojo"]},
        {"id": "cur-p6", "title": "Micro-Francés Dorado Pies", "hex": "#F4E5DF", "accent_hex": "#D4AF37", "design_code": "MICRO_FRANCES", "shape": "CUADRADA", "pattern": "FRENCH", "tags": ["frances", "oro"]},
        {"id": "cur-p7", "title": "Rosa Porcelana Natural", "hex": "#F2D8DC", "accent_hex": "#FFF5F7", "design_code": "LISO_GLOSS", "shape": "NATURAL", "pattern": "OMBRE", "tags": ["nude", "milky"]},
        {"id": "cur-p8", "title": "Baby Boomer Pies Suave", "hex": "#E8AFC0", "accent_hex": "#FFF9FA", "design_code": "BABY_BOOMER", "shape": "CUADRADA", "pattern": "OMBRE", "tags": ["milky", "nude"]},
        {"id": "cur-p9", "title": "Cristales & Oro Dedo Mayor", "hex": "#F4E5DF", "accent_hex": "#E5C158", "design_code": "DETALLE_ORO", "shape": "CUADRADA", "pattern": "FOIL", "tags": ["oro", "nude"]},
        {"id": "cur-p10", "title": "Coral Verano Sunset Pedi", "hex": "#E65F5C", "accent_hex": "#FCD34D", "design_code": "LISO_GLOSS", "shape": "NATURAL", "pattern": "CHROME", "tags": ["coral", "rojo"]},
        {"id": "cur-p11", "title": "Chocolate Espresso Elegante", "hex": "#4A2E20", "accent_hex": "#8B5E4B", "design_code": "LISO_GLOSS", "shape": "CUADRADA", "pattern": "CHROME", "tags": ["nude", "vino"]},
        {"id": "cur-p12", "title": "Francés Negro Minimal Pies", "hex": "#F2D8DC", "accent_hex": "#1C1917", "design_code": "MICRO_FRANCES", "shape": "CUADRADA", "pattern": "FRENCH", "tags": ["frances"]},
    ],
    "BROW_STUDIO": [
        {"id": "cur-b1", "title": "Laminado Pluma Orgánico", "hex": "#5C4233", "accent_hex": "#8B6C58", "design_code": "LAMINADO", "shape": "NATURAL", "pattern": "FEATHER", "tags": ["laminado", "natural", "organica"]},
        {"id": "cur-b2", "title": "Henna Castaño Soft", "hex": "#6A4B3A", "accent_hex": "#A17F6B", "design_code": "HENNA", "shape": "SUAVE", "pattern": "OMBRE", "tags": ["henna", "castano"]},
        {"id": "cur-b3", "title": "Microshading Definido", "hex": "#3E2B22", "accent_hex": "#6B4F41", "design_code": "HIBRIDO", "shape": "ARQUEADA", "pattern": "ARCH", "tags": ["microshading", "definida"]},
        {"id": "cur-b4", "title": "Hilo Orgánico Limpio", "hex": "#7B5E48", "accent_hex": "#A88D77", "design_code": "DEPILACION_HILO", "shape": "NATURAL", "pattern": "FEATHER", "tags": ["natural"]},
        {"id": "cur-b5", "title": "Laminado + Tinte Chocolate", "hex": "#4D3326", "accent_hex": "#7D5540", "design_code": "HIBRIDO", "shape": "SUAVE", "pattern": "HIBRIDO", "tags": ["laminado", "henna"]},
        {"id": "cur-b6", "title": "Cejas Rectas Koreanas", "hex": "#5C493E", "accent_hex": "#8F7A66", "design_code": "HENNA", "shape": "RECTA", "pattern": "RECTA", "tags": ["natural", "henna"]},
        {"id": "cur-b7", "title": "Fox Brow Elevada", "hex": "#4A3224", "accent_hex": "#7E5D49", "design_code": "LAMINADO", "shape": "ARQUEADA", "pattern": "ARCH", "tags": ["laminado", "definida"]},
        {"id": "cur-b8", "title": "Henna Ombré Rubia Cenizo", "hex": "#8F7A66", "accent_hex": "#B5A18D", "design_code": "HENNA", "shape": "SUAVE", "pattern": "OMBRE", "tags": ["henna", "natural"]},
        {"id": "cur-b9", "title": "Diseño Visagismo Espresso", "hex": "#36251E", "accent_hex": "#664E43", "design_code": "CERA", "shape": "ARQUEADA", "pattern": "ARCH", "tags": ["definida"]},
        {"id": "cur-b10", "title": "Laminado Brushed Caramel", "hex": "#754E35", "accent_hex": "#A67C52", "design_code": "LAMINADO", "shape": "SUAVE", "pattern": "FEATHER", "tags": ["laminado", "organica"]},
        {"id": "cur-b11", "title": "Nanopelo Natural Suave", "hex": "#5C4233", "accent_hex": "#8D705F", "design_code": "HIBRIDO", "shape": "NATURAL", "pattern": "FEATHER", "tags": ["natural", "microshading"]},
        {"id": "cur-b12", "title": "Clean Bride Negro Suave", "hex": "#231D1B", "accent_hex": "#524642", "design_code": "DEPILACION_HILO", "shape": "SUAVE", "pattern": "ARCH", "tags": ["definida", "natural"]},
    ],
    "LASH_STUDIO": [
        {"id": "cur-l1", "title": "Lifting Curva C Natural", "hex": "#1C1817", "accent_hex": "#57534E", "design_code": "LIFTING", "shape": "C", "pattern": "CLASICA", "tags": ["lifting", "natural"]},
        {"id": "cur-l2", "title": "Efecto Wet Look Spiky", "hex": "#151212", "accent_hex": "#3F3838", "design_code": "HIBRIDA", "shape": "CC", "pattern": "WET", "tags": ["wet", "foxy"]},
        {"id": "cur-l3", "title": "Híbridas Café Espresso", "hex": "#4A352A", "accent_hex": "#7D5D4B", "design_code": "HIBRIDA", "shape": "C", "pattern": "WET", "tags": ["hibridas", "cafe"]},
        {"id": "cur-l4", "title": "Volumen Ruso Seda", "hex": "#181414", "accent_hex": "#4B3F42", "design_code": "VOLUMEN_RUSO", "shape": "D", "pattern": "VOLUMEN", "tags": ["volumen"]},
        {"id": "cur-l5", "title": "Foxy Eye Curva L", "hex": "#1F1A18", "accent_hex": "#57534E", "design_code": "CAT_EYE", "shape": "L", "pattern": "FOXY", "tags": ["foxy"]},
        {"id": "cur-l6", "title": "Clásicas 1:1 Negro Carbón", "hex": "#111111", "accent_hex": "#44403C", "design_code": "CLASICA", "shape": "C", "pattern": "CLASICA", "tags": ["natural", "lifting"]},
        {"id": "cur-l7", "title": "Wispy Kim-K Estilizada", "hex": "#181516", "accent_hex": "#594A4D", "design_code": "HIBRIDA", "shape": "CC", "pattern": "WET", "tags": ["hibridas", "wet"]},
        {"id": "cur-l8", "title": "Cat-Eye Negro Intenso", "hex": "#121011", "accent_hex": "#3F383A", "design_code": "CAT_EYE", "shape": "CC", "pattern": "FOXY", "tags": ["foxy"]},
        {"id": "cur-l9", "title": "Muñeca Doll Curva D", "hex": "#191516", "accent_hex": "#4E4246", "design_code": "VOLUMEN_RUSO", "shape": "D", "pattern": "VOLUMEN", "tags": ["volumen"]},
        {"id": "cur-l10", "title": "Lifting Tinte Chocolate", "hex": "#3B2820", "accent_hex": "#6E4D3E", "design_code": "LIFTING", "shape": "B", "pattern": "CLASICA", "tags": ["lifting", "cafe"]},
        {"id": "cur-l11", "title": "Anime Look Definido", "hex": "#141213", "accent_hex": "#484042", "design_code": "HIBRIDA", "shape": "CC", "pattern": "WET", "tags": ["wet", "hibridas"]},
        {"id": "cur-l12", "title": "Volumen Ligero Toque Berenjena", "hex": "#3B1F38", "accent_hex": "#6B3D66", "design_code": "VOLUMEN_RUSO", "shape": "C", "pattern": "VOLUMEN", "tags": ["volumen", "hibridas"]},
    ],
    "HAIR_STUDIO": [
        {"id": "cur-h1", "title": "Balayage Miel Dorado", "hex": "#C89B5B", "accent_hex": "#EAD1A7", "design_code": "BALAYAGE", "shape": "MEDIO", "pattern": "BALAYAGE", "tags": ["balayage", "rubio"]},
        {"id": "cur-h2", "title": "Babylights Rubio Perla", "hex": "#D8C7AE", "accent_hex": "#F1E8D8", "design_code": "BABYLIGHTS", "shape": "LARGO", "pattern": "BABYLIGHTS", "tags": ["rubio", "perla"]},
        {"id": "cur-h3", "title": "Castaño Avellana Gloss", "hex": "#7A5238", "accent_hex": "#B58969", "design_code": "GLOSS", "shape": "MEDIO", "pattern": "BABYLIGHTS", "tags": ["avellana"]},
        {"id": "cur-h4", "title": "Cobrizo Terracota Vogue", "hex": "#B55233", "accent_hex": "#DF825F", "design_code": "COLOR_GLOBAL", "shape": "LARGO", "pattern": "OMBRE", "tags": ["cobrizo"]},
        {"id": "cur-h5", "title": "Chocolate Espresso Brillo", "hex": "#3F261A", "accent_hex": "#6E4A36", "design_code": "GLOSS", "shape": "MEDIO", "pattern": "GLOSS", "tags": ["chocolate"]},
        {"id": "cur-h6", "title": "Caramelo Toffee Melt", "hex": "#A96E42", "accent_hex": "#D9A477", "design_code": "BALAYAGE", "shape": "LARGO", "pattern": "BALAYAGE", "tags": ["balayage", "avellana"]},
        {"id": "cur-h7", "title": "Negro Azabache Espejo", "hex": "#161416", "accent_hex": "#3F3F46", "design_code": "GLOSS", "shape": "CORTO", "pattern": "GLOSS", "tags": ["negro"]},
        {"id": "cur-h8", "title": "Rubio Champagne Frío", "hex": "#DDD0BC", "accent_hex": "#F5EFE6", "design_code": "MATIZACION", "shape": "MEDIO", "pattern": "BABYLIGHTS", "tags": ["rubio", "perla"]},
        {"id": "cur-h9", "title": "Ginger Miel Luminoso", "hex": "#CE7E49", "accent_hex": "#EBA87A", "design_code": "COLOR_GLOBAL", "shape": "MEDIO", "pattern": "BALAYAGE", "tags": ["cobrizo", "rubio"]},
        {"id": "cur-h10", "title": "Rojo Borgoña Velvet", "hex": "#7A1F2B", "accent_hex": "#B23A4A", "design_code": "COLOR_GLOBAL", "shape": "LARGO", "pattern": "OMBRE", "tags": ["cobrizo", "chocolate"]},
        {"id": "cur-h11", "title": "Moreno Iluminado Canela", "hex": "#4A2E20", "accent_hex": "#A67C52", "design_code": "BALAYAGE", "shape": "LARGO", "pattern": "BALAYAGE", "tags": ["chocolate", "avellana"]},
        {"id": "cur-h12", "title": "Platino Ice Bob Gloss", "hex": "#E6DFD3", "accent_hex": "#FFFFFF", "design_code": "MATIZACION", "shape": "CORTO", "pattern": "GLOSS", "tags": ["rubio", "perla"]},
    ],
    "BARBER_STUDIO": [
        {"id": "cur-bar1", "title": "Mid Fade + Barba Perfilada", "hex": "#231F20", "accent_hex": "#665E5A", "design_code": "MID_FADE", "shape": "MID_FADE", "pattern": "MID_FADE", "tags": ["mid fade", "barba"]},
        {"id": "cur-bar2", "title": "Low Taper Limpio", "hex": "#2F2A28", "accent_hex": "#78716C", "design_code": "LOW_TAPER", "shape": "LOW_TAPER", "pattern": "LOW_TAPER", "tags": ["taper"]},
        {"id": "cur-bar3", "title": "High Skin Fade Textura", "hex": "#1C1917", "accent_hex": "#57534E", "design_code": "HIGH_FADE", "shape": "HIGH_FADE", "pattern": "HIGH_FADE", "tags": ["high fade"]},
        {"id": "cur-bar4", "title": "Crop Francés + Fade", "hex": "#292524", "accent_hex": "#6E6560", "design_code": "CROP_FRANCES", "shape": "CROP_FRANCES", "pattern": "MID_FADE", "tags": ["crop", "mid fade"]},
        {"id": "cur-bar5", "title": "Modern Mullet + Taper", "hex": "#241F1E", "accent_hex": "#6B625D", "design_code": "MULLET", "shape": "MULLET", "pattern": "MULLET", "tags": ["mullet", "taper"]},
        {"id": "cur-bar6", "title": "Buzz Cut + Barba Fade", "hex": "#2C2725", "accent_hex": "#736B66", "design_code": "BUZZ_CUT", "shape": "BUZZ_CUT", "pattern": "HIGH_FADE", "tags": ["buzz", "barba"]},
        {"id": "cur-bar7", "title": "Ejecutivo Clásico a Tijera", "hex": "#3B2B23", "accent_hex": "#7A6254", "design_code": "TIJERA", "shape": "TIJERA", "pattern": "LOW_TAPER", "tags": ["taper"]},
        {"id": "cur-bar8", "title": "Curly Top + Mid Fade", "hex": "#1E1A18", "accent_hex": "#5C534E", "design_code": "MID_FADE", "shape": "MID_FADE", "pattern": "MID_FADE", "tags": ["mid fade", "barba"]},
        {"id": "cur-bar9", "title": "Barba Completa + Ritual Boxed", "hex": "#1B1817", "accent_hex": "#4D4542", "design_code": "LOW_TAPER", "shape": "LOW_TAPER", "pattern": "LOW_TAPER", "tags": ["barba", "taper"]},
        {"id": "cur-bar10", "title": "Degradado Platinado Ice", "hex": "#D8DCE3", "accent_hex": "#94A3B8", "design_code": "HIGH_FADE", "shape": "HIGH_FADE", "pattern": "HIGH_FADE", "tags": ["high fade", "crop"]},
        {"id": "cur-bar11", "title": "Burst Fade + Crop Textura", "hex": "#262120", "accent_hex": "#665C58", "design_code": "CROP_FRANCES", "shape": "CROP_FRANCES", "pattern": "MULLET", "tags": ["crop", "mullet"]},
        {"id": "cur-bar12", "title": "Clean Razor Sin Barba", "hex": "#201D1C", "accent_hex": "#625A56", "design_code": "MID_FADE", "shape": "MID_FADE", "pattern": "MID_SIN", "tags": ["mid fade"]},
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


def search_designs_for_vertical(vertical_code: str, query: str = "", zone: str = "") -> Dict[str, Any]:
    v_raw = (vertical_code or "NAIL_STUDIO").upper()
    v_key = "NAIL_STUDIO_PIES" if (v_raw == "NAIL_STUDIO" and zone.upper() == "PIES") or v_raw == "NAIL_STUDIO_PIES" else v_raw
    meta = VERTICAL_SEARCH_META.get(v_key, VERTICAL_SEARCH_META["NAIL_STUDIO"])
    q_clean = query.strip()

    ai_store = _load_ai_designs_store()
    ai_generated = list(ai_store.get(v_key, []))

    curated = []
    for item in CURATED_INSPIRATION.get(v_key, CURATED_INSPIRATION["NAIL_STUDIO"]):
        curated.append({
            **item,
            "preview_url": _svg_swatch_card(v_key, item["hex"], item["accent_hex"], item["pattern"]),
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
        "vertical_code": v_key,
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
    zone: str = "",
) -> Dict[str, Any]:
    """Alimenta la librería de diseños usando fal-ai/flux/schnell para crear tendencias nuevas en 1 toque."""
    v_raw = (vertical_code or "NAIL_STUDIO").upper()
    v_upper = "NAIL_STUDIO_PIES" if (v_raw == "NAIL_STUDIO" and zone.upper() == "PIES") or v_raw == "NAIL_STUDIO_PIES" else v_raw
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


def isolate_subject_to_studio_backdrop(image_base64: str, zone_hint: str = "hand") -> Dict[str, Any]:
    """Aísla el sujeto real (mano, pie o rostro) eliminando EXIF y montándolo sobre fondo blanco estudio #FAFAFA."""
    from src.ai_engine.privacy.exif_stripper import ImagePrivacySanitizer, ImageRetentionTier

    raw_str = (image_base64 or "").split(",")[-1].strip()
    if not raw_str:
        raise ValidationError(detail="Falta imagen para aislar fondo.")
    try:
        raw_bytes = base64.b64decode(raw_str, validate=False)
    except Exception:
        raise ValidationError(detail="Formato de imagen inválido.")
    if len(raw_bytes) > 6 * 1024 * 1024:
        raise ValidationError(detail="Imagen excede el máximo de 6 MB.")

    sanitized = ImagePrivacySanitizer.ingest_and_sanitize(
        raw_bytes=raw_bytes,
        retention_tier=ImageRetentionTier.TRYON_EPHEMERAL,
    )
    clean_bytes = sanitized.clean_bytes
    fal_key = os.environ.get("FAL_KEY", "").strip()

    if fal_key and Image is not None:
        try:
            in_uri = "data:image/jpeg;base64," + base64.b64encode(clean_bytes).decode("ascii")
            model_variant = "Portrait" if zone_hint == "face" else "General Use (Light)"
            payload = {
                "image_url": in_uri,
                "model": model_variant,
                "operating_resolution": "1024x1024",
                "output_format": "png",
                "refine_foreground": True,
            }
            req = urllib.request.Request(
                "https://fal.run/fal-ai/birefnet/v2",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Key {fal_key}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=22.0) as resp:
                res_data = json.loads(resp.read().decode("utf-8"))
            out_url = str((res_data.get("image") or {}).get("url") or "").strip()
            if out_url:
                if out_url.startswith("data:image/"):
                    cut_bytes = base64.b64decode(out_url.split(",")[-1])
                else:
                    dl_req = urllib.request.Request(out_url, headers={"User-Agent": "BeautyIntelligence/3.2"})
                    with urllib.request.urlopen(dl_req, timeout=15.0) as r:
                        cut_bytes = r.read(6 * 1024 * 1024)

                with Image.open(io.BytesIO(cut_bytes)) as cut_im:
                    rgba = cut_im.convert("RGBA")
                    bbox = rgba.getbbox()
                    if bbox:
                        x0, y0, x1, y1 = bbox
                        bw = max(1, x1 - x0)
                        bh = max(1, y1 - y0)
                        pad_x = int(bw * 0.14)
                        pad_y = int(bh * 0.14)
                        rgba = rgba.crop((
                            max(0, x0 - pad_x),
                            max(0, y0 - pad_y),
                            min(rgba.width, x1 + pad_x),
                            min(rgba.height, y1 + pad_y),
                        ))
                    bg = Image.new("RGB", rgba.size, (250, 250, 250))
                    bg.paste(rgba, mask=rgba.split()[3])
                    buf = io.BytesIO()
                    bg.save(buf, format="JPEG", quality=92)
                    return {
                        "isolated": True,
                        "provider": "fal-birefnet-v2",
                        "backdrop_hex": "#FAFAFA",
                        "clean_data_url": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii"),
                    }
        except Exception:
            pass

    # Fallback local determinístico: recorte limpio + viñeta editorial suave hacia #FAFAFA en bordes
    if Image is not None:
        with Image.open(io.BytesIO(clean_bytes)) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            bg = Image.new("RGB", (w, h), (250, 250, 250))
            mask = Image.new("L", (w, h), 0)
            draw = ImageDraw.Draw(mask)
            pad_x = max(8, int(w * 0.08))
            pad_y = max(8, int(h * 0.08))
            draw.ellipse((pad_x, pad_y, w - pad_x, h - pad_y), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(radius=max(10, min(w, h) // 16)))
            out_im = Image.composite(rgb, bg, mask)
            buf = io.BytesIO()
            out_im.save(buf, format="JPEG", quality=90)
            clean_bytes = buf.getvalue()

    return {
        "isolated": False,
        "provider": "studio-feather-fallback",
        "backdrop_hex": "#FAFAFA",
        "clean_data_url": "data:image/jpeg;base64," + base64.b64encode(clean_bytes).decode("ascii"),
    }
