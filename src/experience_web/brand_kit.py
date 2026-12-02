"""Tokens de Diseño W3C OKLCH y Validador de Contraste WCAG 2.2 AA (Brand Kit).
Fuente Única de Verdad: SPEC.md (REQ-12, TASK-36, DEC-FE-01).
"""
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class OklchColor:
    l: float
    c: float
    h: float


def oklch_lightness_to_relative_luminance(lightness: float) -> float:
    return max(0.0, min(1.0, lightness)) ** 3


def calculate_wcag_contrast_ratio(l1: float, l2: float) -> float:
    y1 = oklch_lightness_to_relative_luminance(l1)
    y2 = oklch_lightness_to_relative_luminance(l2)
    brighter = max(y1, y2)
    darker = min(y1, y2)
    return (brighter + 0.05) / (darker + 0.05)


def ensure_wcag22_aa_contrast(
    foreground: Dict[str, float],
    background: Dict[str, float],
    is_large_text_or_ui: bool = False,
) -> Dict[str, float]:
    min_ratio = 3.0 if is_large_text_or_ui else 4.5
    ratio = calculate_wcag_contrast_ratio(foreground["l"], background["l"])
    if ratio >= min_ratio:
        return foreground

    is_light_bg = background["l"] >= 0.6
    adjusted_l = foreground["l"]
    for _ in range(20):
        adjusted_l = adjusted_l - 0.05 if is_light_bg else adjusted_l + 0.05
        adjusted_l = max(0.05, min(0.98, adjusted_l))
        if calculate_wcag_contrast_ratio(adjusted_l, background["l"]) >= min_ratio:
            break

    return {"l": round(adjusted_l, 3), "c": foreground["c"], "h": foreground["h"]}


DEFAULT_BRAND_KIT = {
    "name": "Beauty Intelligence Classic",
    "background": {"l": 0.985, "c": 0.005, "h": 80.0},
    "surface": {"l": 0.960, "c": 0.010, "h": 80.0},
    "textPrimary": {"l": 0.180, "c": 0.020, "h": 50.0},
    "primaryAccent": {"l": 0.450, "c": 0.160, "h": 15.0},
}
