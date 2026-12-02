import React, { useEffect, useRef, useState } from 'react';
import { Drawer } from 'vaul';
import { Clipboard, ExternalLink, Search, Sparkles, Upload, X } from 'lucide-react';
import { searchDesigns } from '../api';
import { extractDominantPalette, downscaleImageFile, loadImageToCanvas } from '../visionEngine';
import type { VerticalCode } from '../types';

interface Props {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  vertical: VerticalCode;
  onApplyDesign: (opts: {
    dataUrl: string;
    textureCanvas: HTMLCanvasElement;
    palette: string[];
    title: string;
    primaryHex?: string;
  }) => void;
  onToast: (msg: string) => void;
}

export function DesignFinderSheet({ open, onOpenChange, vertical, onApplyDesign, onToast }: Props) {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [applyingId, setApplyingId] = useState<string | null>(null);
  const [data, setData] = useState<{
    vertical_label: string;
    curated: any[];
    web_results: any[];
    external_portals: Array<{ name: string; url: string }>;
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
      runSearch(query);
    }
  }, [open, vertical]);

  async function handleSelectCurated(item: any) {
    setApplyingId(item.id);
    try {
      const res = await loadImageToCanvas(item.preview_url, 420);
      const palette = [item.hex, item.accent_hex, ...extractDominantPalette(res.canvas)].slice(0, 3);
      onApplyDesign({
        dataUrl: res.dataUrl,
        textureCanvas: res.canvas,
        palette,
        title: item.title,
        primaryHex: item.hex,
      });
      onOpenChange(false);
      onToast(`Aplicado "${item.title}" a tu foto`);
    } catch {
      onToast('No se pudo cargar este estilo.');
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
        textureCanvas: res.canvas,
        palette,
        title: item.title || 'Diseño Web',
        primaryHex: palette[0],
      });
      onOpenChange(false);
      onToast('¡Diseño aplicado sobre tu foto!');
    } catch {
      onToast('Esa imagen externa tardó en responder; prueba otra.');
    } finally {
      setApplyingId(null);
    }
  }

  async function handleLocalFileOrBlob(blob: Blob, label = 'Diseño de Internet') {
    try {
      const res = await downscaleImageFile(blob, 512);
      const palette = extractDominantPalette(res.canvas);
      onApplyDesign({
        dataUrl: res.dataUrl,
        textureCanvas: res.canvas,
        palette,
        title: label,
        primaryHex: palette[0],
      });
      onOpenChange(false);
      onToast('¡Diseño cargado y aplicado a tu foto!');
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
          await handleLocalFileOrBlob(blob, 'Diseño pegado de la web');
          return;
        }
      }
      onToast('Copia primero una imagen o usa "Subir captura".');
    } catch {
      onToast('El navegador no autorizó el portapapeles; usa "Subir captura".');
    }
  }

  return (
    <Drawer.Root open={open} onOpenChange={onOpenChange}>
      <Drawer.Portal>
        <Drawer.Overlay className="fixed inset-0 bg-black/45 backdrop-blur-[2px] z-50" />
        <Drawer.Content className="fixed bottom-0 left-0 right-0 z-50 bg-white rounded-t-3xl max-h-[86dvh] flex flex-col max-w-2xl mx-auto outline-none shadow-2xl">
          <div className="mx-auto w-12 h-1.5 rounded-full bg-[#DFD5CC] my-3 shrink-0" />

          <div className="px-5 pb-3 flex items-center justify-between gap-3 border-b border-[#F2ECE6]">
            <div>
              <Drawer.Title className="font-display font-semibold text-lg text-[#1F1A18]">
                Busca tu diseño
              </Drawer.Title>
              <p className="text-xs text-[#78716C]">
                {data?.vertical_label || 'Tendencias'} · Toca uno y se aplica en tu foto al instante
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

          <div className="p-4 overflow-y-auto space-y-5">
            {/* Barra de búsqueda en vivo */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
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
                  placeholder="Ej. francesa dorada, mármol, balayage miel, mid fade..."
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

            {/* Acciones para diseños encontrados en la web (Pinterest / Google / Captura) */}
            <div className="p-3.5 rounded-2xl bg-[#FAF7F4] space-y-2.5">
              <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                ¿Viste un diseño en internet? Tráelo a tu foto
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
                {(data?.external_portals || []).map((ext) => (
                  <a
                    key={ext.name}
                    href={ext.url}
                    target="_blank"
                    rel="noreferrer"
                    className="min-h-[42px] px-3 rounded-xl bg-white text-[#57534E] text-xs font-medium ring-1 ring-black/[0.06] flex items-center gap-1"
                  >
                    {ext.name} <ExternalLink className="w-3 h-3" />
                  </a>
                ))}
              </div>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                className="hidden"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f) handleLocalFileOrBlob(f, 'Diseño de la web');
                  e.target.value = '';
                }}
              />
            </div>

            {/* Galería web Openverse en tiempo real */}
            {loading ? (
              <div className="grid grid-cols-3 gap-2.5">
                {[1, 2, 3, 4, 5, 6].map((n) => (
                  <div key={n} className="aspect-square rounded-2xl bg-[#EFE9E2] animate-pulse" />
                ))}
              </div>
            ) : (
              <>
                {data?.web_results && data.web_results.length > 0 && (
                  <div className="space-y-2">
                    <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C] flex items-center gap-1">
                      <Sparkles className="w-3.5 h-3.5 text-[var(--brand-primary)]" /> Inspiración de la Web
                    </div>
                    <div className="grid grid-cols-3 gap-2.5">
                      {data.web_results.map((item) => (
                        <button
                          key={item.id}
                          type="button"
                          disabled={applyingId !== null}
                          onClick={() => handleSelectWebPhoto(item)}
                          className="group relative aspect-square rounded-2xl overflow-hidden bg-[#F4EFEA] text-left focus:outline-none ring-1 ring-black/[0.06] active:scale-[0.97] transition-transform"
                        >
                          <img
                            src={item.proxy_url}
                            alt={item.title}
                            loading="lazy"
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                          />
                          <div className="absolute inset-x-0 bottom-0 p-1.5 bg-gradient-to-t from-black/70 to-transparent">
                            <span className="text-[10px] font-medium text-white line-clamp-1">
                              {applyingId === item.id ? 'Aplicando...' : item.title}
                            </span>
                          </div>
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* Estilos Curados Instantáneos */}
                <div className="space-y-2 pb-4">
                  <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                    Estilos de Estudio Instantáneos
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
                          className="w-11 h-11 rounded-xl object-cover shrink-0 shadow-inner"
                        />
                        <div className="min-w-0">
                          <div className="text-xs font-semibold text-[#1F1A18] truncate">{c.title}</div>
                          <div className="text-[10px] text-[#78716C]">Tocar para probar</div>
                        </div>
                      </button>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>
        </Drawer.Content>
      </Drawer.Portal>
    </Drawer.Root>
  );
}
