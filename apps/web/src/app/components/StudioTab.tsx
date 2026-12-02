import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Drawer } from 'vaul';
import {
  Camera,
  Check,
  ImagePlus,
  Palette,
  RotateCcw,
  Scissors,
  SlidersHorizontal,
  Sparkles,
  Upload,
} from 'lucide-react';
import { computeDesignAndVisualParams } from '../designBriefHelper';
import { getOrInitAnchors, useAppStore } from '../store';
import { BarberCutGlyph, BrowArchGlyph, LashCurlGlyph, NailShapeGlyph } from '../svgIcons';
import {
  BeforeAfterStudioRenderer,
  CANVAS_H,
  CANVAS_W,
  detectLandmarksOnPhoto,
  downscaleImageFile,
} from '../visionEngine';

type SheetKind = null | 'shape' | 'design' | 'color' | 'services';

interface StudioTabProps {
  rendererRef: React.MutableRefObject<BeforeAfterStudioRenderer | null>;
  onProceedToBooking: () => void;
  onToast: (msg: string) => void;
}

export function StudioTab({ rendererRef, onProceedToBooking, onToast }: StudioTabProps) {
  const store = useAppStore();
  const {
    bootstrap,
    activeVertical,
    selectedServiceIds,
    nail,
    brow,
    lash,
    hair,
    barber,
    skin,
    userPhotoCanvas,
    inspirationDataUrl,
    selectedNailIdx,
    splitPct,
    aiStatusText,
  } = store;

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const photoInputRef = useRef<HTMLInputElement | null>(null);
  const inspInputRef = useRef<HTMLInputElement | null>(null);
  const rafRef = useRef<number | null>(null);
  const draggingNailRef = useRef<number>(-1);
  const camStreamRef = useRef<MediaStream | null>(null);

  const [openSheet, setOpenSheet] = useState<SheetKind>(null);
  const [cameraActive, setCameraActive] = useState(false);
  const [privacyModalAction, setPrivacyModalAction] = useState<null | 'camera' | 'upload'>(null);
  const [consentPhoto, setConsentPhoto] = useState(false);
  const [consentDelete, setConsentDelete] = useState(false);
  const [analyzingAi, setAnalyzingAi] = useState(false);

  if (!rendererRef.current) {
    rendererRef.current = new BeforeAfterStudioRenderer();
  }

  const anchors = getOrInitAnchors(store, activeVertical);
  const catalog = bootstrap?.studio_catalog || {};
  const vCatalog = catalog[activeVertical] || null;
  const verticalServices = (bootstrap?.services || []).filter((s) => s.vertical_code === activeVertical);

  const { brief, visualParams, selectedColorName } = useMemo(
    () =>
      computeDesignAndVisualParams({
        activeVertical,
        catalog,
        nail,
        brow,
        lash,
        hair,
        barber,
        skin,
      }),
    [activeVertical, catalog, nail, brow, lash, hair, barber, skin]
  );

  // Actualizar buffers Antes / Después solo cuando cambian diseño/foto/anclas
  useEffect(() => {
    const renderer = rendererRef.current;
    if (!renderer || !canvasRef.current) return;
    if (activeVertical === 'BARBER_STUDIO' || activeVertical === 'SKIN_STUDIO') return;
    renderer.updateBuffers(activeVertical, userPhotoCanvas, anchors, visualParams, selectedNailIdx);
    renderer.compositeSplit(canvasRef.current, splitPct);
  }, [activeVertical, userPhotoCanvas, anchors, visualParams, selectedNailIdx]);

  // Compositor 60fps para el slider Antes/Después (~1ms por frame vía rAF)
  useEffect(() => {
    const renderer = rendererRef.current;
    const target = canvasRef.current;
    if (!renderer || !target) return;
    if (activeVertical === 'BARBER_STUDIO' || activeVertical === 'SKIN_STUDIO') return;
    if (rafRef.current) cancelAnimationFrame(rafRef.current);
    rafRef.current = requestAnimationFrame(() => {
      renderer.compositeSplit(target, splitPct);
    });
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [splitPct, activeVertical]);

  useEffect(() => {
    return () => stopCamera();
  }, []);

  function stopCamera() {
    if (camStreamRef.current) {
      camStreamRef.current.getTracks().forEach((t) => t.stop());
      camStreamRef.current = null;
    }
    setCameraActive(false);
  }

  function requestPhotoPrivacy(action: 'camera' | 'upload') {
    if (userPhotoCanvas) {
      if (action === 'camera') startCamera();
      else photoInputRef.current?.click();
      return;
    }
    setConsentPhoto(false);
    setConsentDelete(false);
    setPrivacyModalAction(action);
  }

  async function confirmPrivacyAndProceed() {
    if (!consentPhoto || !consentDelete) {
      onToast('Marca ambas casillas para autorizar el uso temporal.');
      return;
    }
    const action = privacyModalAction;
    setPrivacyModalAction(null);
    if (action === 'camera') await startCamera();
    else if (action === 'upload') photoInputRef.current?.click();
  }

  async function startCamera() {
    if (!navigator.mediaDevices?.getUserMedia) {
      onToast('Usa "Subir Foto" para tomar una foto desde tu cámara nativa.');
      photoInputRef.current?.click();
      return;
    }
    try {
      const facingMode = activeVertical === 'NAIL_STUDIO' ? 'environment' : 'user';
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode, width: { ideal: 1280 } } });
      camStreamRef.current = stream;
      setCameraActive(true);
      setTimeout(() => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      }, 60);
    } catch {
      onToast('No pudimos abrir la cámara en vivo; usa "Subir Foto".');
    }
  }

  async function processPhotoBlob(blob: Blob) {
    setAnalyzingAi(true);
    store.setAiStatusText('Optimizando foto y detectando tus rasgos con IA...');
    try {
      const { canvas, dataUrl } = await downscaleImageFile(blob, 960);
      store.setUserPhoto(canvas, dataUrl);
      store.setSplitPct(14);
      const detection = await detectLandmarksOnPhoto(activeVertical, canvas);
      store.setAnchorsForVertical(activeVertical, detection.anchors);
      store.setAiStatusText(detection.methodLabel);
      onToast(detection.methodLabel);
    } catch {
      onToast('No pudimos procesar la imagen.');
    } finally {
      setAnalyzingAi(false);
    }
  }

  async function captureCameraFrame() {
    if (!videoRef.current) return;
    const vid = videoRef.current;
    const c = document.createElement('canvas');
    c.width = vid.videoWidth || 960;
    c.height = vid.videoHeight || 720;
    c.getContext('2d')?.drawImage(vid, 0, 0, c.width, c.height);
    stopCamera();
    c.toBlob((blob) => {
      if (blob) processPhotoBlob(blob);
    }, 'image/jpeg', 0.9);
  }

  function handleCanvasPointerDown(e: React.PointerEvent<HTMLCanvasElement>) {
    if (activeVertical !== 'NAIL_STUDIO' || !userPhotoCanvas || !canvasRef.current) return;
    const rect = canvasRef.current.getBoundingClientRect();
    const cx = ((e.clientX - rect.left) / rect.width) * CANVAS_W;
    const cy = ((e.clientY - rect.top) / rect.height) * CANVAS_H;
    let best = -1;
    let bestDist = 42;
    anchors.nails.forEach((n, idx) => {
      const d = Math.hypot(cx - n.x, cy - n.y);
      if (d < bestDist) {
        best = idx;
        bestDist = d;
      }
    });
    if (best >= 0) {
      draggingNailRef.current = best;
      store.setSelectedNailIdx(best);
      e.currentTarget.setPointerCapture(e.pointerId);
    }
  }

  function handleCanvasPointerMove(e: React.PointerEvent<HTMLCanvasElement>) {
    const idx = draggingNailRef.current;
    if (idx < 0 || !canvasRef.current) return;
    const rect = canvasRef.current.getBoundingClientRect();
    const cx = Math.max(20, Math.min(CANVAS_W - 20, ((e.clientX - rect.left) / rect.width) * CANVAS_W));
    const cy = Math.max(20, Math.min(CANVAS_H - 20, ((e.clientY - rect.top) / rect.height) * CANVAS_H));
    const updated = anchors.nails.map((n, i) => (i === idx ? { ...n, x: cx, y: cy } : n));
    store.setAnchorsForVertical(activeVertical, { ...anchors, source: 'manual', nails: updated });
  }

  function handleCanvasPointerUp() {
    draggingNailRef.current = -1;
  }

  // Totales del servicio + extras del diseño
  const selectedServices = verticalServices.filter((s) => selectedServiceIds.includes(s.id));
  const baseCop = selectedServices.reduce((a, s) => a + s.price_cop, 0);
  const baseMin = selectedServices.reduce((a, s) => a + s.work_duration_min, 0);
  const totalCop = baseCop + brief.extra_price_cop;
  const totalMin = baseMin + brief.extra_minutes;

  const isVisualCanvasVertical = !['BARBER_STUDIO', 'SKIN_STUDIO'].includes(activeVertical);

  return (
    <div className="w-full max-w-2xl mx-auto px-3.5 pt-2 pb-28 space-y-3">
      {/* =====================================================================
          VISTA PREVIA GRANDE TOP-HALF (44dvh) CON DOBLE BUFFER 60 FPS
         ===================================================================== */}
      {isVisualCanvasVertical ? (
        <div className="bg-white rounded-3xl border border-[#EAE1D8] shadow-sm overflow-hidden">
          <div className="relative w-full aspect-[4/3] max-h-[370px] bg-[#F5EFEA] overflow-hidden">
            {cameraActive ? (
              <video ref={videoRef} autoPlay playsInline className="w-full h-full object-cover" />
            ) : (
              <canvas
                ref={canvasRef}
                onPointerDown={handleCanvasPointerDown}
                onPointerMove={handleCanvasPointerMove}
                onPointerUp={handleCanvasPointerUp}
                onPointerCancel={handleCanvasPointerUp}
                className="w-full h-full object-cover touch-none block"
              />
            )}

            {/* Pill superior de estado AI / Diseño activo */}
            <div className="absolute top-2.5 left-2.5 right-2.5 flex items-center justify-between gap-2 pointer-events-none">
              <span className="px-2.5 py-1 rounded-full bg-black/65 backdrop-blur-md text-white text-[11px] font-medium truncate max-w-[70%]">
                {analyzingAi ? '⏳ Detectando con IA...' : aiStatusText}
              </span>
              {brief.extra_minutes > 0 && (
                <span className="px-2.5 py-1 rounded-full bg-white/90 text-[var(--brand-primary)] text-[11px] font-bold shadow-sm shrink-0">
                  +{brief.extra_minutes}m · +${(brief.extra_price_cop / 1000).toFixed(0)}k
                </span>
              )}
            </div>

            {/* Botones flotantes limpios sobre la parte inferior del canvas */}
            <div className="absolute bottom-2.5 left-2.5 right-2.5 flex items-center justify-between gap-2">
              {cameraActive ? (
                <div className="flex gap-2 w-full justify-center">
                  <button
                    type="button"
                    onClick={captureCameraFrame}
                    className="min-h-[42px] px-4 rounded-full bg-[var(--brand-primary)] text-white text-xs font-semibold shadow-lg flex items-center gap-1.5"
                  >
                    <Camera className="w-4 h-4" /> Capturar Foto
                  </button>
                  <button
                    type="button"
                    onClick={stopCamera}
                    className="min-h-[42px] px-4 rounded-full bg-white/95 text-[#1F1A18] text-xs font-semibold shadow"
                  >
                    Cancelar
                  </button>
                </div>
              ) : (
                <>
                  <div className="flex gap-1.5">
                    <button
                      type="button"
                      onClick={() => requestPhotoPrivacy('camera')}
                      className="min-h-[38px] px-3 rounded-full bg-black/70 backdrop-blur-md text-white text-xs font-semibold flex items-center gap-1.5 active:scale-95"
                    >
                      <Camera className="w-3.5 h-3.5" /> Cámara
                    </button>
                    <button
                      type="button"
                      onClick={() => requestPhotoPrivacy('upload')}
                      className="min-h-[38px] px-3 rounded-full bg-white/92 backdrop-blur-md text-[#1F1A18] text-xs font-semibold flex items-center gap-1.5 shadow-sm active:scale-95"
                    >
                      <Upload className="w-3.5 h-3.5" /> Foto
                    </button>
                    {userPhotoCanvas && (
                      <button
                        type="button"
                        onClick={() => {
                          store.setUserPhoto(null, null);
                          store.setAiStatusText('Modelo interactiva lista · Toca Cámara o Foto');
                        }}
                        className="min-h-[38px] px-2.5 rounded-full bg-white/90 text-[#57534E] text-xs font-medium flex items-center gap-1"
                        title="Volver a modelo"
                      >
                        <RotateCcw className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>

                  <button
                    type="button"
                    onClick={() => inspInputRef.current?.click()}
                    className="min-h-[38px] px-3 rounded-full bg-white/92 backdrop-blur-md text-[#1F1A18] text-xs font-semibold flex items-center gap-1.5 shadow-sm"
                  >
                    <ImagePlus className="w-3.5 h-3.5 text-[var(--brand-primary)]" />
                    {inspirationDataUrl ? 'Ref. ✓' : 'Inspiración'}
                  </button>
                </>
              )}
            </div>

            <input
              ref={photoInputRef}
              type="file"
              accept="image/*"
              capture={activeVertical === 'NAIL_STUDIO' ? 'environment' : 'user'}
              className="hidden"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) processPhotoBlob(f);
                e.target.value = '';
              }}
            />
            <input
              ref={inspInputRef}
              type="file"
              accept="image/*"
              className="hidden"
              onChange={async (e) => {
                const f = e.target.files?.[0];
                if (!f) return;
                const res = await downscaleImageFile(f, 720);
                store.setInspirationDataUrl(res.dataUrl);
                onToast('Foto de inspiración adjuntada al diseño.');
                e.target.value = '';
              }}
            />
          </div>

          {/* Control Antes / Después + Tamaño fino si hay foto propia */}
          <div className="px-3.5 py-2.5 bg-[#FAF6F2] border-t border-[#EFE7DF] space-y-2">
            <div className="flex items-center gap-2.5">
              <span className="text-[11px] font-semibold text-[#6C635E] shrink-0">Antes</span>
              <input
                type="range"
                min={0}
                max={100}
                value={splitPct}
                onChange={(e) => store.setSplitPct(Number(e.target.value))}
                className="w-full h-1.5 accent-[var(--brand-primary)] cursor-pointer"
                aria-label="Comparador Antes y Después"
              />
              <span className="text-[11px] font-semibold text-[var(--brand-primary)] shrink-0">Look</span>
            </div>

            {activeVertical === 'NAIL_STUDIO' && userPhotoCanvas && (
              <div className="flex items-center gap-2 pt-1 border-t border-[#EAE0D8]">
                <SlidersHorizontal className="w-3.5 h-3.5 text-[#6C635E] shrink-0" />
                <span className="text-[11px] text-[#6C635E] shrink-0">Tamaño uña</span>
                <input
                  type="range"
                  min={60}
                  max={150}
                  value={Math.round((anchors.globalScale || 1) * 100)}
                  onChange={(e) =>
                    store.setAnchorsForVertical(activeVertical, {
                      ...anchors,
                      globalScale: Number(e.target.value) / 100,
                    })
                  }
                  className="w-full h-1.5 accent-[var(--brand-primary)]"
                />
                <span className="text-[11px] font-semibold text-[#1F1A18] w-9 text-right">
                  {Math.round((anchors.globalScale || 1) * 100)}%
                </span>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* Vista compacta moderna para Barbería Exprés o Skin Studio */
        <div className="bg-white rounded-3xl border border-[#EAE1D8] p-4 shadow-sm">
          <h2 className="font-display font-bold text-lg text-[#1F1A18]">
            {activeVertical === 'BARBER_STUDIO' ? 'Estilo de Corte y Barba' : 'Ritual Facial Cosmético'}
          </h2>
          <p className="text-xs text-[#6C635E] mt-0.5">
            {activeVertical === 'BARBER_STUDIO'
              ? 'Elige tu corte y reserva en segundos.'
              : 'Protocolo estético no médico · CIIU 9602.'}
          </p>
        </div>
      )}

      {/* =====================================================================
          RESUMEN DEL DISEÑO ACTUAL + 4 PÍLDORAS QUE ABREN BOTTOM SHEETS TÁCTILES
         ===================================================================== */}
      <div className="bg-white rounded-2xl border border-[#EAE1D8] p-3.5 shadow-sm">
        <div className="flex items-center justify-between gap-2 mb-3">
          <div className="flex items-center gap-2.5 min-w-0">
            <span
              className="w-6 h-6 rounded-full border-2 border-white shadow shrink-0"
              style={{ backgroundColor: brief.hex }}
            />
            <div className="min-w-0">
              <div className="text-xs font-bold text-[#1F1A18] truncate">{brief.name}</div>
              <div className="text-[11px] text-[#6C635E] truncate">{brief.chips.slice(0, 3).join(' · ')}</div>
            </div>
          </div>
          <span className="text-xs font-bold text-[var(--brand-primary)] shrink-0">
            $ {totalCop.toLocaleString('es-CO')}
          </span>
        </div>

        {/* Grid 2x2 táctil >= 48px para abrir Bottom Sheets sin desbordar jamás */}
        <div className="grid grid-cols-2 gap-2">
          {isVisualCanvasVertical && (
            <>
              <button
                type="button"
                onClick={() => setOpenSheet('shape')}
                className="min-h-[48px] px-3 rounded-xl bg-[#FAF6F2] border border-[#E8DFD7] flex items-center justify-between text-left active:scale-[0.98]"
              >
                <div>
                  <div className="text-[10px] uppercase tracking-wider text-[#8A7F79] font-semibold">
                    {activeVertical === 'NAIL_STUDIO'
                      ? 'Forma & Largo'
                      : activeVertical === 'BROW_STUDIO'
                      ? 'Arco'
                      : activeVertical === 'LASH_STUDIO'
                      ? 'Curva & Largo'
                      : 'Tono base'}
                  </div>
                  <div className="text-xs font-bold text-[#1F1A18] truncate">{brief.chips[0] || 'Personalizar'}</div>
                </div>
                <Scissors className="w-4 h-4 text-[var(--brand-primary)] shrink-0" />
              </button>

              <button
                type="button"
                onClick={() => setOpenSheet('design')}
                className="min-h-[48px] px-3 rounded-xl bg-[#FAF6F2] border border-[#E8DFD7] flex items-center justify-between text-left active:scale-[0.98]"
              >
                <div>
                  <div className="text-[10px] uppercase tracking-wider text-[#8A7F79] font-semibold">
                    {activeVertical === 'NAIL_STUDIO' ? 'Diseño & Técnica' : 'Técnica'}
                  </div>
                  <div className="text-xs font-bold text-[#1F1A18] truncate">
                    {activeVertical === 'NAIL_STUDIO' ? nail.design.replace('_', ' ') : brief.chips[1] || 'Elegir'}
                  </div>
                </div>
                <Sparkles className="w-4 h-4 text-[var(--brand-primary)] shrink-0" />
              </button>

              <button
                type="button"
                onClick={() => setOpenSheet('color')}
                className="min-h-[48px] px-3 rounded-xl bg-[#FAF6F2] border border-[#E8DFD7] flex items-center justify-between text-left active:scale-[0.98]"
              >
                <div className="min-w-0">
                  <div className="text-[10px] uppercase tracking-wider text-[#8A7F79] font-semibold">Color / Tono</div>
                  <div className="text-xs font-bold text-[#1F1A18] truncate">{selectedColorName}</div>
                </div>
                <Palette className="w-4 h-4 text-[var(--brand-primary)] shrink-0" />
              </button>
            </>
          )}

          <button
            type="button"
            onClick={() => setOpenSheet('services')}
            className={`min-h-[48px] px-3 rounded-xl bg-[#FAF6F2] border border-[#E8DFD7] flex items-center justify-between text-left active:scale-[0.98] ${
              !isVisualCanvasVertical ? 'col-span-2' : ''
            }`}
          >
            <div className="min-w-0">
              <div className="text-[10px] uppercase tracking-wider text-[#8A7F79] font-semibold">Servicio ({selectedServices.length})</div>
              <div className="text-xs font-bold text-[#1F1A18] truncate">
                {selectedServices[0]?.name || 'Elegir servicio'}
              </div>
            </div>
            <Check className="w-4 h-4 text-emerald-700 shrink-0" />
          </button>
        </div>

        {/* Controles cerrados rápidos si es Barbería o Skin Studio */}
        {activeVertical === 'BARBER_STUDIO' && vCatalog && (
          <div className="mt-3 space-y-2.5">
            <div className="grid grid-cols-3 gap-2">
              {vCatalog.cuts?.map((c: any) => (
                <button
                  key={c.code}
                  type="button"
                  onClick={() => store.patchBarber({ cutStyle: c.code })}
                  className={`p-2 rounded-xl border text-center flex flex-col items-center gap-1 ${
                    barber.cutStyle === c.code
                      ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]'
                      : 'border-[#E8DFD7]'
                  }`}
                >
                  <BarberCutGlyph cut={c.code} />
                  <span className="text-[11px] font-bold">{c.label}</span>
                </button>
              ))}
            </div>
            <div className="flex gap-2">
              <label className="flex-1 p-2.5 rounded-xl border border-[#E8DFD7] flex items-center gap-2 text-xs font-medium">
                <input
                  type="checkbox"
                  checked={barber.beardRitual}
                  onChange={(e) => store.patchBarber({ beardRitual: e.target.checked })}
                  className="accent-[var(--brand-primary)]"
                />
                Barba (+$15k)
              </label>
              <label className="flex-1 p-2.5 rounded-xl border border-[#E8DFD7] flex items-center gap-2 text-xs font-medium">
                <input
                  type="checkbox"
                  checked={barber.hotTowel}
                  onChange={(e) => store.patchBarber({ hotTowel: e.target.checked })}
                  className="accent-[var(--brand-primary)]"
                />
                Toalla (+$10k)
              </label>
            </div>
          </div>
        )}

        {activeVertical === 'SKIN_STUDIO' && vCatalog && (
          <div className="mt-3 space-y-2.5">
            <div className="flex flex-wrap gap-1.5">
              {vCatalog.protocols?.map((p: any) => (
                <button
                  key={p.code}
                  type="button"
                  onClick={() => store.patchSkin({ protocol: p.code })}
                  className={`px-3 py-2 rounded-xl border text-xs font-semibold ${
                    skin.protocol === p.code
                      ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)] text-[var(--brand-primary)]'
                      : 'border-[#E8DFD7]'
                  }`}
                >
                  {p.label}
                </button>
              ))}
            </div>
            <label className="flex items-start gap-2 p-2.5 rounded-xl bg-[#FAF6F2] text-xs text-[#473E3A]">
              <input
                type="checkbox"
                checked={skin.nonMedicalAck}
                onChange={(e) => store.patchSkin({ nonMedicalAck: e.target.checked })}
                className="mt-0.5 accent-[var(--brand-primary)]"
              />
              <span>Entiendo que este ritual es 100% cosmético no médico (Ley 711 / CIIU 9602).</span>
            </label>
          </div>
        )}
      </div>

      {/* CTA principal directo al calendario */}
      <button
        type="button"
        onClick={() => {
          if (activeVertical === 'SKIN_STUDIO' && !skin.nonMedicalAck) {
            onToast('Confirma que el servicio facial es cosmético no médico.');
            return;
          }
          onProceedToBooking();
        }}
        className="w-full min-h-[52px] rounded-2xl bg-[var(--brand-primary)] text-white font-semibold text-sm shadow-lg flex items-center justify-between px-5 active:scale-[0.99] transition-transform"
      >
        <span>Elegir Fecha y Hora</span>
        <span className="font-bold">
          $ {totalCop.toLocaleString('es-CO')} · {totalMin} min →
        </span>
      </button>

      {/* =====================================================================
          BOTTOM SHEET TÁCTIL (VAUL) PARA ELEGIR FORMA / DISEÑO / 30 COLORES / SERVICIOS
         ===================================================================== */}
      <Drawer.Root open={openSheet !== null} onOpenChange={(v) => !v && setOpenSheet(null)}>
        <Drawer.Portal>
          <Drawer.Overlay className="fixed inset-0 bg-black/45 z-50" />
          <Drawer.Content className="fixed bottom-0 left-0 right-0 z-50 bg-white rounded-t-3xl max-h-[78dvh] flex flex-col max-w-2xl mx-auto outline-none">
            <div className="mx-auto w-12 h-1.5 rounded-full bg-[#D9CFC6] my-3 shrink-0" />
            <div className="px-5 pb-3 border-b border-[#EFE7DF] flex items-center justify-between">
              <Drawer.Title className="font-display font-bold text-lg text-[#1F1A18]">
                {openSheet === 'shape' && 'Forma y Proporción'}
                {openSheet === 'design' && 'Diseño y Técnica'}
                {openSheet === 'color' && 'Elige tu Color'}
                {openSheet === 'services' && 'Elige tus Servicios'}
              </Drawer.Title>
              <button
                type="button"
                onClick={() => setOpenSheet(null)}
                className="px-3 py-1.5 rounded-full bg-[var(--brand-primary)] text-white text-xs font-semibold"
              >
                Listo
              </button>
            </div>

            <div className="p-4 overflow-y-auto space-y-4">
              {/* SHEET: FORMA */}
              {openSheet === 'shape' && activeVertical === 'NAIL_STUDIO' && vCatalog && (
                <>
                  <div className="grid grid-cols-3 gap-2">
                    {vCatalog.shapes?.map((s: any) => (
                      <button
                        key={s.code}
                        type="button"
                        onClick={() => store.patchNail({ shape: s.code })}
                        className={`p-2.5 rounded-2xl border flex flex-col items-center gap-1 ${
                          nail.shape === s.code
                            ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]'
                            : 'border-[#EAE1D8]'
                        }`}
                      >
                        <NailShapeGlyph shape={s.code} color={visualParams.nail.colorHex} />
                        <span className="text-xs font-bold">{s.label}</span>
                      </button>
                    ))}
                  </div>
                  <div>
                    <div className="text-xs font-bold text-[#6C635E] mb-2">Largo</div>
                    <div className="grid grid-cols-3 gap-2">
                      {vCatalog.lengths?.map((l: any) => (
                        <button
                          key={l.code}
                          type="button"
                          onClick={() => store.patchNail({ length: l.code })}
                          className={`min-h-[44px] px-2 rounded-xl border text-xs font-semibold ${
                            nail.length === l.code
                              ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)] text-[var(--brand-primary)]'
                              : 'border-[#EAE1D8]'
                          }`}
                        >
                          {l.label}
                          {l.extra_cop ? ` (+$${l.extra_cop / 1000}k)` : ''}
                        </button>
                      ))}
                    </div>
                  </div>
                </>
              )}

              {openSheet === 'shape' && activeVertical === 'BROW_STUDIO' && vCatalog && (
                <div className="grid grid-cols-2 gap-2.5">
                  {vCatalog.arches?.map((a: any) => (
                    <button
                      key={a.code}
                      type="button"
                      onClick={() => store.patchBrow({ arch: a.code })}
                      className={`p-3 rounded-2xl border flex flex-col items-center gap-1.5 ${
                        brow.arch === a.code ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-[#EAE1D8]'
                      }`}
                    >
                      <BrowArchGlyph arch={a.code} color={visualParams.brow.pigmentHex} />
                      <span className="text-xs font-bold">{a.label}</span>
                    </button>
                  ))}
                </div>
              )}

              {openSheet === 'shape' && activeVertical === 'LASH_STUDIO' && vCatalog && (
                <div className="grid grid-cols-3 gap-2">
                  {vCatalog.curls?.map((c: any) => (
                    <button
                      key={c.code}
                      type="button"
                      onClick={() => store.patchLash({ curl: c.code })}
                      className={`p-2.5 rounded-2xl border flex flex-col items-center gap-1 ${
                        lash.curl === c.code ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-[#EAE1D8]'
                      }`}
                    >
                      <LashCurlGlyph curl={c.code} />
                      <span className="text-xs font-bold">{c.label}</span>
                    </button>
                  ))}
                </div>
              )}

              {/* SHEET: DISEÑO Y TÉCNICA */}
              {openSheet === 'design' && activeVertical === 'NAIL_STUDIO' && vCatalog && (
                <>
                  <div className="grid grid-cols-2 gap-2">
                    {vCatalog.designs?.map((d: any) => (
                      <button
                        key={d.code}
                        type="button"
                        onClick={() => store.patchNail({ design: d.code })}
                        className={`min-h-[48px] px-3 py-2 rounded-xl border text-left ${
                          nail.design === d.code
                            ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]'
                            : 'border-[#EAE1D8]'
                        }`}
                      >
                        <div className="text-xs font-bold text-[#1F1A18]">{d.label}</div>
                        <div className="text-[10px] text-[#6C635E]">
                          {d.extra_cop ? `+$${(d.extra_cop / 1000).toFixed(0)}k · +${d.extra_min}m` : 'Incluido'}
                        </div>
                      </button>
                    ))}
                  </div>
                  <div>
                    <div className="text-xs font-bold text-[#6C635E] mb-2">Sistema</div>
                    <div className="flex flex-wrap gap-2">
                      {vCatalog.systems?.map((sys: any) => (
                        <button
                          key={sys.code}
                          type="button"
                          onClick={() => store.patchNail({ system: sys.code })}
                          className={`px-3 py-2 rounded-full border text-xs font-semibold ${
                            nail.system === sys.code
                              ? 'bg-[var(--brand-primary)] text-white border-[var(--brand-primary)]'
                              : 'border-[#EAE1D8]'
                          }`}
                        >
                          {sys.label}
                        </button>
                      ))}
                    </div>
                  </div>
                </>
              )}

              {openSheet === 'design' && activeVertical === 'BROW_STUDIO' && vCatalog && (
                <div className="grid grid-cols-2 gap-2">
                  {vCatalog.techniques?.map((t: any) => (
                    <button
                      key={t.code}
                      type="button"
                      onClick={() => store.patchBrow({ technique: t.code })}
                      className={`min-h-[48px] px-3 py-2 rounded-xl border text-left ${
                        brow.technique === t.code ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-[#EAE1D8]'
                      }`}
                    >
                      <div className="text-xs font-bold">{t.label}</div>
                      <div className="text-[10px] text-[#6C635E]">{t.extra_cop ? `+$${t.extra_cop.toLocaleString('es-CO')}` : 'Estándar'}</div>
                    </button>
                  ))}
                </div>
              )}

              {openSheet === 'design' && activeVertical === 'LASH_STUDIO' && vCatalog && (
                <div className="grid grid-cols-2 gap-2">
                  {vCatalog.effects?.map((ef: any) => (
                    <button
                      key={ef.code}
                      type="button"
                      onClick={() => store.patchLash({ effect: ef.code })}
                      className={`min-h-[48px] px-3 py-2 rounded-xl border text-left ${
                        lash.effect === ef.code ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-[#EAE1D8]'
                      }`}
                    >
                      <div className="text-xs font-bold">{ef.label}</div>
                      <div className="text-[10px] text-[#6C635E]">{ef.extra_cop ? `+$${ef.extra_cop.toLocaleString('es-CO')}` : 'Incluido'}</div>
                    </button>
                  ))}
                </div>
              )}

              {openSheet === 'design' && activeVertical === 'HAIR_STUDIO' && vCatalog && (
                <div className="grid grid-cols-2 gap-2">
                  {vCatalog.techniques?.map((t: any) => (
                    <button
                      key={t.code}
                      type="button"
                      onClick={() => store.patchHair({ technique: t.code })}
                      className={`min-h-[48px] px-3 py-2 rounded-xl border text-left ${
                        hair.technique === t.code ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-[#EAE1D8]'
                      }`}
                    >
                      <div className="text-xs font-bold">{t.label}</div>
                      <div className="text-[10px] text-[#6C635E]">{t.extra_cop ? `+$${t.extra_cop.toLocaleString('es-CO')}` : 'Estándar'}</div>
                    </button>
                  ))}
                </div>
              )}

              {/* SHEET: PALETA DE COLORES (30+ TONOS) */}
              {openSheet === 'color' && activeVertical === 'NAIL_STUDIO' && vCatalog && (
                <>
                  <div className="flex gap-1.5 overflow-x-auto no-scrollbar pb-1">
                    {vCatalog.color_families?.map((fam: any) => (
                      <button
                        key={fam.id}
                        type="button"
                        onClick={() => store.patchNail({ familyId: fam.id })}
                        className={`px-3 py-1.5 rounded-full text-xs font-semibold shrink-0 border ${
                          nail.familyId === fam.id
                            ? 'bg-[var(--brand-primary)] text-white border-[var(--brand-primary)]'
                            : 'border-[#EAE1D8] text-[#6C635E]'
                        }`}
                      >
                        {fam.label}
                      </button>
                    ))}
                  </div>
                  <div className="grid grid-cols-3 gap-3 pt-1">
                    {(vCatalog.color_families?.find((f: any) => f.id === nail.familyId)?.colors || []).map((c: any) => (
                      <button
                        key={c.id}
                        type="button"
                        onClick={() => store.patchNail({ colorId: c.id })}
                        className={`p-2 rounded-xl border flex flex-col items-center gap-1.5 ${
                          nail.colorId === c.id ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-transparent'
                        }`}
                      >
                        <span
                          className="w-10 h-10 rounded-full border-2 border-white shadow-md"
                          style={{ backgroundColor: c.hex }}
                        />
                        <span className="text-[11px] font-medium text-center leading-tight">{c.name}</span>
                      </button>
                    ))}
                  </div>
                </>
              )}

              {openSheet === 'color' && activeVertical === 'BROW_STUDIO' && vCatalog && (
                <div className="grid grid-cols-4 gap-3">
                  {vCatalog.pigments?.map((p: any) => (
                    <button
                      key={p.id}
                      type="button"
                      onClick={() => store.patchBrow({ pigmentId: p.id })}
                      className={`p-2 rounded-xl border flex flex-col items-center gap-1.5 ${
                        brow.pigmentId === p.id ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-transparent'
                      }`}
                    >
                      <span className="w-9 h-9 rounded-full border-2 border-white shadow" style={{ backgroundColor: p.hex }} />
                      <span className="text-[11px] font-medium text-center leading-tight">{p.name}</span>
                    </button>
                  ))}
                </div>
              )}

              {openSheet === 'color' && activeVertical === 'HAIR_STUDIO' && vCatalog && (
                <>
                  <div className="flex gap-1.5 overflow-x-auto no-scrollbar pb-1">
                    {vCatalog.tone_families?.map((fam: any) => (
                      <button
                        key={fam.id}
                        type="button"
                        onClick={() => store.patchHair({ familyId: fam.id })}
                        className={`px-3 py-1.5 rounded-full text-xs font-semibold shrink-0 border ${
                          hair.familyId === fam.id
                            ? 'bg-[var(--brand-primary)] text-white border-[var(--brand-primary)]'
                            : 'border-[#EAE1D8] text-[#6C635E]'
                        }`}
                      >
                        {fam.label}
                      </button>
                    ))}
                  </div>
                  <div className="grid grid-cols-3 gap-3">
                    {(vCatalog.tone_families?.find((f: any) => f.id === hair.familyId)?.tones || []).map((t: any) => (
                      <button
                        key={t.id}
                        type="button"
                        onClick={() => store.patchHair({ colorId: t.id })}
                        className={`p-2 rounded-xl border flex flex-col items-center gap-1.5 ${
                          hair.colorId === t.id ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-transparent'
                        }`}
                      >
                        <span className="w-10 h-10 rounded-full border-2 border-white shadow" style={{ backgroundColor: t.hex }} />
                        <span className="text-[11px] font-medium text-center leading-tight">{t.name}</span>
                      </button>
                    ))}
                  </div>
                </>
              )}

              {/* SHEET: SERVICIOS */}
              {openSheet === 'services' && (
                <div className="space-y-2">
                  {verticalServices.map((srv) => {
                    const checked = selectedServiceIds.includes(srv.id);
                    return (
                      <button
                        key={srv.id}
                        type="button"
                        onClick={() => store.toggleServiceId(srv.id)}
                        className={`w-full p-3.5 rounded-2xl border text-left flex items-center justify-between gap-3 ${
                          checked ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)]' : 'border-[#EAE1D8]'
                        }`}
                      >
                        <div className="min-w-0">
                          <div className="text-sm font-bold text-[#1F1A18]">{srv.name}</div>
                          <div className="text-xs text-[#6C635E]">{srv.work_duration_min} min · {srv.description}</div>
                        </div>
                        <div className="text-right shrink-0">
                          <div className="text-sm font-bold text-[var(--brand-primary)]">
                            $ {srv.price_cop.toLocaleString('es-CO')}
                          </div>
                          {checked && <span className="text-[10px] font-bold text-emerald-700">✓ Elegido</span>}
                        </div>
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          </Drawer.Content>
        </Drawer.Portal>
      </Drawer.Root>

      {/* Modal Just-in-Time de Privacidad Biométrica (VETO-03) */}
      {privacyModalAction && (
        <div className="fixed inset-0 bg-black/55 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-5 space-y-3 shadow-2xl">
            <h3 className="font-display font-bold text-lg text-[#1F1A18]">🔒 Tu privacidad primero</h3>
            <p className="text-xs text-[#6C635E]">
              Tu foto se analiza directo en tu dispositivo (y sin datos GPS/EXIF). Confirma para activar la cámara o galería:
            </p>
            <label className="flex items-start gap-2.5 text-xs text-[#3F3734] cursor-pointer">
              <input
                type="checkbox"
                checked={consentPhoto}
                onChange={(e) => setConsentPhoto(e.target.checked)}
                className="mt-0.5 w-4 h-4 accent-[var(--brand-primary)] shrink-0"
              />
              <span>Autorizo procesar esta foto solo para previsualizar mi diseño (mayor de 18 años).</span>
            </label>
            <label className="flex items-start gap-2.5 text-xs text-[#3F3734] cursor-pointer">
              <input
                type="checkbox"
                checked={consentDelete}
                onChange={(e) => setConsentDelete(e.target.checked)}
                className="mt-0.5 w-4 h-4 accent-[var(--brand-primary)] shrink-0"
              />
              <span>Entiendo que los metadatos EXIF/GPS se eliminan y la imagen no queda guardada en biometría.</span>
            </label>
            <div className="flex gap-2 justify-end pt-2">
              <button
                type="button"
                onClick={() => setPrivacyModalAction(null)}
                className="min-h-[44px] px-4 rounded-xl border border-[#DFD5CC] text-xs font-semibold"
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={confirmPrivacyAndProceed}
                className="min-h-[44px] px-4 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold"
              >
                Autorizar y Continuar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
