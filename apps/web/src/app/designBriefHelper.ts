import type { DesignBrief } from './types';
import type { AllDesignParams } from './visionEngine';

interface BriefInput {
  activeVertical: string;
  catalog: any;
  nail: { zone?: 'MANOS' | 'PIES'; shape: string; length: string; system: string; design: string; familyId: string; colorId: string };
  brow: { arch: string; technique: string; pigmentId: string; showGoldenRatio: boolean };
  lash: { curl: string; effect: string; length: string; toneId: string; careAck: boolean };
  hair: { technique: string; length?: string; familyId: string; colorId: string; currentLevel: number };
  barber: { cutStyle: string; beardStyle?: string; beardRitual: boolean; hotTowel: boolean; toneId?: string };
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
    const isFoot = input.nail.zone === 'PIES';
    const shapePool = isFoot && cat.foot_shapes ? cat.foot_shapes : cat.shapes;
    const lenPool = isFoot && cat.foot_lengths ? cat.foot_lengths : cat.lengths;
    const desPool = isFoot && cat.foot_designs ? cat.foot_designs : cat.designs;
    const sh = shapePool?.find((x: any) => x.code === input.nail.shape) || shapePool?.[0];
    const ln = lenPool?.find((x: any) => x.code === input.nail.length) || lenPool?.[0];
    const sys = cat.systems?.find((x: any) => x.code === input.nail.system) || cat.systems?.[0];
    const des = desPool?.find((x: any) => x.code === input.nail.design) || desPool?.[0];
    const allColors = (cat.color_families || []).flatMap((f: any) => f.colors || []);
    const col = allColors.find((c: any) => c.id === input.nail.colorId) || allColors[0] || { hex: '#8B2635', name: 'Vino' };

    extraMin = (sh?.extra_min || 0) + (ln?.extra_min || 0) + (des?.extra_min || 0);
    extraCop = (sh?.extra_cop || 0) + (ln?.extra_cop || 0) + (des?.extra_cop || 0);
    complex = Boolean(ln?.complex || des?.complex);
    nailColorHex = input.customColorHex || col.hex;
    nailAccentHex = input.accentColorHex || col.accent_hex || '#FFFFFF';
    hex = nailColorHex;
    selectedColorName = input.inspirationTitle || (input.customColorHex ? 'Tono de referencia' : col.name);
    const zoneTag = isFoot ? 'Pies (Pedicure)' : 'Manos (Manicure)';
    name = input.inspirationTitle ? `${input.inspirationTitle}` : `${des?.label || 'Clásico'} · ${selectedColorName}`;
    chips = [zoneTag, sh?.label, ln?.label, des?.label, col.name].filter(Boolean);
    morphology = {
      nail_zone: isFoot ? 'PIES' : 'MANOS',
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
    hex = input.customColorHex || pg.hex;
    browColorHex = hex;
    browColorName = input.inspirationTitle || (input.customColorHex ? 'Tono elegido' : pg.name);
    selectedColorName = browColorName;
    name = input.inspirationTitle || `${tc?.label || 'Henna'} · ${ar?.label || 'Suave'}`;
    chips = [ar?.label, tc?.label, browColorName].filter(Boolean);
    morphology = { brow_arch: ar?.code, technique: tc?.code, pigment: browColorName };
  } else if (activeVertical === 'LASH_STUDIO' && cat) {
    const cu = cat.curls?.find((x: any) => x.code === input.lash.curl) || cat.curls?.[0];
    const ef = cat.effects?.find((x: any) => x.code === input.lash.effect) || cat.effects?.[0];
    const tn = cat.tones?.find((x: any) => x.id === input.lash.toneId) || cat.tones?.[0] || { hex: '#181414', name: 'Negro Carbón' };
    extraMin = ef?.extra_min || 0;
    extraCop = ef?.extra_cop || 0;
    hex = input.customColorHex || tn.hex;
    lashToneHex = hex;
    selectedColorName = input.inspirationTitle || tn.name;
    name = input.inspirationTitle || `${ef?.label || 'Híbrida'} · Curva ${cu?.code || 'C'}`;
    chips = [ef?.label, cu?.label, `${input.lash.length} mm`, tn.name].filter(Boolean);
    morphology = { curl_type: cu?.code, effect_style: ef?.code, length_mm: input.lash.length };
  } else if (activeVertical === 'HAIR_STUDIO' && cat) {
    const tc = cat.techniques?.find((x: any) => x.code === input.hair.technique) || cat.techniques?.[0];
    const ln = cat.lengths?.find((x: any) => x.code === input.hair.length) || cat.lengths?.[1];
    const fams = cat.tone_families || cat.color_families || [];
    const allTones = fams.flatMap((f: any) => f.tones || f.colors || []);
    const tn = allTones.find((t: any) => t.id === input.hair.colorId) || allTones[0] || { hex: '#C89B5B', name: 'Miel Dorado' };
    extraMin = (tc?.extra_min || 0) + (ln?.extra_min || 0);
    extraCop = (tc?.extra_cop || 0) + (ln?.extra_cop || 0);
    complex = Boolean(tc?.complex || ln?.complex);
    hex = input.customColorHex || tn.hex;
    hairToneHex = hex;
    hairToneName = input.inspirationTitle || tn.name;
    selectedColorName = hairToneName;
    name = input.inspirationTitle || `${tc?.label || 'Balayage'} · ${tn.name}`;
    chips = [tc?.label, ln?.label, tn.name].filter(Boolean);
    morphology = { technique: tc?.code, length: ln?.code, tone: hairToneName, current_level: input.hair.currentLevel };
  } else if (activeVertical === 'BARBER_STUDIO' && cat) {
    const cutsList = cat.cuts || cat.cut_styles || [];
    const cu = cutsList.find((x: any) => x.code === input.barber.cutStyle) || cutsList[0];
    const bd = cat.beards?.find((x: any) => x.code === input.barber.beardStyle) || cat.beards?.[1];
    const tn = cat.tones?.find((x: any) => x.id === input.barber.toneId) || cat.tones?.[0] || { hex: '#231F20', name: 'Negro Natural' };
    const addons = [];
    if (input.barber.beardRitual || (bd && bd.code !== 'SIN_CAMBIO')) {
      extraMin += 15;
      extraCop += 15000;
      addons.push(bd?.label || 'Barba + Perfilado');
    }
    if (input.barber.hotTowel) {
      extraMin += 10;
      extraCop += 10000;
      addons.push('Toalla Caliente');
    }
    hex = input.customColorHex || tn.hex;
    selectedColorName = tn.name;
    name = input.inspirationTitle || (cu ? `${cu.label}${bd && bd.code !== 'SIN_CAMBIO' ? ' · ' + bd.label : ''}` : 'Mid Fade');
    chips = [cu?.label, ...addons, tn.name].filter(Boolean);
    morphology = { cut_style: cu?.code, beard_style: bd?.code || 'SIN_CAMBIO', beard_ritual: input.barber.beardRitual };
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
