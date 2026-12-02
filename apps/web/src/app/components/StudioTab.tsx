import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Drawer } from 'vaul';
import {
  Camera,
  Check,
  ChevronRight,
  RotateCcw,
  Search,
  SlidersHorizontal,
  Sparkles,
  Upload,
  Wand2,
} from 'lucide-react';
import { isolateStudioBackdrop, renderHdTryOn } from '../api';
import { computeDesignAndVisualParams } from '../designBriefHelper';
import { getOrInitAnchors, useAppStore } from '../store';
import { BarberCutGlyph, BrowArchGlyph, LashCurlGlyph, NailShapeGlyph } from '../svgIcons';
import {
  BeforeAfterStudioRenderer,
  CANVAS_H,
  CANVAS_W,
  detectLandmarksOnPhoto,
  downscaleImageFile,
  loadImageToCanvas,
  smartCropSubjectToStudioCanvas,
} from '../visionEngine';
import { DesignFinderSheet } from './DesignFinderSheet';
import { StudioCameraOverlay } from './StudioCameraOverlay';

interface StudioTabProps {
  rendererRef: React.MutableRefObject<BeforeAfterStudioRenderer | null>;
  onProceedToBooking: () => void;
  onToast: (msg: string) => void;
}

export function StudioTab({ rendererRef, onProceedToBooking, onToast }: StudioTabProps) {
  const store = useAppStore();
  const {
    slug,
    bootstrap,
    clientToken,
    activeVertical,
    selectedServiceIds,
    nail,
    brow,
    lash,
    hair,
    barber,
    skin,
    userPhotoCanvas,
    userPhotoDataUrl,
    inspirationDataUrl,
    inspirationTextureCanvas,
    inspirationPalette,
    inspirationTitle,
    inspirationDesignCode,
    customColorHex,
    accentColorHex,
    nailSizeScale,
    hdRenderedCanvas,
    hdModeLabel,
    hdQuota,
    selectedNailIdx,
    splitPct,
    aiStatusText,
  } = store;

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const photoInputRef = useRef<HTMLInputElement | null>(null);
  const rafRef = useRef<number | null>(null);
  const dragModeRef = useRef<'none' | 'split' | 'nail'>('none');
  const draggingNailRef = useRef<number>(-1);

  const [finderOpen, setFinderOpen] = useState(false);
  const [advancedOpen, setAdvancedOpen] = useState(false);
  const [servicesOpen, setServicesOpen] = useState(false);
  const [cameraActive, setCameraActive] = useState(false);
  const [privacyAction, setPrivacyAction] = useState<null | 'camera' | 'upload' | 'hd'>(null);
  const [consentPhoto, setConsentPhoto] = useState(false);
  const [consentDelete, setConsentDelete] = useState(false);
  const [hasConsentedSession, setHasConsentedSession] = useState(false);
  const [analyzingAi, setAnalyzingAi] = useState(false);
  const [renderingHd, setRenderingHd] = useState(false);
  const [zoom, setZoom] = useState<1 | 2 | 3>(1);
  const [pan, setPan] = useState<{ x: number; y: number }>({ x: 0.5, y: 0.5 });
  const panStartRef = useRef<{ x: number; y: number; px: number; py: number } | null>(null);

  if (!rendererRef.current) {
    rendererRef.current = new BeforeAfterStudioRenderer();
  }

  const anchors = getOrInitAnchors(store, activeVertical);
  const catalog = bootstrap?.studio_catalog || {};
  const vCatalog = catalog[activeVertical] || null;
  const verticalServices = (bootstrap?.services || []).filter((s) => s.vertical_code === activeVertical);

  const { brief, visualParams } = useMemo(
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
        customColorHex,
        accentColorHex,
        nailSizeScale,
        inspirationTitle,
        textureImg: inspirationTextureCanvas,
      }),
    [
      activeVertical,
      catalog,
      nail,
      brow,
      lash,
      hair,
      barber,
      skin,
      customColorHex,
      accentColorHex,
      nailSizeScale,
      inspirationTitle,
      inspirationTextureCanvas,
    ]
  );

  // Re-detectar rasgos si el usuario ya tiene selfie facial y cambia de pestaña (Cejas <-> Pestañas <-> Cabello <-> Barbería)
  useEffect(() => {
    if (!userPhotoCanvas) return;
    if (activeVertical === 'SKIN_STUDIO') return;
    const existing = store.anchorsByVertical[activeVertical];
    if (existing && existing.source === 'mediapipe') return;
    let active = true;
    detectLandmarksOnPhoto(activeVertical, userPhotoCanvas).then((res) => {
      if (!active) return;
      store.setAnchorsForVertical(activeVertical, res.anchors);
      store.setAiStatusText(res.methodLabel);
    });
    return () => {
      active = false;
    };
  }, [activeVertical, userPhotoCanvas]);

  // Actualizar buffers Antes / Después (AI-First: respeta proporción exacta de foto original en 5 verticales)
  useEffect(() => {
    const renderer = rendererRef.current;
    if (!renderer || !canvasRef.current) return;
    if (activeVertical === 'SKIN_STUDIO') return;
    renderer.setHdOverrideImage(hdRenderedCanvas);
    renderer.updateBuffers(activeVertical, userPhotoCanvas, anchors, visualParams);
    renderer.compositeSplit(canvasRef.current, splitPct, null, visualParams.nail, zoom, pan.x, pan.y);
  }, [activeVertical, userPhotoCanvas, anchors, visualParams, hdRenderedCanvas]);

  // Compositor 60fps cuando el usuario mueve Split o Zoom/Paneo
  useEffect(() => {
    const renderer = rendererRef.current;
    const target = canvasRef.current;
    if (!renderer || !target) return;
    if (activeVertical === 'SKIN_STUDIO') return;
    if (rafRef.current) cancelAnimationFrame(rafRef.current);
    rafRef.current = requestAnimationFrame(() => {
      renderer.compositeSplit(target, splitPct, null, visualParams.nail, zoom, pan.x, pan.y);
    });
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [splitPct, zoom, pan, anchors, activeVertical]);

  useEffect(() => () => stopCamera(), []);

  function stopCamera() {
    setCameraActive(false);
  }

  function requestPrivacy(action: 'camera' | 'upload' | 'hd') {
    if (hasConsentedSession || ((action === 'camera' || action === 'upload') && userPhotoCanvas)) {
      if (action === 'camera') setCameraActive(true);
      else if (action === 'upload') photoInputRef.current?.click();
      else if (action === 'hd') runCloudHdRender();
      return;
    }
    setConsentPhoto(false);
    setConsentDelete(false);
    setPrivacyAction(action);
  }

  async function confirmPrivacy() {
    if (!consentPhoto || !consentDelete) {
      onToast('Marca ambas casillas para continuar.');
      return;
    }
    setHasConsentedSession(true);
    const act = privacyAction;
    setPrivacyAction(null);
    if (act === 'camera') setCameraActive(true);
    else if (act === 'upload') photoInputRef.current?.click();
    else if (act === 'hd') await runCloudHdRender();
  }

  async function processPhotoBlob(blob: Blob) {
    setAnalyzingAi(true);
    store.setAiStatusText('Limpiando fondo blanco de estudio...');
    try {
      const { canvas } = await downscaleImageFile(blob, 1080);
      const croppedCanvas = await smartCropSubjectToStudioCanvas(activeVertical, canvas, nail.zone);
      const croppedUrl = croppedCanvas.toDataURL('image/jpeg', 0.92);

      let finalCanvas = croppedCanvas;
      let finalUrl = croppedUrl;
      try {
        const zoneHint: 'hand' | 'foot' | 'face' =
          activeVertical === 'NAIL_STUDIO' ? (nail.zone === 'PIES' ? 'foot' : 'hand') : 'face';
        const iso = await isolateStudioBackdrop(croppedUrl, zoneHint);
        if (iso?.clean_data_url) {
          const cleanLoaded = await loadImageToCanvas(iso.clean_data_url, 1080);
          finalCanvas = cleanLoaded.canvas;
          finalUrl = iso.clean_data_url;
        }
      } catch {
        // Continúa con recorte inteligente si falla aislamiento en red
      }

      setZoom(1);
      setPan({ x: 0.5, y: 0.5 });
      store.setUserPhoto(finalCanvas, finalUrl);
      store.setSplitPct(14);
      const detection = await detectLandmarksOnPhoto(activeVertical, finalCanvas);
      store.setAnchorsForVertical(activeVertical, detection.anchors);
      store.setAiStatusText('Fondo blanco estudio listo · Configura tu diseño y aplica con IA');
      onToast('Foto limpia con fondo blanco lista · Configura tu diseño y toca Aplicar con IA');
    } catch {
      onToast('No pudimos procesar la foto.');
    } finally {
      setAnalyzingAi(false);
    }
  }

  async function runCloudHdRender() {
    if (!userPhotoDataUrl) {
      onToast('Primero toma o sube una foto tuya.');
      return;
    }
    if (hdQuota && hdQuota.remaining <= 0) {
      onToast('Ya usaste tus 3 diseños con IA de los últimos 15 días. Se renueva al cumplir 15 días.');
      return;
    }
    const renderer = rendererRef.current;
    if (!renderer) return;
    setRenderingHd(true);
    try {
      const maskB64 = renderer.exportBinaryMaskBase64(activeVertical, anchors, visualParams);
      const specByVertical =
        activeVertical === 'NAIL_STUDIO'
          ? {
              zone: nail.zone,
              design_name: brief.name,
              design_code: inspirationDesignCode || nail.design,
              target_hex: brief.hex,
              accent_hex: visualParams.nail.accentHex,
              shape: nail.shape,
              length: nail.length,
              finish: 'gloss',
            }
          : activeVertical === 'BROW_STUDIO'
          ? {
              design_name: brief.name,
              design_code: inspirationDesignCode || brow.technique,
              technique: brow.technique,
              shape: brow.arch,
              target_hex: brief.hex,
              accent_hex: accentColorHex || brief.hex,
            }
          : activeVertical === 'LASH_STUDIO'
          ? {
              design_name: brief.name,
              design_code: inspirationDesignCode || lash.effect,
              effect: lash.effect,
              curl: lash.curl,
              length: lash.length,
              target_hex: brief.hex,
              accent_hex: accentColorHex || brief.hex,
            }
          : activeVertical === 'BARBER_STUDIO'
          ? {
              design_name: brief.name,
              design_code: inspirationDesignCode || barber.cutStyle,
              cut_style: barber.cutStyle,
              beard_style: barber.beardStyle,
              target_hex: brief.hex,
              accent_hex: accentColorHex || brief.hex,
            }
          : {
              design_name: brief.name,
              design_code: inspirationDesignCode || hair.technique,
              technique: hair.technique,
              length: hair.length,
              target_hex: brief.hex,
              accent_hex: accentColorHex || brief.hex,
            };

      const res = await renderHdTryOn(slug, clientToken, {
        vertical_code: activeVertical,
        photo_base64: userPhotoDataUrl,
        mask_base64: maskB64,
        reference_image_base64: inspirationDataUrl || undefined,
        design_spec: specByVertical,
        consent: {
          consent_biometric: true,
          consent_ephemeral: true,
          consent_zdr: true,
        },
      });
      if (res?.finops && typeof res.finops.visitor_hd_remaining === 'number') {
        store.setHdQuota({
          limit: res.finops.visitor_hd_limit || 3,
          used: res.finops.visitor_hd_used ?? 0,
          remaining: res.finops.visitor_hd_remaining,
          window_days: res.finops.window_days || 15,
          next_reset_at: res.finops.next_reset_at || null,
        });
      }
      if (res.status === 'CLOUD_HD_SUCCEEDED' && res.rendered_image_data_url) {
        const blobRes = await fetch(res.rendered_image_data_url);
        const blob = await blobRes.blob();
        const hd = await downscaleImageFile(blob, 1200);
        store.setHdRenderedCanvas(hd.canvas, 'Diseño aplicado con IA Real');
        store.setSplitPct(18);
        onToast('¡Diseño aplicado sobre tu foto real! Usa 🔍 para ver el detalle');
      } else {
        store.setHdRenderedCanvas(null, null);
        onToast(res.fallback_reason || 'Configura FAL_KEY en Render para IA Generativa Cloud.');
      }
    } catch (err: any) {
      onToast(err.message || 'No pudimos generar el diseño IA ahora.');
    } finally {
      setRenderingHd(false);
    }
  }

  // Interacción táctil: arrastrar línea Split (⇄) o hacer paneo cuando hay Zoom > 1x
  function handleCanvasPointerDown(e: React.PointerEvent<HTMLCanvasElement>) {
    if (!canvasRef.current || !rendererRef.current) return;
    const rect = canvasRef.current.getBoundingClientRect();
    const { width: bw } = rendererRef.current.getBufferSize();
    const cx = ((e.clientX - rect.left) / rect.width) * bw;

    const splitX = (splitPct / 100) * bw;
    if (Math.abs(cx - splitX) < bw * 0.06) {
      dragModeRef.current = 'split';
      e.currentTarget.setPointerCapture(e.pointerId);
      return;
    }

    if (zoom > 1) {
      dragModeRef.current = 'nail';
      panStartRef.current = { x: e.clientX, y: e.clientY, px: pan.x, py: pan.y };
      e.currentTarget.setPointerCapture(e.pointerId);
    }
  }

  function handleCanvasPointerMove(e: React.PointerEvent<HTMLCanvasElement>) {
    if (!canvasRef.current || !rendererRef.current || dragModeRef.current === 'none') return;
    const rect = canvasRef.current.getBoundingClientRect();
    const { width: bw } = rendererRef.current.getBufferSize();

    if (dragModeRef.current === 'split') {
      const cx = Math.max(0, Math.min(bw, ((e.clientX - rect.left) / rect.width) * bw));
      store.setSplitPct(Math.round((cx / bw) * 100));
      return;
    }

    if (dragModeRef.current === 'nail' && panStartRef.current && zoom > 1) {
      const dx = (e.clientX - panStartRef.current.x) / rect.width / zoom;
      const dy = (e.clientY - panStartRef.current.y) / rect.height / zoom;
      setPan({
        x: Math.max(0.1, Math.min(0.9, panStartRef.current.px - dx)),
        y: Math.max(0.1, Math.min(0.9, panStartRef.current.py - dy)),
      });
    }
  }

  function handleCanvasPointerUp() {
    dragModeRef.current = 'none';
    panStartRef.current = null;
    draggingNailRef.current = -1;
    store.setSelectedNailIdx(-1);
  }

  // Paleta esencial rápida (hasta 8 tonos clave en todas las verticales visuales)
  const quickSwatches = useMemo(() => {
    if (activeVertical === 'NAIL_STUDIO' && vCatalog?.color_families) {
      return vCatalog.color_families.flatMap((f: any) => f.colors.slice(0, 2)).slice(0, 8);
    }
    if (activeVertical === 'BROW_STUDIO' && vCatalog?.pigments) return vCatalog.pigments.slice(0, 8);
    if (activeVertical === 'LASH_STUDIO' && vCatalog?.tones) return vCatalog.tones.slice(0, 8);
    if (activeVertical === 'HAIR_STUDIO') {
      const fams = vCatalog?.tone_families || vCatalog?.color_families || [];
      return fams.flatMap((f: any) => (f.tones || f.colors || []).slice(0, 2)).slice(0, 8);
    }
    if (activeVertical === 'BARBER_STUDIO' && vCatalog?.tones) return vCatalog.tones.slice(0, 8);
    return [];
  }, [activeVertical, vCatalog]);

  const selectedServices = verticalServices.filter((s) => selectedServiceIds.includes(s.id));
  const totalCop = selectedServices.reduce((a, s) => a + s.price_cop, 0) + brief.extra_price_cop;
  const totalMin = selectedServices.reduce((a, s) => a + s.work_duration_min, 0) + brief.extra_minutes;
  const isCanvasVertical = activeVertical !== 'SKIN_STUDIO';
  const canTryHd = ['NAIL_STUDIO', 'BROW_STUDIO', 'LASH_STUDIO', 'HAIR_STUDIO', 'BARBER_STUDIO'].includes(activeVertical);
  const quotaRem = hdQuota?.remaining ?? 3;
  const quotaLim = hdQuota?.limit ?? 3;

  return (
    <div className="w-full max-w-2xl mx-auto px-3.5 pt-2.5 pb-28 space-y-3.5">
      {/* Sub-sección Manos vs Pies dentro de Uñas */}
      {activeVertical === 'NAIL_STUDIO' && (
        <div className="grid grid-cols-2 gap-1.5 p-1 rounded-2xl bg-[#EFE9E2]">
          <button
            type="button"
            onClick={() => store.patchNail({ zone: 'MANOS' })}
            className={`min-h-[38px] rounded-xl text-xs font-semibold transition-all ${
              nail.zone !== 'PIES' ? 'bg-white text-[#1F1A18] shadow-sm' : 'text-[#6C635E]'
            }`}
          >
            ✋ Manos (Manicure)
          </button>
          <button
            type="button"
            onClick={() => store.patchNail({ zone: 'PIES', shape: 'CUADRADA', length: 'CORTO' })}
            className={`min-h-[38px] rounded-xl text-xs font-semibold transition-all ${
              nail.zone === 'PIES' ? 'bg-white text-[#1F1A18] shadow-sm' : 'text-[#6C635E]'
            }`}
          >
            🦶 Pies (Pedicure)
          </button>
        </div>
      )}

      {/* =====================================================================
          1. LIENZO PROTAGONISTA FULL-BLEED + SPLIT TÁCTIL + DOCK FLOTANTE
         ===================================================================== */}
      {isCanvasVertical ? (
        <div className="editorial-card overflow-hidden">
          <div
            className="relative w-full max-h-[60dvh] bg-[#161312] overflow-hidden flex items-center justify-center"
            style={{
              aspectRatio: userPhotoCanvas
                ? `${userPhotoCanvas.width} / ${userPhotoCanvas.height}`
                : '4 / 3',
            }}
          >
            <canvas
              ref={canvasRef}
              onPointerDown={handleCanvasPointerDown}
              onPointerMove={handleCanvasPointerMove}
              onPointerUp={handleCanvasPointerUp}
              onPointerCancel={handleCanvasPointerUp}
              className="w-full h-full object-contain touch-none block"
            />

            {/* Pill superior + Zoom 1x/2x/3x + Reset */}
            <div className="absolute top-3 left-3 right-3 flex items-center justify-between gap-2 pointer-events-none">
              <span className="px-3 py-1 rounded-full bg-black/60 backdrop-blur-md text-white text-[11px] font-medium truncate max-w-[62%]">
                {analyzingAi ? 'Analizando foto...' : renderingHd ? 'Aplicando diseño con IA...' : aiStatusText}
              </span>
              <div className="flex items-center gap-1.5 pointer-events-auto">
                {userPhotoCanvas && (
                  <button
                    type="button"
                    onClick={() => {
                      const nextZ: 1 | 2 | 3 = zoom === 1 ? 2 : zoom === 2 ? 3 : 1;
                      setZoom(nextZ);
                      if (nextZ === 1) setPan({ x: 0.5, y: 0.5 });
                    }}
                    className="h-8 px-2.5 rounded-full glass-pill text-[#1F1A18] text-[11px] font-bold shadow-sm"
                    title="Zoom detalle"
                  >
                    🔍 {zoom}x
                  </button>
                )}
                {userPhotoCanvas && (
                  <button
                    type="button"
                    onClick={() => {
                      setZoom(1);
                      store.setUserPhoto(null, null);
                      store.setAiStatusText('Toma tu foto y aplica diseños reales con IA');
                    }}
                    className="w-8 h-8 rounded-full glass-pill flex items-center justify-center text-[#1F1A18] shadow-sm"
                    title="Volver al modelo"
                  >
                    <RotateCcw className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            </div>

            {/* Dock flotante glassmórfico */}
            <div className="absolute bottom-3 left-3 right-3 flex items-center justify-between gap-2">
              <div className="flex gap-1.5">
                <button
                  type="button"
                  onClick={() => requestPrivacy('camera')}
                  className="min-h-[40px] px-3.5 rounded-full bg-[#1F1A18]/85 backdrop-blur-md text-white text-xs font-semibold flex items-center gap-1.5 active:scale-95"
                >
                  <Camera className="w-3.5 h-3.5" /> Cámara
                </button>
                <button
                  type="button"
                  onClick={() => requestPrivacy('upload')}
                  className="min-h-[40px] px-3 rounded-full glass-pill text-[#1F1A18] text-xs font-semibold shadow-sm flex items-center gap-1.5 active:scale-95"
                >
                  <Upload className="w-3.5 h-3.5" /> Foto
                </button>
              </div>

              {/* BOTÓN PROTAGONISTA: BUSCA TU DISEÑO */}
              <button
                type="button"
                onClick={() => setFinderOpen(true)}
                className="min-h-[40px] px-4 rounded-full bg-[var(--brand-primary)] text-white text-xs font-semibold shadow-lg flex items-center gap-1.5 active:scale-95"
              >
                <Search className="w-3.5 h-3.5" /> Busca tu diseño
              </button>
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
          </div>

          {/* Barra protagonista AI-First: diseño elegido + CTA Aplicar con IA Real */}
          {(inspirationDataUrl || (canTryHd && userPhotoCanvas)) && (
            <div className="px-4 py-3 bg-[#FAF7F4] flex items-center justify-between gap-3 border-t border-black/[0.04]">
              <div className="flex items-center gap-2.5 min-w-0">
                {inspirationDataUrl && (
                  <img
                    src={inspirationDataUrl}
                    alt="Referencia"
                    className="w-11 h-11 rounded-xl object-cover shadow-sm shrink-0"
                  />
                )}
                <div className="min-w-0">
                  <div className="text-xs font-semibold text-[#1F1A18] truncate">
                    {hdModeLabel || inspirationTitle || brief.name}
                  </div>
                  {inspirationPalette.length > 0 && (
                    <div className="flex items-center gap-1.5 mt-1">
                      {inspirationPalette.map((hex) => (
                        <button
                          key={hex}
                          type="button"
                          onClick={() => store.setCustomColorHex(hex)}
                          className="w-4 h-4 rounded-full ring-1 ring-black/15"
                          style={{ backgroundColor: hex }}
                          title={`Usar tono ${hex}`}
                        />
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {canTryHd && userPhotoCanvas && bootstrap?.hd_cloud_enabled && (
                <div className="flex flex-col items-end gap-1 shrink-0">
                  <div className="flex items-center gap-1.5">
                    {hdRenderedCanvas && (
                      <button
                        type="button"
                        onClick={() => store.setHdRenderedCanvas(null, null)}
                        className="min-h-[38px] px-2.5 rounded-full bg-white text-[#1F1A18] text-[11px] font-semibold ring-1 ring-black/10"
                      >
                        Original
                      </button>
                    )}
                    <button
                      type="button"
                      disabled={renderingHd || quotaRem <= 0}
                      onClick={() => requestPrivacy('hd')}
                      className="min-h-[40px] px-4 rounded-full bg-gradient-to-r from-[var(--brand-primary)] to-[#B57B5E] text-white text-xs font-semibold shadow-sm flex items-center gap-1.5 disabled:opacity-55"
                    >
                      <Wand2 className="w-3.5 h-3.5" />
                      {renderingHd
                        ? 'Aplicando IA...'
                        : quotaRem <= 0
                        ? 'Cupo 0/3 (15d)'
                        : hdRenderedCanvas
                        ? 'Aplicar otro ✨'
                        : 'Aplicar con IA ✨'}
                    </button>
                  </div>
                  <span className="text-[10px] font-medium text-[#6C635E]">
                    {quotaRem > 0
                      ? `Te quedan ${quotaRem}/${quotaLim} pruebas IA (cada 15 días)`
                      : 'Cupo de 3 pruebas cada 15 días completado'}
                  </span>
                </div>
              )}
            </div>
          )}

          {/* Controles rápidos inline por vertical para configurar antes de disparar la IA */}
          {activeVertical === 'NAIL_STUDIO' && vCatalog && (
            <div className="px-4 py-3 bg-white border-t border-black/[0.05] space-y-2">
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">
                  {nail.zone === 'PIES' ? 'Diseño Pies:' : 'Diseño:'}
                </span>
                {(nail.zone === 'PIES' && vCatalog.foot_designs ? vCatalog.foot_designs : vCatalog.designs)?.map((d: any) => (
                  <button
                    key={d.code}
                    type="button"
                    onClick={() => {
                      store.patchNail({ design: d.code });
                      store.setInspirationDesign({
                        dataUrl: inspirationDataUrl,
                        textureCanvas: null,
                        palette: inspirationPalette,
                        title: null,
                        accentHex: accentColorHex,
                        designCode: d.code,
                      });
                    }}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      (inspirationDesignCode || nail.design) === d.code
                        ? 'bg-[#1F1A18] text-white'
                        : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {d.label}
                  </button>
                ))}
              </div>

              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Largo:</span>
                {(nail.zone === 'PIES' && vCatalog.foot_lengths ? vCatalog.foot_lengths : vCatalog.lengths)?.map((l: any) => (
                  <button
                    key={l.code}
                    type="button"
                    onClick={() => store.patchNail({ length: l.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      nail.length === l.code
                        ? 'bg-[#1F1A18] text-white'
                        : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {l.label}
                  </button>
                ))}
              </div>

              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Forma:</span>
                {(nail.zone === 'PIES' && vCatalog.foot_shapes ? vCatalog.foot_shapes : vCatalog.shapes)?.map((s: any) => (
                  <button
                    key={s.code}
                    type="button"
                    onClick={() => store.patchNail({ shape: s.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      nail.shape === s.code
                        ? 'bg-[var(--brand-primary)] text-white'
                        : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {s.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          {activeVertical === 'BROW_STUDIO' && vCatalog && (
            <div className="px-4 py-3 bg-white border-t border-black/[0.05] space-y-2">
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Técnica:</span>
                {vCatalog.techniques?.map((t: any) => (
                  <button
                    key={t.code}
                    type="button"
                    onClick={() => store.patchBrow({ technique: t.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      brow.technique === t.code ? 'bg-[#1F1A18] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {t.label}
                  </button>
                ))}
              </div>
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Forma:</span>
                {vCatalog.arches?.map((a: any) => (
                  <button
                    key={a.code}
                    type="button"
                    onClick={() => store.patchBrow({ arch: a.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      brow.arch === a.code ? 'bg-[var(--brand-primary)] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {a.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          {activeVertical === 'LASH_STUDIO' && vCatalog && (
            <div className="px-4 py-3 bg-white border-t border-black/[0.05] space-y-2">
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Efecto:</span>
                {vCatalog.effects?.map((ef: any) => (
                  <button
                    key={ef.code}
                    type="button"
                    onClick={() => store.patchLash({ effect: ef.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      lash.effect === ef.code ? 'bg-[#1F1A18] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {ef.label}
                  </button>
                ))}
              </div>
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Curva:</span>
                {vCatalog.curls?.map((c: any) => (
                  <button
                    key={c.code}
                    type="button"
                    onClick={() => store.patchLash({ curl: c.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      lash.curl === c.code ? 'bg-[var(--brand-primary)] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {c.label}
                  </button>
                ))}
              </div>
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Largo:</span>
                {vCatalog.lengths?.map((l: any) => (
                  <button
                    key={l.code}
                    type="button"
                    onClick={() => store.patchLash({ length: l.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      lash.length === l.code ? 'bg-[#1F1A18] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {l.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          {activeVertical === 'HAIR_STUDIO' && vCatalog && (
            <div className="px-4 py-3 bg-white border-t border-black/[0.05] space-y-2">
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Técnica:</span>
                {vCatalog.techniques?.map((t: any) => (
                  <button
                    key={t.code}
                    type="button"
                    onClick={() => store.patchHair({ technique: t.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      hair.technique === t.code ? 'bg-[#1F1A18] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {t.label}
                  </button>
                ))}
              </div>
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Largo:</span>
                {vCatalog.lengths?.map((l: any) => (
                  <button
                    key={l.code}
                    type="button"
                    onClick={() => store.patchHair({ length: l.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      hair.length === l.code ? 'bg-[var(--brand-primary)] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {l.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          {activeVertical === 'BARBER_STUDIO' && vCatalog && (
            <div className="px-4 py-3 bg-white border-t border-black/[0.05] space-y-2">
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Corte:</span>
                {(vCatalog.cuts || vCatalog.cut_styles)?.map((c: any) => (
                  <button
                    key={c.code}
                    type="button"
                    onClick={() => store.patchBarber({ cutStyle: c.code })}
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      barber.cutStyle === c.code ? 'bg-[#1F1A18] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {c.label}
                  </button>
                ))}
              </div>
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                <span className="text-[11px] font-semibold text-[#78716C] shrink-0 mr-1">Barba:</span>
                {vCatalog.beards?.map((b: any) => (
                  <button
                    key={b.code}
                    type="button"
                    onClick={() =>
                      store.patchBarber({
                        beardStyle: b.code,
                        beardRitual: b.code !== 'SIN_CAMBIO',
                      })
                    }
                    className={`min-h-[32px] px-2.5 rounded-full text-[11px] font-semibold shrink-0 transition-colors ${
                      barber.beardStyle === b.code ? 'bg-[var(--brand-primary)] text-white' : 'bg-[#F6F1EB] text-[#473E3A]'
                    }`}
                  >
                    {b.label}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="editorial-card p-5 space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-display font-semibold text-xl text-[#1F1A18]">Ritual Facial Estético</h2>
              <p className="text-xs text-[#78716C] mt-0.5">Protocolo cosmético no médico enfocado en hidratación.</p>
            </div>
            <button
              type="button"
              onClick={() => setFinderOpen(true)}
              className="min-h-[40px] px-3.5 rounded-full bg-[var(--brand-primary)] text-white text-xs font-semibold flex items-center gap-1.5 shrink-0"
            >
              <Search className="w-3.5 h-3.5" /> Buscar
            </button>
          </div>

          {activeVertical === 'SKIN_STUDIO' && vCatalog && (
            <div className="space-y-2.5 pt-1">
              <div className="flex flex-wrap gap-2">
                {vCatalog.protocols?.map((p: any) => (
                  <button
                    key={p.code}
                    type="button"
                    onClick={() => store.patchSkin({ protocol: p.code })}
                    className={`min-h-[40px] px-3.5 rounded-full text-xs font-semibold ${
                      skin.protocol === p.code
                        ? 'bg-[var(--brand-primary)] text-white'
                        : 'bg-[#FAF7F4] text-[#473E3A]'
                    }`}
                  >
                    {p.label}
                  </button>
                ))}
              </div>
              <label className="flex items-start gap-2.5 p-3 rounded-2xl bg-[#FAF7F4] text-xs text-[#473E3A]">
                <input
                  type="checkbox"
                  checked={skin.nonMedicalAck}
                  onChange={(e) => store.patchSkin({ nonMedicalAck: e.target.checked })}
                  className="mt-0.5 accent-[var(--brand-primary)]"
                />
                <span>Confirmo que este servicio es cosmético estético no médico.</span>
              </label>
            </div>
          )}
        </div>
      )}

      {/* =====================================================================
          2. TIRA RÁPIDA DE TONOS ESENCIALES + AJUSTE AVANZADO DISCRETO (SIN RUIDO)
         ===================================================================== */}
      {quickSwatches.length > 0 && (
        <div className="editorial-card p-3.5 space-y-2.5">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
              Tonos rápidos
            </span>
            <button
              type="button"
              onClick={() => setAdvancedOpen(true)}
              className="text-xs font-semibold text-[var(--brand-primary)] flex items-center gap-1"
            >
              <SlidersHorizontal className="w-3.5 h-3.5" /> Personalizar forma / ver 30+ tonos
            </button>
          </div>

          <div className="flex gap-3 overflow-x-auto no-scrollbar py-1">
            {quickSwatches.map((sw: any) => {
              const active =
                !inspirationTextureCanvas &&
                !customColorHex &&
                (nail.colorId === sw.id ||
                  brow.pigmentId === sw.id ||
                  lash.toneId === sw.id ||
                  hair.colorId === sw.id ||
                  barber.toneId === sw.id);
              return (
                <button
                  key={sw.id}
                  type="button"
                  onClick={() => {
                    store.setCustomColorHex(sw.hex);
                    if (activeVertical === 'NAIL_STUDIO') store.patchNail({ colorId: sw.id });
                    else if (activeVertical === 'BROW_STUDIO') store.patchBrow({ pigmentId: sw.id });
                    else if (activeVertical === 'LASH_STUDIO') store.patchLash({ toneId: sw.id });
                    else if (activeVertical === 'HAIR_STUDIO') store.patchHair({ colorId: sw.id });
                    else if (activeVertical === 'BARBER_STUDIO') store.patchBarber({ toneId: sw.id });
                  }}
                  className="flex flex-col items-center gap-1 shrink-0 min-w-[54px]"
                >
                  <span
                    className={`w-9 h-9 rounded-full shadow-sm transition-transform ${
                      active || customColorHex === sw.hex
                        ? 'ring-2 ring-[var(--brand-primary)] ring-offset-2 scale-105'
                        : 'ring-1 ring-black/10'
                    }`}
                    style={{ backgroundColor: sw.hex }}
                  />
                  <span className="text-[10px] text-[#57534E] truncate max-w-[56px]">{sw.name}</span>
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* =====================================================================
          3. SERVICIO ELEGIDO + CTA RESERVAR
         ===================================================================== */}
      <button
        type="button"
        onClick={() => setServicesOpen(true)}
        className="w-full editorial-card p-3.5 flex items-center justify-between gap-3 text-left active:scale-[0.99] transition-transform"
      >
        <div className="flex items-center gap-3 min-w-0">
          <div className="w-10 h-10 rounded-2xl bg-[var(--brand-primary-soft)] text-[var(--brand-primary)] flex items-center justify-center shrink-0">
            <Sparkles className="w-4 h-4" />
          </div>
          <div className="min-w-0">
            <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
              Servicio ({selectedServices.length}) · {totalMin} min
            </div>
            <div className="text-sm font-semibold text-[#1F1A18] truncate">
              {selectedServices.map((s) => s.name).join(' + ') || 'Seleccionar servicio'}
            </div>
          </div>
        </div>
        <div className="flex items-center gap-1 shrink-0">
          <span className="text-sm font-bold text-[var(--brand-primary)]">$ {totalCop.toLocaleString('es-CO')}</span>
          <ChevronRight className="w-4 h-4 text-[#8A7F79]" />
        </div>
      </button>

      <button
        type="button"
        onClick={() => {
          if (activeVertical === 'SKIN_STUDIO' && !skin.nonMedicalAck) {
            onToast('Confirma que el servicio facial es estético no médico.');
            return;
          }
          onProceedToBooking();
        }}
        className="w-full min-h-[52px] rounded-2xl bg-[var(--brand-primary)] text-white font-semibold text-sm shadow-[0_12px_28px_-6px_rgba(139,38,53,0.4)] flex items-center justify-between px-5 active:scale-[0.99] transition-transform"
      >
        <span>Agendar Cita con este Diseño</span>
        <span className="font-bold">$ {totalCop.toLocaleString('es-CO')} →</span>
      </button>

      {/* =====================================================================
          DRAWERS SECUNDARIOS (BUSCADOR, AJUSTE AVANZADO, SERVICIOS, PRIVACIDAD)
         ===================================================================== */}
      <DesignFinderSheet
        open={finderOpen}
        onOpenChange={setFinderOpen}
        vertical={activeVertical}
        zone={activeVertical === 'NAIL_STUDIO' ? nail.zone : 'MANOS'}
        onToast={onToast}
        onApplyDesign={({ dataUrl, textureCanvas, palette, title, primaryHex, accentHex, designCode, shape }) => {
          store.setCustomColorHex(primaryHex || null);
          store.setInspirationDesign({
            dataUrl,
            textureCanvas,
            palette,
            title,
            accentHex,
            designCode: designCode || null,
          });
          if (activeVertical === 'NAIL_STUDIO') {
            store.patchNail({
              ...(designCode ? { design: designCode } : {}),
              ...(shape ? { shape } : {}),
            });
          } else if (activeVertical === 'BROW_STUDIO') {
            store.patchBrow({
              ...(designCode ? { technique: designCode } : {}),
              ...(shape ? { arch: shape } : {}),
            });
          } else if (activeVertical === 'LASH_STUDIO') {
            store.patchLash({
              ...(designCode ? { effect: designCode } : {}),
              ...(shape ? { curl: shape } : {}),
            });
          } else if (activeVertical === 'HAIR_STUDIO') {
            store.patchHair({
              ...(designCode ? { technique: designCode } : {}),
              ...(shape ? { length: shape } : {}),
            });
          } else if (activeVertical === 'BARBER_STUDIO') {
            store.patchBarber({
              ...(designCode ? { cutStyle: designCode } : shape ? { cutStyle: shape } : {}),
            });
          }
        }}
      />

      <StudioCameraOverlay
        open={cameraActive}
        vertical={activeVertical}
        onToast={onToast}
        onClose={stopCamera}
        onUploadInstead={() => photoInputRef.current?.click()}
        onCaptureBlob={(blob) => {
          stopCamera();
          processPhotoBlob(blob);
        }}
      />

      {/* Drawer Discreto: Personalizar Forma / Técnica / Paleta Completa */}
      <Drawer.Root open={advancedOpen} onOpenChange={setAdvancedOpen}>
        <Drawer.Portal>
          <Drawer.Overlay className="fixed inset-0 bg-black/45 z-50" />
          <Drawer.Content className="fixed bottom-0 left-0 right-0 z-50 bg-white rounded-t-3xl max-h-[82dvh] flex flex-col max-w-2xl mx-auto outline-none">
            <div className="mx-auto w-12 h-1.5 rounded-full bg-[#DFD5CC] my-3 shrink-0" />
            <div className="px-5 pb-3 border-b border-[#F2ECE6] flex items-center justify-between">
              <Drawer.Title className="font-display font-semibold text-lg">Personalización Detallada</Drawer.Title>
              <button
                type="button"
                onClick={() => setAdvancedOpen(false)}
                className="px-3.5 py-1.5 rounded-full bg-[var(--brand-primary)] text-white text-xs font-semibold"
              >
                Listo
              </button>
            </div>
            <div className="p-4 overflow-y-auto space-y-5">
              {activeVertical === 'NAIL_STUDIO' && vCatalog && (
                <>
                  <div>
                    <div className="text-xs font-semibold text-[#78716C] mb-2">Forma</div>
                    <div className="grid grid-cols-5 gap-1.5">
                      {vCatalog.shapes?.map((s: any) => (
                        <button
                          key={s.code}
                          type="button"
                          onClick={() => store.patchNail({ shape: s.code })}
                          className={`p-2 rounded-xl flex flex-col items-center gap-1 ${
                            nail.shape === s.code ? 'bg-[var(--brand-primary-soft)] ring-1 ring-[var(--brand-primary)]' : 'bg-[#FAF7F4]'
                          }`}
                        >
                          <NailShapeGlyph shape={s.code} color={visualParams.nail.colorHex} />
                          <span className="text-[10px] font-semibold">{s.label}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#78716C] mb-2">Largo</div>
                    <div className="flex flex-wrap gap-2">
                      {vCatalog.lengths?.map((l: any) => (
                        <button
                          key={l.code}
                          type="button"
                          onClick={() => store.patchNail({ length: l.code })}
                          className={`min-h-[38px] px-3 rounded-full text-xs font-semibold ${
                            nail.length === l.code ? 'bg-[var(--brand-primary)] text-white' : 'bg-[#FAF7F4] text-[#473E3A]'
                          }`}
                        >
                          {l.label}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#78716C] mb-2">30 Tonos del Estudio</div>
                    <div className="flex gap-1.5 overflow-x-auto no-scrollbar pb-2">
                      {vCatalog.color_families?.map((fam: any) => (
                        <button
                          key={fam.id}
                          type="button"
                          onClick={() => store.patchNail({ familyId: fam.id })}
                          className={`px-3 py-1.5 rounded-full text-xs font-semibold shrink-0 ${
                            nail.familyId === fam.id ? 'bg-[#1F1A18] text-white' : 'bg-[#FAF7F4] text-[#6C635E]'
                          }`}
                        >
                          {fam.label}
                        </button>
                      ))}
                    </div>
                    <div className="grid grid-cols-3 gap-2.5 pt-1">
                      {(vCatalog.color_families?.find((f: any) => f.id === nail.familyId)?.colors || []).map((c: any) => (
                        <button
                          key={c.id}
                          type="button"
                          onClick={() => {
                            store.setCustomColorHex(null);
                            store.setInspirationDesign({ dataUrl: null, textureCanvas: null, palette: [], title: null });
                            store.patchNail({ colorId: c.id });
                          }}
                          className={`p-2 rounded-xl flex flex-col items-center gap-1 ${
                            !customColorHex && nail.colorId === c.id ? 'bg-[var(--brand-primary-soft)] ring-1 ring-[var(--brand-primary)]' : ''
                          }`}
                        >
                          <span className="w-8 h-8 rounded-full ring-1 ring-black/10" style={{ backgroundColor: c.hex }} />
                          <span className="text-[11px] font-medium text-center leading-tight">{c.name}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                </>
              )}

              {activeVertical === 'BROW_STUDIO' && vCatalog && (
                <div className="grid grid-cols-2 gap-2.5">
                  {vCatalog.arches?.map((a: any) => (
                    <button
                      key={a.code}
                      type="button"
                      onClick={() => store.patchBrow({ arch: a.code })}
                      className={`p-3 rounded-2xl flex flex-col items-center gap-1 ${
                        brow.arch === a.code ? 'bg-[var(--brand-primary-soft)] ring-1 ring-[var(--brand-primary)]' : 'bg-[#FAF7F4]'
                      }`}
                    >
                      <BrowArchGlyph arch={a.code} color={visualParams.brow.pigmentHex} />
                      <span className="text-xs font-semibold">{a.label}</span>
                    </button>
                  ))}
                </div>
              )}

              {activeVertical === 'LASH_STUDIO' && vCatalog && (
                <div className="space-y-4">
                  <div className="grid grid-cols-3 gap-2">
                    {vCatalog.curls?.map((c: any) => (
                      <button
                        key={c.code}
                        type="button"
                        onClick={() => store.patchLash({ curl: c.code })}
                        className={`p-2.5 rounded-2xl flex flex-col items-center gap-1 ${
                          lash.curl === c.code ? 'bg-[var(--brand-primary-soft)] ring-1 ring-[var(--brand-primary)]' : 'bg-[#FAF7F4]'
                        }`}
                      >
                        <LashCurlGlyph curl={c.code} />
                        <span className="text-xs font-semibold">{c.label}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {activeVertical === 'HAIR_STUDIO' && vCatalog && (
                <div className="space-y-3">
                  <div className="text-xs font-semibold text-[#78716C]">Todos los Tonos de Cabello</div>
                  <div className="grid grid-cols-3 gap-2">
                    {(vCatalog.tone_families || vCatalog.color_families || [])
                      .flatMap((f: any) => f.tones || f.colors || [])
                      .map((c: any) => (
                        <button
                          key={c.id}
                          type="button"
                          onClick={() => {
                            store.setCustomColorHex(c.hex);
                            store.patchHair({ colorId: c.id });
                          }}
                          className={`p-2 rounded-xl flex flex-col items-center gap-1 ${
                            hair.colorId === c.id ? 'bg-[var(--brand-primary-soft)] ring-1 ring-[var(--brand-primary)]' : 'bg-[#FAF7F4]'
                          }`}
                        >
                          <span className="w-8 h-8 rounded-full ring-1 ring-black/10" style={{ backgroundColor: c.hex }} />
                          <span className="text-[11px] font-medium text-center leading-tight">{c.name}</span>
                        </button>
                      ))}
                  </div>
                </div>
              )}

              {activeVertical === 'BARBER_STUDIO' && vCatalog && (
                <div className="space-y-3">
                  <div className="text-xs font-semibold text-[#78716C]">Estilos de Corte y Extras</div>
                  <div className="grid grid-cols-3 gap-2">
                    {(vCatalog.cuts || vCatalog.cut_styles)?.map((c: any) => (
                      <button
                        key={c.code}
                        type="button"
                        onClick={() => store.patchBarber({ cutStyle: c.code })}
                        className={`p-2.5 rounded-2xl flex flex-col items-center gap-1 ${
                          barber.cutStyle === c.code ? 'bg-[var(--brand-primary-soft)] ring-1 ring-[var(--brand-primary)]' : 'bg-[#FAF7F4]'
                        }`}
                      >
                        <BarberCutGlyph cut={c.code} />
                        <span className="text-[11px] font-semibold">{c.label}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </Drawer.Content>
        </Drawer.Portal>
      </Drawer.Root>

      {/* Drawer Servicios */}
      <Drawer.Root open={servicesOpen} onOpenChange={setServicesOpen}>
        <Drawer.Portal>
          <Drawer.Overlay className="fixed inset-0 bg-black/45 z-50" />
          <Drawer.Content className="fixed bottom-0 left-0 right-0 z-50 bg-white rounded-t-3xl max-h-[75dvh] flex flex-col max-w-2xl mx-auto outline-none">
            <div className="mx-auto w-12 h-1.5 rounded-full bg-[#DFD5CC] my-3 shrink-0" />
            <div className="px-5 pb-3 border-b border-[#F2ECE6] flex items-center justify-between">
              <Drawer.Title className="font-display font-semibold text-lg">Elige tus Servicios</Drawer.Title>
              <button
                type="button"
                onClick={() => setServicesOpen(false)}
                className="px-3.5 py-1.5 rounded-full bg-[var(--brand-primary)] text-white text-xs font-semibold"
              >
                Listo
              </button>
            </div>
            <div className="p-4 overflow-y-auto space-y-2.5">
              {verticalServices.map((srv) => {
                const checked = selectedServiceIds.includes(srv.id);
                return (
                  <button
                    key={srv.id}
                    type="button"
                    onClick={() => store.toggleServiceId(srv.id)}
                    className={`w-full p-3.5 rounded-2xl text-left flex items-center justify-between gap-3 ${
                      checked ? 'bg-[var(--brand-primary-soft)] ring-1 ring-[var(--brand-primary)]' : 'bg-[#FAF7F4]'
                    }`}
                  >
                    <div className="min-w-0">
                      <div className="text-sm font-semibold text-[#1F1A18]">{srv.name}</div>
                      <div className="text-xs text-[#78716C]">{srv.work_duration_min} min · {srv.description}</div>
                    </div>
                    <div className="text-right shrink-0">
                      <div className="text-sm font-bold text-[var(--brand-primary)]">
                        $ {srv.price_cop.toLocaleString('es-CO')}
                      </div>
                      {checked && (
                        <span className="text-[10px] font-bold text-emerald-700 inline-flex items-center gap-0.5">
                          <Check className="w-3 h-3" /> Elegido
                        </span>
                      )}
                    </div>
                  </button>
                );
              })}
            </div>
          </Drawer.Content>
        </Drawer.Portal>
      </Drawer.Root>

      {/* Modal Just-in-Time de Privacidad (VETO-03) */}
      {privacyAction && (
        <div className="fixed inset-0 bg-black/55 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-5 space-y-3 shadow-2xl">
            <h3 className="font-display font-semibold text-lg text-[#1F1A18]">Privacidad de tu imagen</h3>
            <p className="text-xs text-[#6C635E]">
              Eliminamos ubicación GPS/EXIF y no guardamos plantillas biométricas en tu perfil. Confirma para continuar:
            </p>
            <label className="flex items-start gap-2.5 text-xs text-[#3F3734] cursor-pointer">
              <input
                type="checkbox"
                checked={consentPhoto}
                onChange={(e) => setConsentPhoto(e.target.checked)}
                className="mt-0.5 w-4 h-4 accent-[var(--brand-primary)] shrink-0"
              />
              <span>Autorizo procesar esta foto únicamente para previsualizar mi diseño (mayor de 18 años).</span>
            </label>
            <label className="flex items-start gap-2.5 text-xs text-[#3F3734] cursor-pointer">
              <input
                type="checkbox"
                checked={consentDelete}
                onChange={(e) => setConsentDelete(e.target.checked)}
                className="mt-0.5 w-4 h-4 accent-[var(--brand-primary)] shrink-0"
              />
              <span>Entiendo que la foto temporal expira en 15 minutos y se envía sin datos personales.</span>
            </label>
            <div className="flex gap-2 justify-end pt-2">
              <button
                type="button"
                onClick={() => setPrivacyAction(null)}
                className="min-h-[44px] px-4 rounded-xl bg-[#F6F1EB] text-xs font-semibold"
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={confirmPrivacy}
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
