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
  const [sharpnessVal, setSharpnessVal] = useState(0);
  const [progress, setProgress] = useState(0);
  const [hint, setHint] = useState(
    isNail ? 'Acerca tus dedos al centro y espera el enfoque' : 'Centra tu rostro cerca con buena luz'
  );
  const [cameraError, setCameraError] = useState<string | null>(null);

  useEffect(() => {
    setFacing(vertical === 'NAIL_STUDIO' ? 'environment' : 'user');
  }, [vertical]);

  useEffect(() => {
    if (!open) return;
    capturedRef.current = false;
    stableHitsRef.current = 0;
    lastCenterRef.current = null;
    setAligned(false);
    setProgress(0);
    setSharpnessVal(0);
    setCameraError(null);

    let cancelled = false;
    async function bootCamera() {
      if (!navigator.mediaDevices?.getUserMedia) {
        setCameraError('Tu navegador no permite cámara directa.');
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: {
            facingMode: facing,
            width: { ideal: 1440 },
            height: { ideal: 1920 },
          },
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
          onToast('Foto nítida capturada');
          onCaptureBlob(blob);
        }
      },
      'image/jpeg',
      0.93
    );
  }

  // Bucle de enfoque real Laplaciano + quietud (sin siluetas rígidas): captura automática al enfocar nítido
  useEffect(() => {
    if (!open || cameraError) return;
    let timer: number | null = null;
    let active = true;
    lastCenterRef.current = null;
    stableHitsRef.current = 0;

    async function tick() {
      if (!active || capturedRef.current) return;
      const vid = videoRef.current;
      if (vid && vid.readyState >= 2) {
        const res = await analyzeLiveFramingOnVideo(vertical, vid, facing === 'user');
        if (!active || capturedRef.current) return;
        setSharpnessVal(res.sharpness);

        if (autoCapture) {
          let isSteady = false;
          if (res.aligned && res.sharp && res.center) {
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

          if (res.aligned && res.sharp && isSteady) {
            stableHitsRef.current += 1;
            setAligned(true);
            setProgress(Math.min(100, Math.round((stableHitsRef.current / 3) * 100)));
            const rem = Math.max(1, 3 - stableHitsRef.current);
            setHint(stableHitsRef.current >= 3 ? '¡Enfoque listo!' : `Enfoque nítido · Mantén (${rem})`);
            if (stableHitsRef.current >= 3) {
              triggerCapture();
              return;
            }
          } else {
            stableHitsRef.current = 0;
            setAligned(false);
            setProgress(0);
            setHint(res.aligned && res.sharp ? 'Mantén firme un instante...' : res.hint);
          }
        }
      }
      if (active && !capturedRef.current) {
        timer = window.setTimeout(tick, 340);
      }
    }

    timer = window.setTimeout(tick, 1400);
    return () => {
      active = false;
      if (timer) clearTimeout(timer);
    };
  }, [open, vertical, facing, autoCapture, cameraError]);

  if (!open) return null;

  const cornerCls = aligned ? 'border-emerald-400' : 'border-white/75';

  return (
    <div className="fixed inset-0 z-[70] bg-black flex flex-col justify-between select-none">
      {/* Visor limpio en relación nativa */}
      <video
        ref={videoRef}
        autoPlay
        playsInline
        muted
        className={`absolute inset-0 w-full h-full object-cover ${facing === 'user' ? '-scale-x-100' : ''}`}
      />

      {/* Marco profesional minimalista con esquinas de enfoque (cero siluetas rígidas ni garabatos) */}
      <div className="absolute inset-0 pointer-events-none flex items-center justify-center p-8">
        <div className="relative w-full max-w-[330px] aspect-[3/4]">
          <span className={`absolute top-0 left-0 w-9 h-9 border-t-[3px] border-l-[3px] rounded-tl-2xl transition-colors ${cornerCls}`} />
          <span className={`absolute top-0 right-0 w-9 h-9 border-t-[3px] border-r-[3px] rounded-tr-2xl transition-colors ${cornerCls}`} />
          <span className={`absolute bottom-0 left-0 w-9 h-9 border-b-[3px] border-l-[3px] rounded-bl-2xl transition-colors ${cornerCls}`} />
          <span className={`absolute bottom-0 right-0 w-9 h-9 border-b-[3px] border-r-[3px] rounded-br-2xl transition-colors ${cornerCls}`} />

          {/* Aro central discreto de enfoque */}
          <div className="absolute inset-0 flex items-center justify-center">
            <div
              className={`w-16 h-16 rounded-full border transition-all duration-200 ${
                aligned
                  ? 'border-emerald-400 scale-105 bg-emerald-400/10'
                  : 'border-white/35 scale-100'
              }`}
            />
          </div>
        </div>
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
          className={`px-3.5 py-1.5 rounded-full text-xs font-semibold backdrop-blur-md flex items-center gap-1.5 max-w-[66%] truncate ${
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

      {/* Barra inferior con progreso de enfoque + disparador táctil */}
      <div className="relative z-10 p-5 pb-7 bg-gradient-to-t from-black/80 via-black/40 to-transparent space-y-3">
        <div className="flex items-center justify-center gap-2 text-[11px] text-white/75">
          <span>Nitidez: {sharpnessVal >= 120 ? 'Óptima' : 'Ajustando enfoque...'}</span>
        </div>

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
