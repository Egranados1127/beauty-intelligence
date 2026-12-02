"""Motor de Colorimetría CIE L*a*b*, Distancia Delta E 00 (CIEDE2000) y QA ArcFace.
Fuente Única de Verdad: SPEC.md (REQ-10, TASK-30, ADR-09, D02).
Invariante: Delta E 00 <= 3.0 en Nail Studio y <= 4.5 en Hair Color. ArcFace >= 0.65 preservación facial.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class LabColor:
    L: float  # Luminosidad (0 a 100)
    a: float  # Verde (-) a Rojo (+) (-128 a +127)
    b: float  # Azul (-) a Amarillo (+) (-128 a +127)


class ColorimetryEngine:
    """Conversión colorimétrica y cálculo determinístico de tolerancia perceptual Delta E 00."""

    @staticmethod
    def hex_to_rgb(hex_code: str) -> Tuple[int, int, int]:
        clean = hex_code.lstrip("#").strip()
        if len(clean) != 6:
            raise ValueError(f"Código HEX inválido: {hex_code}")
        r = int(clean[0:2], 16)
        g = int(clean[2:4], 16)
        b = int(clean[4:6], 16)
        return r, g, b

    @classmethod
    def rgb_to_lab(cls, r: int, g: int, b: int) -> LabColor:
        """Convierte sRGB (0-255) a CIE L*a*b* (Iluminante D65, 2° observador estándar)."""
        # 1. Normalización sRGB y corrección gamma inversa
        def pivot_rgb(c: float) -> float:
            c = c / 255.0
            return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92

        r_lin = pivot_rgb(r)
        g_lin = pivot_rgb(g)
        b_lin = pivot_rgb(b)

        # 2. Matriz de transformación sRGB a XYZ (D65)
        X = r_lin * 0.4124564 + g_lin * 0.3575761 + b_lin * 0.1804375
        Y = r_lin * 0.2126729 + g_lin * 0.7151522 + b_lin * 0.0721750
        Z = r_lin * 0.0193339 + g_lin * 0.1191920 + b_lin * 0.9503041

        # 3. Normalizar por punto blanco D65
        X_n = 0.95047
        Y_n = 1.00000
        Z_n = 1.08883

        x_r = X / X_n
        y_r = Y / Y_n
        z_r = Z / Z_n

        def pivot_xyz(t: float) -> float:
            return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0)

        fx = pivot_xyz(x_r)
        fy = pivot_xyz(y_r)
        fz = pivot_xyz(z_r)

        L = max(0.0, (116.0 * fy) - 16.0)
        a_val = 500.0 * (fx - fy)
        b_val = 200.0 * (fy - fz)

        return LabColor(round(L, 2), round(a_val, 2), round(b_val, 2))

    @classmethod
    def delta_e_00(cls, c1: LabColor, c2: LabColor) -> float:
        """Cálculo exacto del estándar industrial CIEDE2000 (Delta E 00).
        Considera factores de compensación por luminosidad, croma, tono y rotación elíptica en tonos azules.
        """
        kL = 1.0
        kC = 1.0
        kH = 1.0

        L1, a1, b1 = c1.L, c1.a, c1.b
        L2, a2, b2 = c2.L, c2.a, c2.b

        C1 = math.sqrt(a1 ** 2 + b1 ** 2)
        C2 = math.sqrt(a2 ** 2 + b2 ** 2)
        C_bar = (C1 + C2) / 2.0

        G = 0.5 * (1.0 - math.sqrt((C_bar ** 7) / (C_bar ** 7 + 25.0 ** 7)))

        a1_prime = (1.0 + G) * a1
        a2_prime = (1.0 + G) * a2

        C1_prime = math.sqrt(a1_prime ** 2 + b1 ** 2)
        C2_prime = math.sqrt(a2_prime ** 2 + b2 ** 2)

        def calc_h_prime(a_p: float, b_p: float) -> float:
            if a_p == 0 and b_p == 0:
                return 0.0
            deg = math.degrees(math.atan2(b_p, a_p))
            return deg if deg >= 0 else deg + 360.0

        h1_prime = calc_h_prime(a1_prime, b1)
        h2_prime = calc_h_prime(a2_prime, b2)

        delta_L_prime = L2 - L1
        delta_C_prime = C2_prime - C1_prime

        if C1_prime * C2_prime == 0:
            delta_h_prime = 0.0
        elif abs(h2_prime - h1_prime) <= 180.0:
            delta_h_prime = h2_prime - h1_prime
        elif h2_prime - h1_prime > 180.0:
            delta_h_prime = (h2_prime - h1_prime) - 360.0
        else:
            delta_h_prime = (h2_prime - h1_prime) + 360.0

        delta_H_prime = 2.0 * math.sqrt(C1_prime * C2_prime) * math.sin(math.radians(delta_h_prime / 2.0))

        L_bar_prime = (L1 + L2) / 2.0
        C_bar_prime = (C1_prime + C2_prime) / 2.0

        if C1_prime * C2_prime == 0:
            h_bar_prime = h1_prime + h2_prime
        elif abs(h1_prime - h2_prime) <= 180.0:
            h_bar_prime = (h1_prime + h2_prime) / 2.0
        elif h1_prime + h2_prime < 360.0:
            h_bar_prime = (h1_prime + h2_prime + 360.0) / 2.0
        else:
            h_bar_prime = (h1_prime + h2_prime - 360.0) / 2.0

        T = (
            1.0
            - 0.17 * math.cos(math.radians(h_bar_prime - 30.0))
            + 0.24 * math.cos(math.radians(2.0 * h_bar_prime))
            + 0.32 * math.cos(math.radians(3.0 * h_bar_prime + 6.0))
            - 0.20 * math.cos(math.radians(4.0 * h_bar_prime - 63.0))
        )

        S_L = 1.0 + ((0.015 * ((L_bar_prime - 50.0) ** 2)) / math.sqrt(20.0 + (L_bar_prime - 50.0) ** 2))
        S_C = 1.0 + 0.045 * C_bar_prime
        S_H = 1.0 + 0.015 * C_bar_prime * T

        delta_theta = 30.0 * math.exp(-(((h_bar_prime - 275.0) / 25.0) ** 2))
        R_C = 2.0 * math.sqrt((C_bar_prime ** 7) / (C_bar_prime ** 7 + 25.0 ** 7))
        R_T = -math.sin(math.radians(2.0 * delta_theta)) * R_C

        delta_E = math.sqrt(
            (delta_L_prime / (kL * S_L)) ** 2
            + (delta_C_prime / (kC * S_C)) ** 2
            + (delta_H_prime / (kH * S_H)) ** 2
            + R_T * (delta_C_prime / (kC * S_C)) * (delta_H_prime / (kH * S_H))
        )
        return round(delta_E, 3)

    @classmethod
    def validate_calibration(cls, target_hex: str, generated_hex: str, vertical_code: str) -> bool:
        """Valida si el resultado de inferencia cumple el umbral perceptual del catálogo oficial."""
        r1, g1, b1 = cls.hex_to_rgb(target_hex)
        r2, g2, b2 = cls.hex_to_rgb(generated_hex)

        lab1 = cls.rgb_to_lab(r1, g1, b1)
        lab2 = cls.rgb_to_lab(r2, g2, b2)
        de00 = cls.delta_e_00(lab1, lab2)

        # Umbrales según vertical
        if vertical_code == "NAIL_STUDIO":
            return de00 <= 3.0  # Esmalte físico exacto
        if vertical_code == "HAIR_STUDIO":
            return de00 <= 4.5  # Colorimetría capilar
        return de00 <= 5.0
