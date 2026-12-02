import React from 'react';

export function NailShapeGlyph({ shape, color = '#8B2635' }: { shape: string; color?: string }) {
  const paths: Record<string, string> = {
    ALMENDRA: 'M14 48 L14 24 C14 11, 20 5, 22 5 C24 5, 30 11, 30 24 L30 48 Q22 52 14 48 Z',
    CUADRADA: 'M13 48 L13 9 Q13 6 16 6 L28 6 Q31 6 31 9 L31 48 Q22 52 13 48 Z',
    COFFIN: 'M13 48 L15 8 L29 8 L31 48 Q22 52 13 48 Z',
    STILETTO: 'M13 48 L14 28 L22 4 L30 28 L31 48 Q22 52 13 48 Z',
    NATURAL: 'M14 48 L14 20 C14 12, 30 12, 30 20 L30 48 Q22 52 14 48 Z',
  };
  const d = paths[shape] || paths.ALMENDRA;
  return (
    <svg viewBox="0 0 44 56" className="w-8 h-10">
      <path d={d} fill={color} opacity="0.2" stroke={color} strokeWidth="1.8" />
      <path d="M18 14 C18 11, 22 10, 22 10" stroke="#fff" strokeWidth="1.5" strokeLinecap="round" fill="none" opacity="0.85" />
    </svg>
  );
}

export function BrowArchGlyph({ arch, color = '#5A3E30' }: { arch: string; color?: string }) {
  const shapes: Record<string, string> = {
    NATURAL: 'M6 20 Q28 8 54 15 Q30 12 6 22 Z',
    SUAVE: 'M6 21 Q27 6 54 17 Q28 11 6 23 Z',
    DEFINIDO: 'M6 22 L31 6 L54 18 L31 11 Z',
    RECTO: 'M6 17 Q30 14 54 16 Q30 18 6 19 Z',
  };
  return (
    <svg viewBox="0 0 60 28" className="w-12 h-6">
      <path d={shapes[arch] || shapes.SUAVE} fill={color} />
    </svg>
  );
}

export function LashCurlGlyph({ curl }: { curl: string }) {
  const curves: Record<string, string> = {
    J: 'M10 22 Q24 22 36 16',
    B: 'M10 22 Q25 20 35 12',
    C: 'M10 22 Q26 18 33 7',
    CC: 'M10 22 Q27 16 30 5',
    D: 'M10 22 Q27 13 26 4',
    L: 'M10 22 L20 22 L32 6',
  };
  return (
    <svg viewBox="0 0 44 28" className="w-10 h-7">
      <line x1="6" y1="22" x2="18" y2="22" stroke="#C8A27A" strokeWidth="2.5" strokeLinecap="round" />
      <path d={curves[curl] || curves.C} fill="none" stroke="#1E1918" strokeWidth="2.2" strokeLinecap="round" />
      <path d="M12 22 Q22 18 28 10" fill="none" stroke="#1E1918" strokeWidth="1.2" opacity="0.4" strokeLinecap="round" />
    </svg>
  );
}

export function BarberCutGlyph({ cut }: { cut: string }) {
  const shadeY: Record<string, number> = {
    LOW_FADE: 28,
    MID_FADE: 22,
    HIGH_FADE: 15,
    TAPER_FADE: 31,
    CLASICO: 33,
  };
  const y = shadeY[cut] ?? 22;
  return (
    <svg viewBox="0 0 44 46" className="w-8 h-9">
      <path d="M12 12 C12 6, 32 6, 32 12 L33 34 C33 39, 11 39, 11 34 Z" fill="#F2E4D9" stroke="#C8A27A" strokeWidth="1.3" />
      <path d={`M11 13 C11 5, 33 5, 33 13 L33 ${y} L11 ${y} Z`} fill="#2B2624" />
    </svg>
  );
}
