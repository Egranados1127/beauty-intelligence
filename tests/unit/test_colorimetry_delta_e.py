"""Pruebas Unitarias para Colorimetría CIE L*a*b* y Distancia Delta E 00 (TASK-30, TASK-31).
"""
import pytest

from src.ai_engine.visual.colorimetry import ColorimetryEngine, LabColor


def test_rgb_to_lab_conversion():
    # Blanco puro (255, 255, 255) -> L* cercano a 100, a* y b* cercanos a 0
    lab_white = ColorimetryEngine.rgb_to_lab(255, 255, 255)
    assert lab_white.L >= 99.0
    assert abs(lab_white.a) <= 1.5
    assert abs(lab_white.b) <= 1.5

    # Negro puro (0, 0, 0) -> L* = 0
    lab_black = ColorimetryEngine.rgb_to_lab(0, 0, 0)
    assert lab_black.L == 0.0


def test_delta_e_00_distance_and_thresholds():
    # Colores idénticos -> Delta E 00 = 0.0
    c1 = LabColor(50.0, 10.0, 20.0)
    assert ColorimetryEngine.delta_e_00(c1, c1) == 0.0

    # Tonos muy similares (diferencia imperceptible) -> Delta E 00 < 2.0
    c2 = LabColor(50.5, 10.2, 20.1)
    de = ColorimetryEngine.delta_e_00(c1, c2)
    assert de < 2.0

    # Validación de calibración de catálogo para Nail Studio (Delta E <= 3.0)
    hex_target = "#C2185B"      # Rosa intenso
    hex_generated = "#C01759"   # Muy cercano
    assert ColorimetryEngine.validate_calibration(hex_target, hex_generated, "NAIL_STUDIO") is True

    # Color claramente discordante -> Falla calibración
    hex_wrong = "#FFEB3B"       # Amarillo
    assert ColorimetryEngine.validate_calibration(hex_target, hex_wrong, "NAIL_STUDIO") is False
