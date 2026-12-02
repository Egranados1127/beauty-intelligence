import type { DetectedAnchors, NailAnchor, VerticalCode } from './types';

export const CANVAS_W = 720;
export const CANVAS_H = 540;

export interface NailDesignParams {
  shape: string;
  length: string;
  system: string;
  design: string;
  colorHex: string;
  colorName: string;
}

export interface BrowDesignParams {
  arch: string;
  technique: string;
  pigmentHex: string;
  pigmentName: string;
  showGoldenRatio: boolean;
}

export interface LashDesignParams {
  curl: string;
  effect: string;
  lengthMm: string;
  toneHex: string;
}

export interface HairDesignParams {
  technique: string;
  toneHex: string;
  toneName: string;
  currentLevel: number;
}

export interface AllDesignParams {
  nail: NailDesignParams;
  brow: BrowDesignParams;
  lash: LashDesignParams;
  hair: HairDesignParams;
}

function clamp(v: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, v));
}

function hexToRgb(hex: string): [number, number, number] {
  const c = (hex || '#8B2635').replace('#', '');
  if (c.length !== 6) return [139, 38, 53];
  return [parseInt(c.slice(0, 2), 16), parseInt(c.slice(2, 4), 16), parseInt(c.slice(4, 6), 16)];
}

export function rgba(hex: string, a: number): string {
  const [r, g, b] = hexToRgb(hex);
  return `rgba(${r},${g},${b},${a})`;
}

/** Reduce fotos de cámara (12MP+) a <= 960px y limpia metadatos EXIF antes de procesar/subir */
export async function downscaleImageFile(
  file: Blob,
  maxDim = 960
): Promise<{ canvas: HTMLCanvasElement; dataUrl: string }> {
  let bitmap: ImageBitmap | null = null;
  try {
    bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' });
  } catch {
    bitmap = null;
  }

  let srcW: number;
  let srcH: number;
  let drawable: CanvasImageSource;

  if (bitmap) {
    srcW = bitmap.width;
    srcH = bitmap.height;
    drawable = bitmap;
  } else {
    const url = URL.createObjectURL(file);
    const img = await new Promise<HTMLImageElement>((resolve, reject) => {
      const i = new Image();
      i.onload = () => resolve(i);
      i.onerror = reject;
      i.src = url;
    });
    URL.revokeObjectURL(url);
    srcW = img.naturalWidth || img.width;
    srcH = img.naturalHeight || img.height;
    drawable = img;
  }

  const ratio = Math.min(1, maxDim / Math.max(srcW, srcH));
  const dstW = Math.max(1, Math.round(srcW * ratio));
  const dstH = Math.max(1, Math.round(srcH * ratio));
  const canvas = document.createElement('canvas');
  canvas.width = dstW;
  canvas.height = dstH;
  const ctx = canvas.getContext('2d')!;
  ctx.drawImage(drawable, 0, 0, dstW, dstH);
  if (bitmap) bitmap.close();

  const dataUrl = canvas.toDataURL('image/jpeg', 0.86);
  return { canvas, dataUrl };
}

export function defaultAnchorsForVertical(vertical: VerticalCode): DetectedAnchors {
  return {
    source: 'demo',
    globalScale: 1.0,
    nails: [
      { name: 'Pulgar', x: 186, y: 316, scale: 1.08, angle: -0.44 },
      { name: 'Índice', x: 268, y: 176, scale: 0.96, angle: -0.1 },
      { name: 'Medio', x: 356, y: 152, scale: 1.0, angle: 0.0 },
      { name: 'Anular', x: 444, y: 176, scale: 0.94, angle: 0.1 },
      { name: 'Meñique', x: 520, y: 226, scale: 0.78, angle: 0.24 },
    ],
    leftBrow: [
      { x: 222, y: 205 },
      { x: 266, y: 190 },
      { x: 312, y: 202 },
    ],
    rightBrow: [
      { x: 408, y: 202 },
      { x: 454, y: 190 },
      { x: 498, y: 205 },
    ],
    leftEye: {
      cx: 360,
      cy: 294,
      rx: 122,
      ry: 56,
      upperLid: [
        { x: 228, y: 292 },
        { x: 290, y: 254 },
        { x: 362, y: 244 },
        { x: 432, y: 256 },
        { x: 492, y: 292 },
      ],
    },
    rightEye: undefined,
  };
}

