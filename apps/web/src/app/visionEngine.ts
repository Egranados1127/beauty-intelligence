import type { DetectedAnchors, NailAnchor, VerticalCode } from './types';

export const CANVAS_W = 720;
export const CANVAS_H = 540;

export interface NailDesignParams {
  shape: string;
  length: string;
  system: string;
  design: string;
  colorHex: string;
  accentHex?: string;
  colorName: string;
  sizeScale?: number;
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
  // Proyección fiel 1:1 a las dimensiones exactas de la foto original (cero recorte forzado)
  return {
    x: nx * srcW,
    y: ny * srcH,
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

/**
 * Auto-encuadre limpio centrado en las zonas clave detectadas por MediaPipe (mano o rostro)
 * eliminando escritorios, teclados y desorden lateral sin recortar dedos/rostro.
 */
export async function smartCropSubjectToStudioCanvas(
  vertical: VerticalCode,
  photoCanvas: HTMLCanvasElement,
  zone: 'MANOS' | 'PIES' = 'MANOS'
): Promise<HTMLCanvasElement> {
  if (vertical === 'NAIL_STUDIO' && zone === 'PIES') {
    return photoCanvas;
  }
  const nav: any = typeof navigator !== 'undefined' ? navigator : {};
  if (Number(nav.deviceMemory || 4) <= 2.5) {
    return photoCanvas;
  }
  try {
    const mp = await getVisionBundle();
    const { FilesetResolver, HandLandmarker, FaceLandmarker } = mp;
    const vision = await FilesetResolver.forVisionTasks('/static/mediapipe/wasm');
    const w = photoCanvas.width;
    const h = photoCanvas.height;
    let xs: number[] = [];
    let ys: number[] = [];

    if (vertical === 'NAIL_STUDIO') {
      if (!handLandmarkerInst) {
        handLandmarkerInst = await HandLandmarker.createFromOptions(vision, {
          baseOptions: { modelAssetPath: '/static/mediapipe/models/hand_landmarker.task', delegate: 'CPU' },
          runningMode: 'IMAGE',
          numHands: 1,
          minHandDetectionConfidence: 0.5,
        });
      }
      const lm = handLandmarkerInst.detect(photoCanvas)?.landmarks?.[0];
      if (!lm || lm.length < 21) return photoCanvas;
      xs = lm.map((p: any) => p.x * w);
      ys = lm.map((p: any) => p.y * h);
    } else {
      if (!faceLandmarkerInst) {
        faceLandmarkerInst = await FaceLandmarker.createFromOptions(vision, {
          baseOptions: { modelAssetPath: '/static/mediapipe/models/face_landmarker.task', delegate: 'CPU' },
          runningMode: 'IMAGE',
          numFaces: 1,
          minFaceDetectionConfidence: 0.5,
        });
      }
      const lm = faceLandmarkerInst.detect(photoCanvas)?.faceLandmarks?.[0];
      if (!lm || lm.length < 400) return photoCanvas;
      xs = lm.map((p: any) => p.x * w);
      ys = lm.map((p: any) => p.y * h);
    }

    const minX = Math.min(...xs);
    const maxX = Math.max(...xs);
    const minY = Math.min(...ys);
    const maxY = Math.max(...ys);
    const bw = Math.max(40, maxX - minX);
    const bh = Math.max(40, maxY - minY);
    const padX = bw * 0.24;
    const padTop = bh * (vertical === 'NAIL_STUDIO' ? 0.28 : 0.36);
    const padBot = bh * 0.22;

    const sx = Math.max(0, Math.floor(minX - padX));
    const sy = Math.max(0, Math.floor(minY - padTop));
    const ex = Math.min(w, Math.ceil(maxX + padX));
    const ey = Math.min(h, Math.ceil(maxY + padBot));
    const cw = ex - sx;
    const ch = ey - sy;
    if (cw < 120 || ch < 120 || (cw >= w * 0.92 && ch >= h * 0.92)) {
      return photoCanvas;
    }

    const out = document.createElement('canvas');
    out.width = cw;
    out.height = ch;
    out.getContext('2d')!.drawImage(photoCanvas, sx, sy, cw, ch, 0, 0, cw, ch);
    return out;
  } catch {
    return photoCanvas;
  }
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
        // Cutícula real ubicada ~45% detrás de la punta sobre la falange distal
        const nx = tip.x - vx * 0.45;
        const ny = tip.y - vy * 0.45;
        const bedLen = clamp(distalLen * 0.48, 13, 32);
        const rawHalfW = palmWidth > 40 ? (palmWidth / 158) * factor * 9.8 : bedLen * 0.45;
        const bedWidth = clamp(rawHalfW, bedLen * 0.36, bedLen * 0.56);
        const baseScale = bedLen / 24;
        return {
          name,
          x: clamp(nx, 8, w - 8),
          y: clamp(ny, 8, h - 8),
          scale: clamp(baseScale, 0.52, 1.85),
          angle,
          bedLen,
          bedWidth,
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

      // Polígono anatómico completo de cada ceja (contorno superior + inferior en sentido horario)
      const leftBrow = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46].map(p);
      const rightBrow = [336, 296, 334, 293, 300, 276, 283, 282, 295, 285].map(p);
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
        hairMaskCanvas.width = photoCanvas.width;
        hairMaskCanvas.height = photoCanvas.height;
        const hCtx = hairMaskCanvas.getContext('2d')!;
        hCtx.filter = 'blur(2px)';
        hCtx.drawImage(rawMask, 0, 0, photoCanvas.width, photoCanvas.height);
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

/**
 * Evaluador en vivo de encuadre para Cámara Fullscreen con Auto-Captura MediaPipe.
 * Reutiliza los modelos cargados con un lienzo compacto sin saturar CPU móvil.
 */
/**
 * Calcula nitidez/enfoque real en la región central usando varianza del operador Laplaciano (<2ms).
 */
function computeLaplacianSharpness(ctx: CanvasRenderingContext2D, w: number, h: number): number {
  const x0 = Math.floor(w * 0.25);
  const y0 = Math.floor(h * 0.25);
  const cw = Math.max(32, Math.floor(w * 0.5));
  const ch = Math.max(32, Math.floor(h * 0.5));
  const { data } = ctx.getImageData(x0, y0, cw, ch);
  const lum = (px: number) => 0.299 * data[px] + 0.587 * data[px + 1] + 0.114 * data[px + 2];
  let sum = 0;
  let sumSq = 0;
  let count = 0;
  for (let y = 2; y < ch - 2; y += 2) {
    for (let x = 2; x < cw - 2; x += 2) {
      const idx = (y * cw + x) * 4;
      const lap =
        4 * lum(idx) -
        lum(idx - 4) -
        lum(idx + 4) -
        lum(idx - cw * 4) -
        lum(idx + cw * 4);
      sum += lap;
      sumSq += lap * lap;
      count += 1;
    }
  }
  if (!count) return 0;
  const mean = sum / count;
  return sumSq / count - mean * mean;
}

/**
 * Evaluador de Enfoque Real + Encuadre para Auto-Captura Profesional sin siluetas rígidas.
 */
export async function analyzeLiveFramingOnVideo(
  vertical: VerticalCode,
  videoEl: HTMLVideoElement,
  mirrored = false
): Promise<{ aligned: boolean; sharp: boolean; sharpness: number; hint: string; center?: { x: number; y: number } }> {
  if (!videoEl.videoWidth || !videoEl.videoHeight) {
    return { aligned: false, sharp: false, sharpness: 0, hint: 'Iniciando cámara...' };
  }

  const w = 360;
  const h = Math.max(200, Math.round((videoEl.videoHeight / videoEl.videoWidth) * w));
  const frame = document.createElement('canvas');
  frame.width = w;
  frame.height = h;
  const fCtx = frame.getContext('2d')!;
  if (mirrored) {
    fCtx.translate(w, 0);
    fCtx.scale(-1, 1);
  }
  fCtx.drawImage(videoEl, 0, 0, w, h);

  const sharpness = Math.round(computeLaplacianSharpness(fCtx, w, h));
  const isSharp = sharpness >= 120;

  if (!isSharp) {
    return {
      aligned: false,
      sharp: false,
      sharpness,
      hint: 'Enfocando imagen... mantén firme y con buena luz',
    };
  }

  const nav: any = typeof navigator !== 'undefined' ? navigator : {};
  if (Number(nav.deviceMemory || 4) <= 2.0) {
    return { aligned: true, sharp: true, sharpness, hint: '¡Enfoque nítido! Capturando...', center: { x: 0.5, y: 0.5 } };
  }

  try {
    const mp = await getVisionBundle();
    const { FilesetResolver, HandLandmarker, FaceLandmarker } = mp;
    const vision = await FilesetResolver.forVisionTasks('/static/mediapipe/wasm');

    if (vertical === 'NAIL_STUDIO') {
      if (!handLandmarkerInst) {
        handLandmarkerInst = await HandLandmarker.createFromOptions(vision, {
          baseOptions: { modelAssetPath: '/static/mediapipe/models/hand_landmarker.task', delegate: 'GPU' },
          runningMode: 'IMAGE',
          numHands: 1,
          minHandDetectionConfidence: 0.5,
        }).catch(() =>
          HandLandmarker.createFromOptions(vision, {
            baseOptions: { modelAssetPath: '/static/mediapipe/models/hand_landmarker.task', delegate: 'CPU' },
            runningMode: 'IMAGE',
            numHands: 1,
            minHandDetectionConfidence: 0.5,
          })
        );
      }
      const res = handLandmarkerInst.detect(frame);
      const lm = res?.landmarks?.[0];
      if (!lm || lm.length < 21) {
        return { aligned: false, sharp: isSharp, sharpness, hint: 'Acerca tus dedos al centro del visor' };
      }
      const tipsInside = [4, 8, 12, 16, 20].filter((i) => {
        const p = lm[i];
        return p.x >= 0.08 && p.x <= 0.92 && p.y >= 0.08 && p.y <= 0.92;
      }).length;
      const palmSpan = Math.hypot(lm[5].x - lm[17].x, lm[5].y - lm[17].y);
      if (tipsInside < 3) {
        return { aligned: false, sharp: isSharp, sharpness, hint: 'Centra tus dedos dentro del marco' };
      }
      if (palmSpan < 0.16) {
        return { aligned: false, sharp: isSharp, sharpness, hint: 'Acerca un poco más para ver el detalle' };
      }
      return {
        aligned: true,
        sharp: true,
        sharpness,
        hint: '¡Enfoque perfecto! Mantén quieto...',
        center: { x: lm[9].x, y: lm[9].y },
      };
    }

    if (!faceLandmarkerInst) {
      faceLandmarkerInst = await FaceLandmarker.createFromOptions(vision, {
        baseOptions: { modelAssetPath: '/static/mediapipe/models/face_landmarker.task', delegate: 'GPU' },
        runningMode: 'IMAGE',
        numFaces: 1,
        minFaceDetectionConfidence: 0.5,
      }).catch(() =>
        FaceLandmarker.createFromOptions(vision, {
          baseOptions: { modelAssetPath: '/static/mediapipe/models/face_landmarker.task', delegate: 'CPU' },
          runningMode: 'IMAGE',
          numFaces: 1,
          minFaceDetectionConfidence: 0.5,
        })
      );
    }
    const res = faceLandmarkerInst.detect(frame);
    const lm = res?.faceLandmarks?.[0];
    if (!lm || lm.length < 400) {
      return { aligned: false, sharp: isSharp, sharpness, hint: 'Centra tu rostro frente a la cámara' };
    }
    const nose = lm[1];
    const leftEye = lm[33];
    const rightEye = lm[263];
    const eyeSpan = Math.hypot(rightEye.x - leftEye.x, rightEye.y - leftEye.y);
    const tilt = Math.abs(rightEye.y - leftEye.y);
    const centered = nose.x >= 0.28 && nose.x <= 0.72 && nose.y >= 0.25 && nose.y <= 0.75;
    if (!centered) {
      return { aligned: false, sharp: isSharp, sharpness, hint: 'Centra tu rostro en el visor' };
    }
    if (eyeSpan < 0.18) {
      return { aligned: false, sharp: isSharp, sharpness, hint: 'Acércate un poco para mejor detalle' };
    }
    if (tilt > 0.065) {
      return { aligned: false, sharp: isSharp, sharpness, hint: 'Mantén la cabeza recta' };
    }
    return {
      aligned: true,
      sharp: true,
      sharpness,
      hint: '¡Enfoque perfecto! Mantén quieto...',
      center: { x: nose.x, y: nose.y },
    };
  } catch {
    return { aligned: isSharp, sharp: isSharp, sharpness, hint: 'Enfoca y toca capturar' };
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

function getNailDimensions(
  anchor: NailAnchor,
  globalScale: number,
  params: NailDesignParams
): { w: number; h: number } {
  const ratioMap: Record<string, number> = {
    CORTO: 1.0,
    MEDIO: 1.22,
    LARGO: 1.48,
    EXTRA_LARGO: 1.74,
    XL: 1.92,
  };
  const lenRatio = ratioMap[params.length] || 1.0;
  const userSize = clamp(params.sizeScale ?? 1.0, 0.72, 1.45);
  const baseH = anchor.bedLen ? anchor.bedLen : 24 * anchor.scale;
  const baseW = anchor.bedWidth ? anchor.bedWidth : 10.2 * anchor.scale;
  return {
    w: baseW * globalScale * userSize,
    h: baseH * lenRatio * globalScale * userSize,
  };
}

function traceNailPath(ctx: CanvasRenderingContext2D, shape: string, w: number, h: number) {
  ctx.beginPath();
  if (shape === 'CUADRADA') {
    const r = 2.8;
    ctx.moveTo(-w * 0.9, 0);
    ctx.lineTo(-w, -h + r);
    ctx.quadraticCurveTo(-w, -h, -w + r, -h);
    ctx.lineTo(w - r, -h);
    ctx.quadraticCurveTo(w, -h, w, -h + r);
    ctx.lineTo(w * 0.9, 0);
  } else if (shape === 'COFFIN') {
    ctx.moveTo(-w * 0.9, 0);
    ctx.lineTo(-w * 0.92, -h * 0.42);
    ctx.lineTo(-w * 0.52, -h);
    ctx.lineTo(w * 0.52, -h);
    ctx.lineTo(w * 0.92, -h * 0.42);
    ctx.lineTo(w * 0.9, 0);
  } else if (shape === 'STILETTO') {
    ctx.moveTo(-w * 0.9, 0);
    ctx.lineTo(-w * 0.85, -h * 0.36);
    ctx.quadraticCurveTo(-w * 0.62, -h * 0.76, 0, -h);
    ctx.quadraticCurveTo(w * 0.62, -h * 0.76, w * 0.85, -h * 0.36);
    ctx.lineTo(w * 0.9, 0);
  } else if (shape === 'ALMENDRA') {
    // Paredes laterales rectas hasta ~42% de altura antes de afinar suavemente (cero conos triangulares)
    ctx.moveTo(-w * 0.9, 0);
    ctx.lineTo(-w * 0.94, -h * 0.42);
    ctx.bezierCurveTo(-w * 0.92, -h * 0.78, -w * 0.42, -h, 0, -h);
    ctx.bezierCurveTo(w * 0.42, -h, w * 0.92, -h * 0.78, w * 0.94, -h * 0.42);
    ctx.lineTo(w * 0.9, 0);
  } else {
    // NATURAL anatómica: laterales paralelos y borde libre ovalado natural
    ctx.moveTo(-w * 0.9, 0);
    ctx.lineTo(-w * 0.96, -h * 0.58);
    ctx.bezierCurveTo(-w * 0.96, -h * 0.94, -w * 0.46, -h, 0, -h);
    ctx.bezierCurveTo(w * 0.46, -h, w * 0.96, -h * 0.94, w * 0.96, -h * 0.58);
    ctx.lineTo(w * 0.9, 0);
  }
  ctx.quadraticCurveTo(0, 4.5, -w * 0.9, 0);
  ctx.closePath();
}

/**
 * Render fotográfico realista en capa offscreen con cutícula difuminada,
 * shaders vectoriales de salón (sin aplastar fotos completas) y fusión lumínica en piel.
 */
function renderRealisticNailOnCtx(
  targetCtx: CanvasRenderingContext2D,
  anchor: NailAnchor,
  globalScale: number,
  params: NailDesignParams,
  hasRealPhoto: boolean
) {
  const { w, h } = getNailDimensions(anchor, globalScale, params);
  const accent = params.accentHex || '#FFFFFF';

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

  // Base pigmentada limpia
  nCtx.fillStyle = params.colorHex;
  nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);

  const d = params.design;
  if (d === 'FRANCES_CLASICO' || d === 'MICRO_FRANCES' || d === 'FRANCES_COLOR') {
    const baseTone = d === 'MICRO_FRANCES' || d === 'FRANCES_CLASICO' ? params.colorHex || '#F5DCE0' : params.colorHex;
    const tipColor = accent || '#FFFFFF';
    nCtx.fillStyle = baseTone;
    nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
    const tipDepth = d === 'MICRO_FRANCES' ? 0.80 : 0.68;
    nCtx.fillStyle = tipColor;
    nCtx.beginPath();
    nCtx.moveTo(-w - 1, -h * tipDepth);
    nCtx.quadraticCurveTo(0, -h * (tipDepth - 0.12), w + 1, -h * tipDepth);
    nCtx.lineTo(w + 1, -h - 2);
    nCtx.lineTo(-w - 1, -h - 2);
    nCtx.closePath();
    nCtx.fill();
  } else if (d === 'BABY_BOOMER') {
    const bb = nCtx.createLinearGradient(0, 0, 0, -h);
    bb.addColorStop(0, params.colorHex);
    bb.addColorStop(0.55, rgba(params.colorHex, 0.45));
    bb.addColorStop(1, accent || '#FFF9FA');
    nCtx.fillStyle = bb;
    nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
  } else if (d === 'AURA_OMBRE') {
    const aura = nCtx.createRadialGradient(0, -h * 0.52, w * 0.08, 0, -h * 0.52, Math.max(w, h) * 0.72);
    aura.addColorStop(0, accent || '#FCE8EE');
    aura.addColorStop(1, rgba(params.colorHex, 0));
    nCtx.fillStyle = aura;
    nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
  } else if (d === 'CAT_EYE') {
    const cat = nCtx.createLinearGradient(-w, -h * 0.85, w, -h * 0.15);
    cat.addColorStop(0, 'rgba(0,0,0,0)');
    cat.addColorStop(0.42, rgba(accent, 0.25));
    cat.addColorStop(0.5, rgba(accent, 0.85));
    cat.addColorStop(0.58, rgba(accent, 0.25));
    cat.addColorStop(1, 'rgba(0,0,0,0)');
    nCtx.fillStyle = cat;
    nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);
  } else if (d === 'DETALLE_ORO') {
    nCtx.fillStyle = accent || '#E8C364';
    nCtx.beginPath();
    nCtx.arc(w * 0.22, -h * 0.65, w * 0.15, 0, Math.PI * 2);
    nCtx.arc(-w * 0.18, -h * 0.42, w * 0.11, 0, Math.PI * 2);
    nCtx.fill();
  } else if (d === 'MARMOL' || d === 'MINIMAL_ART') {
    nCtx.strokeStyle = rgba(accent || '#FFFFFF', 0.72);
    nCtx.lineWidth = 1.1;
    nCtx.beginPath();
    nCtx.moveTo(-w * 0.62, -h * 0.25);
    nCtx.bezierCurveTo(0, -h * 0.45, -w * 0.15, -h * 0.72, w * 0.65, -h * 0.82);
    nCtx.stroke();
  }

  // Volumen 3D natural (curvatura C lateral sutil)
  const cyl = nCtx.createLinearGradient(-w, 0, w, 0);
  cyl.addColorStop(0, 'rgba(0,0,0,0.22)');
  cyl.addColorStop(0.24, 'rgba(255,255,255,0.08)');
  cyl.addColorStop(0.76, 'rgba(0,0,0,0.03)');
  cyl.addColorStop(1, 'rgba(0,0,0,0.24)');
  nCtx.fillStyle = cyl;
  nCtx.fillRect(-w - 2, -h - 2, w * 2 + 4, h + 12);

  // Reflejo cristal tipo gel realista (excepto mate)
  if (d !== 'LISO_MATE') {
    const glossAlpha = d === 'GLAZED_PERLA' ? 0.68 : 0.48;
    nCtx.strokeStyle = `rgba(255,255,255,${glossAlpha})`;
    nCtx.lineWidth = Math.max(1.2, w * 0.13);
    nCtx.lineCap = 'round';
    nCtx.beginPath();
    nCtx.moveTo(-w * 0.34, -h * 0.24);
    nCtx.quadraticCurveTo(-w * 0.38, -h * 0.56, -w * 0.14, -h * 0.78);
    nCtx.stroke();
  }

  // Soft feathering en la cutícula (se funde suavemente con el pliegue del dedo)
  nCtx.globalCompositeOperation = 'destination-out';
  const cutFade = nCtx.createLinearGradient(0, 6, 0, -h * 0.20);
  cutFade.addColorStop(0, 'rgba(0,0,0,0.95)');
  cutFade.addColorStop(1, 'rgba(0,0,0,0)');
  nCtx.fillStyle = cutFade;
  nCtx.fillRect(-w - 2, -h * 0.24, w * 2 + 4, h * 0.34);

  nCtx.restore();

  targetCtx.save();
  targetCtx.translate(anchor.x, anchor.y);
  targetCtx.rotate(anchor.angle);
  targetCtx.shadowColor = 'rgba(28, 16, 14, 0.16)';
  targetCtx.shadowBlur = 3;
  targetCtx.shadowOffsetY = 1;
  targetCtx.globalAlpha = hasRealPhoto ? 0.84 : 0.94;
  targetCtx.drawImage(nailCanvas, -boxW / 2, -(boxH - pad));

  if (hasRealPhoto) {
    targetCtx.shadowColor = 'transparent';
    targetCtx.globalCompositeOperation = 'multiply';
    targetCtx.globalAlpha = 0.18;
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
  const alpha = params.technique === 'HENNA' || params.technique === 'HIBRIDO' ? 0.56 : 0.40;
  const archDelta = params.arch === 'ARQUEADA' ? -2.2 : params.arch === 'RECTA' ? 1.8 : 0;

  const browBuf = document.createElement('canvas');
  browBuf.width = CANVAS_W;
  browBuf.height = CANVAS_H;
  const bCtx = browBuf.getContext('2d')!;

  const drawOne = (pts: Array<{ x: number; y: number }>) => {
    if (!pts || pts.length < 3) return;
    bCtx.save();
    bCtx.filter = 'blur(2.4px)';
    bCtx.fillStyle = rgba(params.pigmentHex, alpha);
    bCtx.beginPath();

    if (pts.length >= 8) {
      // Polígono anatómico real de 10 puntos (superior + inferior) pegado a la ceja real
      pts.forEach((pt, idx) => {
        const yOff = idx >= 1 && idx <= 3 ? archDelta : 0;
        if (idx === 0) bCtx.moveTo(pt.x, pt.y + yOff);
        else bCtx.lineTo(pt.x, pt.y + yOff);
      });
      bCtx.closePath();
    } else {
      const p0 = pts[0];
      const pMid = pts[Math.floor(pts.length / 2)];
      const pEnd = pts[pts.length - 1];
      bCtx.moveTo(p0.x, p0.y - 4);
      bCtx.quadraticCurveTo(pMid.x, pMid.y - 6 + archDelta, pEnd.x, pEnd.y - 2);
      bCtx.quadraticCurveTo(pMid.x, pMid.y + 4, p0.x, p0.y + 4);
      bCtx.closePath();
    }
    bCtx.fill();
    bCtx.restore();
  };

  if (anchors.leftBrow) drawOne(anchors.leftBrow);
  if (anchors.rightBrow) drawOne(anchors.rightBrow);

  ctx.save();
  ctx.globalCompositeOperation = 'multiply';
  ctx.drawImage(browBuf, 0, 0);
  ctx.restore();
}

function drawLashOverlay(ctx: CanvasRenderingContext2D, anchors: DetectedAnchors, params: LashDesignParams) {
  const curlFactor: Record<string, number> = { J: 0.14, B: 0.17, C: 0.21, CC: 0.24, D: 0.28, L: 0.26 };
  const baseFactor = curlFactor[params.curl] || 0.20;
  const density = params.effect === 'VOLUMEN' ? 32 : params.effect === 'HIBRIDA' ? 26 : 20;

  const drawForEye = (lid: Array<{ x: number; y: number }>) => {
    if (!lid || lid.length < 3) return;
    const eyeSpan = Math.hypot(lid[lid.length - 1].x - lid[0].x, lid[lid.length - 1].y - lid[0].y);
    // Largo anatómico real proporcional al ojo (6 a 17 px máx, nunca bloques gruesos)
    const baseLen = clamp(eyeSpan * baseFactor, 6, 17);

    ctx.save();
    ctx.lineCap = 'round';

    // Delineado sutil en raíz de pestañas (tightline)
    ctx.strokeStyle = rgba(params.toneHex || '#1C1817', 0.42);
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    lid.forEach((p, idx) => (idx === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
    ctx.stroke();

    // Fibras cónicas finas y difuminadas hacia la punta
    for (let i = 0; i < density; i++) {
      const t = i / (density - 1);
      const idxFloat = t * (lid.length - 1);
      const i0 = Math.min(lid.length - 2, Math.floor(idxFloat));
      const frac = idxFloat - i0;
      const sx = lid[i0].x + (lid[i0 + 1].x - lid[i0].x) * frac;
      const sy = lid[i0].y + (lid[i0 + 1].y - lid[i0].y) * frac;
      const isFoxy = params.effect === 'CAT_EYE' || params.effect === 'FOXY' || params.effect === 'WET';
      const outerBoost = isFoxy ? 0.55 + t * 0.55 : 0.72 + Math.sin(t * Math.PI) * 0.38;
      const len = baseLen * outerBoost;
      const spreadX = (t - 0.45) * (eyeSpan * 0.14);
      const tx = sx + spreadX;
      const ty = sy - len;

      const grad = ctx.createLinearGradient(sx, sy, tx, ty);
      grad.addColorStop(0, rgba(params.toneHex || '#1C1817', 0.78));
      grad.addColorStop(0.65, rgba(params.toneHex || '#1C1817', 0.42));
      grad.addColorStop(1, rgba(params.toneHex || '#1C1817', 0.0));
      ctx.strokeStyle = grad;
      ctx.lineWidth = params.effect === 'VOLUMEN' ? 0.95 : 0.65;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.quadraticCurveTo(sx + spreadX * 0.45, sy - len * 0.55, tx, ty);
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
  private bufW = CANVAS_W;
  private bufH = CANVAS_H;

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

  public getBufferSize(): { width: number; height: number } {
    return { width: this.bufW, height: this.bufH };
  }

  private drawSourceBase(
    ctx: CanvasRenderingContext2D,
    vertical: VerticalCode,
    userCanvas: HTMLCanvasElement | null
  ) {
    if (userCanvas) {
      // Mantiene proporción 100% exacta de la foto del usuario (sin recortes ni aplastamiento)
      ctx.drawImage(userCanvas, 0, 0, this.bufW, this.bufH);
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
    const nextW = userCanvas ? userCanvas.width : CANVAS_W;
    const nextH = userCanvas ? userCanvas.height : CANVAS_H;
    this.bufW = nextW;
    this.bufH = nextH;

    if (this.beforeBuf.width !== nextW || this.beforeBuf.height !== nextH) {
      this.beforeBuf.width = nextW;
      this.beforeBuf.height = nextH;
      this.afterBuf.width = nextW;
      this.afterBuf.height = nextH;
    }

    const bCtx = this.beforeBuf.getContext('2d')!;
    const aCtx = this.afterBuf.getContext('2d')!;

    bCtx.clearRect(0, 0, nextW, nextH);
    this.drawSourceBase(bCtx, vertical, userCanvas);

    aCtx.clearRect(0, 0, nextW, nextH);
    if (userCanvas) {
      // AI-First: sobre fotos reales nunca dibujamos stickers 2D de fantasía; solo mostramos foto limpia o resultado Cloud IA
      if (this.hdOverrideImg) {
        aCtx.drawImage(this.hdOverrideImg, 0, 0, nextW, nextH);
      } else {
        this.drawSourceBase(aCtx, vertical, userCanvas);
      }
      return;
    }

    this.drawSourceBase(aCtx, vertical, null);
    if (vertical === 'NAIL_STUDIO') {
      anchors.nails.forEach((n) => {
        renderRealisticNailOnCtx(aCtx, n, anchors.globalScale, params.nail, false);
      });
    } else if (vertical === 'BROW_STUDIO') {
      drawBrowOverlay(aCtx, anchors, params.brow);
    } else if (vertical === 'LASH_STUDIO') {
      drawLashOverlay(aCtx, anchors, params.lash);
    } else if (vertical === 'HAIR_STUDIO') {
      drawHairColorLayer(aCtx, anchors, params.hair, false);
    } else if (vertical === 'BARBER_STUDIO') {
      aCtx.save();
      aCtx.fillStyle = rgba('#231F20', 0.14);
      aCtx.beginPath();
      aCtx.ellipse(CANVAS_W * 0.5, CANVAS_H * 0.28, 120, 75, 0, 0, Math.PI * 2);
      aCtx.fill();
      aCtx.restore();
    }
  }

  /**
   * Dibuja Split Antes/Después + Zoom de detalle (1x–3x) y Paneo sobre la foto real.
   */
  public compositeSplit(
    targetCanvas: HTMLCanvasElement,
    splitPct: number,
    _activeGuideAnchor: NailAnchor | null = null,
    _params?: NailDesignParams,
    zoom = 1,
    panX = 0.5,
    panY = 0.5
  ) {
    const w = this.bufW;
    const h = this.bufH;
    if (targetCanvas.width !== w || targetCanvas.height !== h) {
      targetCanvas.width = w;
      targetCanvas.height = h;
    }
    const ctx = targetCanvas.getContext('2d');
    if (!ctx) return;

    const z = clamp(zoom, 1, 3.5);
    const cropW = w / z;
    const cropH = h / z;
    const sx = clamp(panX * w - cropW / 2, 0, Math.max(0, w - cropW));
    const sy = clamp(panY * h - cropH / 2, 0, Math.max(0, h - cropH));

    const splitX = Math.round((clamp(splitPct, 0, 100) / 100) * w);
    ctx.clearRect(0, 0, w, h);
    ctx.drawImage(this.beforeBuf, sx, sy, cropW, cropH, 0, 0, w, h);

    ctx.save();
    ctx.beginPath();
    ctx.rect(splitX, 0, w - splitX, h);
    ctx.clip();
    ctx.drawImage(this.afterBuf, sx, sy, cropW, cropH, 0, 0, w, h);
    ctx.restore();

    if (splitPct > 2 && splitPct < 98) {
      ctx.save();
      ctx.strokeStyle = 'rgba(255,255,255,0.92)';
      ctx.lineWidth = Math.max(2, w * 0.003);
      ctx.beginPath();
      ctx.moveTo(splitX, 0);
      ctx.lineTo(splitX, h);
      ctx.stroke();

      const radius = Math.max(15, w * 0.025);
      ctx.fillStyle = 'rgba(255,255,255,0.95)';
      ctx.shadowColor = 'rgba(0,0,0,0.22)';
      ctx.shadowBlur = 10;
      ctx.beginPath();
      ctx.arc(splitX, h * 0.5, radius, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowColor = 'transparent';
      ctx.fillStyle = '#1F1A18';
      ctx.font = `600 ${Math.round(radius * 0.75)}px sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('⇄', splitX, h * 0.5 + 0.5);
      ctx.restore();
    }
  }

  public exportAfterSnapshot(): string {
    return this.afterBuf.toDataURL('image/jpeg', 0.9);
  }

  public exportBinaryMaskBase64(
    vertical: VerticalCode,
    anchors: DetectedAnchors,
    params: AllDesignParams
  ): string {
    const mCanvas = document.createElement('canvas');
    mCanvas.width = this.bufW;
    mCanvas.height = this.bufH;
    const ctx = mCanvas.getContext('2d')!;
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, this.bufW, this.bufH);

    if (vertical === 'NAIL_STUDIO') {
      anchors.nails.forEach((n) => {
        const { w, h } = getNailDimensions(n, anchors.globalScale, params.nail);
        ctx.save();
        ctx.translate(n.x, n.y);
        ctx.rotate(n.angle);
        traceNailPath(ctx, params.nail.shape, w, h);
        ctx.fillStyle = '#FFFFFF';
        ctx.fill();
        ctx.restore();
      });
    } else if (vertical === 'BROW_STUDIO') {
      ctx.fillStyle = '#FFFFFF';
      [anchors.leftBrow, anchors.rightBrow].forEach((pts) => {
        if (!pts || pts.length < 3) return;
        ctx.beginPath();
        pts.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y)));
        ctx.closePath();
        ctx.fill();
      });
    } else if (vertical === 'HAIR_STUDIO' && anchors.hairMaskCanvas) {
      ctx.drawImage(anchors.hairMaskCanvas, 0, 0, this.bufW, this.bufH);
    } else {
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.ellipse(this.bufW * 0.5, this.bufH * 0.38, this.bufW * 0.16, this.bufH * 0.08, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    return mCanvas.toDataURL('image/png');
  }
}
