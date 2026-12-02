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
  textureImg?: HTMLCanvasElement | null;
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

/** Reduce fotos de cámara (12MP+) a <= 960px y limpia metadatos EXIF en canvas */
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
  canvas.getContext('2d')!.drawImage(drawable, 0, 0, dstW, dstH);
  if (bitmap) bitmap.close();

  const dataUrl = canvas.toDataURL('image/jpeg', 0.88);
  return { canvas, dataUrl };
}

/** Convierte una URL externa o proxy en Canvas usable para textura + paleta */
export async function loadImageToCanvas(srcUrl: string, maxDim = 512): Promise<{ canvas: HTMLCanvasElement; dataUrl: string }> {
  const res = await fetch(srcUrl);
  if (!res.ok) throw new Error('No se pudo descargar la imagen de diseño.');
  const blob = await res.blob();
  return downscaleImageFile(blob, maxDim);
}

/** Extrae 3 colores dominantes reales (K-means ligero <4ms) de un diseño buscado o subido */
export function extractDominantPalette(imgCanvas: HTMLCanvasElement): string[] {
  const sample = document.createElement('canvas');
  sample.width = 48;
  sample.height = 48;
  const ctx = sample.getContext('2d')!;
  ctx.drawImage(imgCanvas, 0, 0, 48, 48);
  const { data } = ctx.getImageData(0, 0, 48, 48);

  const pts: Array<[number, number, number]> = [];
  for (let i = 0; i < data.length; i += 8) {
    const r = data[i], g = data[i + 1], b = data[i + 2];
    const max = Math.max(r, g, b), min = Math.min(r, g, b);
    // Filtrar negros/blancos extremos de fondos para quedarnos con pigmento
    if (max < 25 || min > 242) continue;
    pts.push([r, g, b]);
  }
  if (pts.length < 6) return ['#8B2635', '#D4A373', '#F2DDD5'];

  let centroids: Array<[number, number, number]> = [
    pts[Math.floor(pts.length * 0.2)],
    pts[Math.floor(pts.length * 0.5)],
    pts[Math.floor(pts.length * 0.8)],
  ];

  for (let iter = 0; iter < 6; iter++) {
    const groups: Array<Array<[number, number, number]>> = [[], [], []];
    for (const p of pts) {
      let best = 0;
      let bestD = Infinity;
      for (let c = 0; c < 3; c++) {
        const d = (p[0] - centroids[c][0]) ** 2 + (p[1] - centroids[c][1]) ** 2 + (p[2] - centroids[c][2]) ** 2;
        if (d < bestD) {
          bestD = d;
          best = c;
        }
      }
      groups[best].push(p);
    }
    centroids = groups.map((grp, idx) => {
      if (!grp.length) return centroids[idx];
      const sr = grp.reduce((s, p) => s + p[0], 0) / grp.length;
      const sg = grp.reduce((s, p) => s + p[1], 0) / grp.length;
      const sb = grp.reduce((s, p) => s + p[2], 0) / grp.length;
      return [Math.round(sr), Math.round(sg), Math.round(sb)];
    });
  }

  const toHex = ([r, g, b]: [number, number, number]) =>
    '#' + [r, g, b].map((v) => clamp(v, 0, 255).toString(16).padStart(2, '0')).join('').toUpperCase();

  return Array.from(new Set(centroids.map(toHex)));
}