/** Proyección exacta tipo object-fit: cover desde coordenadas normalizadas [0..1] a 720x540 */
function projectCoverPoint(nx: number, ny: number, srcW: number, srcH: number): { x: number; y: number } {
  const scale = Math.max(CANVAS_W / srcW, CANVAS_H / srcH);
  const dx = (CANVAS_W - srcW * scale) / 2;
  const dy = (CANVAS_H - srcH * scale) / 2;
  return {
    x: nx * srcW * scale + dx,
    y: ny * srcH * scale + dy,
  };
}

let cachedVisionMod: any = null;
let handLandmarkerInst: any = null;
let faceLandmarkerInst: any = null;

async function getVisionBundle() {
  if (!cachedVisionMod) {
    cachedVisionMod = await import('@mediapipe/tasks-vision');
  }
  return cachedVisionMod;
}

export function releaseVisionModels() {
  try {
    handLandmarkerInst?.close?.();
  } catch {}
  try {
    faceLandmarkerInst?.close?.();
  } catch {}
  handLandmarkerInst = null;
  faceLandmarkerInst = null;
}

/**
 * Ejecuta MediaPipe On-Device ($0) bajo demanda para detectar mano (21 puntos)
 * o rostro (478 puntos) y anclar cada uña/ceja/pestaña exactamente sobre la foto del cliente.
 */
