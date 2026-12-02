"""Registro Declarativo de Widgets por Vertical (TASK-38).
"""
from typing import Dict, Any, List

VERTICAL_WIDGET_CONFIGS: Dict[str, Dict[str, Any]] = {
    "NAIL_STUDIO": {
        "title": "Personalización de Uñas y Nail Art",
        "fields": [
            {"id": "nail_shape", "label": "Forma", "type": "chips", "required": True},
            {"id": "nail_length", "label": "Largo", "type": "select", "required": True},
            {"id": "nail_art_tier", "label": "Nivel de Arte", "type": "select", "required": True},
        ],
    },
    "BROW_STUDIO": {
        "title": "Diseño y Visagismo de Cejas",
        "fields": [
            {"id": "brow_technique", "label": "Técnica Deseada", "type": "chips", "required": True},
        ],
    },
    "LASH_STUDIO": {
        "title": "Extensiones y Lifting de Pestañas",
        "fields": [
            {"id": "lash_volume", "label": "Volumen", "type": "chips", "required": True},
            {"id": "lash_curvature", "label": "Curvatura", "type": "select", "required": True},
        ],
    },
    "HAIR_STUDIO": {
        "title": "Colorimetría y Estilismo Capilar",
        "fields": [
            {"id": "hair_length", "label": "Largo", "type": "select", "required": True},
        ],
    },
    "BARBER_STUDIO": {
        "title": "Corte y Cuidado de Barba",
        "fields": [
            {"id": "fade_type", "label": "Tipo de Fade", "type": "chips", "required": True},
        ],
    },
    "SKIN_STUDIO": {
        "title": "Valoración Facial Cosmetológica (No Médica)",
        "fields": [
            {"id": "skin_type", "label": "Tipo de Piel", "type": "select", "required": True},
            {"id": "contraindications", "label": "Contraindicaciones", "type": "checkbox_group", "required": False},
        ],
    },
}