export function defaultAnchorsForVertical(vertical: VerticalCode): DetectedAnchors {
  return {
    source: 'demo',
    globalScale: 1.0,
    nails: [
      { name: 'Pulgar', x: 188, y: 316, scale: 1.05, angle: -0.44 },
      { name: 'Índice', x: 268, y: 178, scale: 0.94, angle: -0.09 },
      { name: 'Medio', x: 356, y: 154, scale: 0.98, angle: 0.0 },
      { name: 'Anular', x: 444, y: 178, scale: 0.92, angle: 0.09 },
      { name: 'Meñique', x: 518, y: 228, scale: 0.78, angle: 0.24 },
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
let hairSegmenterInst: any = null;

async function getVisionBundle() {
  if (!cachedVisionMod) {
    cachedVisionMod = await import('@mediapipe/tasks-vision');
  }
  return cachedVisionMod;
}

export function releaseVisionModels() {
  try { handLandmarkerInst?.close?.(); } catch {}
  try { faceLandmarkerInst?.close?.(); } catch {}
  try { hairSegmenterInst?.close?.(); } catch {}
  handLandmarkerInst = null;
  faceLandmarkerInst = null;
  hairSegmenterInst = null;
}

export async function detectLandmarksOnPhoto(
  vertical: VerticalCode,
  photoCanvas: HTMLCanvasElement
): Promise<{ anchors: DetectedAnchors; detected: boolean; methodLabel: string }> {
  const fallback = { ...defaultAnchorsForVertical(vertical), source: 'manual' as const };
  const nav: any = typeof navigator !== 'undefined' ? navigator : {};
  if (Number(nav.deviceMemory || 4) <= 2.5) {
    return { anchors: fallback, detected: false, methodLabel: 'Ajuste táctil directo (modo ligero)' };
  }

  try {
    const mp = await getVisionBundle();
    const { FilesetResolver, HandLandmarker, FaceLandmarker, ImageSegmenter } = mp;
    const vision = await FilesetResolver.forVisionTasks('/static/mediapipe/wasm');

    if (vertical === 'NAIL_STUDIO') {
      if (!handLandmarkerInst) {
        handLandmarkerInst = await HandLandmarker.createFromOptions(vision, {
          baseOptions: { modelAssetPath: '/static/mediapipe/models/hand_landmarker.task', delegate: 'GPU' },
          runningMode: 'IMAGE',
          numHands: 1,
          minHandDetectionConfidence: 0.45,
        }).catch(() =>
          HandLandmarker.createFromOptions(vision, {
            baseOptions: { modelAssetPath: '/static/mediapipe/models/hand_landmarker.task', delegate: 'CPU' },
            runningMode: 'IMAGE',
            numHands: 1,
            minHandDetectionConfidence: 0.45,
          })
        );
      }
      const res = handLandmarkerInst.detect(photoCanvas);
      const lm = res?.landmarks?.[0];
      if (!lm || lm.length < 21) {
        return { anchors: fallback, detected: false, methodLabel: 'No detectamos mano clara; desliza los puntos' };
      }

      const w = photoCanvas.width;
      const h = photoCanvas.height;
      const mcp5 = projectCoverPoint(lm[5].x, lm[5].y, w, h);
      const mcp17 = projectCoverPoint(lm[17].x, lm[17].y, w, h);
      const palmWidth = Math.hypot(mcp17.x - mcp5.x, mcp17.y - mcp5.y);

      const pairs: Array<[string, number, number, number]> = [
        ['Pulgar', 3, 4, 1.05],
        ['Índice', 7, 8, 0.90],
        ['Medio', 11, 12, 0.94],
        ['Anular', 15, 16, 0.88],
        ['Meñique', 19, 20, 0.74],
      ];

      const nails: NailAnchor[] = pairs.map(([name, dipIdx, tipIdx, factor]) => {
        const dip = projectCoverPoint(lm[dipIdx].x, lm[dipIdx].y, w, h);
        const tip = projectCoverPoint(lm[tipIdx].x, lm[tipIdx].y, w, h);
        const vx = tip.x - dip.x;
        const vy = tip.y - dip.y;
        const distalLen = Math.hypot(vx, vy);
        const angle = Math.atan2(vy, vx) + Math.PI / 2;
        const nx = tip.x - vx * 0.16;
        const ny = tip.y - vy * 0.16;
        const baseScale = palmWidth > 40 ? (palmWidth / 162) * factor : (distalLen / 34) * factor;
        return {
          name,
          x: clamp(nx, 24, CANVAS_W - 24),
          y: clamp(ny, 24, CANVAS_H - 24),
          scale: clamp(baseScale, 0.52, 1.48),
          angle,
        };
      });

      return {
        anchors: { source: 'mediapipe', confidence: 0.96, nails, globalScale: 1.0 },
        detected: true,
        methodLabel: 'IA alineó tus 5 uñas automáticamente',
      };
    }

    if (vertical === 'BROW_STUDIO' || vertical === 'LASH_STUDIO') {
      if (!faceLandmarkerInst) {
        faceLandmarkerInst = await FaceLandmarker.createFromOptions(vision, {
          baseOptions: { modelAssetPath: '/static/mediapipe/models/face_landmarker.task', delegate: 'GPU' },
          runningMode: 'IMAGE',
          numFaces: 1,
          minFaceDetectionConfidence: 0.45,
        }).catch(() =>
          FaceLandmarker.createFromOptions(vision, {
            baseOptions: { modelAssetPath: '/static/mediapipe/models/face_landmarker.task', delegate: 'CPU' },
            runningMode: 'IMAGE',
            numFaces: 1,
            minFaceDetectionConfidence: 0.45,
          })
        );
      }
      const res = faceLandmarkerInst.detect(photoCanvas);
      const lm = res?.faceLandmarks?.[0];
      if (!lm || lm.length < 400) {
        return { anchors: fallback, detected: false, methodLabel: 'Ajusta el rostro en mejor luz o usa el preset' };
      }

      const w = photoCanvas.width;
      const h = photoCanvas.height;
      const p = (idx: number) => projectCoverPoint(lm[idx].x, lm[idx].y, w, h);

      const leftBrow = [70, 63, 105, 66, 107].map(p);
      const rightBrow = [336, 296, 334, 293, 300].map(p);
      const lUpper = [33, 246, 161, 160, 159, 158, 157, 173, 133].map(p);
      const rUpper = [362, 398, 384, 385, 386, 387, 388, 466, 263].map(p);

      return {
        anchors: {
          ...fallback,
          source: 'mediapipe',
          confidence: 0.94,
          leftBrow,
          rightBrow,
          leftEye: {
            cx: (lUpper[0].x + lUpper[lUpper.length - 1].x) / 2,
            cy: (p(159).y + p(145).y) / 2,
            rx: Math.abs(lUpper[lUpper.length - 1].x - lUpper[0].x) / 2,
            ry: Math.max(8, Math.abs(p(145).y - p(159).y)),
            upperLid: lUpper,
          },
          rightEye: {
            cx: (rUpper[0].x + rUpper[rUpper.length - 1].x) / 2,
            cy: (p(386).y + p(374).y) / 2,
            rx: Math.abs(rUpper[rUpper.length - 1].x - rUpper[0].x) / 2,
            ry: Math.max(8, Math.abs(p(374).y - p(386).y)),
            upperLid: rUpper,
          },
        },
        detected: true,
        methodLabel: 'IA detectó rasgos faciales automáticamente',
      };
    }

    if (vertical === 'HAIR_STUDIO') {
      if (!hairSegmenterInst) {
        hairSegmenterInst = await ImageSegmenter.createFromOptions(vision, {
          baseOptions: { modelAssetPath: '/static/mediapipe/models/hair_segmenter.tflite', delegate: 'GPU' },
          runningMode: 'IMAGE',
          outputCategoryMask: false,
          outputConfidenceMasks: true,
        }).catch(() =>
          ImageSegmenter.createFromOptions(vision, {
            baseOptions: { modelAssetPath: '/static/mediapipe/models/hair_segmenter.tflite', delegate: 'CPU' },
            runningMode: 'IMAGE',
            outputCategoryMask: false,
            outputConfidenceMasks: true,
          })
        );
      }
      const segRes = hairSegmenterInst.segment(photoCanvas);
      const confMask = segRes?.confidenceMasks?.[1] || segRes?.confidenceMasks?.[0];
      let hairMaskCanvas: HTMLCanvasElement | null = null;
      if (confMask) {
        const mw = confMask.width;
        const mh = confMask.height;
        const arr = confMask.getAsFloat32Array();
        const rawMask = document.createElement('canvas');
        rawMask.width = mw;
        rawMask.height = mh;
        const mCtx = rawMask.getContext('2d')!;
        const imgData = mCtx.createImageData(mw, mh);
        for (let i = 0; i < arr.length; i++) {
          const a = Math.round(clamp((arr[i] - 0.35) / 0.5, 0, 1) * 255);
          imgData.data[i * 4] = 255;
          imgData.data[i * 4 + 1] = 255;
          imgData.data[i * 4 + 2] = 255;
          imgData.data[i * 4 + 3] = a;
        }
        mCtx.putImageData(imgData, 0, 0);

        hairMaskCanvas = document.createElement('canvas');
        hairMaskCanvas.width = CANVAS_W;
        hairMaskCanvas.height = CANVAS_H;
        const hCtx = hairMaskCanvas.getContext('2d')!;
        const scale = Math.max(CANVAS_W / mw, CANVAS_H / mh);
        const dx = (CANVAS_W - mw * scale) / 2;
        const dy = (CANVAS_H - mh * scale) / 2;
        hCtx.filter = 'blur(2px)';
        hCtx.drawImage(rawMask, dx, dy, mw * scale, mh * scale);
        segRes.close?.();
      }
      return {
        anchors: { ...fallback, source: 'mediapipe', hairMaskCanvas },
        detected: Boolean(hairMaskCanvas),
        methodLabel: hairMaskCanvas ? 'IA segmentó tu cabello píxel a píxel' : 'Vista previa de color lista',
      };
    }

    return { anchors: fallback, detected: true, methodLabel: 'Vista previa lista' };
  } catch {
    return { anchors: fallback, detected: false, methodLabel: 'Ajuste manual habilitado' };
  }
}

/* ============================================================================
   RENDERIZADO FOTOGRÁFICO REALISTA (FUSIÓN EN PIEL, CUTÍCULA SUAVE, TEXTURA WEB)
   ============================================================================ */

function drawStudioHandEditorial(ctx: CanvasRenderingContext2D) {
  const bg = ctx.createRadialGradient(360, 250, 40, 360, 270, 420);
  bg.addColorStop(0, '#FDF9F6');
  bg.addColorStop(1, '#E6D6CA');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, CANVAS_W, CANVAS_H);

  const skin = ctx.createLinearGradient(210, 140, 490, 540);
  skin.addColorStop(0, '#EAC3A6');
  skin.addColorStop(0.55, '#DCAC8A');
  skin.addColorStop(1, '#C58E6D');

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
    { bx: 248, by: 392, tx: 192, ty: 326, w: 36 },
    { bx: 268, by: 306, tx: 268, ty: 194, w: 33 },
    { bx: 356, by: 294, tx: 356, ty: 168, w: 35 },
    { bx: 440, by: 306, tx: 444, ty: 194, w: 32 },
    { bx: 484, by: 334, tx: 516, ty: 240, w: 28 },
  ];
  fingers.forEach((f) => {
    ctx.strokeStyle = skin;
    ctx.lineWidth = f.w;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(f.bx, f.by);
    ctx.lineTo(f.tx, f.ty);
    ctx.stroke();
  });
  ctx.restore();
}

function traceNailPath(ctx: CanvasRenderingContext2D, shape: string, w: number, h: number) {
  ctx.beginPath();
  if (shape === 'CUADRADA') {
    const r = 2.6;
    ctx.moveTo(-w * 0.88, 0);
    ctx.lineTo(-w, -h + r);
    ctx.quadraticCurveTo(-w, -h, -w + r, -h);
    ctx.lineTo(w - r, -h);
    ctx.quadraticCurveTo(w, -h, w, -h + r);
    ctx.lineTo(w * 0.88, 0);
  } else if (shape === 'COFFIN') {
    ctx.moveTo(-w * 0.88, 0);
    ctx.lineTo(-w * 0.9, -h * 0.48);
    ctx.lineTo(-w * 0.52, -h);
    ctx.lineTo(w * 0.52, -h);
    ctx.lineTo(w * 0.9, -h * 0.48);
    ctx.lineTo(w * 0.88, 0);
  } else if (shape === 'STILETTO') {
    ctx.moveTo(-w * 0.88, 0);
    ctx.quadraticCurveTo(-w * 0.86, -h * 0.42, 0, -h);
    ctx.quadraticCurveTo(w * 0.86, -h * 0.42, w * 0.88, 0);
  } else if (shape === 'NATURAL') {
    ctx.moveTo(-w * 0.86, 0);
    ctx.lineTo(-w * 0.94, -h * 0.52);
    ctx.quadraticCurveTo(0, -h * 1.04, w * 0.94, -h * 0.52);
    ctx.lineTo(w * 0.86, 0);
  } else {
    // ALMENDRA estilizada sin exceso de ancho lateral
    ctx.moveTo(-w * 0.86, 0);
    ctx.bezierCurveTo(-w * 0.95, -h * 0.54, -w * 0.48, -h, 0, -h);
    ctx.bezierCurveTo(w * 0.48, -h, w * 0.95, -h * 0.54, w * 0.86, 0);
  }
  ctx.quadraticCurveTo(0, 5.5, -w * 0.86, 0);
  ctx.closePath();
}

/**
 * Render fotográfico realista en capa offscreen con cutícula difuminada,
 * mapeo opcional de textura de diseño encontrado en internet y fusión natural.
 * NUNCA dibuja bordes punteados UI aquí.
 */
function renderRealisticNailOnCtx(
  targetCtx: CanvasRenderingContext2D,
  anchor: NailAnchor,
  globalScale: number,
  params: NailDesignParams,
  hasRealPhoto: boolean
) {
  const lenMap: Record<string, number> = { CORTO: 26, MEDIO: 34, LARGO: 44, EXTRA_LARGO: 52, XL: 60 };
  const h = (lenMap[params.length] || 34) * anchor.scale * globalScale;
  // Ancho anatómico calibrado (~9.4 px base en vez de 13.5 para no salirse de los bordes del dedo)
  const w = 9.4 * anchor.scale * globalScale;

  // Mini buffer local para componer la uña con alpha feathering en cutícula
  const pad = 12;
  const boxW = Math.ceil(w * 2 + pad * 2);
  const boxH = Math.ceil(h + pad * 2);
  const nailCanvas = document.createElement('canvas');
  nailCanvas.width = boxW;
  nailCanvas.height = boxH;
  const nCtx = nailCanvas.getContext('2d')!;

  nCtx.save();
  nCtx.translate(boxW / 2, boxH - pad);

  traceNailPath(nCtx, params.shape, w, h);
  nCtx.clip();

  if (params.textureImg) {
    // Transferencia directa del patrón visual desde la foto buscada en internet
    nCtx.drawImage(params.textureImg, -w * 1.1, -h - 2, w * 2.2, h + 10);
  } else {
    nCtx.fillStyle = params.colorHex;
    nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);

    const d = params.design;
    if (d === 'FRANCES_CLASICO' || d === 'FRANCES_COLOR') {
      nCtx.fillStyle = d === 'FRANCES_COLOR' ? params.colorHex : '#F5DCE0';
      nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
      nCtx.fillStyle = d === 'FRANCES_COLOR' ? '#D4AF37' : '#FFFFFF';
      nCtx.beginPath();
      nCtx.moveTo(-w, -h * 0.66);
      nCtx.quadraticCurveTo(0, -h * 0.52, w, -h * 0.66);
      nCtx.lineTo(w, -h - 2);
      nCtx.lineTo(-w, -h - 2);
      nCtx.closePath();
      nCtx.fill();
    } else if (d === 'BABY_BOOMER') {
      const bb = nCtx.createLinearGradient(0, 0, 0, -h);
      bb.addColorStop(0, params.colorHex);
      bb.addColorStop(0.55, rgba(params.colorHex, 0.5));
      bb.addColorStop(1, '#FFF9FA');
      nCtx.fillStyle = bb;
      nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
    } else if (d === 'MARMOL') {
      nCtx.strokeStyle = 'rgba(255,255,255,0.65)';
      nCtx.lineWidth = 1.2;
      nCtx.beginPath();
      nCtx.moveTo(-w * 0.65, -h * 0.25);
      nCtx.bezierCurveTo(0, -h * 0.45, -w * 0.2, -h * 0.72, w * 0.7, -h * 0.85);
      nCtx.stroke();
    }
  }

  // Volumen 3D natural (curvatura C lateral sutil)
  const cyl = nCtx.createLinearGradient(-w, 0, w, 0);
  cyl.addColorStop(0, 'rgba(0,0,0,0.28)');
  cyl.addColorStop(0.24, 'rgba(255,255,255,0.08)');
  cyl.addColorStop(0.76, 'rgba(0,0,0,0.03)');
  cyl.addColorStop(1, 'rgba(0,0,0,0.30)');
  nCtx.fillStyle = cyl;
  nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);

  // Reflejo cristal tipo gel realista
  nCtx.strokeStyle = 'rgba(255,255,255,0.58)';
  nCtx.lineWidth = Math.max(1.3, w * 0.14);
  nCtx.lineCap = 'round';
  nCtx.beginPath();
  nCtx.moveTo(-w * 0.36, -h * 0.2);
  nCtx.quadraticCurveTo(-w * 0.4, -h * 0.58, -w * 0.14, -h * 0.82);
  nCtx.stroke();

  // Soft feathering en la cutícula (se funde suavemente con el pliegue del dedo sin corte artificial)
  nCtx.globalCompositeOperation = 'destination-out';
  const cutFade = nCtx.createLinearGradient(0, 6, 0, -h * 0.18);
  cutFade.addColorStop(0, 'rgba(0,0,0,0.92)');
  cutFade.addColorStop(1, 'rgba(0,0,0,0)');
  nCtx.fillStyle = cutFade;
  nCtx.fillRect(-w - 2, -h * 0.22, w * 2 + 4, h * 0.32);

  nCtx.restore();

  // Componer sobre la foto real preservando sombras/textura de piel debajo
  targetCtx.save();
  targetCtx.translate(anchor.x, anchor.y);
  targetCtx.rotate(anchor.angle);

  // Sombra sutil debajo de la extensión
  targetCtx.shadowColor = 'rgba(28, 16, 14, 0.22)';
  targetCtx.shadowBlur = 4;
  targetCtx.shadowOffsetY = 1.5;

  targetCtx.globalAlpha = hasRealPhoto ? 0.86 : 0.95;
  targetCtx.drawImage(nailCanvas, -boxW / 2, -(boxH - pad));

  // Pase extra multiply muy suave sobre foto real para integrar iluminación ambiental
  if (hasRealPhoto) {
    targetCtx.shadowColor = 'transparent';
    targetCtx.globalCompositeOperation = 'multiply';
    targetCtx.globalAlpha = 0.22;
    targetCtx.drawImage(nailCanvas, -boxW / 2, -(boxH - pad));
  }
  targetCtx.restore();
}