export async function detectLandmarksOnPhoto(
  vertical: VerticalCode,
  photoCanvas: HTMLCanvasElement
): Promise<{ anchors: DetectedAnchors; detected: boolean; methodLabel: string }> {
  const fallback = { ...defaultAnchorsForVertical(vertical), source: 'manual' as const };
  const nav: any = typeof navigator !== 'undefined' ? navigator : {};
  const lowMem = Number(nav.deviceMemory || 4) <= 2.5;
  if (lowMem) {
    return { anchors: fallback, detected: false, methodLabel: 'Ajuste táctil directo (modo ligero)' };
  }

  try {
    const mp = await getVisionBundle();
    const { FilesetResolver, HandLandmarker, FaceLandmarker } = mp;
    const vision = await FilesetResolver.forVisionTasks('/static/mediapipe/wasm');

    if (vertical === 'NAIL_STUDIO') {
      if (!handLandmarkerInst) {
        handLandmarkerInst = await HandLandmarker.createFromOptions(vision, {
          baseOptions: {
            modelAssetPath: '/static/mediapipe/models/hand_landmarker.task',
            delegate: 'GPU',
          },
          runningMode: 'IMAGE',
          numHands: 1,
          minHandDetectionConfidence: 0.45,
        }).catch(() =>
          HandLandmarker.createFromOptions(vision, {
            baseOptions: {
              modelAssetPath: '/static/mediapipe/models/hand_landmarker.task',
              delegate: 'CPU',
            },
            runningMode: 'IMAGE',
            numHands: 1,
            minHandDetectionConfidence: 0.45,
          })
        );
      }
      const res = handLandmarkerInst.detect(photoCanvas);
      const lm = res?.landmarks?.[0];
      if (!lm || lm.length < 21) {
        return { anchors: fallback, detected: false, methodLabel: 'No detectamos mano clara; puedes deslizar los puntos' };
      }

      const w = photoCanvas.width;
      const h = photoCanvas.height;
      const mcp5 = projectCoverPoint(lm[5].x, lm[5].y, w, h);
      const mcp17 = projectCoverPoint(lm[17].x, lm[17].y, w, h);
      const palmWidth = Math.hypot(mcp17.x - mcp5.x, mcp17.y - mcp5.y);

      const pairs: Array<[string, number, number, number]> = [
        ['Pulgar', 3, 4, 1.08],
        ['Índice', 7, 8, 0.94],
        ['Medio', 11, 12, 0.98],
        ['Anular', 15, 16, 0.92],
        ['Meñique', 19, 20, 0.78],
      ];

      const nails: NailAnchor[] = pairs.map(([name, dipIdx, tipIdx, factor]) => {
        const dip = projectCoverPoint(lm[dipIdx].x, lm[dipIdx].y, w, h);
        const tip = projectCoverPoint(lm[tipIdx].x, lm[tipIdx].y, w, h);
        const vx = tip.x - dip.x;
        const vy = tip.y - dip.y;
        const distalLen = Math.hypot(vx, vy);
        const angle = Math.atan2(vy, vx) + Math.PI / 2;
        const nx = tip.x - vx * 0.14;
        const ny = tip.y - vy * 0.14;
        const baseScale = palmWidth > 40 ? (palmWidth / 155) * factor : (distalLen / 30) * factor;
        return {
          name,
          x: clamp(nx, 24, CANVAS_W - 24),
          y: clamp(ny, 24, CANVAS_H - 24),
          scale: clamp(baseScale, 0.55, 1.65),
          angle,
        };
      });

      return {
        anchors: { source: 'mediapipe', confidence: 0.95, nails, globalScale: 1.0 },
        detected: true,
        methodLabel: 'IA detectó tus 5 dedos automáticamente',
      };
    }

    if (vertical === 'BROW_STUDIO' || vertical === 'LASH_STUDIO') {
      if (!faceLandmarkerInst) {
        faceLandmarkerInst = await FaceLandmarker.createFromOptions(vision, {
          baseOptions: {
            modelAssetPath: '/static/mediapipe/models/face_landmarker.task',
            delegate: 'GPU',
          },
          runningMode: 'IMAGE',
          numFaces: 1,
          minFaceDetectionConfidence: 0.45,
        }).catch(() =>
          FaceLandmarker.createFromOptions(vision, {
            baseOptions: {
              modelAssetPath: '/static/mediapipe/models/face_landmarker.task',
              delegate: 'CPU',
            },
            runningMode: 'IMAGE',
            numFaces: 1,
            minFaceDetectionConfidence: 0.45,
          })
        );
      }
      const res = faceLandmarkerInst.detect(photoCanvas);
      const lm = res?.faceLandmarks?.[0];
      if (!lm || lm.length < 400) {
        return { anchors: fallback, detected: false, methodLabel: 'Ajusta tu rostro en mejor luz o usa la modelo' };
      }

      const w = photoCanvas.width;
      const h = photoCanvas.height;
      const p = (idx: number) => projectCoverPoint(lm[idx].x, lm[idx].y, w, h);

      const leftBrow = [70, 63, 105, 66, 107].map(p);
      const rightBrow = [336, 296, 334, 293, 300].map(p);
      const lUpper = [33, 246, 161, 160, 159, 158, 157, 173, 133].map(p);
      const rUpper = [362, 398, 384, 385, 386, 387, 388, 466, 263].map(p);

      const lCenter = p(159);
      const lBottom = p(145);
      const rCenter = p(386);
      const rBottom = p(374);

      return {
        anchors: {
          ...fallback,
          source: 'mediapipe',
          confidence: 0.94,
          leftBrow,
          rightBrow,
          leftEye: {
            cx: (lUpper[0].x + lUpper[lUpper.length - 1].x) / 2,
            cy: (lCenter.y + lBottom.y) / 2,
            rx: Math.abs(lUpper[lUpper.length - 1].x - lUpper[0].x) / 2,
            ry: Math.max(8, Math.abs(lBottom.y - lCenter.y)),
            upperLid: lUpper,
          },
          rightEye: {
            cx: (rUpper[0].x + rUpper[rUpper.length - 1].x) / 2,
            cy: (rCenter.y + rBottom.y) / 2,
            rx: Math.abs(rUpper[rUpper.length - 1].x - rUpper[0].x) / 2,
            ry: Math.max(8, Math.abs(rBottom.y - rCenter.y)),
            upperLid: rUpper,
          },
        },
        detected: true,
        methodLabel: 'IA detectó rasgos faciales automáticamente',
      };
    }

    return { anchors: fallback, detected: true, methodLabel: 'Vista previa lista' };
  } catch {
    return { anchors: fallback, detected: false, methodLabel: 'Ajuste manual habilitado' };
  }
}

/* ============================================================================
   RENDERIZADO LOCALIZADO DE ALTA CALIDAD + DOBLE BUFFER 60 FPS
   ============================================================================ */

