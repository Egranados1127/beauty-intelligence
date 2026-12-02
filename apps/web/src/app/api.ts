import type {
  AppointmentMessage,
  AppointmentRecord,
  ArcoItem,
  AvailabilityResponse,
  BootstrapPayload,
  ClientProfile,
  HdQuotaStatus,
  OwnerCalendarResponse,
  ScheduleRequestItem,
} from './types';

function getOrCreateVisitorId(): string {
  const key = 'bi_visitor_id_v1';
  try {
    let val = localStorage.getItem(key);
    if (!val) {
      val = `vis-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
      localStorage.setItem(key, val);
    }
    return val;
  } catch {
    return 'visitor-session';
  }
}

async function apiJson<T>(url: string, options: RequestInit = {}, token?: string | null): Promise<T> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    'X-Visitor-Id': getOrCreateVisitorId(),
    ...((options.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers['X-Client-Token'] = token;
  }
  const res = await fetch(url, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = data.detail || data.title || 'Error procesando la solicitud.';
    throw new Error(msg);
  }
  return data as T;
}

export function fetchBootstrap(slug: string, token?: string | null): Promise<BootstrapPayload> {
  return apiJson<BootstrapPayload>(`/api/v1/public/tenants/${encodeURIComponent(slug)}/bootstrap`, {}, token);
}

export function fetchTryOnQuota(slug: string, token?: string | null): Promise<HdQuotaStatus> {
  return apiJson<HdQuotaStatus>(`/api/v1/public/tenants/${encodeURIComponent(slug)}/tryon-quota`, {}, token);
}

export function fetchAvailability(
  slug: string,
  payload: {
    date: string;
    service_ids: string[];
    professional_id?: string;
    extra_minutes?: number;
    extra_price_cop?: number;
  }
): Promise<AvailabilityResponse> {
  return apiJson<AvailabilityResponse>(`/api/v1/public/tenants/${encodeURIComponent(slug)}/availability`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function registerClient(
  slug: string,
  payload: {
    full_name: string;
    phone_e164: string;
    email?: string;
    client_pin: string;
    accept_ley1581: boolean;
    marketing_opt_in: boolean;
    style_preferences?: string;
  }
): Promise<{ client_session_token: string; client: ClientProfile }> {
  return apiJson(`/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/register`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function loginClient(
  slug: string,
  payload: { phone_e164: string; client_pin?: string; appointment_code?: string }
): Promise<{ client_session_token: string; client: ClientProfile }> {
  return apiJson(`/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/session`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function fetchClientProfile(
  slug: string,
  token: string
): Promise<{ client: ClientProfile; arco_requests: ArcoItem[] }> {
  return apiJson(`/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/me`, {}, token);
}

export function fetchClientAppointments(
  slug: string,
  token: string
): Promise<{ appointments: AppointmentRecord[] }> {
  return apiJson(`/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/me/appointments`, {}, token);
}

export function createAppointment(
  slug: string,
  token: string | null,
  payload: Record<string, unknown>
): Promise<AppointmentRecord> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/appointments`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    },
    token
  );
}

export function decideDesignAdjustment(
  slug: string,
  token: string,
  appointmentId: string,
  decision: 'APPROVE_ADJUSTMENT' | 'REJECT_AND_CANCEL',
  comment = ''
): Promise<AppointmentRecord> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/me/appointments/${encodeURIComponent(appointmentId)}/design-decision`,
    {
      method: 'POST',
      body: JSON.stringify({ decision, comment }),
    },
    token
  );
}

export function rescheduleAppointment(
  slug: string,
  token: string,
  appointmentId: string,
  payload: { date: string; start_time: string; professional_id?: string }
): Promise<AppointmentRecord> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/me/appointments/${encodeURIComponent(appointmentId)}/reschedule`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    },
    token
  );
}

export function postClientMessage(
  slug: string,
  token: string,
  appointmentId: string,
  body: string
): Promise<AppointmentMessage> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/me/appointments/${encodeURIComponent(appointmentId)}/messages`,
    {
      method: 'POST',
      body: JSON.stringify({ body }),
    },
    token
  );
}

export function createClientScheduleRequest(
  slug: string,
  token: string,
  payload: {
    requested_date: string;
    preferred_time_hint?: string;
    service_ids: string[];
    professional_id?: string;
    extra_minutes?: number;
    extra_price_cop?: number;
    design_brief?: Record<string, unknown>;
    message: string;
  }
): Promise<ScheduleRequestItem> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/schedule-requests`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    },
    token
  );
}

