import React, { useEffect, useState } from 'react';
import {
  BarChart3,
  CalendarCheck,
  Check,
  Copy,
  Eye,
  KeyRound,
  LogOut,
  MessageSquare,
  Palette,
  Plus,
  Send,
  Share2,
  ShieldCheck,
  Sparkles,
  Trash2,
  Upload,
  X,
  ZoomIn,
} from 'lucide-react';
import {
  applyAdminAction,
  createProfessional,
  createService,
  createTenant,
  deleteService,
  fetchAdminDashboard,
  getOwnerToken,
  getSuperadminToken,
  sendAdminMessage,
  setOwnerToken,
  updateBrand,
  verifyAdminPin,
} from '../api';

type AdminTab = 'agenda' | 'brand' | 'catalog' | 'finance';

const ALL_VERTICALS = [
  { code: 'NAIL_STUDIO', label: 'Uñas & Nail Art' },
  { code: 'BROW_STUDIO', label: 'Cejas & Visagismo' },
  { code: 'LASH_STUDIO', label: 'Pestañas & Lifting' },
  { code: 'HAIR_STUDIO', label: 'Cabello & Color' },
  { code: 'BARBER_STUDIO', label: 'Barbería & Barba' },
  { code: 'SKIN_STUDIO', label: 'Facial Cosmético' },
];

const CURATED_PALETTES = [
  { name: 'Borgoña Atelier', p: '#8B2635', a: '#C8A27A', b: '#FAF7F4' },
  { name: 'Terracota Cálida', p: '#A84B31', a: '#D9A78C', b: '#FDF9F5' },
  { name: 'Esmeralda Botánica', p: '#1B5E48', a: '#B89B6A', b: '#F7FAF8' },
  { name: 'Obsidiana & Champán', p: '#231F1D', a: '#C8A27A', b: '#FAF8F5' },
];

