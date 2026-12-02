import React, { Suspense, lazy, useEffect, useRef, useState } from 'react';
import { AnimatePresence, LazyMotion, domAnimation, m } from 'framer-motion';
import { CalendarDays, CalendarCheck2, Sparkles, User } from 'lucide-react';
import { fetchBootstrap, fetchClientAppointments, fetchClientProfile, fetchTryOnQuota } from './api';
import { AppointmentsTab } from './components/AppointmentsTab';
import { AuthGateScreen } from './components/AuthGateScreen';
import { BookingTab } from './components/BookingTab';
import { ProfileTab } from './components/ProfileTab';
import { StudioTab } from './components/StudioTab';
import { loadStoredToken, useAppStore } from './store';
import type { NavTab, VerticalCode } from './types';
import type { BeforeAfterStudioRenderer } from './visionEngine';

const LazyAdminApp = lazy(() => import('./components/AdminApp'));
const LazyPortalLauncher = lazy(() =>
  import('./components/PortalLauncher').then((mod) => ({ default: mod.PortalLauncher }))
);

const VERTICAL_LABELS: Record<VerticalCode, string> = {
  NAIL_STUDIO: 'Uñas',
  BROW_STUDIO: 'Cejas',
  LASH_STUDIO: 'Pestañas',
  HAIR_STUDIO: 'Cabello',
  BARBER_STUDIO: 'Barbería',
  SKIN_STUDIO: 'Facial',
};

function applyThemeTokens(primary: string, accent: string, bg: string) {
  const root = document.documentElement;
  root.style.setProperty('--brand-primary', primary || '#8B2635');
  root.style.setProperty('--brand-accent', accent || '#C8A27A');
  root.style.setProperty('--brand-bg', bg || '#FAF7F4');
}

function resolveRouteMode(): { mode: 'portal' | 'admin' | 'client'; slug: string } {
  const pathname = (typeof window !== 'undefined' ? window.location.pathname : '/').replace(/\/+$/, '') || '/';
  const bodySlug = document.body.getAttribute('data-tenant-slug') || 'deicy-yuliana';
  if (pathname === '/' || pathname === '/superadmin') return { mode: 'portal', slug: bodySlug };
  if (pathname === '/admin') return { mode: 'admin', slug: bodySlug };
  const adminMatch = pathname.match(/^\/s\/([^/]+)\/admin$/);
  if (adminMatch) return { mode: 'admin', slug: decodeURIComponent(adminMatch[1]) };
  const clientMatch = pathname.match(/^\/s\/([^/]+)$/);
  if (clientMatch) return { mode: 'client', slug: decodeURIComponent(clientMatch[1]) };
  const attrMode = document.body.getAttribute('data-route-mode');
  if (attrMode === 'portal' || attrMode === 'admin') return { mode: attrMode, slug: bodySlug };
  return { mode: 'client', slug: bodySlug };
}

