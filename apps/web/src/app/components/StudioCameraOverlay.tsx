import React, { useEffect, useRef, useState } from 'react';
import { Camera, RefreshCw, Sparkles, Upload, X } from 'lucide-react';
import type { VerticalCode } from '../types';
import { analyzeLiveFramingOnVideo } from '../visionEngine';

interface Props {
  open: boolean;
  vertical: VerticalCode;
  onCaptureBlob: (blob: Blob) => void;
  onUploadInstead: () => void;
  onClose: () => void;
  onToast: (msg: string) => void;
}

export function StudioCameraOverlay({ open, vertical, onCaptureBlob, onUploadInstead, onClose, onToast }: Props) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const capturedRef = useRef(false);
  const stableHitsRef = useRef(0);
  const lastCenterRef = useRef<{ x: number; y: number } | null>(null);

  const isNail = vertical === 'NAIL_STUDIO';
  const [facing, setFacing] = useState<'environment' | 'user'>(isNail ? 'environment' : 'user');
  const [autoCapture, setAutoCapture] = useState(true);
  const [aligned, setAligned] = useState(false);
  const [progress, setProgress] = useState(0);
  const [hint, setHint] = useState(
    isNail ? 'Coloca tu mano abierta dentro de la silueta' : 'Centra tu rostro dentro del óvalo'
  );
  const [cameraError, setCameraError] = useState<string | null>(null);

  useEffect(() => {
    setFacing(vertical === 'NAIL_STUDIO' ? 'environment' : 'user');
  }, [vertical]);

  useEffect(() => {
    if (!open) return;
    capturedRef.current = false;
    stableHitsRef.current = 0;
    setAligned(false);
    setProgress(0);
    setCameraError(null);

    let cancelled = false;
    async function bootCamera() {
      if (!navigator.mediaDevices?.getUserMedia) {
        setCameraError('Tu navegador no permite cámara directa.');
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: facing, width: { ideal: 1280 }, height: { ideal: 960 } },
          audio: false,
        });
        if (cancelled) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }
        streamRef.current = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play().catch(() => {});
        }
      } catch {
        if (!cancelled) {
          setCameraError('No pudimos abrir la cámara. Usa "Elegir de galería" o revisa permisos.');
        }
      }
    }
    bootCamera();

    return () => {
      cancelled = true;
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
        streamRef.current = null;
      }
    };
  }, [open, facing]);

  function triggerCapture() {
    const vid = videoRef.current;
    if (!vid || capturedRef.current || !vid.videoWidth) return;
    capturedRef.current = true;
    const c = document.createElement('canvas');
    c.width = vid.videoWidth;
    c.height = vid.videoHeight;
    const ctx = c.getContext('2d')!;
    if (facing === 'user') {
      ctx.translate(c.width, 0);
      ctx.scale(-1, 1);
    }
    ctx.drawImage(vid, 0, 0, c.width, c.height);
    c.toBlob(
      (blob) => {
        if (blob) {
          onToast('Foto capturada');
          onCaptureBlob(blob);
        }
      },
      'image/jpeg',
      0.92
    );
  }

  // Bucle inteligente de guía y auto-captura MediaPipe con warmup 1.6s y quietud real (4 lecturas estables)
  useEffect(() => {
    if (!open || cameraError) return;
    let timer: number | null = null;
    let active = true;
    lastCenterRef.current = null;
    stableHitsRef.current = 0;

    async function tick() {
      if (!active || capturedRef.current) return;
      const vid = videoRef.current;
      if (vid && vid.readyState >= 2 && autoCapture) {
        const res = await analyzeLiveFramingOnVideo(vertical, vid, facing === 'user');
        if (!active || capturedRef.current) return;

        let isSteady = false;
        if (res.aligned && res.center) {
          if (lastCenterRef.current) {
            const moveDist = Math.hypot(
              res.center.x - lastCenterRef.current.x,
              res.center.y - lastCenterRef.current.y
            );
            isSteady = moveDist < 0.025;
          } else {
            isSteady = true;
          }
          lastCenterRef.current = res.center;
        } else {
          lastCenterRef.current = null;
        }

        if (res.aligned && isSteady) {
          stableHitsRef.current += 1;
          setAligned(true);
          const remaining = Math.max(1, 4 - stableHitsRef.current);
          setHint(
            stableHitsRef.current >= 4
              ? '¡Capturando ahora!'
              : `${res.hint} (${remaining})`
          );
          setProgress(Math.min(100, stableHitsRef.current * 25));
          if (stableHitsRef.current >= 4) {
            triggerCapture();
            return;
          }
        } else {
          stableHitsRef.current = 0;
          setAligned(false);
          setProgress(0);
          setHint(res.aligned ? 'Mantén la mano o rostro más quieto...' : res.hint);
        }
      }
      if (active && !capturedRef.current) {
        timer = window.setTimeout(tick, 350);
      }
    }

    // Espera 1.6s iniciales antes de empezar auto-captura para dejar acomodar el teléfono
    timer = window.setTimeout(tick, 1600);
    return () => {
      active = false;
      if (timer) clearTimeout(timer);
    };
  }, [open, vertical, facing, autoCapture, cameraError]);

  if (!open) return null;

  const strokeColor = aligned ? '#34D399' : 'rgba(255,255,255,0.78)';

  return (
    <div className="fixed inset-0 z-[70] bg-black flex flex-col justify-between select-none">
      {/* Visor a pantalla completa 100dvh */}
      <video
        ref={videoRef}
        autoPlay
        playsInline
        muted
        className={`absolute inset-0 w-full h-full object-cover ${facing === 'user' ? '-scale-x-100' : ''}`}
      />

      {/* Sombra oscurecida exterior + Silueta guía translúcida */}
      <div className="absolute inset-0 pointer-events-none flex items-center justify-center">
        {isNail ? (
          <svg viewBox="0 0 360 480" className="w-[88vw] max-w-[380px] h-[64vh] drop-shadow-[0_0_16px_rgba(0,0,0,0.45)]">
            {/* Silueta anatómica de mano abierta con 5 dedos para guiar ubicación y tamaño */}
            <path
              d="M116 420 L114 316 L68 274 C58 264 62 248 76 250 L112 276 L112 162 C112 146 134 146 134 162 L138 242 L154 118 C156 102 180 102 182 118 L184 236 L204 128 C206 112 228 114 228 130 L226 244 L250 176 C255 162 276 168 272 184 L244 300 L242 420"
              fill={aligned ? 'rgba(52, 211, 153, 0.12)' : 'rgba(255, 255, 255, 0.06)'}
              stroke={strokeColor}
              strokeWidth="3"
              strokeDasharray={aligned ? 'none' : '8 6'}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        ) : (
          <svg viewBox="0 0 320 420" className="w-[82vw] max-w-[340px] h-[58vh] drop-shadow-[0_0_16px_rgba(0,0,0,0.45)]">
            {/* Óvalo guía facial + línea sutil de altura de ojos/cejas */}
            <ellipse
              cx="160"
              cy="205"
              rx="108"
              ry="148"
              fill={aligned ? 'rgba(52, 211, 153, 0.10)' : 'rgba(255, 255, 255, 0.05)'}
              stroke={strokeColor}
              strokeWidth="3"
              strokeDasharray={aligned ? 'none' : '8 6'}
            />
            <path
              d="M95 178 L225 178 M160 95 L160 310"
              stroke={aligned ? 'rgba(52,211,153,0.45)' : 'rgba(255,255,255,0.28)'}
              strokeWidth="1.5"
              strokeDasharray="4 4"
            />
          </svg>
        )}
      </div>

      {/* Barra superior */}
      <div className="relative z-10 p-4 flex items-center justify-between gap-2 bg-gradient-to-b from-black/70 to-transparent">
        <button
          type="button"
          onClick={onClose}
          className="w-10 h-10 rounded-full bg-black/50 backdrop-blur-md text-white flex items-center justify-center"
          aria-label="Cerrar cámara"
        >
          <X className="w-5 h-5" />
        </button>

        <div
          className={`px-3.5 py-1.5 rounded-full text-xs font-semibold backdrop-blur-md flex items-center gap-1.5 max-w-[65%] truncate ${
            aligned ? 'bg-emerald-500/90 text-white' : 'bg-black/60 text-white'
          }`}
        >
          <Sparkles className="w-3.5 h-3.5 shrink-0" />
          <span className="truncate">{cameraError || hint}</span>
        </div>

        <button
          type="button"
          onClick={() => setAutoCapture((v) => !v)}
          className={`px-3 py-1.5 rounded-full text-[11px] font-semibold backdrop-blur-md ${
            autoCapture ? 'bg-white text-[#1F1A18]' : 'bg-black/50 text-white/80'
          }`}
        >
          Auto {autoCapture ? 'ON' : 'OFF'}
        </button>
      </div>

      {/* Error si no hay cámara disponible */}
      {cameraError && (
        <div className="relative z-10 mx-6 my-auto p-5 rounded-3xl bg-white/95 text-center space-y-3">
          <p className="text-sm font-semibold text-[#1F1A18]">{cameraError}</p>
          <button
            type="button"
            onClick={() => {
              onClose();
              onUploadInstead();
            }}
            className="w-full min-h-[46px] rounded-2xl bg-[var(--brand-primary)] text-white text-xs font-semibold"
          >
            Elegir foto desde galería
          </button>
        </div>
      )}

      {/* Barra inferior con disparador táctil grande y barra de progreso */}
      <div className="relative z-10 p-5 pb-7 bg-gradient-to-t from-black/80 via-black/40 to-transparent space-y-3">
        {autoCapture && progress > 0 && (
          <div className="w-48 h-1.5 mx-auto rounded-full bg-white/25 overflow-hidden">
            <div className="h-full bg-emerald-400 transition-all duration-200" style={{ width: `${progress}%` }} />
          </div>
        )}

        <div className="flex items-center justify-around max-w-md mx-auto">
          <button
            type="button"
            onClick={() => {
              onClose();
              onUploadInstead();
            }}
            className="flex flex-col items-center gap-1 text-white/90 text-[11px] font-medium min-w-[64px]"
          >
            <span className="w-11 h-11 rounded-full bg-white/15 backdrop-blur-md flex items-center justify-center">
              <Upload className="w-4 h-4" />
            </span>
            Galería
          </button>

          <button
            type="button"
            onClick={triggerCapture}
            className="w-18 h-18 rounded-full border-4 border-white p-1 flex items-center justify-center active:scale-95 transition-transform"
            aria-label="Capturar foto"
          >
            <span
              className={`w-14 h-14 rounded-full flex items-center justify-center ${
                aligned ? 'bg-emerald-400 text-[#1F1A18]' : 'bg-white text-[#1F1A18]'
              }`}
            >
              <Camera className="w-6 h-6" />
            </span>
          </button>

          <button
            type="button"
            onClick={() => setFacing((f) => (f === 'user' ? 'environment' : 'user'))}
            className="flex flex-col items-center gap-1 text-white/90 text-[11px] font-medium min-w-[64px]"
          >
            <span className="w-11 h-11 rounded-full bg-white/15 backdrop-blur-md flex items-center justify-center">
              <RefreshCw className="w-4 h-4" />
            </span>
            Voltear
          </button>
        </div>
      </div>
    </div>
  );
}
