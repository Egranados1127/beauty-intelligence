"""Catálogo Profesional Multi-Vertical del Estudio Visual Interactivo.
Fuente Única de Verdad: CONTRATOS/verticals/*.v1.json y D07_Experiencia_Usuario_UX.md.
Estructura cada vertical con sus propios ejes reales:
- Morfología / Forma / Corte / Largo
- Gama rica de colores / pigmentos por familia (30 tonos en Uñas, 8 en Cejas, 20 en Cabello, etc.)
- Diseños / Técnicas / Acabados con impacto real en duración (+min) y precio (+$ COP)
"""
from __future__ import annotations

from typing import Any, Dict


STUDIO_CATALOG: Dict[str, Dict[str, Any]] = {
    "NAIL_STUDIO": {
        "vertical_code": "NAIL_STUDIO",
        "display_name": "Uñas & Nail Art",
        "accent_hex": "#A63A4E",
        "flow_mode": "visual_studio",
        "camera_hint": "Coloca tu mano extendida con buena luz y alinea tus uñas en la guía.",
        "zones": [
            {"code": "MANOS", "label": "Manos (Manicure)"},
            {"code": "PIES", "label": "Pies (Pedicure)"},
        ],
        "foot_shapes": [
            {"code": "CUADRADA", "label": "Cuadrada Recta", "extra_min": 0, "extra_cop": 0},
            {"code": "NATURAL", "label": "Natural Suave", "extra_min": 0, "extra_cop": 0},
            {"code": "ALMENDRA", "label": "Ovalada Limpia", "extra_min": 5, "extra_cop": 5000},
        ],
        "foot_lengths": [
            {"code": "CORTO", "label": "Al Ras Limpio", "scale": 0.85, "extra_min": 0, "extra_cop": 0},
            {"code": "MEDIO", "label": "Corto Pulido", "scale": 1.0, "extra_min": 5, "extra_cop": 5000},
            {"code": "LARGO", "label": "Semi-Largo Spa", "scale": 1.15, "extra_min": 10, "extra_cop": 10000},
        ],
        "foot_designs": [
            {"code": "LISO_GLOSS", "label": "Liso Gloss", "art_complexity": "LISO", "finish": "gloss", "extra_min": 0, "extra_cop": 0},
            {"code": "FRANCES_CLASICO", "label": "Francés Pies", "art_complexity": "FRANCES", "finish": "gloss", "extra_min": 10, "extra_cop": 10000},
            {"code": "MICRO_FRANCES", "label": "Micro-Francés", "art_complexity": "FRANCES", "finish": "gloss", "extra_min": 10, "extra_cop": 10000},
            {"code": "GLAZED_PERLA", "label": "Glazed Perla", "art_complexity": "NAIL_ART_BASICO", "finish": "pearl", "extra_min": 10, "extra_cop": 10000},
            {"code": "BABY_BOOMER", "label": "Baby Boomer", "art_complexity": "NAIL_ART_BASICO", "finish": "gloss", "extra_min": 15, "extra_cop": 12000},
            {"code": "DETALLE_ORO", "label": "Piedra / Oro", "art_complexity": "NAIL_ART_AVANZADO", "finish": "foil", "extra_min": 15, "extra_cop": 15000, "complex": True},
        ],
        "shapes": [
            {"code": "NATURAL", "label": "Natural", "extra_min": 0, "extra_cop": 0},
            {"code": "CUADRADA", "label": "Cuadrada", "extra_min": 0, "extra_cop": 0},
            {"code": "ALMENDRA", "label": "Almendra", "extra_min": 5, "extra_cop": 0},
            {"code": "COFFIN", "label": "Coffin", "extra_min": 10, "extra_cop": 5000},
            {"code": "STILETTO", "label": "Stiletto", "extra_min": 15, "extra_cop": 10000},
        ],
        "lengths": [
            {"code": "CORTO", "label": "Corto #1", "scale": 0.85, "extra_min": 0, "extra_cop": 0},
            {"code": "MEDIO", "label": "Medio #2-3", "scale": 1.0, "extra_min": 10, "extra_cop": 8000},
            {"code": "LARGO", "label": "Largo #4-5", "scale": 1.22, "extra_min": 20, "extra_cop": 18000, "complex": True},
            {"code": "XL", "label": "Extra Largo", "scale": 1.42, "extra_min": 30, "extra_cop": 28000, "complex": True},
        ],
        "systems": [
            {"code": "SEMIPERMANENTE", "label": "Semipermanente"},
            {"code": "ACRILICO", "label": "Acrílico"},
            {"code": "POLYGEL", "label": "Polygel"},
            {"code": "PRESS_ON", "label": "Press-On"},
            {"code": "TRADICIONAL", "label": "Tradicional"},
        ],
        "designs": [
            {"code": "LISO_GLOSS", "label": "Liso Gloss", "art_complexity": "LISO", "finish": "gloss", "extra_min": 0, "extra_cop": 0},
            {"code": "LISO_MATE", "label": "Liso Mate", "art_complexity": "LISO", "finish": "matte", "extra_min": 5, "extra_cop": 5000},
            {"code": "GLAZED_PERLA", "label": "Glazed Perla", "art_complexity": "NAIL_ART_BASICO", "finish": "pearl", "extra_min": 10, "extra_cop": 10000},
            {"code": "MICRO_FRANCES", "label": "Micro-Francés", "art_complexity": "FRANCES", "finish": "gloss", "extra_min": 10, "extra_cop": 10000},
            {"code": "FRANCES_CLASICO", "label": "Francés Clásico", "art_complexity": "FRANCES", "finish": "gloss", "extra_min": 15, "extra_cop": 12000},
            {"code": "BABY_BOOMER", "label": "Baby Boomer", "art_complexity": "NAIL_ART_BASICO", "finish": "gloss", "extra_min": 15, "extra_cop": 15000},
            {"code": "CAT_EYE", "label": "Cat-Eye", "art_complexity": "NAIL_ART_BASICO", "finish": "cateye", "extra_min": 15, "extra_cop": 15000},
            {"code": "AURA_OMBRE", "label": "Aura / Ombré", "art_complexity": "NAIL_ART_AVANZADO", "finish": "gloss", "extra_min": 20, "extra_cop": 20000, "complex": True},
            {"code": "DETALLE_ORO", "label": "Hoja de Oro", "art_complexity": "NAIL_ART_AVANZADO", "finish": "foil", "extra_min": 20, "extra_cop": 22000, "complex": True},
            {"code": "MINIMAL_ART", "label": "Minimalista", "art_complexity": "NAIL_ART_BASICO", "finish": "gloss", "extra_min": 15, "extra_cop": 15000},
        ],
        "color_families": [
            {
                "id": "nudes",
                "label": "Nudes & Milky",
                "colors": [
                    {"id": "n-milky", "name": "Milky Cloud", "hex": "#F7F1EB", "accent_hex": "#FFFFFF", "undertone": "TODOS"},
                    {"id": "n-porcelana", "name": "Rosa Porcelana", "hex": "#F2D8DC", "accent_hex": "#FFF5F7", "undertone": "FRIO"},
                    {"id": "n-champagne", "name": "Champagne Nude", "hex": "#E3C9B7", "accent_hex": "#F7E9DF", "undertone": "CALIDO"},
                    {"id": "n-almendra", "name": "Almendra Suave", "hex": "#D5B19A", "accent_hex": "#ECD5C6", "undertone": "CALIDO"},
                    {"id": "n-cacao", "name": "Capuchino Seda", "hex": "#B58A73", "accent_hex": "#D7B6A4", "undertone": "NEUTRO"},
                    {"id": "n-ballet", "name": "Ballet Slipper", "hex": "#EED2D8", "accent_hex": "#FFF2F5", "undertone": "TODOS"},
                ],
            },
            {
                "id": "rojos",
                "label": "Rojos & Vinos",
                "colors": [
                    {"id": "r-clasico", "name": "Rojo Clásico", "hex": "#C81D25", "accent_hex": "#F25C66", "undertone": "TODOS"},
                    {"id": "r-carmesi", "name": "Carmesí Imperial", "hex": "#9E1B32", "accent_hex": "#D6455E", "undertone": "FRIO"},
                    {"id": "r-vino", "name": "Vino Borgoña", "hex": "#6E1423", "accent_hex": "#A63446", "undertone": "CALIDO"},
                    {"id": "r-cereza", "name": "Cereza Espresso", "hex": "#4D0F1C", "accent_hex": "#8A2438", "undertone": "NEUTRO"},
                    {"id": "r-coral", "name": "Coral Verano", "hex": "#E65F5C", "accent_hex": "#FF9B98", "undertone": "CALIDO"},
                    {"id": "r-fucsia", "name": "Fucsia Berry", "hex": "#B8296B", "accent_hex": "#E86DA4", "undertone": "FRIO"},
                ],
            },
            {
                "id": "pasteles",
                "label": "Pasteles & Glazed",
                "colors": [
                    {"id": "p-cuarzo", "name": "Cuarzo Rosado", "hex": "#E8AFC0", "accent_hex": "#FCE8EE", "undertone": "FRIO"},
                    {"id": "p-lavanda", "name": "Lavanda Perla", "hex": "#C9B6E4", "accent_hex": "#EFE7FA", "undertone": "FRIO"},
                    {"id": "p-cielo", "name": "Azul Bruma", "hex": "#A7C7E7", "accent_hex": "#E4F1FC", "undertone": "FRIO"},
                    {"id": "p-menta", "name": "Menta Pistacho", "hex": "#B8D8BA", "accent_hex": "#E8F5E9", "undertone": "NEUTRO"},
                    {"id": "p-durazno", "name": "Durazno Glow", "hex": "#F4C2A6", "accent_hex": "#FFE8DB", "undertone": "CALIDO"},
                    {"id": "p-mantequilla", "name": "Vainilla Suave", "hex": "#F3E2A9", "accent_hex": "#FFF8DE", "undertone": "CALIDO"},
                ],
            },
            {
                "id": "tierra",
                "label": "Tierra & Verdes",
                "colors": [
                    {"id": "t-terracota", "name": "Terracota Caldas", "hex": "#B55D43", "accent_hex": "#DE967E", "undertone": "CALIDO"},
                    {"id": "t-canela", "name": "Canela Tostada", "hex": "#9C5B3E", "accent_hex": "#CC8E70", "undertone": "CALIDO"},
                    {"id": "t-chocolate", "name": "Chocolate Amargo", "hex": "#4A2E20", "accent_hex": "#7D5540", "undertone": "TODOS"},
                    {"id": "t-oliva", "name": "Verde Oliva", "hex": "#6B7B54", "accent_hex": "#9EAE85", "undertone": "CALIDO"},
                    {"id": "t-esmeralda", "name": "Esmeralda Profundo", "hex": "#1B5E4A", "accent_hex": "#4C9A82", "undertone": "FRIO"},
                    {"id": "t-salvia", "name": "Salvia Botánica", "hex": "#8FA998", "accent_hex": "#C4D8CB", "undertone": "NEUTRO"},
                ],
            },
            {
                "id": "oscuros",
                "label": "Oscuros & Chrome",
                "colors": [
                    {"id": "o-obsidiana", "name": "Negro Obsidiana", "hex": "#1C1917", "accent_hex": "#57534E", "undertone": "TODOS"},
                    {"id": "o-noche", "name": "Azul Medianoche", "hex": "#1B2A4A", "accent_hex": "#4E6899", "undertone": "FRIO"},
                    {"id": "o-ciruela", "name": "Ciruela Nocturna", "hex": "#4B1E46", "accent_hex": "#8A4D82", "undertone": "FRIO"},
                    {"id": "o-oro", "name": "Oro Champán", "hex": "#CFA66A", "accent_hex": "#F7E2B8", "undertone": "CALIDO"},
                    {"id": "o-plata", "name": "Plata Espejo", "hex": "#C4C9CE", "accent_hex": "#F1F5F9", "undertone": "FRIO"},
                    {"id": "o-bronce", "name": "Bronce Cobrizo", "hex": "#A66347", "accent_hex": "#E0A489", "undertone": "CALIDO"},
                ],
            },
        ],
    },
    "BROW_STUDIO": {
        "vertical_code": "BROW_STUDIO",
        "display_name": "Cejas & Visagismo",
        "accent_hex": "#7C5238",
        "flow_mode": "visual_studio",
        "camera_hint": "Mira de frente sin gafas, con el rostro bien iluminado y la frente despejada.",
        "arches": [
            {"code": "NATURAL", "label": "Natural", "desc": "Sigue tu hueso natural"},
            {"code": "SUAVE", "label": "Arco Suave", "desc": "Elevación delicada"},
            {"code": "ARQUEADA", "label": "Arqueada", "desc": "Mirada estilizada"},
            {"code": "RECTA", "label": "Recta Koreana", "desc": "Efecto juvenil y fresco"},
        ],
        "techniques": [
            {"code": "DEPILACION_HILO", "label": "Hilo Orgánico", "extra_min": 0, "extra_cop": 0},
            {"code": "CERA", "label": "Cera Suave", "extra_min": 0, "extra_cop": 0},
            {"code": "HENNA", "label": "Henna Ombré", "extra_min": 10, "extra_cop": 10000},
            {"code": "LAMINADO", "label": "Laminado Pluma", "extra_min": 20, "extra_cop": 25000},
            {"code": "HIBRIDO", "label": "Laminado + Henna", "extra_min": 25, "extra_cop": 35000},
        ],
        "pigments": [
            {"id": "b-rubio-cenizo", "name": "Rubio Cenizo", "hex": "#8F7A66", "undertone": "FRIO"},
            {"id": "b-rubio-dorado", "name": "Rubio Dorado", "hex": "#9A7B56", "undertone": "CALIDO"},
            {"id": "b-castano-claro", "name": "Castaño Claro", "hex": "#7B5E48", "undertone": "CALIDO"},
            {"id": "b-castano-frio", "name": "Castaño Medio Frío", "hex": "#5C493E", "undertone": "FRIO"},
            {"id": "b-castano-calido", "name": "Castaño Cálido", "hex": "#664632", "undertone": "CALIDO"},
            {"id": "b-chocolate", "name": "Chocolate Intenso", "hex": "#4D3326", "undertone": "TODOS"},
            {"id": "b-espresso", "name": "Espresso Profundo", "hex": "#36251E", "undertone": "TODOS"},
            {"id": "b-negro-suave", "name": "Negro Suave", "hex": "#231D1B", "undertone": "FRIO"},
        ],
    },
    "LASH_STUDIO": {
        "vertical_code": "LASH_STUDIO",
        "display_name": "Pestañas & Mirada",
        "accent_hex": "#5B3B6B",
        "flow_mode": "visual_studio",
        "camera_hint": "Acerca suavemente el rostro mirando al frente sin rímel para probar el mapa de pestañas.",
        "curls": [
            {"code": "J", "label": "Curva J", "angle": 25, "desc": "Muy natural"},
            {"code": "B", "label": "Curva B", "angle": 35, "desc": "Suave diaria"},
            {"code": "C", "label": "Curva C", "angle": 48, "desc": "Efecto rizador"},
            {"code": "CC", "label": "Curva CC", "angle": 58, "desc": "Elevación media"},
            {"code": "D", "label": "Curva D", "angle": 70, "desc": "Efecto dramático"},
            {"code": "L", "label": "Curva L", "angle": 78, "desc": "Alargamiento Foxy"},
        ],
        "effects": [
            {"code": "LIFTING", "label": "Lifting + Tinte", "density": 0.45, "extra_min": 0, "extra_cop": 0},
            {"code": "CLASICA", "label": "Clásica 1:1", "density": 0.6, "extra_min": 15, "extra_cop": 25000},
            {"code": "HIBRIDA", "label": "Híbrida / Wet", "density": 0.8, "extra_min": 25, "extra_cop": 40000},
            {"code": "VOLUMEN_RUSO", "label": "Volumen Ruso", "density": 1.0, "extra_min": 35, "extra_cop": 55000},
            {"code": "CAT_EYE", "label": "Cat-Eye / Foxy", "density": 0.85, "extra_min": 25, "extra_cop": 45000},
        ],
        "lengths": [
            {"code": "8-11", "label": "8–11 mm (Natural)"},
            {"code": "9-12", "label": "9–12 mm (Medio)"},
            {"code": "10-13", "label": "10–13 mm (Largo)"},
            {"code": "11-14", "label": "11–14 mm (Intenso)"},
        ],
        "tones": [
            {"id": "l-carbon", "name": "Negro Carbón", "hex": "#141213"},
            {"id": "l-natural", "name": "Negro Natural", "hex": "#2A2527"},
            {"id": "l-espresso", "name": "Café Espresso", "hex": "#4A3327"},
            {"id": "l-berenjena", "name": "Toque Berenjena", "hex": "#3B1F38"},
        ],
        "care_checklist": [
            "Llegar sin rímel, delineador ni aceites en los ojos.",
            "Evitar lentes de contacto durante la aplicación.",
            "No mojar las pestañas durante las primeras 24 horas.",
        ],
    },
    "HAIR_STUDIO": {
        "vertical_code": "HAIR_STUDIO",
        "display_name": "Cabello & Color",
        "accent_hex": "#6E2E4D",
        "flow_mode": "visual_studio",
        "camera_hint": "Toma una foto con luz natural donde se vea bien el largo y color actual de tu cabello.",
        "lengths": [
            {"code": "CORTO", "label": "Corto / Bob", "extra_min": 0, "extra_cop": 0},
            {"code": "MEDIO", "label": "Medio / Hombros", "extra_min": 15, "extra_cop": 20000},
            {"code": "LARGO", "label": "Largo / Espalda", "extra_min": 30, "extra_cop": 45000},
            {"code": "EXTRA_LARGO", "label": "Extra Largo", "extra_min": 45, "extra_cop": 70000, "complex": True},
        ],
        "densities": [
            {"code": "BAJA", "label": "Baja / Fino"},
            {"code": "MEDIA", "label": "Media"},
            {"code": "ALTA", "label": "Alta / Abundante"},
        ],
        "techniques": [
            {"code": "GLOSS", "label": "Baño de Gloss", "mode": "global", "apply_min": 25, "gap_min": 20, "wash_min": 15},
            {"code": "COLOR_GLOBAL", "label": "Color Global", "mode": "global", "apply_min": 35, "gap_min": 35, "wash_min": 20},
            {"code": "BALAYAGE", "label": "Balayage", "mode": "balayage", "apply_min": 55, "gap_min": 50, "wash_min": 30, "complex": True},
            {"code": "BABYLIGHTS", "label": "Babylights", "mode": "highlights", "apply_min": 60, "gap_min": 45, "wash_min": 30, "complex": True},
            {"code": "MATIZACION", "label": "Matización Fría", "mode": "global", "apply_min": 20, "gap_min": 20, "wash_min": 20},
        ],
        "tone_families": [
            {
                "id": "oscuros",
                "label": "Negros & Castaños",
                "tones": [
                    {"id": "h-1", "name": "1.0 Negro Azabache", "level": 1, "hex": "#1B1918"},
                    {"id": "h-3", "name": "3.0 Castaño Oscuro", "level": 3, "hex": "#33251E"},
                    {"id": "h-4", "name": "4.0 Castaño Medio", "level": 4, "hex": "#4A3426"},
                    {"id": "h-5", "name": "5.1 Castaño Cenizo", "level": 5, "hex": "#5C493C"},
                    {"id": "h-53", "name": "5.3 Castaño Dorado", "level": 5, "hex": "#6B4C32"},
                ],
            },
            {
                "id": "chocolates",
                "label": "Chocolates & Avellana",
                "tones": [
                    {"id": "h-57", "name": "5.7 Chocolate Puro", "level": 5, "hex": "#543222"},
                    {"id": "h-67", "name": "6.7 Avellana Seda", "level": 6, "hex": "#754E35"},
                    {"id": "h-635", "name": "6.35 Caramelo", "level": 6, "hex": "#8B5A34"},
                    {"id": "h-77", "name": "7.7 Mocha Luminoso", "level": 7, "hex": "#936A4B"},
                    {"id": "h-732", "name": "7.32 Bronce Suave", "level": 7, "hex": "#A67C52"},
                ],
            },
            {
                "id": "cobrizos",
                "label": "Cobrizos & Rojizos",
                "tones": [
                    {"id": "h-64", "name": "6.4 Cobrizo Otoño", "level": 6, "hex": "#994628"},
                    {"id": "h-74", "name": "7.4 Cobre Dorado", "level": 7, "hex": "#BA5C32"},
                    {"id": "h-66", "name": "6.6 Rojo Borgoña", "level": 6, "hex": "#7A1F2B"},
                    {"id": "h-55", "name": "5.5 Caoba Intenso", "level": 5, "hex": "#612529"},
                    {"id": "h-843", "name": "8.43 Ginger Miel", "level": 8, "hex": "#CE7E49"},
                ],
            },
            {
                "id": "rubios",
                "label": "Rubios Miel & Perla",
                "tones": [
                    {"id": "h-73", "name": "7.3 Rubio Miel", "level": 7, "hex": "#B58A4D"},
                    {"id": "h-81", "name": "8.1 Rubio Cenizo", "level": 8, "hex": "#B8A68E"},
                    {"id": "h-83", "name": "8.3 Rubio Dorado", "level": 8, "hex": "#CCA25E"},
                    {"id": "h-92", "name": "9.2 Rubio Perla", "level": 9, "hex": "#DDD0BC"},
                    {"id": "h-101", "name": "10.1 Platino Frío", "level": 10, "hex": "#E6DFD3"},
                ],
            },
        ],
        "color_families": [
            {
                "id": "oscuros",
                "label": "Negros & Castaños",
                "colors": [
                    {"id": "h-1", "name": "1.0 Negro Azabache", "level": 1, "hex": "#1B1918"},
                    {"id": "h-3", "name": "3.0 Castaño Oscuro", "level": 3, "hex": "#33251E"},
                    {"id": "h-4", "name": "4.0 Castaño Medio", "level": 4, "hex": "#4A3426"},
                    {"id": "h-5", "name": "5.1 Castaño Cenizo", "level": 5, "hex": "#5C493C"},
                    {"id": "h-53", "name": "5.3 Castaño Dorado", "level": 5, "hex": "#6B4C32"},
                ],
            },
            {
                "id": "chocolates",
                "label": "Chocolates & Avellana",
                "colors": [
                    {"id": "h-57", "name": "5.7 Chocolate Puro", "level": 5, "hex": "#543222"},
                    {"id": "h-67", "name": "6.7 Avellana Seda", "level": 6, "hex": "#754E35"},
                    {"id": "h-635", "name": "6.35 Caramelo", "level": 6, "hex": "#8B5A34"},
                    {"id": "h-77", "name": "7.7 Mocha Luminoso", "level": 7, "hex": "#936A4B"},
                    {"id": "h-732", "name": "7.32 Bronce Suave", "level": 7, "hex": "#A67C52"},
                ],
            },
            {
                "id": "cobrizos",
                "label": "Cobrizos & Rojizos",
                "colors": [
                    {"id": "h-64", "name": "6.4 Cobrizo Otoño", "level": 6, "hex": "#994628"},
                    {"id": "h-74", "name": "7.4 Cobre Dorado", "level": 7, "hex": "#BA5C32"},
                    {"id": "h-66", "name": "6.6 Rojo Borgoña", "level": 6, "hex": "#7A1F2B"},
                    {"id": "h-55", "name": "5.5 Caoba Intenso", "level": 5, "hex": "#612529"},
                    {"id": "h-843", "name": "8.43 Ginger Miel", "level": 8, "hex": "#CE7E49"},
                ],
            },
            {
                "id": "rubios",
                "label": "Rubios Miel & Perla",
                "colors": [
                    {"id": "h-73", "name": "7.3 Rubio Miel", "level": 7, "hex": "#B58A4D"},
                    {"id": "h-81", "name": "8.1 Rubio Cenizo", "level": 8, "hex": "#B8A68E"},
                    {"id": "h-83", "name": "8.3 Rubio Dorado", "level": 8, "hex": "#CCA25E"},
                    {"id": "h-92", "name": "9.2 Rubio Perla", "level": 9, "hex": "#DDD0BC"},
                    {"id": "h-101", "name": "10.1 Platino Frío", "level": 10, "hex": "#E6DFD3"},
                ],
            },
        ],
    },
    "BARBER_STUDIO": {
        "vertical_code": "BARBER_STUDIO",
        "display_name": "Barbería & Estilo",
        "accent_hex": "#2F3542",
        "flow_mode": "visual_studio",
        "camera_hint": "Mira de frente o ligeramente de lado con buena luz para probar corte y barba con IA.",
        "cuts": [
            {"code": "MID_FADE", "label": "Mid Fade", "desc": "Degradado medio limpio y moderno"},
            {"code": "LOW_TAPER", "label": "Low Taper", "desc": "Sien y nuca limpias natural"},
            {"code": "HIGH_FADE", "label": "High Skin Fade", "desc": "Contraste marcado al ras"},
            {"code": "CROP_FRANCES", "label": "Crop Textura", "desc": "Flequillo corto con textura"},
            {"code": "MULLET", "label": "Modern Mullet", "desc": "Taper lateral y nuca definida"},
            {"code": "BUZZ_CUT", "label": "Buzz Cut", "desc": "Rapado uniforme + cerquillo"},
            {"code": "TIJERA", "label": "Clásico Tijera", "desc": "Caída natural de salón"},
        ],
        "cut_styles": [
            {"code": "MID_FADE", "label": "Mid Fade", "desc": "Degradado medio limpio y moderno"},
            {"code": "LOW_TAPER", "label": "Low Taper", "desc": "Sien y nuca limpias natural"},
            {"code": "HIGH_FADE", "label": "High Skin Fade", "desc": "Contraste marcado al ras"},
            {"code": "CROP_FRANCES", "label": "Crop Textura", "desc": "Flequillo corto con textura"},
            {"code": "MULLET", "label": "Modern Mullet", "desc": "Taper lateral y nuca definida"},
            {"code": "BUZZ_CUT", "label": "Buzz Cut", "desc": "Rapado uniforme + cerquillo"},
            {"code": "TIJERA", "label": "Clásico Tijera", "desc": "Caída natural de salón"},
        ],
        "beards": [
            {"code": "SIN_CAMBIO", "label": "Solo Corte"},
            {"code": "PERFILADA_FADE", "label": "Barba Fade"},
            {"code": "BARBA_COMPLETA", "label": "Barba Completa"},
            {"code": "CANDADO", "label": "Estilo Candado"},
            {"code": "AFEITADO_LIMPIO", "label": "Afeitado Limpio"},
        ],
        "tones": [
            {"id": "bar-natural", "name": "Negro Natural", "hex": "#181617"},
            {"id": "bar-castano-osc", "name": "Castaño Oscuro", "hex": "#3B2B23"},
            {"id": "bar-castano-med", "name": "Castaño Medio", "hex": "#664938"},
            {"id": "bar-cenizo", "name": "Rubio Cenizo", "hex": "#9D8873"},
            {"id": "bar-platino", "name": "Platinado Ice", "hex": "#D8DCE3"},
        ],
        "addons": [
            {"code": "beard_ritual", "label": "Perfilado y Ritual de Barba", "extra_min": 15, "extra_cop": 15000},
            {"code": "hot_towel", "label": "Toalla Caliente Aromática", "extra_min": 10, "extra_cop": 10000},
        ],
    },
    "SKIN_STUDIO": {
        "vertical_code": "SKIN_STUDIO",
        "display_name": "Cuidado Facial (Cosmético)",
        "accent_hex": "#2E6F5E",
        "flow_mode": "cosmetic_safe_intake",
        "disclaimer": "Uso exclusivamente cosmético no invasivo (CIIU 9602 / Ley 711). No ingreses diagnósticos médicos, enfermedades ni medicamentos.",
        "skin_types": [
            {"code": "NORMAL", "label": "Normal"},
            {"code": "SECA", "label": "Seca"},
            {"code": "MIXTA", "label": "Mixta"},
            {"code": "GRASA", "label": "Grasa"},
            {"code": "SENSIBLE", "label": "Sensible"},
        ],
        "protocols": [
            {"code": "LIMPIEZA_COSMETICA", "label": "Limpieza Cosmética", "desc": "Higiene profunda suave y extracción no invasiva"},
            {"code": "HIDRATACION_PROFUNDA", "label": "Hidratación Glow", "desc": "Luminosidad y nutrición superficial"},
            {"code": "VAPOR_OZONO_SUAVE", "label": "Vapor Suave & Calma", "desc": "Relajación facial y confort cutáneo"},
            {"code": "DRENAJE_COSMETICO", "label": "Masaje & Drenaje", "desc": "Masaje facial relajante y descongestivo"},
        ],
        "comfort_preferences": [
            "Sin fragancias fuertes",
            "Temperatura tibia suave",
            "Masaje relajante en cuello y hombros",
            "Sin extracciones intensas",
        ],
    },
}


def get_studio_catalog_for_verticals(active_verticals: list[str]) -> Dict[str, Any]:
    active_set = {v.upper() for v in active_verticals}
    return {k: v for k, v in STUDIO_CATALOG.items() if k in active_set}
