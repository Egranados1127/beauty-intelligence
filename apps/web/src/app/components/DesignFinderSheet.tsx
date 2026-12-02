import React, { useEffect, useRef, useState } from 'react';
import { Drawer } from 'vaul';
import { Clipboard, Link2, Search, Sparkles, Upload, X } from 'lucide-react';
import { importDesignFromUrl, searchDesigns } from '../api';
import { downscaleImageFile, extractDominantPalette, loadImageToCanvas } from '../visionEngine';
import type { VerticalCode } from '../types';

interface Props {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  vertical: VerticalCode;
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

export function DesignFinderSheet({ open, onOpenChange, vertical, onApplyDesign, onToast }: Props) {
  const [query, setQuery] = useState('');
  const [activeTag, setActiveTag] = useState('Todos');
  const [urlInput, setUrlInput] = useState('');
  const [importingUrl, setImportingUrl] = useState(false);
  const [loading, setLoading] = useState(false);
  const [applyingId, setApplyingId] = useState<string | null>(null);
  const [data, setData] = useState<{
    vertical_label: string;
    quick_tags?: string[];
    curated: any[];
    web_results: any[];
  } | null>(null);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  async function runSearch(q: string) {
    setLoading(true);
    try {
      const res = await searchDesigns(vertical, q);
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
  }, [open, vertical]);

  function handleSelectCurated(item: any) {
    setApplyingId(item.id);
    try {
      onApplyDesign({
        dataUrl: item.preview_url,
        textureCanvas: null,
        palette: [item.hex, item.accent_hex || '#FFFFFF'],
        title: item.title,
        primaryHex: item.hex,
        accentHex: item.accent_hex || '#FFFFFF',
        designCode: item.design_code,
        shape: item.shape,
      });
      onOpenChange(false);
      onToast(`Aplicado "${item.title}" respetando tu tamaño`);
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
      onToast('Paleta del diseño aplicada a tu foto');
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
      onToast('Diseño importado y aplicado a tu foto');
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
      onToast('Diseño cargado y aplicado manteniendo tu tamaño');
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
        <Drawer.Content className="fixed bottom-0 left-0 right-0 z-50 bg-white rounded-t-3xl max-h-[88dvh] flex flex-col max-w-2xl mx-auto outline-none shadow-2xl">
          <div className="mx-auto w-12 h-1.5 rounded-full bg-[#DFD5CC] my-3 shrink-0" />

          <div className="px-5 pb-3 flex items-center justify-between gap-3 border-b border-[#F2ECE6]">
            <div>
              <Drawer.Title className="font-display font-semibold text-lg text-[#1F1A18]">
                Busca tu diseño (sin salir de la app)
              </Drawer.Title>
              <p className="text-xs text-[#78716C]">
                {data?.vertical_label || 'Tendencias'} · Toca cualquiera y se aplica directo en tu foto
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
            {/* Buscador + Chips rápidos */}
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
                  placeholder="Ej. francesa, aura, vino, cat-eye, balayage..."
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
                      activeTag === tag
                        ? 'bg-[var(--brand-primary)] text-white'
                        : 'bg-[#FAF7F4] text-[#57534E]'
                    }`}
                  >
                    {tag}
                  </button>
                ))}
              </div>
            )}

            {/* 1. Estilos editoriales curados listos en 1 toque */}
            {loading ? (
              <div className="grid grid-cols-2 gap-2.5">
                {[1, 2, 3, 4].map((n) => (
                  <div key={n} className="h-20 rounded-2xl bg-[#EFE9E2] animate-pulse" />
                ))}
              </div>
            ) : (
              <>
                <div className="space-y-2">
                  <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C] flex items-center gap-1">
                    <Sparkles className="w-3.5 h-3.5 text-[var(--brand-primary)]" /> Diseños Listos para Probar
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
                            <span className="text-[10px] text-[#78716C]">Tocar para aplicar</span>
                          </div>
                        </div>
                      </button>
                    ))}
                  </div>
                </div>

                {/* 2. Galería Web en Vivo dentro de la app */}
                {data?.web_results && data.web_results.length > 0 && (
                  <div className="space-y-2">
                    <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                      Fotos Reales de la Web (toca para extraer tono)
                    </div>
                    <div className="grid grid-cols-3 gap-2.5">
                      {data.web_results.map((item) => (
                        <button
                          key={item.id}
                          type="button"
                          disabled={applyingId !== null}
                          onClick={() => handleSelectWebPhoto(item)}
                          className="group relative aspect-square rounded-2xl overflow-hidden bg-[#F4EFEA] text-left ring-1 ring-black/[0.06] active:scale-[0.97] transition-transform"
                        >
                          <img
                            src={item.proxy_url}
                            alt={item.title}
                            loading="lazy"
                            className="w-full h-full object-cover"
                          />
                          <div className="absolute inset-x-0 bottom-0 p-1.5 bg-gradient-to-t from-black/75 to-transparent">
                            <span className="text-[10px] font-medium text-white line-clamp-1">
                              {applyingId === item.id ? 'Aplicando...' : item.title}
                            </span>
                          </div>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </>
            )}

            {/* 3. Importar captura propia o link directo sin salir de la app */}
            <div className="p-3.5 rounded-2xl bg-[#FAF7F4] space-y-2.5 mb-3">
              <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                ¿Guardaste una foto o captura de Pinterest / Instagram?
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="min-h-[42px] px-3.5 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold flex items-center gap-1.5"
                >
                  <Upload className="w-3.5 h-3.5" /> Subir captura o foto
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
                    placeholder="O pega enlace directo https://... de una imagen"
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
                  if (f) handleLocalFileOrBlob(f, 'Captura de referencia');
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