export function AdminApp({ initialSlug }: { initialSlug: string }) {
  const [slug, setSlug] = useState(initialSlug || 'deicy-yuliana');
  const [tab, setTab] = useState<AdminTab>('agenda');
  const [dash, setDash] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [needsOwnerPin, setNeedsOwnerPin] = useState(false);
  const [pinInput, setPinInput] = useState('');
  const [verifyingPin, setVerifyingPin] = useState(false);
  const [pinErr, setPinErr] = useState('');
  const [toast, setToast] = useState<string | null>(null);

  // Lightbox limpio para diseño enviado por la clienta
  const [lightbox, setLightbox] = useState<{ img: string; title: string; subtitle?: string } | null>(null);

  // Chat In-App & Propuesta Ajuste sin usar window.prompt()
  const [msgDrafts, setMsgDrafts] = useState<Record<string, string>>({});
  const [adjustTargetId, setAdjustTargetId] = useState<string | null>(null);
  const [adjMinutes, setAdjMinutes] = useState(15);
  const [adjPrice, setAdjPrice] = useState(15000);
  const [adjNote, setAdjNote] = useState('Este diseño requiere detalle y tiempo adicional.');

  // Brand Kit Form
  const [brandForm, setBrandForm] = useState<any>({});
  const [logoPreview, setLogoPreview] = useState('');
  const [savingBrand, setSavingBrand] = useState(false);

  // Nuevo Servicio / Profesional / Salón
  const [srvForm, setSrvForm] = useState({
    vertical_code: 'NAIL_STUDIO',
    name: '',
    description: '',
    price_cop: 55000,
    work_duration_min: 60,
    cleanup_buffer_min: 10,
  });
  const [proName, setProName] = useState('');
  const [showNewTenant, setShowNewTenant] = useState(false);
  const [ntForm, setNtForm] = useState({ brand_name: '', owner_name: '', municipality: 'Caldas, Antioquia', whatsapp_e164: '' });

  function notify(msg: string) {
    setToast(msg);
    window.clearTimeout((window as any).__admToastT);
    (window as any).__admToastT = window.setTimeout(() => setToast(null), 3200);
  }

  async function loadDash(targetSlug = slug) {
    if (!getSuperadminToken() && !getOwnerToken(targetSlug)) {
      setNeedsOwnerPin(true);
      setLoading(false);
      return;
    }
    setLoading(true);
    try {
      const data = await fetchAdminDashboard(targetSlug);
      setDash(data);
      setNeedsOwnerPin(false);
      const t = data.tenant;
      document.documentElement.style.setProperty('--brand-primary', t.theme.primary_color || '#8B2635');
      document.title = `${t.brand_name} · Panel Administración`;
      setBrandForm({
        brand_name: t.brand_name || '',
        owner_name: t.owner_name || '',
        slogan: t.slogan || '',
        municipality: t.municipality || '',
        address: t.address || '',
        whatsapp_e164: t.whatsapp_e164 || '',
        business_hours: t.business_hours || '',
        primary_color: t.theme.primary_color || '#8B2635',
        accent_color: t.theme.accent_color || '#C8A27A',
        bg_color: t.theme.bg_color || '#FAF7F4',
        active_verticals: t.active_verticals || ['NAIL_STUDIO'],
        new_pin: '',
      });
      setLogoPreview(t.logo_data_url || '');
    } catch {
      setOwnerToken(targetSlug, null);
      setNeedsOwnerPin(true);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDash(slug);
  }, [slug]);

  async function handleVerifyOwnerPin(e: React.FormEvent) {
    e.preventDefault();
    setPinErr('');
    setVerifyingPin(true);
    try {
      await verifyAdminPin(slug, pinInput.trim());
      setPinInput('');
      setNeedsOwnerPin(false);
      await loadDash(slug);
    } catch (err: any) {
      setPinErr(err.message || 'PIN incorrecto.');
    } finally {
      setVerifyingPin(false);
    }
  }

  if (needsOwnerPin && !dash) {
    return (
      <div className="min-h-[100dvh] w-full bg-[#FAF7F4] text-[#1F1A18] flex items-center justify-center p-4">
        <form onSubmit={handleVerifyOwnerPin} className="editorial-card max-w-sm w-full p-6 space-y-4">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-[var(--brand-primary)] text-white flex items-center justify-center shrink-0">
              <KeyRound className="w-5 h-5" />
            </div>
            <div className="min-w-0">
              <h1 className="font-display font-bold text-lg text-[#1F1A18] truncate">Acceso Dueño del Salón</h1>
              <p className="text-xs text-[#78716C] truncate">Local: /{slug}</p>
            </div>
          </div>

          <p className="text-xs text-[#57534E]">
            Ingresa el PIN privado de tu salón para administrar citas, diseños, tu marca y link de WhatsApp.
          </p>

          <input
            type="password"
            inputMode="numeric"
            value={pinInput}
            onChange={(e) => setPinInput(e.target.value)}
            placeholder="PIN de tu local (inicial: 1234)"
            className="w-full min-h-[46px] px-3.5 rounded-2xl bg-[#FAF7F4] border border-black/[0.08] text-sm focus:outline-none focus:border-[var(--brand-primary)]"
            autoFocus
          />

          {pinErr && <div className="text-xs font-semibold text-red-700">{pinErr}</div>}

          <button
            type="submit"
            disabled={verifyingPin || pinInput.trim().length < 4}
            className="w-full min-h-[46px] rounded-2xl bg-[var(--brand-primary)] text-white text-xs font-semibold disabled:opacity-50"
          >
            {verifyingPin ? 'Verificando...' : 'Entrar a Mi Salón'}
          </button>
        </form>
      </div>
    );
  }

  if (loading && !dash) {
    return (
      <div className="min-h-[100dvh] flex items-center justify-center bg-[#FAF7F4] text-sm font-semibold text-[#57534E]">
        Cargando administración...
      </div>
    );
  }

  const t = dash?.tenant;
  const origin = typeof window !== 'undefined' ? window.location.origin : '';
  const publicBase = dash?.share_info?.public_base_url;
  const shareUrl = publicBase ? `${publicBase}/s/${t?.slug}` : `${origin}/s/${t?.slug}`;
  const waShareHref = `https://wa.me/?text=${encodeURIComponent(
    `Hola! Ya puedes diseñar tu look con tu foto y agendar tu cita en ${t?.brand_name}:\n\n${shareUrl}`
  )}`;

  async function handleAction(aptId: string, action: string) {
    try {
      await applyAdminAction(slug, aptId, { action });
      notify('Cita actualizada.');
      await loadDash(slug);
    } catch (err: any) {
      notify(err.message || 'No se pudo actualizar.');
    }
  }

  async function handleProposeAdjustment() {
    if (!adjustTargetId) return;
    try {
      await applyAdminAction(slug, adjustTargetId, {
        action: 'propose_adjustment',
        extra_minutes: adjMinutes,
        extra_price_cop: adjPrice,
        tech_note: adjNote,
      });
      setAdjustTargetId(null);
      notify('Propuesta enviada directo a la app de la clienta.');
      await loadDash(slug);
    } catch (err: any) {
      notify(err.message || 'No pudimos enviar la propuesta.');
    }
  }

  async function handleSendMsg(aptId: string) {
    const txt = (msgDrafts[aptId] || '').trim();
    if (!txt) return;
    try {
      await sendAdminMessage(slug, aptId, txt);
      setMsgDrafts((p) => ({ ...p, [aptId]: '' }));
      notify('Mensaje enviado a la app de la clienta.');
      await loadDash(slug);
    } catch (err: any) {
      notify(err.message || 'Error enviando mensaje.');
    }
  }

  function handleLogoUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      const img = new Image();
      img.onload = () => {
        const c = document.createElement('canvas');
        c.width = 256;
        c.height = 256;
        const side = Math.min(img.width, img.height);
        c.getContext('2d')!.drawImage(img, (img.width - side) / 2, (img.height - side) / 2, side, side, 0, 0, 256, 256);
        setLogoPreview(c.toDataURL('image/png', 0.9));
        notify('Logo cargado; pulsa Guardar Cambios.');
      };
      img.src = String(ev.target?.result || '');
    };
    reader.readAsDataURL(f);
  }

  async function handleSaveBrand(e: React.FormEvent) {
    e.preventDefault();
    setSavingBrand(true);
    try {
      await updateBrand(slug, {
        brand_name: brandForm.brand_name,
        owner_name: brandForm.owner_name,
        slogan: brandForm.slogan,
        municipality: brandForm.municipality,
        address: brandForm.address,
        whatsapp_e164: brandForm.whatsapp_e164,
        business_hours: brandForm.business_hours,
        active_verticals: brandForm.active_verticals,
        logo_data_url: logoPreview,
        theme: {
          primary_color: brandForm.primary_color,
          accent_color: brandForm.accent_color,
          bg_color: brandForm.bg_color,
        },
        ...(brandForm.new_pin && brandForm.new_pin.trim().length >= 4 ? { admin_pin: brandForm.new_pin.trim() } : {}),
      });
      notify('Marca y configuración actualizadas.');
      await loadDash(slug);
    } catch (err: any) {
      notify(err.message || 'No se pudo guardar.');
    } finally {
      setSavingBrand(false);
    }
  }

  async function handleAddService(e: React.FormEvent) {
    e.preventDefault();
    if (!srvForm.name.trim()) return notify('Escribe el nombre del servicio.');
    try {
      await createService(slug, srvForm);
      setSrvForm((p) => ({ ...p, name: '', description: '' }));
      notify('Servicio agregado.');
      await loadDash(slug);
    } catch (err: any) {
      notify(err.message || 'Error al validar reglas.');
    }
  }

  async function handleAddPro() {
    if (proName.trim().length < 2) return notify('Escribe el nombre de la especialista.');
    try {
      await createProfessional(slug, { display_name: proName.trim() });
      setProName('');
      notify('Especialista agregada.');
      await loadDash(slug);
    } catch (err: any) {
      notify(err.message || 'No se pudo agregar.');
    }
  }

  async function handleCreateTenant(e: React.FormEvent) {
    e.preventDefault();
    if (ntForm.brand_name.trim().length < 2) return;
    try {
      const created = await createTenant(ntForm);
      setShowNewTenant(false);
      setSlug(created.slug);
      notify(`Salón "${created.brand_name}" creado.`);
    } catch (err: any) {
      notify(err.message || 'No se pudo crear.');
    }
  }

  const appointments = dash?.appointments || [];
  const metrics = dash?.metrics || {};
  const isSuperadmin = dash?.role_scope === 'SUPERADMIN';

  return (
    <div className="min-h-[100dvh] w-full bg-[#FAF7F4] text-[#1F1A18] overflow-x-clip pb-24">
      {/* Header Editorial Admin (estrictamente aislado: Dueño solo ve su local; Adamo ve plataforma) */}
      <header className="sticky top-0 z-30 bg-white/90 backdrop-blur-md border-b border-black/[0.05]">
        <div className="max-w-4xl mx-auto px-4 h-14 flex items-center justify-between gap-2">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-9 h-9 rounded-xl bg-[var(--brand-primary)] text-white flex items-center justify-center font-display font-bold text-xs overflow-hidden shrink-0">
              {t?.logo_data_url ? (
                <img src={t.logo_data_url} alt={t.brand_name} className="w-full h-full object-cover" />
              ) : (
                t?.monogram || 'BI'
              )}
            </div>
            <div className="min-w-0">
              {isSuperadmin ? (
                <select
                  value={slug}
                  onChange={(e) => setSlug(e.target.value)}
                  className="font-display font-bold text-sm bg-transparent focus:outline-none truncate max-w-[165px]"
                >
                  {(dash?.all_tenants || []).map((it: any) => (
                    <option key={it.slug} value={it.slug}>
                      {it.brand_name}
                    </option>
                  ))}
                </select>
              ) : (
                <div className="font-display font-bold text-sm text-[#1F1A18] truncate max-w-[175px]">
                  {t?.brand_name}
                </div>
              )}
              <div className="text-[10px] text-[#78716C] truncate">
                {isSuperadmin ? `Adamo · Pruebas (${t?.municipality})` : `Dueño del Local · ${t?.municipality}`}
              </div>
            </div>
          </div>

          <div className="flex items-center gap-1.5 shrink-0">
            {isSuperadmin && (
              <>
                <a
                  href="/"
                  className="min-h-[36px] px-2.5 rounded-xl bg-[#1F1A18] text-white text-xs font-semibold flex items-center gap-1"
                >
                  Plataforma
                </a>
                <button
                  type="button"
                  onClick={() => setShowNewTenant((v) => !v)}
                  className="min-h-[36px] px-2.5 rounded-xl bg-[#FAF7F4] text-xs font-semibold flex items-center gap-1"
                >
                  <Plus className="w-3.5 h-3.5" /> Salón
                </button>
              </>
            )}
            <a
              href={`/s/${encodeURIComponent(slug)}`}
              target="_blank"
              rel="noreferrer"
              className="min-h-[36px] px-3 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold flex items-center gap-1"
            >
              <Eye className="w-3.5 h-3.5" /> Ver App
            </a>
            {!isSuperadmin && (
              <button
                type="button"
                onClick={() => {
                  setOwnerToken(slug, null);
                  setDash(null);
                  setNeedsOwnerPin(true);
                }}
                className="min-h-[36px] px-2.5 rounded-xl bg-[#FAF7F4] text-[#57534E] text-xs font-semibold flex items-center gap-1"
                title="Cerrar sesión"
              >
                <LogOut className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 pt-4 space-y-4">
        {isSuperadmin && showNewTenant && (
          <form onSubmit={handleCreateTenant} className="editorial-card p-4 space-y-3">
            <div className="flex justify-between items-center">
              <h2 className="font-display font-semibold text-base">Nuevo Salón Independiente</h2>
              <button type="button" onClick={() => setShowNewTenant(false)} className="text-xs text-[#78716C]">Cerrar</button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              <input
                type="text"
                placeholder="Nombre del salón *"
                value={ntForm.brand_name}
                onChange={(e) => setNtForm({ ...ntForm, brand_name: e.target.value })}
                className="min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] border border-black/[0.08] text-xs"
              />
              <input
                type="text"
                placeholder="Municipio"
                value={ntForm.municipality}
                onChange={(e) => setNtForm({ ...ntForm, municipality: e.target.value })}
                className="min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] border border-black/[0.08] text-xs"
              />
            </div>
            <button type="submit" className="min-h-[42px] px-4 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold">
              Crear Salón
            </button>
          </form>
        )}

        {/* Tarjeta única para enviar link de bienvenida por WhatsApp */}
        <section className="editorial-card p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="min-w-0">
            <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-emerald-700">
              Link único de entrada por WhatsApp
            </div>
            <div className="text-xs font-mono text-[#1F1A18] truncate mt-0.5">{shareUrl}</div>
          </div>
          <div className="flex gap-2 shrink-0">
            <button
              type="button"
              onClick={async () => {
                await navigator.clipboard?.writeText(shareUrl);
                notify('Enlace copiado.');
              }}
              className="min-h-[38px] px-3 rounded-xl bg-[#FAF7F4] text-xs font-semibold flex items-center gap-1.5"
            >
              <Copy className="w-3.5 h-3.5" /> Copiar
            </button>
            <a
              href={waShareHref}
              target="_blank"
              rel="noreferrer"
              className="min-h-[38px] px-3.5 rounded-xl bg-[#16A34A] text-white text-xs font-semibold flex items-center gap-1.5"
            >
              <Share2 className="w-3.5 h-3.5" /> Enviar WhatsApp
            </a>
          </div>
        </section>

        {/* TAB 1: AGENDA Y VALIDACIÓN VISUAL */}
        {tab === 'agenda' && (
          <section className="space-y-3">
            {metrics.pending_validations_count > 0 && (
              <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 text-amber-900 text-xs font-semibold">
                Tienes {metrics.pending_validations_count} diseño(s) esperando tu revisión antes de la cita.
              </div>
            )}

            {appointments.length === 0 ? (
              <div className="editorial-card p-8 text-center text-xs text-[#78716C]">
                Aún no hay citas en la agenda de {t?.brand_name}. Comparte tu enlace arriba para recibir la primera reserva.
              </div>
            ) : (
              appointments.map((a: any) => {
                const brief = a.design_brief || a.look_reference;
                const isPending = a.status === 'PENDING_TECH_VALIDATION';
                const isClosed = a.status === 'COMPLETED' || a.status === 'CANCELLED';
                return (
                  <div key={a.id} className="editorial-card p-4 space-y-3">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="text-xs font-semibold text-[#78716C]">
                          {a.date} · {a.start_time} - {a.end_time} · {a.code}
                        </div>
                        <h3 className="font-bold text-base text-[#1F1A18]">
                          {a.client_name} <span className="text-xs font-normal text-[#78716C]">({a.client_phone})</span>
                        </h3>
                        <div className="text-xs text-[#57534E]">
                          {a.service_names.join(' + ')} · Con {a.professional_name} ·{' '}
                          <strong className="text-[var(--brand-primary)]">$ {Number(a.total_cop).toLocaleString('es-CO')}</strong>
                        </div>
                      </div>
                      <span className="px-2.5 py-1 rounded-full bg-[#FAF7F4] text-[10px] font-bold shrink-0">
                        {a.status}
                      </span>
                    </div>

                    {brief && (
                      <div className="p-2.5 rounded-2xl bg-[#FAF7F4] flex items-center gap-3">
                        {brief.preview_snapshot_data_url && (
                          <button
                            type="button"
                            onClick={() =>
                              setLightbox({
                                img: brief.preview_snapshot_data_url,
                                title: `${brief.name || 'Diseño'} · ${a.client_name}`,
                                subtitle: (brief.chips || []).join(' · '),
                              })
                            }
                            className="relative w-20 h-16 rounded-xl overflow-hidden shrink-0 group ring-1 ring-black/10"
                          >
                            <img src={brief.preview_snapshot_data_url} alt="Diseño" className="w-full h-full object-cover" />
                            <span className="absolute inset-0 bg-black/25 opacity-0 group-hover:opacity-100 flex items-center justify-center text-white">
                              <ZoomIn className="w-4 h-4" />
                            </span>
                          </button>
                        )}
                        <div className="min-w-0">
                          <div className="text-xs font-semibold text-[#1F1A18] truncate">{brief.name || 'Look'}</div>
                          <div className="text-[11px] text-[#78716C] truncate">{(brief.chips || []).join(' · ')}</div>
                        </div>
                      </div>
                    )}

                    {/* Botones de acción limpia */}
                    {!isClosed && (
                      <div className="flex flex-wrap gap-2">
                        {isPending && (
                          <>
                            <button
                              type="button"
                              onClick={() => handleAction(a.id, 'approve_tech')}
                              className="min-h-[38px] px-3.5 rounded-xl bg-emerald-700 text-white text-xs font-semibold"
                            >
                              Aprobar Diseño
                            </button>
                            <button
                              type="button"
                              onClick={() => handleAction(a.id, 'approve_and_extend_15m')}
                              className="min-h-[38px] px-3 rounded-xl bg-[#FAF7F4] text-xs font-semibold"
                            >
                              +15m y Aprobar
                            </button>
                            <button
                              type="button"
                              onClick={() => setAdjustTargetId(a.id)}
                              className="min-h-[38px] px-3 rounded-xl bg-purple-50 text-purple-800 text-xs font-semibold"
                            >
                              Proponer ajuste
                            </button>
                          </>
                        )}
                        {!isPending && (
                          <>
                            <button
                              type="button"
                              onClick={() => handleAction(a.id, 'check_in')}
                              className="min-h-[38px] px-3 rounded-xl bg-[#FAF7F4] text-xs font-semibold"
                            >
                              Llegó
                            </button>
                            <button
                              type="button"
                              onClick={() => handleAction(a.id, 'complete')}
                              className="min-h-[38px] px-3.5 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold"
                            >
                              Completar
                            </button>
                          </>
                        )}
                        <button
                          type="button"
                          onClick={() => handleAction(a.id, 'cancel')}
                          className="min-h-[38px] px-3 rounded-xl bg-red-50 text-red-700 text-xs font-semibold"
                        >
                          Cancelar
                        </button>
                      </div>
                    )}

                    {/* Hilo In-App con la clienta */}
                    <div className="pt-2.5 border-t border-black/[0.05] space-y-2">
                      <div className="text-[11px] font-semibold text-[#78716C] flex items-center gap-1">
                        <MessageSquare className="w-3.5 h-3.5" /> Mensajes dentro de la app
                      </div>
                      <div className="space-y-1 max-h-28 overflow-y-auto">
                        {(a.messages || []).map((m: any) => (
                          <div key={m.id} className="text-xs text-[#3F3734]">
                            <strong>{m.sender_role === 'SALON' ? 'Tú' : m.sender_name}:</strong> {m.body}
                          </div>
                        ))}
                      </div>
                      {!isClosed && (
                        <div className="flex gap-1.5">
                          <input
                            type="text"
                            value={msgDrafts[a.id] || ''}
                            onChange={(e) => setMsgDrafts((p) => ({ ...p, [a.id]: e.target.value }))}
                            placeholder="Responder a la app de la clienta..."
                            className="flex-1 min-h-[38px] px-3 rounded-xl bg-[#FAF7F4] text-xs focus:outline-none"
                          />
                          <button
                            type="button"
                            onClick={() => handleSendMsg(a.id)}
                            className="min-w-[40px] min-h-[38px] rounded-xl bg-[#1F1A18] text-white flex items-center justify-center"
                          >
                            <Send className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })
            )}
          </section>
        )}

        {/* TAB 2: MARCA, LOGO Y VERTICALES ACTIVAS */}
        {tab === 'brand' && (
          <form onSubmit={handleSaveBrand} className="editorial-card p-5 space-y-5">
            <div className="flex items-center gap-4">
              <div
                className="w-16 h-16 rounded-2xl text-white flex items-center justify-center font-display font-bold text-xl overflow-hidden shrink-0"
                style={{ backgroundColor: brandForm.primary_color }}
              >
                {logoPreview ? <img src={logoPreview} alt="Logo" className="w-full h-full object-cover" /> : t?.monogram}
              </div>
              <div className="space-y-1.5">
                <div className="text-sm font-semibold">Logo de tu salón</div>
                <label className="inline-flex items-center gap-1.5 min-h-[36px] px-3.5 rounded-xl bg-[#FAF7F4] text-xs font-semibold cursor-pointer">
                  <Upload className="w-3.5 h-3.5" /> Subir logo
                  <input type="file" accept="image/*" className="hidden" onChange={handleLogoUpload} />
                </label>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <input
                type="text"
                placeholder="Nombre comercial"
                value={brandForm.brand_name || ''}
                onChange={(e) => setBrandForm({ ...brandForm, brand_name: e.target.value })}
                className="min-h-[44px] px-3.5 rounded-xl bg-[#FAF7F4] text-xs"
              />
              <input
                type="text"
                placeholder="Municipio / Ciudad"
                value={brandForm.municipality || ''}
                onChange={(e) => setBrandForm({ ...brandForm, municipality: e.target.value })}
                className="min-h-[44px] px-3.5 rounded-xl bg-[#FAF7F4] text-xs"
              />
              <input
                type="text"
                placeholder="Eslogan"
                value={brandForm.slogan || ''}
                onChange={(e) => setBrandForm({ ...brandForm, slogan: e.target.value })}
                className="min-h-[44px] px-3.5 rounded-xl bg-[#FAF7F4] text-xs sm:col-span-2"
              />
            </div>

            <div>
              <div className="text-xs font-semibold text-[#78716C] mb-2">Paletas de Color Curadas</div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {CURATED_PALETTES.map((pal) => (
                  <button
                    key={pal.name}
                    type="button"
                    onClick={() => setBrandForm({ ...brandForm, primary_color: pal.p, accent_color: pal.a, bg_color: pal.b })}
                    className="p-2.5 rounded-2xl bg-[#FAF7F4] flex items-center gap-2 text-left"
                  >
                    <div className="flex -space-x-1.5 shrink-0">
                      <span className="w-4 h-4 rounded-full ring-1 ring-white" style={{ backgroundColor: pal.p }} />
                      <span className="w-4 h-4 rounded-full ring-1 ring-white" style={{ backgroundColor: pal.a }} />
                    </div>
                    <span className="text-[11px] font-semibold truncate">{pal.name}</span>
                  </button>
                ))}
              </div>
            </div>

            <div>
              <div className="text-xs font-semibold text-[#78716C] mb-2">Especialidades activas en tu App Clienta</div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                {ALL_VERTICALS.map((v) => {
                  const checked = (brandForm.active_verticals || []).includes(v.code);
                  return (
                    <button
                      key={v.code}
                      type="button"
                      onClick={() => {
                        const curr = new Set(brandForm.active_verticals || []);
                        if (curr.has(v.code) && curr.size > 1) curr.delete(v.code);
                        else curr.add(v.code);
                        setBrandForm({ ...brandForm, active_verticals: Array.from(curr) });
                      }}
                      className={`min-h-[42px] px-3 rounded-xl text-xs font-semibold flex items-center justify-between ${
                        checked ? 'bg-[var(--brand-primary-soft)] text-[var(--brand-primary)] ring-1 ring-[var(--brand-primary)]' : 'bg-[#FAF7F4] text-[#57534E]'
                      }`}
                    >
                      <span>{v.label}</span>
                      {checked && <Check className="w-3.5 h-3.5" />}
                    </button>
                  );
                })}
              </div>
            </div>

            <div>
              <div className="text-xs font-semibold text-[#78716C] mb-1.5">PIN privado del Dueño (opcional cambiar)</div>
              <input
                type="password"
                inputMode="numeric"
                placeholder="Nuevo PIN de 4+ dígitos (dejar vacío para mantener)"
                value={brandForm.new_pin || ''}
                onChange={(e) => setBrandForm({ ...brandForm, new_pin: e.target.value })}
                className="w-full min-h-[42px] px-3.5 rounded-xl bg-[#FAF7F4] text-xs"
              />
            </div>

            <button
              type="submit"
              disabled={savingBrand}
              className="min-h-[48px] px-6 rounded-2xl bg-[var(--brand-primary)] text-white text-xs font-semibold"
            >
              {savingBrand ? 'Guardando...' : 'Guardar Cambios'}
            </button>
          </form>
        )}

        {/* TAB 3: SERVICIOS Y EQUIPO */}
        {tab === 'catalog' && (
          <section className="space-y-4">
            <form onSubmit={handleAddService} className="editorial-card p-4 space-y-3">
              <h3 className="font-display font-semibold text-base">Agregar Servicio</h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <select
                  value={srvForm.vertical_code}
                  onChange={(e) => setSrvForm({ ...srvForm, vertical_code: e.target.value })}
                  className="min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] text-xs"
                >
                  {ALL_VERTICALS.map((v) => (
                    <option key={v.code} value={v.code}>{v.label}</option>
                  ))}
                </select>
                <input
                  type="text"
                  placeholder="Nombre del servicio"
                  value={srvForm.name}
                  onChange={(e) => setSrvForm({ ...srvForm, name: e.target.value })}
                  className="min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] text-xs"
                />
                <input
                  type="number"
                  placeholder="Precio COP"
                  value={srvForm.price_cop}
                  onChange={(e) => setSrvForm({ ...srvForm, price_cop: Number(e.target.value) })}
                  className="min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] text-xs"
                />
                <input
                  type="number"
                  placeholder="Duración (min)"
                  value={srvForm.work_duration_min}
                  onChange={(e) => setSrvForm({ ...srvForm, work_duration_min: Number(e.target.value) })}
                  className="min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] text-xs"
                />
              </div>
              <button type="submit" className="min-h-[42px] px-4 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold">
                + Agregar Servicio
              </button>
            </form>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {(dash?.services || []).map((s: any) => (
                <div key={s.id} className="editorial-card p-3.5 flex items-center justify-between gap-2">
                  <div>
                    <span className="text-[10px] font-bold text-[#78716C]">{s.vertical_code}</span>
                    <div className="text-sm font-semibold">{s.name}</div>
                    <div className="text-xs text-[var(--brand-primary)] font-bold">
                      $ {Number(s.price_cop).toLocaleString('es-CO')} · {s.work_duration_min} min
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={async () => {
                      await deleteService(slug, s.id);
                      await loadDash(slug);
                    }}
                    className="w-9 h-9 rounded-xl bg-red-50 text-red-700 flex items-center justify-center shrink-0"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>

            <div className="editorial-card p-4 space-y-2.5">
              <h3 className="font-display font-semibold text-base">Equipo</h3>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={proName}
                  onChange={(e) => setProName(e.target.value)}
                  placeholder="Nombre de especialista"
                  className="flex-1 min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] text-xs"
                />
                <button
                  type="button"
                  onClick={handleAddPro}
                  className="min-h-[42px] px-4 rounded-xl bg-[#1F1A18] text-white text-xs font-semibold"
                >
                  Agregar
                </button>
              </div>
              <div className="flex flex-wrap gap-2">
                {(dash?.professionals || []).map((p: any) => (
                  <span key={p.id} className="px-3 py-1.5 rounded-full bg-[#FAF7F4] text-xs font-semibold">
                    {p.display_name}
                  </span>
                ))}
              </div>
            </div>
          </section>
        )}

        {/* TAB 4: FINANZAS & CUMPLIMIENTO */}
        {tab === 'finance' && (
          <section className="space-y-4">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {[
                { label: 'Citas Hoy', val: metrics.today_count || 0 },
                { label: 'Devengado', val: `$ ${Number(metrics.accrual_revenue_cop || 0).toLocaleString('es-CO')}` },
                { label: 'Caja Cobrada', val: `$ ${Number(metrics.cash_collected_cop || 0).toLocaleString('es-CO')}` },
                { label: 'IVA 19% Est.', val: `$ ${Number(metrics.iva_19_cop || 0).toLocaleString('es-CO')}` },
              ].map((k) => (
                <div key={k.label} className="editorial-card p-4">
                  <div className="text-[11px] font-semibold text-[#78716C]">{k.label}</div>
                  <div className="text-lg font-bold text-[#1F1A18] mt-1 tabular-nums">{k.val}</div>
                </div>
              ))}
            </div>

            <div className="editorial-card p-4 space-y-2">
              <div className="flex items-center gap-2 text-xs font-bold text-emerald-800">
                <ShieldCheck className="w-4 h-4" /> Auditoría WORM SHA-256 ({dash?.worm_audit?.chain_valid ? 'Íntegra' : 'Revisar'})
              </div>
              <p className="text-xs text-[#78716C]">
                Bloques sellados: {dash?.worm_audit?.total_blocks || 0} · Solicitudes ARCO Ley 1581: {(dash?.arco_requests || []).length}
              </p>
            </div>
          </section>
        )}
      </main>

      {/* Bottom Navigation Admin Móvil */}
      <nav className="fixed bottom-0 left-0 right-0 z-40 bg-white/95 backdrop-blur-lg border-t border-black/[0.06] safe-pb">
        <div className="max-w-4xl mx-auto grid grid-cols-4 h-16">
          {[
            { id: 'agenda', label: 'Agenda', Icon: CalendarCheck },
            { id: 'brand', label: 'Marca', Icon: Palette },
            { id: 'catalog', label: 'Catálogo', Icon: Sparkles },
            { id: 'finance', label: 'Finanzas', Icon: BarChart3 },
          ].map(({ id, label, Icon }) => {
            const active = tab === id;
            return (
              <button
                key={id}
                type="button"
                onClick={() => setTab(id as AdminTab)}
                className={`flex flex-col items-center justify-center gap-0.5 min-h-[48px] ${
                  active ? 'text-[var(--brand-primary)] font-bold' : 'text-[#78716C]'
                }`}
              >
                <Icon className="w-5 h-5" strokeWidth={active ? 2.2 : 1.7} />
                <span className="text-[11px]">{label}</span>
              </button>
            );
          })}
        </div>
      </nav>

      {/* Lightbox limpio y nítido */}
      {lightbox && (
        <div className="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-4 space-y-3 shadow-2xl">
            <div className="flex items-center justify-between gap-2">
              <div className="min-w-0">
                <h3 className="font-display font-semibold text-base truncate">{lightbox.title}</h3>
                {lightbox.subtitle && <p className="text-[11px] text-[#78716C] truncate">{lightbox.subtitle}</p>}
              </div>
              <button
                type="button"
                onClick={() => setLightbox(null)}
                className="w-8 h-8 rounded-full bg-[#FAF7F4] flex items-center justify-center shrink-0"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <img src={lightbox.img} alt={lightbox.title} className="w-full rounded-2xl object-cover" />
          </div>
        </div>
      )}

      {/* Modal limpio de propuesta de ajuste (cero window.prompt) */}
      {adjustTargetId && (
        <div className="fixed inset-0 bg-black/55 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-sm w-full p-5 space-y-3 shadow-2xl">
            <h3 className="font-display font-semibold text-lg">Proponer ajuste a la clienta</h3>
            <div className="grid grid-cols-2 gap-2.5">
              <div>
                <label className="block text-[11px] font-semibold text-[#78716C] mb-1">Minutos extra</label>
                <input
                  type="number"
                  value={adjMinutes}
                  onChange={(e) => setAdjMinutes(Number(e.target.value))}
                  className="w-full min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] text-xs"
                />
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-[#78716C] mb-1">Valor extra COP</label>
                <input
                  type="number"
                  value={adjPrice}
                  onChange={(e) => setAdjPrice(Number(e.target.value))}
                  className="w-full min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] text-xs"
                />
              </div>
            </div>
            <input
              type="text"
              value={adjNote}
              onChange={(e) => setAdjNote(e.target.value)}
              className="w-full min-h-[42px] px-3 rounded-xl bg-[#FAF7F4] text-xs"
            />
            <div className="flex gap-2 justify-end">
              <button type="button" onClick={() => setAdjustTargetId(null)} className="min-h-[40px] px-4 rounded-xl bg-[#FAF7F4] text-xs font-semibold">
                Cancelar
              </button>
              <button type="button" onClick={handleProposeAdjustment} className="min-h-[40px] px-4 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold">
                Enviar Propuesta
              </button>
            </div>
          </div>
        </div>
      )}

      {toast && (
        <div className="fixed top-16 left-1/2 -translate-x-1/2 z-[100] px-4 py-2 rounded-full bg-[#1F1A18] text-white text-xs font-semibold shadow-xl">
          {toast}
        </div>
      )}
    </div>
  );
}
export default AdminApp;
