import type { DesignBrief } from './types';
import type { AllDesignParams } from './visionEngine';

interface BriefInput {
  activeVertical: string;
  catalog: any;
  nail: { shape: string; length: string; system: string; design: string; familyId: string; colorId: string };
  brow: { arch: string; technique: string; pigmentId: string; showGoldenRatio: boolean };
  lash: { curl: string; effect: string; length: string; toneId: string; careAck: boolean };
  hair: { technique: string; familyId: string; colorId: string; currentLevel: number };
  barber: { cutStyle: string; beardRitual: boolean; hotTowel: boolean };
  skin: { skinType: string; protocol: string; nonMedicalAck: boolean };
  customColorHex?: string | null;
  accentColorHex?: string | null;
  nailSizeScale?: number;
  inspirationTitle?: string | null;
  textureImg?: HTMLCanvasElement | null;
}

export function computeDesignAndVisualParams(input: BriefInput): {
  brief: DesignBrief;
  visualParams: AllDesignParams;
  selectedColorName: string;
} {
  const { activeVertical, catalog } = input;
  const cat = catalog?.[activeVertical] || null;

  let extraMin = 0;
  let extraCop = 0;
  let complex = false;
  let name = 'Look personalizado';
  let hex = '#8B2635';
  let chips: string[] = [];
  let morphology: Record<string, unknown> = {};
  let selectedColorName = 'Vino Borgoña';

  // Defaults visuales
  let nailColorHex = '#8B2635';
  let nailAccentHex = '#FFFFFF';
  let browColorHex = '#5B4031';
  let browColorName = 'Castaño Medio';
  let lashToneHex = '#181414';
  let hairToneHex = '#C89B5B';
  let hairToneName = 'Miel Dorado';

  if (activeVertical === 'NAIL_STUDIO' && cat) {
    const sh = cat.shapes?.find((x: any) => x.code === input.nail.shape) || cat.shapes?.[0];
    const ln = cat.lengths?.find((x: any) => x.code === input.nail.length) || cat.lengths?.[0];
    const sys = cat.systems?.find((x: any) => x.code === input.nail.system) || cat.systems?.[0];
    const des = cat.designs?.find((x: any) => x.code === input.nail.design) || cat.designs?.[0];
    const allColors = (cat.color_families || []).flatMap((f: any) => f.colors || []);
    const col = allColors.find((c: any) => c.id === input.nail.colorId) || allColors[0] || { hex: '#8B2635', name: 'Vino' };

    extraMin = (sh?.extra_min || 0) + (ln?.extra_min || 0) + (des?.extra_min || 0);
    extraCop = (sh?.extra_cop || 0) + (ln?.extra_cop || 0) + (des?.extra_cop || 0);
    complex = Boolean(ln?.complex || des?.complex);
    nailColorHex = input.customColorHex || col.hex;
    nailAccentHex = input.accentColorHex || col.accent_hex || '#FFFFFF';
    hex = nailColorHex;
    selectedColorName = input.inspirationTitle || (input.customColorHex ? 'Tono de referencia' : col.name);
    name = input.inspirationTitle ? `${input.inspirationTitle}` : `${des?.label || 'Clásico'} · ${selectedColorName}`;
    chips = [sh?.label, ln?.label, sys?.label, des?.label, col.name].filter(Boolean);
    morphology = {
      nail_shape: sh?.code,
      nail_length: ln?.code,
      polish_system: sys?.code,
      design_code: des?.code,
    };
  } else if (activeVertical === 'BROW_STUDIO' && cat) {
    const ar = cat.arches?.find((x: any) => x.code === input.brow.arch) || cat.arches?.[0];
    const tc = cat.techniques?.find((x: any) => x.code === input.brow.technique) || cat.techniques?.[0];
    const pg = cat.pigments?.find((x: any) => x.id === input.brow.pigmentId) || cat.pigments?.[0] || { hex: '#5B4031', name: 'Castaño' };
    extraMin = tc?.extra_min || 0;
    extraCop = tc?.extra_cop || 0;
    hex = pg.hex;
    browColorHex = pg.hex;
    browColorName = pg.name;
    selectedColorName = pg.name;
    name = `${tc?.label || 'Henna'} · ${ar?.label || 'Suave'}`;
    chips = [ar?.label, tc?.label, pg.name].filter(Boolean);
    morphology = { brow_arch: ar?.code, technique: tc?.code, pigment: pg.name };
  } else if (activeVertical === 'LASH_STUDIO' && cat) {
    const cu = cat.curls?.find((x: any) => x.code === input.lash.curl) || cat.curls?.[0];
    const ef = cat.effects?.find((x: any) => x.code === input.lash.effect) || cat.effects?.[0];
    const tn = cat.tones?.find((x: any) => x.id === input.lash.toneId) || cat.tones?.[0] || { hex: '#181414', name: 'Negro Carbón' };
    extraMin = ef?.extra_min || 0;
    extraCop = ef?.extra_cop || 0;
    hex = tn.hex;
    lashToneHex = tn.hex;
    selectedColorName = tn.name;
    name = `${ef?.label || 'Híbrida'} · Curva ${cu?.code || 'C'}`;
    chips = [ef?.label, cu?.label, `${input.lash.length} mm`, tn.name].filter(Boolean);
    morphology = { curl_type: cu?.code, effect_style: ef?.code, length_mm: input.lash.length };
  } else if (activeVertical === 'HAIR_STUDIO' && cat) {
    const tc = cat.techniques?.find((x: any) => x.code === input.hair.technique) || cat.techniques?.[0];
    const allTones = (cat.tone_families || []).flatMap((f: any) => f.tones || []);
    const tn = allTones.find((t: any) => t.id === input.hair.colorId) || allTones[0] || { hex: '#C89B5B', name: 'Miel Dorado' };
    extraMin = tc?.extra_min || 0;
    extraCop = tc?.extra_cop || 0;
    complex = Boolean(tc?.complex);
    hex = tn.hex;
    hairToneHex = tn.hex;
    hairToneName = tn.name;
    selectedColorName = tn.name;
    name = `${tc?.label || 'Balayage'} · ${tn.name}`;
    chips = [tc?.label, tn.name, `Base #${input.hair.currentLevel}`].filter(Boolean);
    morphology = { technique: tc?.code, tone: tn.name, current_level: input.hair.currentLevel };
  } else if (activeVertical === 'BARBER_STUDIO' && cat) {
    const cu = cat.cuts?.find((x: any) => x.code === input.barber.cutStyle) || cat.cuts?.[0];
    const addons = [];
    if (input.barber.beardRitual) {
      extraMin += 15;
      extraCop += 15000;
      addons.push('Barba + Perfilado');
    }
    if (input.barber.hotTowel) {
      extraMin += 10;
      extraCop += 10000;
      addons.push('Toalla Caliente');
    }
    name = cu?.label || 'Mid Fade';
    hex = '#292524';
    selectedColorName = name;
    chips = [cu?.label, ...addons].filter(Boolean);
    morphology = { cut_style: cu?.code, beard_ritual: input.barber.beardRitual };
  } else if (activeVertical === 'SKIN_STUDIO' && cat) {
    const st = cat.skin_types?.find((x: any) => x.code === input.skin.skinType) || cat.skin_types?.[0];
    const pr = cat.protocols?.find((x: any) => x.code === input.skin.protocol) || cat.protocols?.[0];
    name = pr?.label || 'Limpieza Cosmética';
    hex = '#E7D8C9';
    selectedColorName = st?.label || 'Piel Mixta';
    chips = [pr?.label, `Piel ${st?.label || ''}`].filter(Boolean);
    morphology = { skin_type: st?.code, protocol: pr?.code };
  }

  return {
    brief: {
      vertical_code: activeVertical as any,
      name,
      hex,
      extra_minutes: extraMin,
      extra_price_cop: extraCop,
      complex,
      chips,
      morphology,
    },
    visualParams: {
      nail: {
        shape: input.nail.shape,
        length: input.nail.length,
        system: input.nail.system,
        design: input.nail.design,
        colorHex: nailColorHex,
        accentHex: nailAccentHex,
        colorName: selectedColorName,
        sizeScale: input.nailSizeScale ?? 1.0,
        textureImg: input.textureImg || null,
      },
      brow: {
        arch: input.brow.arch,
        technique: input.brow.technique,
        pigmentHex: browColorHex,
        pigmentName: browColorName,
        showGoldenRatio: input.brow.showGoldenRatio,
      },
      lash: {
        curl: input.lash.curl,
        effect: input.lash.effect,
        lengthMm: input.lash.length,
        toneHex: lashToneHex,
      },
      hair: {
        technique: input.hair.technique,
        toneHex: hairToneHex,
        toneName: hairToneName,
        currentLevel: input.hair.currentLevel,
      },
    },
    selectedColorName,
  };
}