function drawDemoHandBase(ctx: CanvasRenderingContext2D) {
  const bg = ctx.createLinearGradient(0, 0, 0, CANVAS_H);
  bg.addColorStop(0, '#F7EFE9');
  bg.addColorStop(1, '#EADBD0');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, CANVAS_W, CANVAS_H);

  ctx.fillStyle = 'rgba(255,255,255,0.45)';
  ctx.beginPath();
  ctx.arc(360, 265, 215, 0, Math.PI * 2);
  ctx.fill();

  const skin = ctx.createLinearGradient(220, 140, 480, 540);
  skin.addColorStop(0, '#E8BE9E');
  skin.addColorStop(0.5, '#DBA885');
  skin.addColorStop(1, '#C58D6B');

  ctx.save();
  ctx.fillStyle = skin;
  ctx.beginPath();
  ctx.moveTo(228, 540);
  ctx.quadraticCurveTo(222, 415, 226, 338);
  ctx.quadraticCurveTo(224, 290, 268, 286);
  ctx.lineTo(446, 286);
  ctx.quadraticCurveTo(494, 294, 496, 355);
  ctx.quadraticCurveTo(494, 445, 466, 540);
  ctx.closePath();
  ctx.fill();

  const fingers = [
    { bx: 248, by: 392, tx: 192, ty: 326, w: 38 },
    { bx: 268, by: 306, tx: 268, ty: 194, w: 35 },
    { bx: 356, by: 294, tx: 356, ty: 168, w: 37 },
    { bx: 440, by: 306, tx: 444, ty: 194, w: 34 },
    { bx: 484, by: 334, tx: 516, ty: 240, w: 30 },
  ];
  fingers.forEach((f) => {
    ctx.strokeStyle = skin;
    ctx.lineWidth = f.w;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(f.bx, f.by);
    ctx.lineTo(f.tx, f.ty);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(130, 82, 58, 0.24)';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(f.tx - f.w * 0.26, (f.by + f.ty) * 0.5);
    ctx.lineTo(f.tx + f.w * 0.26, (f.by + f.ty) * 0.5);
    ctx.stroke();
  });
  ctx.restore();
}

function traceNailPath(ctx: CanvasRenderingContext2D, shape: string, w: number, h: number) {
  ctx.beginPath();
  if (shape === 'CUADRADA') {
    const r = 3;
    ctx.moveTo(-w, 0);
    ctx.lineTo(-w, -h + r);
    ctx.quadraticCurveTo(-w, -h, -w + r, -h);
    ctx.lineTo(w - r, -h);
    ctx.quadraticCurveTo(w, -h, w, -h + r);
    ctx.lineTo(w, 0);
  } else if (shape === 'COFFIN') {
    ctx.moveTo(-w, 0);
    ctx.lineTo(-w * 0.92, -h * 0.48);
    ctx.lineTo(-w * 0.56, -h);
    ctx.lineTo(w * 0.56, -h);
    ctx.lineTo(w * 0.92, -h * 0.48);
    ctx.lineTo(w, 0);
  } else if (shape === 'STILETTO') {
    ctx.moveTo(-w, 0);
    ctx.quadraticCurveTo(-w * 0.9, -h * 0.42, 0, -h);
    ctx.quadraticCurveTo(w * 0.9, -h * 0.42, w, 0);
  } else if (shape === 'NATURAL') {
    ctx.moveTo(-w, 0);
    ctx.lineTo(-w * 0.98, -h * 0.52);
    ctx.quadraticCurveTo(0, -h * 1.05, w * 0.98, -h * 0.52);
    ctx.lineTo(w, 0);
  } else {
    // ALMENDRA
    ctx.moveTo(-w, 0);
    ctx.bezierCurveTo(-w, -h * 0.55, -w * 0.52, -h, 0, -h);
    ctx.bezierCurveTo(w * 0.52, -h, w, -h * 0.55, w, 0);
  }
  ctx.quadraticCurveTo(0, 7, -w, 0);
  ctx.closePath();
}

