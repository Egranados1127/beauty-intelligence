/**
 * Tokens de Diseño W3C OKLCH de 3 Capas y Validador de Contraste WCAG 2.2 AA (Brand Kit).
 * Fuente Única de Verdad: SPEC.md (REQ-12, TASK-36, DEC-FE-01).
 * Invariantes: Contraste mínimo 4.5:1 para texto normal y 3.0:1 para componentes de UI/texto grande.
 */

export interface OklchColor {
  l: number; // Lightness [0..1]
  c: number; // Chroma [0..0.4]
  h: number; // Hue [0..360]
}

export function formatOklch(color: OklchColor): string {
  return `oklch(${color.l.toFixed(3)} ${color.c.toFixed(3)} ${color.h.toFixed(1)})`;
}

/**
 * Aproximación matemática rápida de Luminancia Relativa sRGB desde OKLCH Lightness.
 */
export function oklchLightnessToRelativeLuminance(lightness: number): number {
  // L_oklch se relaciona de forma monotónica cúbica con la luminancia relativa CIE Y
  return Math.pow(Math.max(0, Math.min(1, lightness)), 3);
}

/**
 * Calcula la relación de contraste WCAG (L1 + 0.05) / (L2 + 0.05).
 */
export function calculateWcagContrastRatio(l1: number, l2: number): number {
  const y1 = oklchLightnessToRelativeLuminance(l1);
  const y2 = oklchLightnessToRelativeLuminance(l2);
  const brighter = Math.max(y1, y2);
  const darker = Math.min(y1, y2);
  return (brighter + 0.05) / (darker + 0.05);
}

/**
 * Validador y autocorrector de contraste para el Brand Kit del salón.
 */
export function ensureWcag22AaContrast(
  foreground: OklchColor,
  background: OklchColor,
  isLargeTextOrUi: boolean = false
): OklchColor {
  const minRatio = isLargeTextOrUi ? 3.0 : 4.5;
  let ratio = calculateWcagContrastRatio(foreground.l, background.l);

  if (ratio >= minRatio) {
    return foreground;
  }

  // Ajuste automático de luminosidad: si el fondo es claro, oscurecemos el frente; si es oscuro, lo aclaramos
  const isLightBg = background.l >= 0.6;
  let adjustedL = foreground.l;

  for (let i = 0; i < 20; i++) {
    adjustedL = isLightBg ? adjustedL - 0.05 : adjustedL + 0.05;
    adjustedL = Math.max(0.05, Math.min(0.98, adjustedL));
    if (calculateWcagContrastRatio(adjustedL, background.l) >= minRatio) {
      break;
    }
  }

  return { ...foreground, l: adjustedL };
}

/**
 * Tokens de Marca por Defecto para Beauty Intelligence (Capa Semántica).
 */
export const DEFAULT_BRAND_KIT = {
  name: "Beauty Intelligence Classic",
  background: { l: 0.985, c: 0.005, h: 80.0 }, // Blanco cálido marfil
  surface: { l: 0.960, c: 0.010, h: 80.0 },
  textPrimary: { l: 0.180, c: 0.020, h: 50.0 }, // Café obsidiana profundo (Ratio > 10:1)
  primaryAccent: { l: 0.450, c: 0.160, h: 15.0 }, // Borgoña / Berry elegante
  success: { l: 0.520, c: 0.130, h: 145.0 },
  warning: { l: 0.600, c: 0.150, h: 75.0 },
  error: { l: 0.500, c: 0.200, h: 25.0 },
};
