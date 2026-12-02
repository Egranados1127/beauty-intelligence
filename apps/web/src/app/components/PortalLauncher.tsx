import React, { useEffect, useState } from 'react';
import { ArrowRight, KeyRound, LogOut, MapPin, Plus, ShieldCheck, Sparkles, Store } from 'lucide-react';
import {
  authenticateSuperadmin,
  createTenant,
  fetchTenantsList,
  getSuperadminToken,
  setSuperadminToken,
} from '../api';

export function PortalLauncher() {
  const [supToken, setSupTokenState] = useState<string | null>(() => getSuperadminToken());
  const [pinInput, setPinInput] = useState('');
  const [authError, setAuthError] = useState('');
  const [authenticating, setAuthenticating] = useState(false);

  const [tenants, setTenants] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [showCreate, setShowCreate] = useState(false);
  const [brandName, setBrandName] = useState('');
  const [ownerName, setOwnerName] = useState('');
  const [municipality, setMunicipality] = useState('');
  const [whatsapp, setWhatsapp] = useState('');
  const [slogan, setSlogan] = useState('');
  const [creating, setCreating] = useState(false);
  const [errMsg, setErrMsg] = useState('');

  async function load() {
    setLoading(true);
    try {
      const res = await fetchTenantsList();
      setTenants(res.tenants || []);
    } catch {
      setSuperadminToken(null);
      setSupTokenState(null);
      setTenants([]);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    document.title = 'Beauty Intelligence · Superadmin Plataforma (Adamo)';
    if (supToken) {
      load();
    }
  }, [supToken]);

  async function handleSuperadminLogin(e: React.FormEvent) {
    e.preventDefault();
    setAuthError('');
    setAuthenticating(true);
    try {
      const res = await authenticateSuperadmin(pinInput.trim());
      setSupTokenState(res.superadmin_token);
      setPinInput('');
    } catch (err: any) {
      setAuthError(err.message || 'Clave de Superadmin incorrecta.');
    } finally {
      setAuthenticating(false);
    }
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setErrMsg('');
    if (brandName.trim().length < 2) return setErrMsg('Escribe el nombre de tu salón.');
    setCreating(true);
    try {
      const t = await createTenant({
        brand_name: brandName.trim(),
        owner_name: ownerName.trim() || brandName.trim(),
        municipality: municipality.trim() || 'Colombia',
        whatsapp_e164: whatsapp.trim(),
        slogan: slogan.trim(),
      });
      window.location.href = `/s/${encodeURIComponent(t.slug)}/admin`;
    } catch (err: any) {
      setErrMsg(err.message || 'No pudimos crear el salón.');
    } finally {
      setCreating(false);
    }
  }

  if (!supToken) {
    return (
      <div className="min-h-[100dvh] w-full bg-[#FAF7F4] text-[#1F1A18] flex items-center justify-center p-4">
        <form onSubmit={handleSuperadminLogin} className="editorial-card max-w-md w-full p-6 space-y-4">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-[#1F1A18] text-white flex items-center justify-center shrink-0">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <h1 className="font-display font-bold text-lg text-[#1F1A18]">Superadmin Plataforma · Adamo</h1>
              <p className="text-xs text-[#78716C]">Control multi-salón, creación y pruebas globales.</p>
            </div>
          </div>

          <p className="text-xs text-[#57534E] leading-relaxed">
            Por seguridad, este acceso es exclusivo del administrador de plataforma. Cada salón y clienta operan de forma independiente en su propio enlace.
          </p>

          <div className="space-y-1.5">
            <label className="text-[11px] font-semibold text-[#57534E] flex items-center gap-1">
              <KeyRound className="w-3.5 h-3.5" /> Clave de Superadmin
            </label>
            <input
              type="password"
              value={pinInput}
              onChange={(e) => setPinInput(e.target.value)}
              placeholder="Ingresa tu clave maestra (ej. ADAMO-2026)"
              className="w-full min-h-[46px] px-3.5 rounded-2xl bg-[#FAF7F4] border border-black/[0.08] text-sm focus:outline-none focus:border-[#1F1A18]"
              autoFocus
            />
          </div>

          {authError && <div className="text-xs font-semibold text-red-700">{authError}</div>}

          <button
            type="submit"
            disabled={authenticating || pinInput.trim().length < 4}
            className="w-full min-h-[46px] rounded-2xl bg-[#1F1A18] text-white text-xs font-semibold disabled:opacity-50"
          >
            {authenticating ? 'Verificando...' : 'Entrar como Adamo (Plataforma)'}
          </button>
        </form>
      </div>
    );
  }

  const primarySlug = tenants[0]?.slug || 'deicy-yuliana';

  return (
    <div className="min-h-[100dvh] w-full bg-[#FAF7F4] text-[#1F1A18] overflow-x-clip">
      <header className="sticky top-0 z-30 bg-white/88 backdrop-blur-md border-b border-black/[0.05]">
        <div className="max-w-4xl mx-auto px-4 h-14 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-9 h-9 rounded-xl bg-[#1F1A18] text-white flex items-center justify-center font-display font-bold text-sm shrink-0">
              BI
            </div>
            <div className="min-w-0">
              <div className="font-display font-bold text-base truncate">Superadmin · Adamo</div>
              <div className="text-[11px] text-[#78716C] truncate">Gobierno Global Multi-Salón</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <a
              href="/admin"
              className="min-h-[38px] px-3.5 rounded-full bg-[#1F1A18] text-white text-xs font-semibold flex items-center gap-1.5 shrink-0"
            >
              Modo Pruebas Global
            </a>
            <button
              type="button"
              onClick={() => {
                setSuperadminToken(null);
                setSupTokenState(null);
              }}
              className="min-h-[38px] px-3 rounded-full bg-[#FAF7F4] text-[#57534E] text-xs font-semibold flex items-center gap-1 shrink-0"
            >
              <LogOut className="w-3.5 h-3.5" /> Salir
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-7 space-y-6">
        <section className="editorial-card p-6 md:p-7 space-y-3">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[var(--brand-primary-soft)] text-[var(--brand-primary)] text-[11px] font-semibold">
            <Sparkles className="w-3.5 h-3.5" /> Consola Plataforma Adamo · {tenants.length} Salones
          </span>
          <h1 className="font-display font-semibold text-2xl md:text-3xl text-[#1F1A18] tracking-tight">
            Gestión de Salones y Pruebas Globales
          </h1>
          <p className="text-xs text-[#6C635E] max-w-2xl leading-relaxed">
            Desde aquí creas y auditas cualquier negocio en la plataforma. Los dueños solo ven su propio local en <code>/s/slug/admin</code> y las clientas solo su App en <code>/s/slug</code>.
          </p>
          <div className="flex flex-wrap gap-2.5 pt-1">
            <a
              href={`/s/${encodeURIComponent(primarySlug)}`}
              className="min-h-[42px] px-4 rounded-2xl bg-[var(--brand-primary)] text-white text-xs font-semibold shadow-sm flex items-center gap-2"
            >
              Probar App Clienta <ArrowRight className="w-4 h-4" />
            </a>
            <button
              type="button"
              onClick={() => setShowCreate((v) => !v)}
              className="min-h-[42px] px-4 rounded-2xl bg-white ring-1 ring-black/[0.08] text-xs font-semibold flex items-center gap-1.5"
            >
              <Plus className="w-4 h-4" /> Crear Nuevo Salón
            </button>
          </div>
        </section>

        {showCreate && (
          <form onSubmit={handleCreate} className="editorial-card p-5 space-y-3.5">
            <h2 className="font-display font-semibold text-lg">Registrar Nuevo Salón</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <input
                type="text"
                placeholder="Nombre comercial *"
                value={brandName}
                onChange={(e) => setBrandName(e.target.value)}
                className="min-h-[44px] px-3.5 rounded-xl bg-[#FAF7F4] border border-black/[0.08] text-xs"
              />
              <input
                type="text"
                placeholder="Dueña / Especialista principal"
                value={ownerName}
                onChange={(e) => setOwnerName(e.target.value)}
                className="min-h-[44px] px-3.5 rounded-xl bg-[#FAF7F4] border border-black/[0.08] text-xs"
              />
              <input
                type="text"
                placeholder="Ciudad / Municipio (ej. Caldas, Antioquia)"
                value={municipality}
                onChange={(e) => setMunicipality(e.target.value)}
                className="min-h-[44px] px-3.5 rounded-xl bg-[#FAF7F4] border border-black/[0.08] text-xs"
              />
              <input
                type="tel"
                placeholder="WhatsApp (ej. +573001234567)"
                value={whatsapp}
                onChange={(e) => setWhatsapp(e.target.value)}
                className="min-h-[44px] px-3.5 rounded-xl bg-[#FAF7F4] border border-black/[0.08] text-xs"
              />
            </div>
            <input
              type="text"
              placeholder="Eslogan de bienvenida"
              value={slogan}
              onChange={(e) => setSlogan(e.target.value)}
              className="w-full min-h-[44px] px-3.5 rounded-xl bg-[#FAF7F4] border border-black/[0.08] text-xs"
            />
            {errMsg && <div className="text-xs text-red-700 font-medium">{errMsg}</div>}
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowCreate(false)}
                className="min-h-[42px] px-4 rounded-xl bg-[#F6F1EB] text-xs font-semibold"
              >
                Cancelar
              </button>
              <button
                type="submit"
                disabled={creating}
                className="min-h-[42px] px-5 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold"
              >
                {creating ? 'Creando...' : 'Crear y Configurar'}
              </button>
            </div>
          </form>
        )}

        <section className="space-y-3">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.06em] text-[#78716C]">
            <Store className="w-4 h-4" /> Salones Activos
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {[1, 2].map((n) => (
                <div key={n} className="h-28 rounded-3xl bg-white/60 animate-pulse" />
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
              {tenants.map((t) => (
                <div key={t.slug} className="editorial-card p-4 flex items-center justify-between gap-3">
                  <div className="flex items-center gap-3 min-w-0">
                    <div
                      className="w-12 h-12 rounded-2xl text-white flex items-center justify-center font-display font-bold text-base overflow-hidden shrink-0"
                      style={{ backgroundColor: t.primary_color || '#8B2635' }}
                    >
                      {t.logo_data_url ? (
                        <img src={t.logo_data_url} alt={t.brand_name} className="w-full h-full object-cover" />
                      ) : (
                        t.brand_name.slice(0, 2).toUpperCase()
                      )}
                    </div>
                    <div className="min-w-0">
                      <h3 className="font-semibold text-sm text-[#1F1A18] truncate">{t.brand_name}</h3>
                      <p className="text-xs text-[#78716C] flex items-center gap-1 truncate">
                        <MapPin className="w-3 h-3 shrink-0" /> {t.municipality}
                      </p>
                      <p className="text-[11px] text-[#8A7F79]">{t.services_count} servicios · {t.appointments_count} citas</p>
                    </div>
                  </div>
                  <div className="flex flex-col gap-1.5 shrink-0">
                    <a
                      href={`/s/${encodeURIComponent(t.slug)}`}
                      className="min-h-[34px] px-3 rounded-xl bg-[var(--brand-primary)] text-white text-[11px] font-semibold flex items-center justify-center"
                    >
                      App Clienta
                    </a>
                    <a
                      href={`/s/${encodeURIComponent(t.slug)}/admin`}
                      className="min-h-[34px] px-3 rounded-xl bg-[#FAF7F4] text-[#473E3A] text-[11px] font-semibold flex items-center justify-center"
                    >
                      Administrar
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