function drawSculptedNail(
  ctx: CanvasRenderingContext2D,
  anchor: NailAnchor,
  globalScale: number,
  params: NailDesignParams,
  isSelected: boolean
) {
  const lenMap: Record<string, number> = { CORTO: 32, MEDIO: 42, LARGO: 54, EXTRA_LARGO: 64, XL: 72 };
  const h = (lenMap[params.length] || 42) * anchor.scale * globalScale;
  const w = 13.5 * anchor.scale * globalScale;

  ctx.save();
  ctx.translate(anchor.x, anchor.y);
  ctx.rotate(anchor.angle);

  // Sombra suave natural de la uña sobre el dedo
  ctx.shadowColor = 'rgba(20, 10, 10, 0.25)';
  ctx.shadowBlur = 5;
  ctx.shadowOffsetY = 2;

  traceNailPath(ctx, params.shape, w, h);
  const grad = ctx.createLinearGradient(-w, -h * 0.5, w, 0);
  grad.addColorStop(0, params.colorHex);
  grad.addColorStop(0.55, params.colorHex);
  grad.addColorStop(1, rgba('#000000', 0.22));
  ctx.fillStyle = params.colorHex;
  ctx.fill();

  ctx.shadowColor = 'transparent';

  ctx.save();
  traceNailPath(ctx, params.shape, w, h);
  ctx.clip();

  // Shading 3D cilíndrico del esmalte
  const cyl = ctx.createLinearGradient(-w, 0, w, 0);
  cyl.addColorStop(0, 'rgba(0,0,0,0.20)');
  cyl.addColorStop(0.28, 'rgba(255,255,255,0.06)');
  cyl.addColorStop(0.75, 'rgba(0,0,0,0.04)');
  cyl.addColorStop(1, 'rgba(0,0,0,0.24)');
  ctx.fillStyle = cyl;
  ctx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);

  // Nail Art localizado
  const d = params.design;
  if (d === 'FRANCES_CLASICO' || d === 'FRANCES_COLOR') {
    const tipColor = d === 'FRANCES_COLOR' ? '#FF5E7E' : '#FFFFFF';
    ctx.fillStyle = d === 'FRANCES_CLASICO' ? '#F6DCE0' : params.colorHex;
    ctx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
    ctx.fillStyle = tipColor;
    ctx.beginPath();
    ctx.moveTo(-w, -h * 0.62);
    ctx.quadraticCurveTo(0, -h * 0.48, w, -h * 0.62);
    ctx.lineTo(w, -h - 2);
    ctx.lineTo(-w, -h - 2);
    ctx.closePath();
    ctx.fill();
  } else if (d === 'BABY_BOOMER') {
    const bb = ctx.createLinearGradient(0, 0, 0, -h);
    bb.addColorStop(0, params.colorHex);
    bb.addColorStop(0.55, rgba(params.colorHex, 0.55));
    bb.addColorStop(1, '#FFF9FA');
    ctx.fillStyle = bb;
    ctx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
  } else if (d === 'CHROME_GLAZED') {
    const chr = ctx.createRadialGradient(-w * 0.25, -h * 0.55, 2, 0, -h * 0.45, w * 1.4);
    chr.addColorStop(0, 'rgba(255,255,255,0.75)');
    chr.addColorStop(0.5, 'rgba(255,255,255,0.16)');
    chr.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = chr;
    ctx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
  } else if (d === 'CAT_EYE') {
    ctx.save();
    ctx.translate(0, -h * 0.52);
    ctx.rotate(-0.45);
    const cat = ctx.createLinearGradient(-w, 0, w, 0);
    cat.addColorStop(0, 'rgba(255,255,255,0)');
    cat.addColorStop(0.5, 'rgba(255,235,245,0.72)');
    cat.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = cat;
    ctx.fillRect(-w * 1.5, -h, w * 3, h * 2);
    ctx.restore();
  } else if (d === 'AURA') {
    const aura = ctx.createRadialGradient(0, -h * 0.5, 2, 0, -h * 0.5, w * 0.95);
    aura.addColorStop(0, 'rgba(255, 190, 215, 0.9)');
    aura.addColorStop(0.65, rgba(params.colorHex, 0.35));
    aura.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = aura;
    ctx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
  } else if (d === 'MARMOL') {
    ctx.strokeStyle = 'rgba(255,255,255,0.6)';
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.moveTo(-w * 0.7, -h * 0.22);
    ctx.bezierCurveTo(0, -h * 0.42, -w * 0.2, -h * 0.7, w * 0.75, -h * 0.85);
    ctx.stroke();
  } else if (d === 'PEDRERIA') {
    [
      [0, -h * 0.16, 2.8],
      [-4.2, -h * 0.21, 1.8],
      [4.2, -h * 0.21, 1.8],
    ].forEach(([gx, gy, r]) => {
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(gx, gy, r, 0, Math.PI * 2);
      ctx.fill();
    });
  } else if (d === 'FLORAL') {
    ctx.fillStyle = '#FFFFFF';
    for (let a = 0; a < 5; a++) {
      const rx = Math.cos((a * Math.PI * 2) / 5) * 4.5;
      const ry = Math.sin((a * Math.PI * 2) / 5) * 4.5 - h * 0.54;
      ctx.beginPath();
      ctx.arc(rx, ry, 2.4, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = '#F59E0B';
    ctx.beginPath();
    ctx.arc(0, -h * 0.54, 2.1, 0, Math.PI * 2);
    ctx.fill();
  }

  // Brillo especular tipo gel
  ctx.strokeStyle = 'rgba(255,255,255,0.72)';
  ctx.lineWidth = 2.4;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(-w * 0.44, -h * 0.16);
  ctx.quadraticCurveTo(-w * 0.48, -h * 0.56, -w * 0.18, -h * 0.82);
  ctx.stroke();

  // Suavizado de cutícula en la base
  const cut = ctx.createLinearGradient(0, 6, 0, -6);
  cut.addColorStop(0, 'rgba(235, 195, 175, 0.35)');
  cut.addColorStop(1, 'rgba(235, 195, 175, 0)');
  ctx.fillStyle = cut;
  ctx.fillRect(-w, -6, w * 2, 12);

  ctx.restore();

  if (isSelected) {
    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = 2;
    ctx.setLineDash([4, 3]);
    traceNailPath(ctx, params.shape, w + 3, h + 3);
    ctx.stroke();
    ctx.setLineDash([]);
  }
  ctx.restore();
}

function drawDemoFaceBase(ctx: CanvasRenderingContext2D, isEyeZoom: boolean) {
  const bg = ctx.createLinearGradient(0, 0, 0, CANVAS_H);
  bg.addColorStop(0, '#F6ECE4');
  bg.addColorStop(1, '#E9D6C9');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, CANVAS_W, CANVAS_H);

  if (isEyeZoom) {
    // Ojo estilizado limpio para pestañas
    ctx.fillStyle = '#DFB699';
    ctx.beginPath();
    ctx.ellipse(360, 290, 225, 145, 0, 0, Math.PI * 2);
    ctx.fill();

    // Esclera e iris
    ctx.fillStyle = '#FFFDFC';
    ctx.beginPath();
    ctx.moveTo(222, 292);
    ctx.quadraticCurveTo(360, 232, 498, 292);
    ctx.quadraticCurveTo(360, 344, 222, 292);
    ctx.fill();

    ctx.fillStyle = '#5E4230';
    ctx.beginPath();
    ctx.arc(360, 292, 36, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#181414';
    ctx.beginPath();
    ctx.arc(360, 292, 16, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(372, 280, 6, 0, Math.PI * 2);
    ctx.fill();
    return;
  }

  // Rostro frontal limpio para Cejas / Cabello
  ctx.fillStyle = '#E0B495';
  ctx.beginPath();
  ctx.ellipse(360, 275, 134, 174, 0, 0, Math.PI * 2);
  ctx.fill();

  // Ojos naturales de referencia
  [272, 448].forEach((ex) => {
    ctx.fillStyle = '#FFFDFC';
    ctx.beginPath();
    ctx.ellipse(ex, 245, 28, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#4B3629';
    ctx.beginPath();
    ctx.arc(ex, 245, 9, 0, Math.PI * 2);
    ctx.fill();
  });
  ctx.strokeStyle = 'rgba(130, 82, 58, 0.25)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(360, 248);
  ctx.lineTo(354, 316);
  ctx.quadraticCurveTo(360, 326, 370, 316);
  ctx.stroke();

  ctx.fillStyle = '#C98486';
  ctx.beginPath();
  ctx.ellipse(360, 364, 32, 10, 0, 0, Math.PI * 2);
  ctx.fill();
}

function drawBrowOverlay(ctx: CanvasRenderingContext2D, anchors: DetectedAnchors, params: BrowDesignParams) {
  const drawOne = (pts: Array<{ x: number; y: number }>, flip: number) => {
    if (!pts || pts.length < 2) return;
    const p0 = pts[0];
    const pMid = pts[Math.floor(pts.length / 2)];
    const pEnd = pts[pts.length - 1];
    const peakLift = params.arch === 'DEFINIDO' ? -10 : params.arch === 'RECTO' ? 2 : -4;
    const thickness = params.technique === 'LAMINADO' ? 14 : 11;
    const alpha = params.technique === 'HENNA' || params.technique === 'MICROSHADING' ? 0.78 : 0.62;

    ctx.save();
    ctx.beginPath();
    ctx.moveTo(p0.x, p0.y - thickness * 0.45);
    ctx.quadraticCurveTo(pMid.x, pMid.y - thickness * 0.55 + peakLift, pEnd.x, pEnd.y - 2);
    ctx.quadraticCurveTo(pMid.x, pMid.y + thickness * 0.35 + peakLift * 0.5, p0.x, p0.y + thickness * 0.45);
    ctx.closePath();
    ctx.fillStyle = rgba(params.pigmentHex, alpha);
    ctx.fill();

    // Pelitos orgánicos reales
    ctx.strokeStyle = rgba(params.pigmentHex, 0.9);
    ctx.lineWidth = 1.3;
    const steps = 16;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const hx = p0.x + (pEnd.x - p0.x) * t;
      const hy = p0.y + (pEnd.y - p0.y) * t + Math.sin(t * Math.PI) * (peakLift - 3);
      ctx.beginPath();
      ctx.moveTo(hx, hy + 5);
      ctx.lineTo(hx + flip * (4 + t * 4), hy - (params.technique === 'LAMINADO' ? 10 : 6));
      ctx.stroke();
    }
    ctx.restore();
  };

  if (anchors.leftBrow) drawOne(anchors.leftBrow, -1);
  if (anchors.rightBrow) drawOne(anchors.rightBrow, 1);

  if (params.showGoldenRatio && anchors.leftBrow && anchors.rightBrow) {
    ctx.save();
    ctx.strokeStyle = 'rgba(200, 162, 122, 0.72)';
    ctx.setLineDash([4, 4]);
    ctx.lineWidth = 1.4;
    const lb0 = anchors.leftBrow[0];
    const rb0 = anchors.rightBrow[0];
    [lb0, anchors.leftBrow[Math.floor(anchors.leftBrow.length / 2)], rb0, anchors.rightBrow[Math.floor(anchors.rightBrow.length / 2)]].forEach(
      (pt) => {
        ctx.beginPath();
        ctx.moveTo(pt.x, pt.y - 28);
        ctx.lineTo(pt.x, pt.y + 42);
        ctx.stroke();
      }
    );
    ctx.restore();
  }
}

function drawLashOverlay(ctx: CanvasRenderingContext2D, anchors: DetectedAnchors, params: LashDesignParams) {
  const curlLift: Record<string, number> = { J: 16, B: 22, C: 28, CC: 34, D: 40, L: 36 };
  const lift = curlLift[params.curl] || 28;
  const density = params.effect === 'VOLUMEN' ? 42 : params.effect === 'HIBRIDA' ? 32 : 22;

  const drawForEye = (lid: Array<{ x: number; y: number }>) => {
    if (!lid || lid.length < 3) return;
    ctx.save();
    ctx.strokeStyle = params.toneHex || '#1C1817';
    ctx.lineCap = 'round';
    for (let i = 0; i < density; i++) {
      const t = i / (density - 1);
      const idxFloat = t * (lid.length - 1);
      const i0 = Math.min(lid.length - 2, Math.floor(idxFloat));
      const frac = idxFloat - i0;
      const sx = lid[i0].x + (lid[i0 + 1].x - lid[i0].x) * frac;
      const sy = lid[i0].y + (lid[i0 + 1].y - lid[i0].y) * frac;
      const outerBoost = params.effect === 'CAT_EYE' || params.effect === 'FOXY' ? 0.65 + t * 0.7 : 0.8 + Math.sin(t * Math.PI) * 0.45;
      const len = lift * outerBoost;
      const spreadX = (t - 0.5) * 18;
      ctx.lineWidth = params.effect === 'VOLUMEN' ? 2.0 : 1.5;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.quadraticCurveTo(sx + spreadX * 0.5, sy - len * 0.55, sx + spreadX, sy - len);
      ctx.stroke();
    }
    ctx.restore();
  };

  if (anchors.leftEye?.upperLid) drawForEye(anchors.leftEye.upperLid);
  if (anchors.rightEye?.upperLid) drawForEye(anchors.rightEye.upperLid);
}

function drawHairDemoOverlay(ctx: CanvasRenderingContext2D, params: HairDesignParams, applyTint: boolean) {
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(195, 420);
  ctx.bezierCurveTo(182, 230, 230, 82, 360, 74);
  ctx.bezierCurveTo(490, 82, 538, 230, 525, 420);
  ctx.lineTo(485, 435);
  ctx.bezierCurveTo(480, 210, 440, 145, 360, 145);
  ctx.bezierCurveTo(280, 145, 240, 210, 235, 435);
  ctx.closePath();

  const baseTone = applyTint ? params.toneHex : '#4A3428';
  if (applyTint && params.technique === 'BALAYAGE') {
    const g = ctx.createLinearGradient(0, 80, 0, 435);
    g.addColorStop(0, '#3C2B22');
    g.addColorStop(0.45, '#594032');
    g.addColorStop(1, baseTone);
    ctx.fillStyle = g;
  } else {
    ctx.fillStyle = rgba(baseTone, 0.92);
  }
  ctx.fill();
  ctx.restore();
}

export class BeforeAfterStudioRenderer {
  private beforeBuf: HTMLCanvasElement;
  private afterBuf: HTMLCanvasElement;

  constructor() {
    this.beforeBuf = document.createElement('canvas');
    this.beforeBuf.width = CANVAS_W;
    this.beforeBuf.height = CANVAS_H;
    this.afterBuf = document.createElement('canvas');
    this.afterBuf.width = CANVAS_W;
    this.afterBuf.height = CANVAS_H;
  }

  private drawSourceBase(ctx: CanvasRenderingContext2D, vertical: VerticalCode, userCanvas: HTMLCanvasElement | null, params: AllDesignParams) {
    if (userCanvas) {
      const scale = Math.max(CANVAS_W / userCanvas.width, CANVAS_H / userCanvas.height);
      const dx = (CANVAS_W - userCanvas.width * scale) / 2;
      const dy = (CANVAS_H - userCanvas.height * scale) / 2;
      ctx.drawImage(userCanvas, dx, dy, userCanvas.width * scale, userCanvas.height * scale);
      return;
    }
    if (vertical === 'NAIL_STUDIO') {
      drawDemoHandBase(ctx);
    } else if (vertical === 'LASH_STUDIO') {
      drawDemoFaceBase(ctx, true);
    } else {
      drawDemoFaceBase(ctx, false);
      if (vertical === 'HAIR_STUDIO') {
        drawHairDemoOverlay(ctx, params.hair, false);
      }
    }
  }

  public updateBuffers(
    vertical: VerticalCode,
    userCanvas: HTMLCanvasElement | null,
    anchors: DetectedAnchors,
    params: AllDesignParams,
    selectedNailIdx: number
  ) {
    const bCtx = this.beforeBuf.getContext('2d')!;
    const aCtx = this.afterBuf.getContext('2d')!;

    bCtx.clearRect(0, 0, CANVAS_W, CANVAS_H);
    this.drawSourceBase(bCtx, vertical, userCanvas, params);

    aCtx.clearRect(0, 0, CANVAS_W, CANVAS_H);
    this.drawSourceBase(aCtx, vertical, userCanvas, params);

    if (vertical === 'NAIL_STUDIO') {
      anchors.nails.forEach((n, idx) => {
        drawSculptedNail(aCtx, n, anchors.globalScale, params.nail, Boolean(userCanvas && idx === selectedNailIdx));
      });
    } else if (vertical === 'BROW_STUDIO') {
      drawBrowOverlay(aCtx, anchors, params.brow);
    } else if (vertical === 'LASH_STUDIO') {
      drawLashOverlay(aCtx, anchors, params.lash);
    } else if (vertical === 'HAIR_STUDIO') {
      if (userCanvas) {
        aCtx.save();
        aCtx.globalCompositeOperation = 'soft-light';
        aCtx.fillStyle = rgba(params.hair.toneHex, 0.55);
        aCtx.beginPath();
        aCtx.ellipse(CANVAS_W * 0.5, CANVAS_H * 0.34, CANVAS_W * 0.32, CANVAS_H * 0.28, 0, 0, Math.PI * 2);
        aCtx.fill();
        aCtx.restore();
      } else {
        drawHairDemoOverlay(aCtx, params.hair, true);
      }
    }
  }

  /** Blit GPU ultra rápido (~1ms) para mover el slider Antes/Después a 60fps constantes */
  public compositeSplit(targetCanvas: HTMLCanvasElement, splitPct: number) {
    if (targetCanvas.width !== CANVAS_W || targetCanvas.height !== CANVAS_H) {
      targetCanvas.width = CANVAS_W;
      targetCanvas.height = CANVAS_H;
    }
    const ctx = targetCanvas.getContext('2d');
    if (!ctx) return;

    const splitX = Math.round((clamp(splitPct, 0, 100) / 100) * CANVAS_W);
    ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);
    ctx.drawImage(this.beforeBuf, 0, 0);

    ctx.save();
    ctx.beginPath();
    ctx.rect(splitX, 0, CANVAS_W - splitX, CANVAS_H);
    ctx.clip();
    ctx.drawImage(this.afterBuf, 0, 0);
    ctx.restore();

    if (splitPct > 2 && splitPct < 98) {
      ctx.save();
      ctx.strokeStyle = 'rgba(255,255,255,0.94)';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(splitX, 0);
      ctx.lineTo(splitX, CANVAS_H);
      ctx.stroke();

      ctx.fillStyle = '#FFFFFF';
      ctx.shadowColor = 'rgba(0,0,0,0.28)';
      ctx.shadowBlur = 8;
      ctx.beginPath();
      ctx.arc(splitX, CANVAS_H * 0.5, 16, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowColor = 'transparent';
      ctx.fillStyle = '#231F1D';
      ctx.font = 'bold 12px sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('⇄', splitX, CANVAS_H * 0.5 + 0.5);
      ctx.restore();
    }
  }

  public exportAfterSnapshot(): string {
    return this.afterBuf.toDataURL('image/jpeg', 0.85);
  }
}