export function fetchClientScheduleRequests(
  slug: string,
  token: string
): Promise<{ schedule_requests: ScheduleRequestItem[] }> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/me/schedule-requests`,
    {},
    token
  );
}

export function postClientScheduleMessage(
  slug: string,
  token: string,
  reqId: string,
  body: string
): Promise<AppointmentMessage> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/me/schedule-requests/${encodeURIComponent(reqId)}/messages`,
    {
      method: 'POST',
      body: JSON.stringify({ body }),
    },
    token
  );
}

export function fileClientArco(
  slug: string,
  token: string,
  request_type: 'ACCESO_CONSULTA' | 'RECTIFICACION' | 'SUPRESION' | 'REVOCATORIA_CONSENTIMIENTO',
  reason: string
): Promise<ArcoItem> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/clients/me/arco`,
    {
      method: 'POST',
      body: JSON.stringify({ request_type, reason }),
    },
    token
  );
}

export function analyzeTryOnPhoto(
  slug: string,
  payload: {
    vertical_code: string;
    image_base64: string;
    consent_biometric: boolean;
    consent_ephemeral: boolean;
    consent_zdr: boolean;
  }
): Promise<any> {
  return apiJson(`/api/v1/public/tenants/${encodeURIComponent(slug)}/tryon-analyze`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function searchDesigns(vertical: string, q = '', zone = ''): Promise<any> {
  const qs = new URLSearchParams({ vertical, q, ...(zone ? { zone } : {}) });
  return apiJson(`/api/v1/public/designs/search?${qs.toString()}`);
}

export function importDesignFromUrl(
  url: string
): Promise<{ title: string; data_url: string; palette: string[]; primary_hex: string }> {
  return apiJson('/api/v1/public/designs/import-url', {
    method: 'POST',
    body: JSON.stringify({ url }),
  });
}

export function generateAiDesigns(
  vertical_code: string,
  theme = '',
  count = 4,
  zone = ''
): Promise<{ vertical_code: string; provider: string; generated: any[]; ai_generated: any[] }> {
  return apiJson('/api/v1/public/designs/generate-ai', {
    method: 'POST',
    body: JSON.stringify({ vertical_code, theme, count, zone }),
  });
}

export function isolateStudioBackdrop(
  image_base64: string,
  zone_hint: 'hand' | 'foot' | 'face' = 'hand'
): Promise<{ isolated: boolean; provider: string; backdrop_hex: string; clean_data_url: string }> {
  return apiJson('/api/v1/public/designs/isolate-studio-backdrop', {
    method: 'POST',
    body: JSON.stringify({ image_base64, zone_hint }),
  });
}

export function renderHdTryOn(
  slug: string,
  token: string | null,
  payload: {
    vertical_code: string;
    photo_base64: string;
    mask_base64?: string;
    reference_image_base64?: string;
    design_spec?: Record<string, unknown>;
    consent: { consent_biometric: boolean; consent_ephemeral: boolean; consent_zdr: boolean };
    turnstile_token?: string;
  }
): Promise<any> {
  return apiJson(
    `/api/v1/public/tenants/${encodeURIComponent(slug)}/tryon-hd`,
    { method: 'POST', body: JSON.stringify(payload) },
    token
  );
}

/* ============================================================================
   SESIONES & API SEPARADA POR ROL (SUPERADMIN ADAMO / DUEÑO LOCAL)
   ============================================================================ */
const SUPERADMIN_KEY = 'bi_superadmin_token_v1';
const OWNER_KEY = (slug: string) => `bi_owner_token_${slug}`;

export function getSuperadminToken(): string | null {
  try {
    return sessionStorage.getItem(SUPERADMIN_KEY);
  } catch {
    return null;
  }
}

export function setSuperadminToken(tok: string | null) {
  try {
    if (tok) sessionStorage.setItem(SUPERADMIN_KEY, tok);
    else sessionStorage.removeItem(SUPERADMIN_KEY);
  } catch {}
}

export function getOwnerToken(slug: string): string | null {
  try {
    return sessionStorage.getItem(OWNER_KEY(slug));
  } catch {
    return null;
  }
}

export function setOwnerToken(slug: string, tok: string | null) {
  try {
    if (tok) sessionStorage.setItem(OWNER_KEY(slug), tok);
    else sessionStorage.removeItem(OWNER_KEY(slug));
  } catch {}
}

function roleHeaders(slug?: string): Record<string, string> {
  const h: Record<string, string> = {};
  const sup = getSuperadminToken();
  if (sup) h['X-Superadmin-Token'] = sup;
  if (slug) {
    const own = getOwnerToken(slug);
    if (own) h['X-Admin-Token'] = own;
  }
  return h;
}

export async function authenticateSuperadmin(
  pin: string
): Promise<{ authenticated: boolean; role: string; superadmin_token: string }> {
  const res = await apiJson<{ authenticated: boolean; role: string; superadmin_token: string }>(
    '/api/v1/superadmin/auth',
    { method: 'POST', body: JSON.stringify({ pin }) }
  );
  if (res.superadmin_token) setSuperadminToken(res.superadmin_token);
  return res;
}

export function fetchTenantsList(): Promise<{ default_slug: string; tenants: any[] }> {
  return apiJson('/api/v1/tenants', { headers: roleHeaders() });
}

export function createTenant(payload: Record<string, unknown>): Promise<any> {
  return apiJson('/api/v1/tenants', {
    method: 'POST',
    headers: roleHeaders(),
    body: JSON.stringify(payload),
  });
}

export function fetchAdminDashboard(slug: string): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/dashboard`, {
    headers: roleHeaders(slug),
  });
}