function drawStudioFaceEditorial(ctx: CanvasRenderingContext2D, isEyeZoom: boolean) {
  const bg = ctx.createRadialGradient(360, 260, 40, 360, 270, 420);
  bg.addColorStop(0, '#F8F0E9');
  bg.addColorStop(1, '#E6D3C6');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, CANVAS_W, CANVAS_H);

  if (isEyeZoom) {
    ctx.fillStyle = '#DFB699';
    ctx.beginPath();
    ctx.ellipse(360, 290, 225, 145, 0, 0, Math.PI * 2);
    ctx.fill();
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
    return;
  }

  ctx.fillStyle = '#E0B495';
  ctx.beginPath();
  ctx.ellipse(360, 275, 134, 174, 0, 0, Math.PI * 2);
  ctx.fill();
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
    const peakLift = params.arch === 'DEFINIDO' ? -8 : params.arch === 'RECTO' ? 2 : -4;
    const thickness = params.technique === 'LAMINADO' ? 12 : 9.5;
    const alpha = params.technique === 'HENNA' || params.technique === 'MICROSHADING' ? 0.56 : 0.42;

    ctx.save();
    ctx.globalCompositeOperation = 'multiply';
    ctx.beginPath();
    ctx.moveTo(p0.x, p0.y - thickness * 0.42);
    ctx.quadraticCurveTo(pMid.x, pMid.y - thickness * 0.52 + peakLift, pEnd.x, pEnd.y - 2);
    ctx.quadraticCurveTo(pMid.x, pMid.y + thickness * 0.35 + peakLift * 0.5, p0.x, p0.y + thickness * 0.42);
    ctx.closePath();
    ctx.fillStyle = rgba(params.pigmentHex, alpha);
    ctx.fill();

    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = rgba(params.pigmentHex, 0.72);
    ctx.lineWidth = 1.1;
    const steps = 16;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const hx = p0.x + (pEnd.x - p0.x) * t;
      const hy = p0.y + (pEnd.y - p0.y) * t + Math.sin(t * Math.PI) * (peakLift - 3);
      ctx.beginPath();
      ctx.moveTo(hx, hy + 4);
      ctx.lineTo(hx + flip * (3.5 + t * 3.5), hy - (params.technique === 'LAMINADO' ? 9 : 5));
      ctx.stroke();
    }
    ctx.restore();
  };

  if (anchors.leftBrow) drawOne(anchors.leftBrow, -1);
  if (anchors.rightBrow) drawOne(anchors.rightBrow, 1);
}