function ClientStudioApp() {
  const store = useAppStore();
  const {
    slug,
    bootstrap,
    loading,
    error,
    activeTab,
    activeVertical,
    clientToken,
    clientProfile,
    appointments,
  } = store;

  const rendererRef = useRef<BeforeAfterStudioRenderer | null>(null);
  const [toastMsg, setToastMsg] = useState<string | null>(null);

  function showToast(msg: string) {
    setToastMsg(msg);
    window.clearTimeout((window as any).__biToastT);
    (window as any).__biToastT = window.setTimeout(() => setToastMsg(null), 3400);
  }

  useEffect(() => {
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch(() => {});
    }
    let active = true;
    const storedToken = loadStoredToken(slug);
    store.setLoading(true);
    fetchBootstrap(slug, storedToken)
      .then(async (data) => {
        if (!active) return;
        applyThemeTokens(
          data.tenant.theme.primary_color,
          data.tenant.theme.accent_color,
          data.tenant.theme.bg_color
        );
        document.title = `${data.tenant.brand_name} · Estudio Visual`;
        store.setBootstrap(data);

        if (storedToken) {
          try {
            const prof = await fetchClientProfile(slug, storedToken);
            if (!active) return;
            store.setClientSession(storedToken, prof.client);
            const [ap, qRes] = await Promise.all([
              fetchClientAppointments(slug, storedToken),
              fetchTryOnQuota(slug, storedToken).catch(() => null),
            ]);
            if (active) {
              store.setAppointments(ap.appointments);
              if (qRes) store.setHdQuota(qRes);
            }
          } catch {
            store.setClientSession(null, null);
          }
        }
      })
      .catch((err) => {
        if (active) store.setError(err.message || 'No pudimos cargar el estudio.');
      });
    return () => {
      active = false;
    };
  }, [slug]);

  if (loading) {
    return (
      <div className="min-h-[100dvh] flex flex-col items-center justify-center p-6 text-center bg-[var(--brand-bg)]">
        <div className="w-12 h-12 rounded-2xl bg-[var(--brand-primary)] animate-pulse mb-3" />
        <p className="text-sm font-semibold text-[#473E3A]">Cargando estudio...</p>
      </div>
    );
  }

  if (error || !bootstrap) {
    return (
      <div className="min-h-[100dvh] flex flex-col items-center justify-center p-6 text-center bg-[var(--brand-bg)]">
        <p className="font-bold text-base text-[#1F1A18] mb-2">No pudimos abrir este estudio</p>
        <p className="text-xs text-[#6C635E] mb-4">{error}</p>
        <button
          type="button"
          onClick={() => window.location.reload()}
          className="min-h-[44px] px-5 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold"
        >
          Reintentar
        </button>
      </div>
    );
  }

  if (!clientToken || !clientProfile) {
    return (
      <>
        <AuthGateScreen
          tenant={bootstrap.tenant}
          onToast={showToast}
          onAuthenticated={async (token, profile) => {
            store.setClientSession(token, profile);
            try {
              const ap = await fetchClientAppointments(slug, token);
              store.setAppointments(ap.appointments);
            } catch {}
          }}
        />
        {toastMsg && (
          <div className="fixed top-4 left-1/2 -translate-x-1/2 z-[100] px-4 py-2.5 rounded-full bg-[#1F1A18] text-white text-xs font-semibold shadow-xl">
            {toastMsg}
          </div>
        )}
      </>
    );
  }

  const tenant = bootstrap.tenant;
  const activeVerticals = (tenant.active_verticals || ['NAIL_STUDIO']) as VerticalCode[];
  const pendingActionCount = appointments.filter(
    (a) => a.status === 'PENDING_CLIENT_APPROVAL' || a.status === 'PENDING_TECH_VALIDATION'
  ).length;

  const navItems: Array<{ id: NavTab; label: string; Icon: any; badge?: number }> = [
    { id: 'studio', label: 'Estudio', Icon: Sparkles },
    { id: 'booking', label: 'Agendar', Icon: CalendarDays },
    { id: 'appointments', label: 'Mis Citas', Icon: CalendarCheck2, badge: pendingActionCount },
    { id: 'profile', label: 'Perfil', Icon: User },
  ];

  return (
    <LazyMotion features={domAnimation}>
      <div className="min-h-[100dvh] w-full flex flex-col bg-[var(--brand-bg)] overflow-x-clip">
        {/* Top Bar Compacta Editorial */}
        <header className="sticky top-0 z-40 bg-white/90 backdrop-blur-md border-b border-black/[0.05]">
          <div className="max-w-2xl mx-auto px-3.5 h-12 flex items-center justify-between gap-2">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="w-8 h-8 rounded-xl bg-[var(--brand-primary)] text-white flex items-center justify-center font-display font-bold text-xs overflow-hidden shrink-0">
                {tenant.logo_data_url ? (
                  <img src={tenant.logo_data_url} alt={tenant.brand_name} className="w-full h-full object-cover" />
                ) : (
                  tenant.monogram || tenant.brand_name.slice(0, 2).toUpperCase()
                )}
              </div>
              <div className="min-w-0">
                <div className="font-display font-bold text-sm text-[#1F1A18] truncate leading-tight">
                  {tenant.brand_name}
                </div>
                <div className="text-[10px] text-[#78716C] truncate leading-tight">
                  {tenant.municipality || 'Estudio de Belleza'}
                </div>
              </div>
            </div>

            <div className="text-[11px] font-semibold text-[#473E3A] bg-[#FAF7F4] px-3 py-1 rounded-full shrink-0 truncate max-w-[130px]">
              {clientProfile.full_name.split(' ')[0]}
            </div>
          </div>

          {activeTab === 'studio' && (
            <div className="max-w-2xl mx-auto px-3.5 pb-2 pt-0.5 flex gap-1.5 overflow-x-auto no-scrollbar">
              {activeVerticals.map((vCode) => {
                const active = activeVertical === vCode;
                return (
                  <button
                    key={vCode}
                    type="button"
                    onClick={() => store.setActiveVertical(vCode)}
                    className={`min-h-[34px] px-3.5 rounded-full text-xs font-semibold shrink-0 transition-all ${
                      active ? 'bg-[var(--brand-primary)] text-white shadow-sm' : 'bg-[#FAF7F4] text-[#57534E]'
                    }`}
                  >
                    {VERTICAL_LABELS[vCode] || vCode}
                  </button>
                );
              })}
            </div>
          )}
        </header>

        <main className="flex-1 w-full">
          <AnimatePresence mode="wait">
            <m.div
              key={activeTab}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.16 }}
            >
              {activeTab === 'studio' && (
                <StudioTab
                  rendererRef={rendererRef}
                  onProceedToBooking={() => store.setActiveTab('booking')}
                  onToast={showToast}
                />
              )}
              {activeTab === 'booking' && (
                <BookingTab
                  rendererRef={rendererRef}
                  onBookedSuccess={() => store.setActiveTab('appointments')}
                  onToast={showToast}
                />
              )}
              {activeTab === 'appointments' && (
                <AppointmentsTab
                  onGoStudio={() => store.setActiveTab('studio')}
                  onToast={showToast}
                />
              )}
              {activeTab === 'profile' && <ProfileTab onToast={showToast} />}
            </m.div>
          </AnimatePresence>
        </main>

        <nav
          aria-label="Navegación principal"
          className="fixed bottom-0 left-0 right-0 z-40 bg-white/95 backdrop-blur-lg border-t border-black/[0.06] safe-pb"
        >
          <div className="max-w-2xl mx-auto grid grid-cols-4 h-16">
            {navItems.map(({ id, label, Icon, badge }) => {
              const active = activeTab === id;
              return (
                <button
                  key={id}
                  type="button"
                  onClick={() => store.setActiveTab(id)}
                  className={`relative flex flex-col items-center justify-center gap-0.5 min-h-[48px] transition-colors ${
                    active ? 'text-[var(--brand-primary)]' : 'text-[#78716C]'
                  }`}
                >
                  <div className="relative">
                    <Icon className="w-5 h-5" strokeWidth={active ? 2.2 : 1.6} />
                    {badge !== undefined && badge > 0 && (
                      <span className="absolute -top-1.5 -right-2.5 min-w-[16px] h-4 px-1 rounded-full bg-[var(--brand-primary)] text-white text-[10px] font-bold flex items-center justify-center">
                        {badge}
                      </span>
                    )}
                  </div>
                  <span className={`text-[11px] ${active ? 'font-bold' : 'font-medium'}`}>{label}</span>
                </button>
              );
            })}
          </div>
        </nav>

        {toastMsg && (
          <div className="fixed top-14 left-1/2 -translate-x-1/2 z-[100] px-4 py-2 rounded-full bg-[#1F1A18] text-white text-xs font-semibold shadow-xl max-w-[90vw] truncate">
            {toastMsg}
          </div>
        )}
      </div>
    </LazyMotion>
  );
}

export function App() {
  const { mode, slug } = resolveRouteMode();
  const fallback = (
    <div className="min-h-[100dvh] flex items-center justify-center bg-[#FAF7F4] text-xs font-semibold text-[#78716C]">
      Cargando...
    </div>
  );

  if (mode === 'portal') {
    return (
      <Suspense fallback={fallback}>
        <LazyPortalLauncher />
      </Suspense>
    );
  }
  if (mode === 'admin') {
    return (
      <Suspense fallback={fallback}>
        <LazyAdminApp initialSlug={slug} />
      </Suspense>
    );
  }
  return <ClientStudioApp />;
}

export default App;