export async function verifyAdminPin(
  slug: string,
  pin: string
): Promise<{ authenticated: boolean; role?: string; slug?: string; admin_token?: string }> {
  const res = await apiJson<{ authenticated: boolean; role?: string; slug?: string; admin_token?: string }>(
    `/api/v1/admin/tenants/${encodeURIComponent(slug)}/verify-pin`,
    { method: 'POST', body: JSON.stringify({ pin }) }
  );
  if (res.admin_token) setOwnerToken(slug, res.admin_token);
  return res;
}

export function updateBrand(slug: string, payload: Record<string, unknown>): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/brand`, {
    method: 'PUT',
    headers: roleHeaders(slug),
    body: JSON.stringify(payload),
  });
}

export function createService(slug: string, payload: Record<string, unknown>): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/services`, {
    method: 'POST',
    headers: roleHeaders(slug),
    body: JSON.stringify(payload),
  });
}

export function deleteService(slug: string, serviceId: string): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/services/${encodeURIComponent(serviceId)}`, {
    method: 'DELETE',
    headers: roleHeaders(slug),
  });
}

export function updateService(
  slug: string,
  serviceId: string,
  payload: { name?: string; description?: string; price_cop?: number; work_duration_min?: number; cleanup_buffer_min?: number }
): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/services/${encodeURIComponent(serviceId)}`, {
    method: 'PUT',
    headers: roleHeaders(slug),
    body: JSON.stringify(payload),
  });
}

export function fetchOwnerCalendar(slug: string, date: string): Promise<OwnerCalendarResponse> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/calendar?date=${encodeURIComponent(date)}`, {
    headers: roleHeaders(slug),
  });
}

export function updateOwnerCalendar(
  slug: string,
  payload: { date: string; is_open?: boolean; open_time?: string; close_time?: string; blocked_slots?: string[]; note?: string }
): Promise<OwnerCalendarResponse> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/calendar`, {
    method: 'PUT',
    headers: roleHeaders(slug),
    body: JSON.stringify(payload),
  });
}

export function sendAdminScheduleMessage(slug: string, reqId: string, body: string): Promise<AppointmentMessage> {
  return apiJson(
    `/api/v1/admin/tenants/${encodeURIComponent(slug)}/schedule-requests/${encodeURIComponent(reqId)}/messages`,
    { method: 'POST', headers: roleHeaders(slug), body: JSON.stringify({ body }) }
  );
}

export function confirmAdminScheduleRequest(
  slug: string,
  reqId: string,
  payload: { date: string; start_time: string; professional_id?: string; owner_note?: string }
): Promise<{ schedule_request: ScheduleRequestItem; appointment: AppointmentRecord }> {
  return apiJson(
    `/api/v1/admin/tenants/${encodeURIComponent(slug)}/schedule-requests/${encodeURIComponent(reqId)}/confirm`,
    { method: 'POST', headers: roleHeaders(slug), body: JSON.stringify(payload) }
  );
}

export function createProfessional(slug: string, payload: Record<string, unknown>): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/professionals`, {
    method: 'POST',
    headers: roleHeaders(slug),
    body: JSON.stringify(payload),
  });
}

export function applyAdminAction(
  slug: string,
  appointmentId: string,
  payload: { action: string; extra_minutes?: number; extra_price_cop?: number; tech_note?: string }
): Promise<any> {
  return apiJson(
    `/api/v1/admin/tenants/${encodeURIComponent(slug)}/appointments/${encodeURIComponent(appointmentId)}/action`,
    { method: 'POST', headers: roleHeaders(slug), body: JSON.stringify(payload) }
  );
}

export function sendAdminMessage(slug: string, appointmentId: string, body: string): Promise<any> {
  return apiJson(
    `/api/v1/admin/tenants/${encodeURIComponent(slug)}/appointments/${encodeURIComponent(appointmentId)}/messages`,
    { method: 'POST', headers: roleHeaders(slug), body: JSON.stringify({ body }) }
  );
}
