import { create } from 'zustand';
import type {
  AppointmentRecord,
  BootstrapPayload,
  ClientProfile,
  DetectedAnchors,
  HdQuotaStatus,
  NavTab,
  VerticalCode,
} from './types';
import { defaultAnchorsForVertical } from './visionEngine';

interface AppState {
  slug: string;
  bootstrap: BootstrapPayload | null;
  loading: boolean;
  error: string | null;

  activeTab: NavTab;
  activeVertical: VerticalCode;
  selectedServiceIds: string[];

  // Sesión previa clienta (WhatsApp = solo puerta inicial, todo lo demás in-app)
  clientToken: string | null;
  clientProfile: ClientProfile | null;
  appointments: AppointmentRecord[];

  // Parámetros por vertical
  nail: { zone: 'MANOS' | 'PIES'; shape: string; length: string; system: string; design: string; familyId: string; colorId: string };
  brow: { arch: string; technique: string; pigmentId: string; showGoldenRatio: boolean };
  lash: { curl: string; effect: string; length: string; toneId: string; careAck: boolean };
  hair: { technique: string; length: string; familyId: string; colorId: string; currentLevel: number };
  barber: { cutStyle: string; beardStyle: string; beardRitual: boolean; hotTowel: boolean; toneId: string };
  skin: { skinType: string; protocol: string; nonMedicalAck: boolean };

  // Foto propia aislada por grupo anatómico (hand vs foot vs face), landmarks y diseño
  photosByGroup: Partial<Record<'hand' | 'foot' | 'face', { canvas: HTMLCanvasElement; dataUrl: string }>>;
  userPhotoCanvas: HTMLCanvasElement | null;
  userPhotoDataUrl: string | null;
  inspirationDataUrl: string | null;
  inspirationTextureCanvas: HTMLCanvasElement | null;
  inspirationPalette: string[];
  inspirationTitle: string | null;
  inspirationDesignCode: string | null;
  customColorHex: string | null;
  accentColorHex: string | null;
  nailSizeScale: number;
  hdRenderedCanvas: HTMLCanvasElement | null;
  hdModeLabel: string | null;
  hdQuota: HdQuotaStatus | null;
  anchorsByVertical: Partial<Record<VerticalCode, DetectedAnchors>>;
  selectedNailIdx: number;
  splitPct: number;
  aiStatusText: string;

  // Actions
  setSlug: (slug: string) => void;
  setBootstrap: (data: BootstrapPayload) => void;
  setLoading: (v: boolean) => void;
  setError: (msg: string | null) => void;
  setActiveTab: (tab: NavTab) => void;
  setActiveVertical: (v: VerticalCode) => void;
  toggleServiceId: (id: string) => void;
  setClientSession: (token: string | null, profile: ClientProfile | null) => void;
  setAppointments: (apts: AppointmentRecord[]) => void;

  patchNail: (p: Partial<AppState['nail']>) => void;
  patchBrow: (p: Partial<AppState['brow']>) => void;
  patchLash: (p: Partial<AppState['lash']>) => void;
  patchHair: (p: Partial<AppState['hair']>) => void;
  patchBarber: (p: Partial<AppState['barber']>) => void;
  patchSkin: (p: Partial<AppState['skin']>) => void;

  setUserPhoto: (canvas: HTMLCanvasElement | null, dataUrl: string | null) => void;
  setInspirationDesign: (data: {
    dataUrl: string | null;
    textureCanvas?: HTMLCanvasElement | null;
    palette?: string[];
    title?: string | null;
    accentHex?: string | null;
    designCode?: string | null;
  }) => void;
  setCustomColorHex: (hex: string | null) => void;
  setAccentColorHex: (hex: string | null) => void;
  setNailSizeScale: (scale: number) => void;
  setHdRenderedCanvas: (canvas: HTMLCanvasElement | null, label?: string | null) => void;
  setHdQuota: (q: HdQuotaStatus | null) => void;
  setAnchorsForVertical: (v: VerticalCode, anchors: DetectedAnchors) => void;
  setSelectedNailIdx: (idx: number) => void;
  setSplitPct: (pct: number) => void;
  setAiStatusText: (txt: string) => void;
}

const TOKEN_STORAGE_KEY = (slug: string) => `bi_client_token_${slug}`;

export function loadStoredToken(slug: string): string | null {
  try {
    return localStorage.getItem(TOKEN_STORAGE_KEY(slug));
  } catch {
    return null;
  }
}