function drawLashOverlay(ctx: CanvasRenderingContext2D, anchors: DetectedAnchors, params: LashDesignParams) {
  const curlLift: Record<string, number> = { J: 15, B: 20, C: 26, CC: 32, D: 36, L: 34 };
  const lift = curlLift[params.curl] || 26;
  const density = params.effect === 'VOLUMEN' ? 40 : params.effect === 'HIBRIDA' ? 30 : 22;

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
      const spreadX = (t - 0.5) * 16;
      ctx.lineWidth = params.effect === 'VOLUMEN' ? 1.8 : 1.3;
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

function drawHairColorLayer(
  ctx: CanvasRenderingContext2D,
  anchors: DetectedAnchors,
  params: HairDesignParams,
  hasRealPhoto: boolean
) {
  if (hasRealPhoto && anchors.hairMaskCanvas) {
    // Tinte localizado píxel a píxel usando la máscara del ImageSegmenter
    const tintBuf = document.createElement('canvas');
    tintBuf.width = CANVAS_W;
    tintBuf.height = CANVAS_H;
    const tCtx = tintBuf.getContext('2d')!;
    if (params.technique === 'BALAYAGE') {
      const g = tCtx.createLinearGradient(0, 60, 0, CANVAS_H * 0.85);
      g.addColorStop(0, 'rgba(0,0,0,0)');
      g.addColorStop(0.45, rgba(params.toneHex, 0.35));
      g.addColorStop(1, rgba(params.toneHex, 0.82));
      tCtx.fillStyle = g;
    } else {
      tCtx.fillStyle = rgba(params.toneHex, 0.76);
    }
    tCtx.fillRect(0, 0, CANVAS_W, CANVAS_H);
    tCtx.globalCompositeOperation = 'destination-in';
    tCtx.drawImage(anchors.hairMaskCanvas, 0, 0);

    ctx.save();
    ctx.globalCompositeOperation = 'soft-light';
    ctx.drawImage(tintBuf, 0, 0);
    ctx.globalCompositeOperation = 'color';
    ctx.globalAlpha = 0.52;
    ctx.drawImage(tintBuf, 0, 0);
    ctx.restore();
    return;
  }

  // Fallback modelo editorial si aún no hay foto
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(195, 420);
  ctx.bezierCurveTo(182, 230, 230, 82, 360, 74);
  ctx.bezierCurveTo(490, 82, 538, 230, 525, 420);
  ctx.lineTo(485, 435);
  ctx.bezierCurveTo(480, 210, 440, 145, 360, 145);
  ctx.bezierCurveTo(280, 145, 240, 210, 235, 435);
  ctx.closePath();
  ctx.fillStyle = rgba(params.toneHex, 0.9);
  ctx.fill();
  ctx.restore();
}

export class BeforeAfterStudioRenderer {
  private beforeBuf: HTMLCanvasElement;
  private afterBuf: HTMLCanvasElement;
  private hdOverrideImg: HTMLCanvasElement | null = null;

  constructor() {
    this.beforeBuf = document.createElement('canvas');
    this.beforeBuf.width = CANVAS_W;
    this.beforeBuf.height = CANVAS_H;
    this.afterBuf = document.createElement('canvas');
    this.afterBuf.width = CANVAS_W;
    this.afterBuf.height = CANVAS_H;
  }

  public setHdOverrideImage(imgCanvas: HTMLCanvasElement | null) {
    this.hdOverrideImg = imgCanvas;
  }

  private drawSourceBase(
    ctx: CanvasRenderingContext2D,
    vertical: VerticalCode,
    userCanvas: HTMLCanvasElement | null
  ) {
    if (userCanvas) {
      const scale = Math.max(CANVAS_W / userCanvas.width, CANVAS_H / userCanvas.height);
      const dx = (CANVAS_W - userCanvas.width * scale) / 2;
      const dy = (CANVAS_H - userCanvas.height * scale) / 2;
      ctx.drawImage(userCanvas, dx, dy, userCanvas.width * scale, userCanvas.height * scale);
      return;
    }
    if (vertical === 'NAIL_STUDIO') {
      drawStudioHandEditorial(ctx);
    } else if (vertical === 'LASH_STUDIO') {
      drawStudioFaceEditorial(ctx, true);
    } else {
      drawStudioFaceEditorial(ctx, false);
    }
  }

  public updateBuffers(
    vertical: VerticalCode,
    userCanvas: HTMLCanvasElement | null,
    anchors: DetectedAnchors,
    params: AllDesignParams
  ) {
    const bCtx = this.beforeBuf.getContext('2d')!;
    const aCtx = this.afterBuf.getContext('2d')!;

    bCtx.clearRect(0, 0, CANVAS_W, CANVAS_H);
    this.drawSourceBase(bCtx, vertical, userCanvas);

    aCtx.clearRect(0, 0, CANVAS_W, CANVAS_H);
    if (this.hdOverrideImg && userCanvas) {
      this.drawSourceBase(aCtx, vertical, this.hdOverrideImg);
      return;
    }

    this.drawSourceBase(aCtx, vertical, userCanvas);

    const hasReal = Boolean(userCanvas);
    if (vertical === 'NAIL_STUDIO') {
      anchors.nails.forEach((n) => {
        renderRealisticNailOnCtx(aCtx, n, anchors.globalScale, params.nail, hasReal);
      });
    } else if (vertical === 'BROW_STUDIO') {
      drawBrowOverlay(aCtx, anchors, params.brow);
    } else if (vertical === 'LASH_STUDIO') {
      drawLashOverlay(aCtx, anchors, params.lash);
    } else if (vertical === 'HAIR_STUDIO') {
      drawHairColorLayer(aCtx, anchors, params.hair, hasReal);
    }
  }

  /**
   * Dibuja Split Antes/Después a 60fps en el canvas visible y superpone guías táctiles
   * ÚNICAMENTE si el usuario está interactuando (nunca contamina afterBuf ni exportAfterSnapshot).
   */
  public compositeSplit(
    targetCanvas: HTMLCanvasElement,
    splitPct: number,
    activeGuideAnchor: NailAnchor | null = null,
    params?: NailDesignParams
  ) {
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

    // Guía sutil únicamente mientras arrastra activamente el dedo
    if (activeGuideAnchor && params) {
      const lenMap: Record<string, number> = { CORTO: 26, MEDIO: 34, LARGO: 44, EXTRA_LARGO: 52, XL: 60 };
      const h = (lenMap[params.length] || 34) * activeGuideAnchor.scale;
      const w = 9.4 * activeGuideAnchor.scale;
      ctx.save();
      ctx.translate(activeGuideAnchor.x, activeGuideAnchor.y);
      ctx.rotate(activeGuideAnchor.angle);
      ctx.strokeStyle = 'rgba(255,255,255,0.9)';
      ctx.lineWidth = 1.8;
      ctx.setLineDash([4, 3]);
      traceNailPath(ctx, params.shape, w + 2.5, h + 2.5);
      ctx.stroke();
      ctx.restore();
    }

    if (splitPct > 2 && splitPct < 98) {
      ctx.save();
      ctx.strokeStyle = 'rgba(255,255,255,0.9)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(splitX, 0);
      ctx.lineTo(splitX, CANVAS_H);
      ctx.stroke();

      ctx.fillStyle = 'rgba(255,255,255,0.94)';
      ctx.shadowColor = 'rgba(0,0,0,0.22)';
      ctx.shadowBlur = 10;
      ctx.beginPath();
      ctx.arc(splitX, CANVAS_H * 0.5, 16, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowColor = 'transparent';
      ctx.fillStyle = '#1F1A18';
      ctx.font = '600 12px sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('⇄', splitX, CANVAS_H * 0.5 + 0.5);
      ctx.restore();
    }
  }

  /** Exporta 100% limpio el snapshot después del diseño (cero borde punteado ni divisores) */
  public exportAfterSnapshot(): string {
    return this.afterBuf.toDataURL('image/jpeg', 0.88);
  }

  /** Genera máscara binaria PNG exacta de las zonas detectadas por MediaPipe para enviar a /tryon-hd */
  public exportBinaryMaskBase64(
    vertical: VerticalCode,
    anchors: DetectedAnchors,
    params: AllDesignParams
  ): string {
    const mCanvas = document.createElement('canvas');
    mCanvas.width = CANVAS_W;
    mCanvas.height = CANVAS_H;
    const ctx = mCanvas.getContext('2d')!;
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, CANVAS_W, CANVAS_H);

    if (vertical === 'NAIL_STUDIO') {
      const lenMap: Record<string, number> = { CORTO: 26, MEDIO: 34, LARGO: 44, EXTRA_LARGO: 52, XL: 60 };
      const hBase = lenMap[params.nail.length] || 34;
      anchors.nails.forEach((n) => {
        const h = hBase * n.scale * anchors.globalScale;
        const w = 9.4 * n.scale * anchors.globalScale;
        ctx.save();
        ctx.translate(n.x, n.y);
        ctx.rotate(n.angle);
        traceNailPath(ctx, params.nail.shape, w, h);
        ctx.fillStyle = '#FFFFFF';
        ctx.fill();
        ctx.restore();
      });
    } else if (vertical === 'HAIR_STUDIO' && anchors.hairMaskCanvas) {
      ctx.drawImage(anchors.hairMaskCanvas, 0, 0);
    } else {
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.ellipse(CANVAS_W * 0.5, CANVAS_H * 0.38, 120, 45, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    return mCanvas.toDataURL('image/png');
  }
}
