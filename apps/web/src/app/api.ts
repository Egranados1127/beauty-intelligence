import type {
  AppointmentMessage,
  AppointmentRecord,
  ArcoItem,
  AvailabilityResponse,
  BootstrapPayload,
  ClientProfile,
  HdQuotaStatus,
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

export function searchDesigns(vertical: string, q = ''): Promise<any> {
  const qs = new URLSearchParams({ vertical, q });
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
  count = 4
): Promise<{ vertical_code: string; provider: string; generated: any[]; ai_generated: any[] }> {
  return apiJson('/api/v1/public/designs/generate-ai', {
    method: 'POST',
    body: JSON.stringify({ vertical_code, theme, count }),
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
   API PORTAL & ADMINISTRACIÓN UNIFICADA
   ============================================================================ */
export function fetchTenantsList(): Promise<{ default_slug: string; tenants: any[] }> {
  return apiJson('/api/v1/tenants');
}

export function createTenant(payload: Record<string, unknown>): Promise<any> {
  return apiJson('/api/v1/tenants', { method: 'POST', body: JSON.stringify(payload) });
}

export function fetchAdminDashboard(slug: string): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/dashboard`);
}

export function verifyAdminPin(slug: string, pin: string): Promise<{ authenticated: boolean }> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/verify-pin`, {
    method: 'POST',
    body: JSON.stringify({ pin }),
  });
}

export function updateBrand(slug: string, payload: Record<string, unknown>): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/brand`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
}

export function createService(slug: string, payload: Record<string, unknown>): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/services`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function deleteService(slug: string, serviceId: string): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/services/${encodeURIComponent(serviceId)}`, {
    method: 'DELETE',
  });
}

export function createProfessional(slug: string, payload: Record<string, unknown>): Promise<any> {
  return apiJson(`/api/v1/admin/tenants/${encodeURIComponent(slug)}/professionals`, {
    method: 'POST',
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
    { method: 'POST', body: JSON.stringify(payload) }
  );
}

export function sendAdminMessage(slug: string, appointmentId: string, body: string): Promise<any> {
  return apiJson(
    `/api/v1/admin/tenants/${encodeURIComponent(slug)}/appointments/${encodeURIComponent(appointmentId)}/messages`,
    { method: 'POST', body: JSON.stringify({ body }) }
  );
}