export function saveStoredToken(slug: string, token: string | null) {
  try {
    if (token) localStorage.setItem(TOKEN_STORAGE_KEY(slug), token);
    else localStorage.removeItem(TOKEN_STORAGE_KEY(slug));
  } catch {}
}

export const useAppStore = create<AppState>((set, get) => ({
  slug: document.body.getAttribute('data-tenant-slug') || 'deicy-yuliana',
  bootstrap: null,
  loading: true,
  error: null,

  activeTab: 'studio',
  activeVertical: 'NAIL_STUDIO',
  selectedServiceIds: [],

  clientToken: null,
  clientProfile: null,
  appointments: [],

  nail: {
    zone: 'MANOS',
    shape: 'NATURAL',
    length: 'CORTO',
    system: 'SEMIPERMANENTE',
    design: 'LISO_GLOSS',
    familyId: 'rojos',
    colorId: 'r-vino',
  },
  brow: {
    arch: 'SUAVE',
    technique: 'HENNA',
    pigmentId: 'b-chocolate',
    showGoldenRatio: true,
  },
  lash: {
    curl: 'C',
    effect: 'HIBRIDA',
    length: '9-12',
    toneId: 'l-carbon',
    careAck: false,
  },
  hair: {
    technique: 'BALAYAGE',
    length: 'MEDIO',
    familyId: 'rubios',
    colorId: 'h-73',
    currentLevel: 3,
  },
  barber: {
    cutStyle: 'MID_FADE',
    beardStyle: 'PERFILADA_FADE',
    beardRitual: false,
    hotTowel: false,
    toneId: 'bar-natural',
  },
  skin: {
    skinType: 'MIXTA',
    protocol: 'LIMPIEZA_COSMETICA',
    nonMedicalAck: false,
  },

  photosByGroup: {},
  userPhotoCanvas: null,
  userPhotoDataUrl: null,
  inspirationDataUrl: null,
  inspirationTextureCanvas: null,
  inspirationPalette: [],
  inspirationTitle: null,
  inspirationDesignCode: null,
  customColorHex: null,
  accentColorHex: null,
  nailSizeScale: 1.0,
  hdRenderedCanvas: null,
  hdModeLabel: null,
  hdQuota: null,
  anchorsByVertical: {},
  selectedNailIdx: -1,
  splitPct: 18,
  aiStatusText: 'Toma tu foto, configura tu diseño y aplica con IA',

  setSlug: (slug) => set({ slug }),
  setBootstrap: (bootstrap) => {
    const active = (bootstrap.tenant.active_verticals?.[0] || 'NAIL_STUDIO') as VerticalCode;
    const firstSrv = bootstrap.services.find((s) => s.vertical_code === active);
    set({
      bootstrap,
      loading: false,
      error: null,
      activeVertical: active,
      selectedServiceIds: firstSrv ? [firstSrv.id] : [],
      hdQuota: bootstrap.hd_quota || null,
    });
  },
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error, loading: false }),
  setActiveTab: (activeTab) => set({ activeTab }),
  setActiveVertical: (v) => {
    const { bootstrap, photosByGroup, nail } = get();
    const firstSrv = bootstrap?.services.find((s) => s.vertical_code === v);
    const grp = v === 'NAIL_STUDIO' ? (nail.zone === 'PIES' ? 'foot' : 'hand') : 'face';
    const grpPhoto = photosByGroup[grp] || null;
    set({
      activeVertical: v,
      selectedServiceIds: firstSrv ? [firstSrv.id] : [],
      userPhotoCanvas: grpPhoto?.canvas || null,
      userPhotoDataUrl: grpPhoto?.dataUrl || null,
      hdRenderedCanvas: null,
      hdModeLabel: null,
      aiStatusText: grpPhoto
        ? 'Foto lista · Ajusta o busca un diseño'
        : 'Toca tu foto o busca un diseño para probarlo',
    });
  },
  toggleServiceId: (id) =>
    set((s) => {
      const exists = s.selectedServiceIds.includes(id);
      if (exists && s.selectedServiceIds.length === 1) return s;
      return {
        selectedServiceIds: exists
          ? s.selectedServiceIds.filter((x) => x !== id)
          : [...s.selectedServiceIds, id],
      };
    }),
  setClientSession: (clientToken, clientProfile) => {
    saveStoredToken(get().slug, clientToken);
    set({ clientToken, clientProfile });
  },
  setAppointments: (appointments) => set({ appointments }),

  patchNail: (p) =>
    set((s) => {
      const nextNail = { ...s.nail, ...p };
      if (p.zone && p.zone !== s.nail.zone) {
        const grp = p.zone === 'PIES' ? 'foot' : 'hand';
        const grpPhoto = s.photosByGroup[grp] || null;
        return {
          nail: nextNail,
          userPhotoCanvas: grpPhoto?.canvas || null,
          userPhotoDataUrl: grpPhoto?.dataUrl || null,
          hdRenderedCanvas: null,
          hdModeLabel: null,
          inspirationDataUrl: null,
          inspirationTitle: null,
          inspirationDesignCode: null,
          aiStatusText: grpPhoto
            ? 'Foto lista · Configura diseño y aplica con IA'
            : p.zone === 'PIES'
            ? 'Toma foto de tus pies y prueba diseños de pedicure con IA'
            : 'Toma foto de tu mano y prueba diseños con IA',
        };
      }
      return { nail: nextNail, hdRenderedCanvas: null, hdModeLabel: null };
    }),
  patchBrow: (p) => set((s) => ({ brow: { ...s.brow, ...p }, hdRenderedCanvas: null, hdModeLabel: null })),
  patchLash: (p) => set((s) => ({ lash: { ...s.lash, ...p }, hdRenderedCanvas: null, hdModeLabel: null })),
  patchHair: (p) => set((s) => ({ hair: { ...s.hair, ...p }, hdRenderedCanvas: null, hdModeLabel: null })),
  patchBarber: (p) => set((s) => ({ barber: { ...s.barber, ...p }, hdRenderedCanvas: null, hdModeLabel: null })),
  patchSkin: (p) => set((s) => ({ skin: { ...s.skin, ...p } })),

  setUserPhoto: (userPhotoCanvas, userPhotoDataUrl) =>
    set((s) => {
      const grp = s.activeVertical === 'NAIL_STUDIO' ? (s.nail.zone === 'PIES' ? 'foot' : 'hand') : 'face';
      const nextGroups = { ...s.photosByGroup };
      if (userPhotoCanvas && userPhotoDataUrl) {
        nextGroups[grp] = { canvas: userPhotoCanvas, dataUrl: userPhotoDataUrl };
      } else {
        delete nextGroups[grp];
      }
      return {
        photosByGroup: nextGroups,
        userPhotoCanvas,
        userPhotoDataUrl,
        hdRenderedCanvas: null,
        hdModeLabel: null,
      };
    }),
  setInspirationDesign: ({ dataUrl, textureCanvas = null, palette = [], title = null, accentHex = null, designCode = null }) =>
    set({
      inspirationDataUrl: dataUrl,
      inspirationTextureCanvas: textureCanvas,
      inspirationPalette: palette,
      inspirationTitle: title,
      inspirationDesignCode: designCode,
      accentColorHex: accentHex ?? palette[1] ?? null,
      hdRenderedCanvas: null,
      hdModeLabel: null,
    }),
  setCustomColorHex: (customColorHex) => set({ customColorHex, hdRenderedCanvas: null, hdModeLabel: null }),
  setAccentColorHex: (accentColorHex) => set({ accentColorHex, hdRenderedCanvas: null, hdModeLabel: null }),
  setNailSizeScale: (nailSizeScale) => set({ nailSizeScale, hdRenderedCanvas: null, hdModeLabel: null }),
  setHdRenderedCanvas: (hdRenderedCanvas, hdModeLabel = null) => set({ hdRenderedCanvas, hdModeLabel }),
  setHdQuota: (hdQuota) => set({ hdQuota }),
  setAnchorsForVertical: (v, anchors) =>
    set((s) => ({ anchorsByVertical: { ...s.anchorsByVertical, [v]: anchors } })),
  setSelectedNailIdx: (selectedNailIdx) => set({ selectedNailIdx }),
  setSplitPct: (splitPct) => set({ splitPct }),
  setAiStatusText: (aiStatusText) => set({ aiStatusText }),
}));

export function getOrInitAnchors(state: AppState, v?: VerticalCode): DetectedAnchors {
  const code = v || state.activeVertical;
  return state.anchorsByVertical[code] || defaultAnchorsForVertical(code);
}
