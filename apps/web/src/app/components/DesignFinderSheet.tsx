import React, { useEffect, useRef, useState } from 'react';
import { Drawer } from 'vaul';
import { Clipboard, Link2, Search, Sparkles, Upload, Wand2, X } from 'lucide-react';
import { generateAiDesigns, importDesignFromUrl, searchDesigns } from '../api';
import { downscaleImageFile, extractDominantPalette, loadImageToCanvas } from '../visionEngine';
import type { VerticalCode } from '../types';

interface Props {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  vertical: VerticalCode;
  zone?: 'MANOS' | 'PIES';
  onApplyDesign: (opts: {
    dataUrl: string;
    textureCanvas?: HTMLCanvasElement | null;
    palette: string[];
    title: string;
    primaryHex?: string;
    accentHex?: string;
    designCode?: string;
    shape?: string;
  }) => void;
  onToast: (msg: string) => void;
}

export function DesignFinderSheet({ open, onOpenChange, vertical, zone = 'MANOS', onApplyDesign, onToast }: Props) {
  const [query, setQuery] = useState('');
  const [activeTag, setActiveTag] = useState('Todos');
  const [urlInput, setUrlInput] = useState('');
  const [importingUrl, setImportingUrl] = useState(false);
  const [feedingAi, setFeedingAi] = useState(false);
  const [loading, setLoading] = useState(false);
  const [applyingId, setApplyingId] = useState<string | null>(null);
  const [data, setData] = useState<{
    vertical_label: string;
    quick_tags?: string[];
    ai_generated?: any[];
    curated: any[];
    web_results: any[];
    ai_feeder_enabled?: boolean;
  } | null>(null);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  async function runSearch(q: string) {
    setLoading(true);
    try {
      const res = await searchDesigns(vertical, q, vertical === 'NAIL_STUDIO' ? zone : '');
      setData(res);
    } catch {
      onToast('No pudimos cargar diseños ahora.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (open) {
      setActiveTag('Todos');
      runSearch(query);
    }
  }, [open, vertical, zone]);

  async function handleFeedWithAi() {
    setFeedingAi(true);
    try {
      const theme = query.trim() || (activeTag !== 'Todos' ? activeTag : '');
      const res = await generateAiDesigns(vertical, theme, 4, vertical === 'NAIL_STUDIO' ? zone : '');
      setData((prev) =>
        prev
          ? {
              ...prev,
              ai_generated: res.ai_generated?.length ? res.ai_generated : res.generated,
            }
          : prev
      );
      onToast(
        res.provider === 'fal-flux-schnell'
          ? `¡IA generó ${res.generated.length} diseños nuevos en tu librería!`
          : 'Nuevas sugerencias agregadas'
      );
    } catch {
      onToast('No pudimos generar nuevos diseños IA ahora.');
    } finally {
      setFeedingAi(false);
    }
  }

  function handleSelectCurated(item: any) {
    setApplyingId(item.id);
    try {
      onApplyDesign({
        dataUrl: item.preview_url,
        textureCanvas: null,
        palette: item.palette || [item.hex || item.primary_hex || '#8B2635', item.accent_hex || '#FFFFFF'],
        title: item.title,
        primaryHex: item.hex || item.primary_hex,
        accentHex: item.accent_hex || '#FFFFFF',
        designCode: item.design_code,
        shape: item.shape,
      });
      onOpenChange(false);
      onToast(`Estilo "${item.title}" listo para aplicar con IA`);
    } finally {
      setApplyingId(null);
    }
  }

  async function handleSelectAiDesign(item: any) {
    setApplyingId(item.id);
    try {
      onApplyDesign({
        dataUrl: item.preview_url,
        textureCanvas: null,
        palette: item.palette || ['#8B2635', '#D4A373'],
        title: item.title,
        primaryHex: item.primary_hex || item.palette?.[0],
        accentHex: item.palette?.[1] || '#FFFFFF',
        designCode: item.design_code,
      });
      onOpenChange(false);
      onToast(`"${item.title}" seleccionado — ajusta forma/tamaño/color y toca Aplicar con IA`);
    } finally {
      setApplyingId(null);
    }
  }

  async function handleSelectWebPhoto(item: any) {
    setApplyingId(item.id);
    try {
      const res = await loadImageToCanvas(item.proxy_url, 512);
      const palette = extractDominantPalette(res.canvas);
      onApplyDesign({
        dataUrl: res.dataUrl,
        textureCanvas: null,
        palette,
        title: item.title || 'Inspiración Web',
        primaryHex: palette[0],
        accentHex: palette[1] || '#FFFFFF',
      });
      onOpenChange(false);
      onToast('Referencia cargada — toca Aplicar Diseño con IA');
    } catch {
      onToast('Esa imagen externa tardó en responder; prueba otra.');
    } finally {
      setApplyingId(null);
    }
  }

  async function handleImportFromUrl(e: React.FormEvent) {
    e.preventDefault();
    if (!urlInput.trim()) return;
    setImportingUrl(true);
    try {
      const res = await importDesignFromUrl(urlInput.trim());
      onApplyDesign({
        dataUrl: res.data_url,
        textureCanvas: null,
        palette: res.palette,
        title: res.title,
        primaryHex: res.primary_hex,
        accentHex: res.palette[1] || '#FFFFFF',
      });
      setUrlInput('');
      onOpenChange(false);
      onToast('Diseño importado — toca Aplicar Diseño con IA');
    } catch (err: any) {
      onToast(err.message || 'Usa un enlace directo a imagen (.jpg/.png) o sube captura.');
    } finally {
      setImportingUrl(false);
    }
  }

  async function handleLocalFileOrBlob(blob: Blob, label = 'Diseño de Internet') {
    try {
      const res = await downscaleImageFile(blob, 512);
      const palette = extractDominantPalette(res.canvas);
      onApplyDesign({
        dataUrl: res.dataUrl,
        textureCanvas: null,
        palette,
        title: label,
        primaryHex: palette[0],
        accentHex: palette[1] || '#FFFFFF',
      });
      onOpenChange(false);
      onToast('Diseño cargado — toca Aplicar Diseño con IA');
    } catch {
      onToast('No pudimos leer esa imagen.');
    }
  }

  async function handlePasteFromClipboard() {
    try {
      if (!navigator.clipboard?.read) {
        onToast('Usa "Subir captura" para elegir la imagen guardada.');
        return;
      }
      const items = await navigator.clipboard.read();
      for (const item of items) {
        const imgType = item.types.find((t) => t.startsWith('image/'));
        if (imgType) {
          const blob = await item.getType(imgType);
          await handleLocalFileOrBlob(blob, 'Diseño pegado');
          return;
        }
      }
      onToast('Copia primero una imagen o usa "Subir captura".');
    } catch {
      onToast('Usa "Subir captura" o pega un enlace https:// abajo.');
    }
  }

  return (
    <Drawer.Root open={open} onOpenChange={onOpenChange}>
      <Drawer.Portal>
        <Drawer.Overlay className="fixed inset-0 bg-black/45 backdrop-blur-[2px] z-50" />
        <Drawer.Content className="fixed bottom-0 left-0 right-0 z-50 bg-white rounded-t-3xl max-h-[89dvh] flex flex-col max-w-2xl mx-auto outline-none shadow-2xl">
          <div className="mx-auto w-12 h-1.5 rounded-full bg-[#DFD5CC] my-3 shrink-0" />

          <div className="px-5 pb-3 flex items-center justify-between gap-3 border-b border-[#F2ECE6]">
            <div>
              <Drawer.Title className="font-display font-semibold text-lg text-[#1F1A18]">
                Busca o crea tu diseño
              </Drawer.Title>
              <p className="text-xs text-[#78716C]">
                {data?.vertical_label || 'Tendencias'} · Nutre con IA o elige un estilo para tu foto
              </p>
            </div>
            <button
              type="button"
              onClick={() => onOpenChange(false)}
              className="w-9 h-9 rounded-full bg-[#F6F1EB] flex items-center justify-center text-[#473E3A]"
              aria-label="Cerrar buscador"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="p-4 overflow-y-auto space-y-4">
            {/* Buscador + Botón Alimentar con IA */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                setActiveTag('Todos');
                runSearch(query);
              }}
              className="flex gap-2"
            >
              <div className="relative flex-1">
                <Search className="w-4 h-4 text-[#8A7F79] absolute left-3.5 top-3.5" />
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder={
                    vertical === 'NAIL_STUDIO'
                      ? 'Ej. francesa, coquette, glazed, aura...'
                      : vertical === 'BROW_STUDIO'
                      ? 'Ej. laminado, henna, microshading, hilo...'
                      : vertical === 'LASH_STUDIO'
                      ? 'Ej. foxy, wet look, lifting, volumen...'
                      : vertical === 'BARBER_STUDIO'
                      ? 'Ej. mid fade, taper, crop, mullet, barba...'
                      : 'Ej. balayage, cobrizo, rubio perla, gloss...'
                  }
                  className="w-full min-h-[44px] pl-10 pr-3 rounded-2xl bg-[#FAF7F4] border border-black/[0.07] text-xs focus:outline-none focus:border-[var(--brand-primary)]"
                />
              </div>
              <button
                type="submit"
                className="min-h-[44px] px-4 rounded-2xl bg-[#1F1A18] text-white text-xs font-semibold shrink-0"
              >
                Buscar
              </button>
            </form>

            {/* Botón Protagonista: Alimentar herramienta con IA */}
            <button
              type="button"
              disabled={feedingAi}
              onClick={handleFeedWithAi}
              className="w-full min-h-[44px] px-4 rounded-2xl bg-gradient-to-r from-[var(--brand-primary)] to-[#B57B5E] text-white text-xs font-semibold shadow-sm flex items-center justify-center gap-2 active:scale-[0.99] disabled:opacity-60"
            >
              <Wand2 className="w-4 h-4" />
              {feedingAi
                ? 'Creando 4 diseños nuevos con IA...'
                : query.trim()
                ? `✨ Alimentar galería IA con "${query.trim()}"`
                : '✨ Alimentar con 4 diseños nuevos de IA'}
            </button>

            {data?.quick_tags && (
              <div className="flex gap-1.5 overflow-x-auto no-scrollbar pb-0.5">
                {data.quick_tags.map((tag) => (
                  <button
                    key={tag}
                    type="button"
                    onClick={() => {
                      setActiveTag(tag);
                      const nextQ = tag === 'Todos' ? '' : tag;
                      setQuery(nextQ);
                      runSearch(nextQ);
                    }}
                    className={`min-h-[34px] px-3 rounded-full text-xs font-semibold shrink-0 transition-colors ${
                      activeTag === tag ? 'bg-[#1F1A18] text-white' : 'bg-[#FAF7F4] text-[#57534E]'
                    }`}
                  >
                    {tag}
                  </button>
                ))}
              </div>
            )}

            {loading ? (
              <div className="grid grid-cols-2 gap-2.5">
                {[1, 2, 3, 4].map((n) => (
                  <div key={n} className="h-24 rounded-2xl bg-[#EFE9E2] animate-pulse" />
                ))}
              </div>
            ) : (
              <>
                {/* 1. Diseños Generados y Guardados por la IA del Salón */}
                {data?.ai_generated && data.ai_generated.length > 0 && (
                  <div className="space-y-2">
                    <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[var(--brand-primary)] flex items-center gap-1">
                      <Sparkles className="w-3.5 h-3.5" /> Creados por tu IA ({data.ai_generated.length})
                    </div>
                    <div className="grid grid-cols-2 gap-2.5">
                      {data.ai_generated.map((item) => (
                        <button
                          key={item.id}
                          type="button"
                          disabled={applyingId !== null}
                          onClick={() => handleSelectAiDesign(item)}
                          className="group relative aspect-square rounded-2xl overflow-hidden bg-[#F4EFEA] text-left ring-1 ring-black/[0.08] active:scale-[0.98]"
                        >
                          <img src={item.preview_url} alt={item.title} className="w-full h-full object-cover" />
                          <div className="absolute inset-x-0 bottom-0 p-2 bg-gradient-to-t from-black/75 to-transparent">
                            <span className="text-[11px] font-semibold text-white line-clamp-1">{item.title}</span>
                          </div>
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* 2. Catálogo curado nutrido (24+ estilos uñas / 6-7 por vertical) */}
                <div className="space-y-2">
                  <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                    Estilos del Salón ({data?.curated?.length || 0})
                  </div>
                  <div className="grid grid-cols-2 gap-2.5">
                    {(data?.curated || []).map((c) => (
                      <button
                        key={c.id}
                        type="button"
                        disabled={applyingId !== null}
                        onClick={() => handleSelectCurated(c)}
                        className="p-2.5 rounded-2xl bg-white ring-1 ring-black/[0.06] shadow-sm flex items-center gap-2.5 text-left active:scale-[0.98]"
                      >
                        <img
                          src={c.preview_url}
                          alt={c.title}
                          className="w-12 h-12 rounded-xl object-cover shrink-0 shadow-inner"
                        />
                        <div className="min-w-0">
                          <div className="text-xs font-semibold text-[#1F1A18] truncate">{c.title}</div>
                          <div className="flex items-center gap-1 mt-1">
                            <span className="w-3 h-3 rounded-full ring-1 ring-black/15" style={{ backgroundColor: c.hex }} />
                            <span className="text-[10px] text-[#78716C]">Elegir estilo</span>
                          </div>
                        </div>
                      </button>
                    ))}
                  </div>
                </div>

                {/* 3. Galería Web en Vivo */}
                {data?.web_results && data.web_results.length > 0 && (
                  <div className="space-y-2">
                    <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                      Inspiración Web Real
                    </div>
                    <div className="grid grid-cols-3 gap-2.5">
                      {data.web_results.map((item) => (
                        <button
                          key={item.id}
                          type="button"
                          disabled={applyingId !== null}
                          onClick={() => handleSelectWebPhoto(item)}
                          className="group relative aspect-square rounded-2xl overflow-hidden bg-[#F4EFEA] text-left ring-1 ring-black/[0.06] active:scale-[0.97]"
                        >
                          <img src={item.proxy_url} alt={item.title} loading="lazy" className="w-full h-full object-cover" />
                          <div className="absolute inset-x-0 bottom-0 p-1.5 bg-gradient-to-t from-black/75 to-transparent">
                            <span className="text-[10px] font-medium text-white line-clamp-1">{item.title}</span>
                          </div>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </>
            )}

            {/* 4. Subir captura propia / URL directa */}
            <div className="p-3.5 rounded-2xl bg-[#FAF7F4] space-y-2.5 mb-3">
              <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                ¿Tienes tu propia foto o enlace de referencia?
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="min-h-[42px] px-3.5 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold flex items-center gap-1.5"
                >
                  <Upload className="w-3.5 h-3.5" /> Subir diseño
                </button>
                <button
                  type="button"
                  onClick={handlePasteFromClipboard}
                  className="min-h-[42px] px-3.5 rounded-xl bg-white text-[#1F1A18] text-xs font-semibold shadow-sm ring-1 ring-black/[0.06] flex items-center gap-1.5"
                >
                  <Clipboard className="w-3.5 h-3.5" /> Pegar imagen
                </button>
              </div>
              <form onSubmit={handleImportFromUrl} className="flex gap-1.5 pt-1">
                <div className="relative flex-1">
                  <Link2 className="w-3.5 h-3.5 text-[#8A7F79] absolute left-3 top-3" />
                  <input
                    type="url"
                    value={urlInput}
                    onChange={(e) => setUrlInput(e.target.value)}
                    placeholder="Enlace directo https://... de imagen"
                    className="w-full min-h-[38px] pl-8 pr-2.5 rounded-xl bg-white border border-black/[0.08] text-[11px] focus:outline-none focus:border-[var(--brand-primary)]"
                  />
                </div>
                <button
                  type="submit"
                  disabled={importingUrl || !urlInput.trim()}
                  className="min-h-[38px] px-3 rounded-xl bg-[#1F1A18] text-white text-[11px] font-semibold disabled:opacity-40"
                >
                  {importingUrl ? '...' : 'Cargar'}
                </button>
              </form>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                className="hidden"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f) handleLocalFileOrBlob(f, 'Diseño de referencia');
                  e.target.value = '';
                }}
              />
            </div>
          </div>
        </Drawer.Content>
      </Drawer.Portal>
    </Drawer.Root>
  );
}
