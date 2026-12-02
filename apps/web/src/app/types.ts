export type VerticalCode =
  | 'NAIL_STUDIO'
  | 'BROW_STUDIO'
  | 'LASH_STUDIO'
  | 'HAIR_STUDIO'
  | 'BARBER_STUDIO'
  | 'SKIN_STUDIO';

export type NavTab = 'studio' | 'booking' | 'appointments' | 'profile';

export interface TenantTheme {
  primary_color: string;
  accent_color: string;
  bg_color: string;
  font_style?: string;
}

export interface TenantInfo {
  tenant_id: string;
  slug: string;
  brand_name: string;
  slogan: string;
  owner_name: string;
  municipality: string;
  address: string;
  whatsapp_e164: string;
  instagram_handle?: string;
  business_hours: string;
  logo_data_url: string;
  monogram: string;
  theme: TenantTheme;
  active_verticals: VerticalCode[];
}

export interface ServiceItem {
  id: string;
  vertical_code: VerticalCode;
  name: string;
  description: string;
  price_cop: number;
  work_duration_min: number;
  cleanup_buffer_min: number;
  resource_type: string;
}

export interface ProfessionalItem {
  id: string;
  display_name: string;
  role: string;
  bio: string;
  avatar_initials: string;
  skills: string[];
}

export interface UpcomingDay {
  iso: string;
  day_num: number;
  weekday: string;
  month: string;
  is_today: boolean;
  is_holiday: boolean;
  is_sunday: boolean;
  is_open: boolean;
  label: string;
}

export interface AvailabilitySlot {
  start_time: string;
  end_time: string;
  cleanup_end_time: string;
  label_12h: string;
  period: string;
  professional_id: string;
  professional_name: string;
}

export interface SmartDaySuggestion {
  date: string;
  label: string;
  slots_count: number;
  recommended_slot: AvailabilitySlot;
}

export interface SmartSuggestions {
  recommended_slot?: AvailabilitySlot | null;
  blocked_by_duration_count: number;
  required_total_min: number;
  next_days_suggestions: SmartDaySuggestion[];
  message: string;
}

export interface AvailabilityResponse {
  date: string;
  is_holiday: boolean;
  is_open: boolean;
  closed_reason?: string;
  total_work_min: number;
  cleanup_buffer_min: number;
  total_price_cop: number;
  deposit_required_cop: number;
  slots: AvailabilitySlot[];
  smart_suggestions?: SmartSuggestions;
}

export interface ScheduleRequestItem {
  id: string;
  code: string;
  status: 'OPEN' | 'CONFIRMED' | 'DECLINED';
  client_id: string;
  client_name: string;
  client_phone: string;
  requested_date: string;
  preferred_time_hint: string;
  service_ids: string[];
  service_names: string[];
  vertical_code: VerticalCode;
  total_work_min: number;
  total_price_cop: number;
  professional_id: string;
  professional_name: string;
  appointment_id?: string | null;
  appointment_code?: string | null;
  messages: AppointmentMessage[];
  created_at: string;
  updated_at: string;
}

export interface OwnerCalendarSlot {
  time: string;
  label_12h: string;
  state: 'FREE' | 'BLOCKED' | 'BOOKED' | 'LUNCH' | 'CLOSED_HOURS';
  appointment_code?: string | null;
  client_name?: string | null;
  service_summary?: string | null;
}

export interface OwnerCalendarResponse {
  date: string;
  is_holiday: boolean;
  is_open: boolean;
  open_time: string;
  close_time: string;
  blocked_slots: string[];
  note: string;
  slots: OwnerCalendarSlot[];
  schedule_requests: ScheduleRequestItem[];
}

export interface ClientProfile {
  client_id: string;
  full_name: string;
  phone_e164: string;
  email: string;
  style_preferences: string;
  accept_ley1581: boolean;
  marketing_opt_in: boolean;
  anonymized: boolean;
  created_at: string;
}

export interface AppointmentMessage {
  id: string;
  sender_role: 'CLIENT' | 'SALON';
  sender_name: string;
  body: string;
  created_at: string;
}

export interface ProposedAdjustment {
  extra_minutes: number;
  extra_price_cop: number;
  tech_note: string;
  proposed_at: string;
  resolved?: 'APPROVED' | 'REJECTED';
}

export interface DesignBrief {
  vertical_code: VerticalCode;
  name: string;
  hex: string;
  extra_minutes: number;
  extra_price_cop: number;
  complex: boolean;
  chips: string[];
  morphology: Record<string, unknown>;
  preview_snapshot_data_url?: string;
  inspiration_photo_data_url?: string;
}

export interface AppointmentRecord {
  id: string;
  code: string;
  date: string;
  start_time: string;
  end_time: string;
  cleanup_end_time: string;
  professional_id: string;
  professional_name: string;
  client_name: string;
  client_phone: string;
  service_ids: string[];
  service_names: string[];
  vertical_code: VerticalCode;
  total_cop: number;
  deposit_required_cop: number;
  paid_cop: number;
  payment_method: string;
  status: string;
  design_brief?: DesignBrief | null;
  proposed_adjustment?: ProposedAdjustment | null;
  messages?: AppointmentMessage[];
  notes?: string;
  payment_checkout?: {
    method: string;
    amount_cop: number;
    llave_breb?: string;
    redirect_url?: string;
  } | null;
}

export interface ArcoItem {
  request_id: string;
  client_name: string;
  request_type: string;
  reason?: string;
  filing_date: string;
  due_date: string;
  status: string;
}

export interface HdQuotaStatus {
  limit: number;
  used: number;
  remaining: number;
  window_days: number;
  next_reset_at?: string | null;
}

export interface BootstrapPayload {
  tenant: TenantInfo;
  professionals: ProfessionalItem[];
  services: ServiceItem[];
  studio_catalog: Record<string, any>;
  upcoming_days: UpcomingDay[];
  hd_cloud_enabled?: boolean;
  hd_provider?: string | null;
  hd_quota?: HdQuotaStatus;
  public_base_url?: string;
}

export interface NailAnchor {
  name: string;
  x: number;
  y: number;
  scale: number;
  angle: number;
  bedLen?: number;
  bedWidth?: number;
}

export interface DetectedAnchors {
  source: 'demo' | 'mediapipe' | 'manual';
  confidence?: number;
  nails: NailAnchor[];
  leftBrow?: Array<{ x: number; y: number }>;
  rightBrow?: Array<{ x: number; y: number }>;
  leftEye?: { cx: number; cy: number; rx: number; ry: number; upperLid: Array<{ x: number; y: number }> };
  rightEye?: { cx: number; cy: number; rx: number; ry: number; upperLid: Array<{ x: number; y: number }> };
  hairMaskCanvas?: HTMLCanvasElement | null;
  globalScale: number;
}
