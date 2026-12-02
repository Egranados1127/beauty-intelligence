"""Rutas FastAPI Reales Multi-Tenant (White-Label SaaS) para BEAUTY INTELLIGENCE.
Expone gestión de salones, personalización de marca (logo, eslogan, colores), disponibilidad real,
agendamiento con bloqueo GIST, probador virtual con cámara/foto + colorimetría CIE Lab y panel admin.
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from fastapi import APIRouter, Header, HTTPException, Response
from pydantic import BaseModel, Field

from src.pilot_api.design_search import (
    fetch_verified_image_bytes,
    generate_ai_designs_for_vertical,
    import_design_image_from_url,
    isolate_subject_to_studio_backdrop,
    search_designs_for_vertical,
)
from src.pilot_api.store import get_saas_store

router = APIRouter(prefix="/api/v1", tags=["Beauty Intelligence SaaS API"])


class TenantCreatePayload(BaseModel):
    brand_name: str = Field(..., min_length=2, max_length=80)
    slug: Optional[str] = None
    owner_name: Optional[str] = None
    municipality: str = Field(default="Caldas, Antioquia", max_length=80)
    slogan: str = Field(default="", max_length=160)
    address: str = Field(default="", max_length=160)
    whatsapp_e164: str = Field(default="", max_length=30)
    primary_color: str = Field(default="#8B2635")
    accent_color: str = Field(default="#C8A27A")
    bg_color: str = Field(default="#FCF9F6")
    logo_data_url: Optional[str] = None
    active_verticals: Optional[List[str]] = None
    admin_pin: str = Field(default="1234", min_length=4, max_length=12)


class BrandUpdatePayload(BaseModel):
    brand_name: Optional[str] = None
    slogan: Optional[str] = None
    owner_name: Optional[str] = None
    municipality: Optional[str] = None
    address: Optional[str] = None
    whatsapp_e164: Optional[str] = None
    instagram_handle: Optional[str] = None
    business_hours: Optional[str] = None
    logo_data_url: Optional[str] = None
    active_verticals: Optional[List[str]] = None
    theme: Optional[Dict[str, str]] = None
    admin_pin: Optional[str] = None


class AvailabilityPayload(BaseModel):
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    service_ids: List[str] = Field(..., min_length=1)
    professional_id: Optional[str] = "ANY"
    extra_minutes: int = Field(default=0, ge=0, le=240)
    extra_price_cop: int = Field(default=0, ge=0)


class AppointmentCreatePayload(BaseModel):
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    service_ids: List[str] = Field(..., min_length=1)
    professional_id: Optional[str] = "ANY"
    client_name: str = Field(..., min_length=2, max_length=100)
    client_phone: str = Field(..., min_length=7, max_length=25)
    payment_method: str = Field(default="EN_SEDE")
    look_reference: Optional[Dict[str, Any]] = None
    design_brief: Optional[Dict[str, Any]] = None
    extra_minutes: int = Field(default=0, ge=0, le=240)
    extra_price_cop: int = Field(default=0, ge=0)
    notes: str = Field(default="", max_length=400)
    needs_tech_validation: bool = False


class TryOnAnalyzePayload(BaseModel):
    vertical_code: str = Field(default="NAIL_STUDIO")
    image_base64: Optional[str] = None
    consent_biometric: bool = False
    consent_ephemeral: bool = False
    consent_zdr: bool = False


class TryOnHdPayload(BaseModel):
    vertical_code: str = Field(default="NAIL_STUDIO")
    photo_base64: str
    mask_base64: Optional[str] = None
    mask_landmarks: Optional[List[Dict[str, Any]]] = None
    reference_image_base64: Optional[str] = None
    design_spec: Optional[Dict[str, Any]] = None
    consent: Dict[str, Any] = Field(default_factory=dict)
    turnstile_token: str = Field(default="web-session-token")
    preferred_provider: str = Field(default="AUTO")
    retention_tier: str = Field(default="TRYON_EPHEMERAL")


class ServiceCreatePayload(BaseModel):
    vertical_code: str
    name: str = Field(..., min_length=2, max_length=100)
    description: str = Field(default="", max_length=300)
    price_cop: int = Field(..., ge=1000)
    work_duration_min: int = Field(..., ge=10, le=360)
    cleanup_buffer_min: Optional[int] = Field(default=None, ge=0, le=60)


class ServiceUpdatePayload(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=300)
    price_cop: Optional[int] = Field(default=None, ge=1000)
    work_duration_min: Optional[int] = Field(default=None, ge=10, le=360)
    cleanup_buffer_min: Optional[int] = Field(default=None, ge=0, le=60)


class OwnerCalendarUpdatePayload(BaseModel):
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    is_open: Optional[bool] = None
    open_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    close_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    blocked_slots: Optional[List[str]] = None
    note: Optional[str] = Field(default=None, max_length=240)


class ClientScheduleRequestPayload(BaseModel):
    requested_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    preferred_time_hint: str = Field(default="", max_length=60)
    service_ids: List[str] = Field(..., min_length=1)
    professional_id: Optional[str] = "ANY"
    extra_minutes: int = Field(default=0, ge=0, le=240)
    extra_price_cop: int = Field(default=0, ge=0)
    design_brief: Optional[Dict[str, Any]] = None
    message: str = Field(..., min_length=2, max_length=500)


class ConfirmScheduleRequestPayload(BaseModel):
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    professional_id: Optional[str] = None
    owner_note: str = Field(default="", max_length=300)


class ProfessionalCreatePayload(BaseModel):
    display_name: str = Field(..., min_length=2, max_length=80)
    role: str = Field(default="Especialista", max_length=80)
    bio: str = Field(default="", max_length=240)
    skills: Optional[List[str]] = None
    shift_start: str = Field(default="08:00")
    shift_end: str = Field(default="19:00")


class AppointmentActionPayload(BaseModel):
    action: str
    extra_minutes: int = Field(default=0, ge=0, le=240)
    extra_price_cop: int = Field(default=0, ge=0)
    tech_note: str = Field(default="", max_length=300)


class ClientRegisterPayload(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    phone_e164: str = Field(..., min_length=7, max_length=25)
    email: str = Field(default="", max_length=120)
    client_pin: str = Field(..., pattern=r"^\d{4,6}$")
    accept_ley1581: bool = False
    marketing_opt_in: bool = False
    style_preferences: str = Field(default="", max_length=240)


class ClientLoginPayload(BaseModel):
    phone_e164: str = Field(..., min_length=7, max_length=25)
    client_pin: Optional[str] = None
    appointment_code: Optional[str] = None


class ClientDesignDecisionPayload(BaseModel):
    decision: Literal["APPROVE_ADJUSTMENT", "REJECT_AND_CANCEL"]
    comment: str = Field(default="", max_length=300)


class ClientReschedulePayload(BaseModel):
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    professional_id: Optional[str] = "ANY"


class AppointmentMessagePayload(BaseModel):
    body: str = Field(..., min_length=1, max_length=500)


class ClientArcoPayload(BaseModel):
    request_type: Literal["ACCESO_CONSULTA", "RECTIFICACION", "SUPRESION", "REVOCATORIA_CONSENTIMIENTO"] = "ACCESO_CONSULTA"
    reason: str = Field(default="", max_length=300)


class PinVerifyPayload(BaseModel):
    pin: str


class ArcoCreatePayload(BaseModel):
    client_name: str = Field(..., min_length=2)
    request_type: str = Field(default="ACCESO_CONSULTA")


class SuperadminAuthPayload(BaseModel):
    pin: str = Field(..., min_length=4, max_length=64)


def _require_superadmin(x_superadmin_token: Optional[str]) -> str:
    store = get_saas_store()
    role = store.resolve_admin_role(target_slug=None, superadmin_token=x_superadmin_token)
    if role != "SUPERADMIN":
        raise HTTPException(status_code=401, detail="Acceso exclusivo de Superadmin de Plataforma (Adamo).")
    return role


def _require_salon_admin(slug: str, x_admin_token: Optional[str], x_superadmin_token: Optional[str]) -> str:
    store = get_saas_store()
    role = store.resolve_admin_role(target_slug=slug, admin_token=x_admin_token, superadmin_token=x_superadmin_token)
    if not role:
        raise HTTPException(status_code=401, detail="Ingresa el PIN del dueño del salón para continuar.")
    return role


@router.post("/superadmin/auth")
async def superadmin_auth(payload: SuperadminAuthPayload):
    store = get_saas_store()
    tok = store.issue_superadmin_token(payload.pin)
    if not tok:
        raise HTTPException(status_code=401, detail="Clave de Superadmin incorrecta.")
    return {"authenticated": True, "role": "SUPERADMIN", "superadmin_token": tok}


@router.get("/tenants")
async def list_tenants(x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token")):
    _require_superadmin(x_superadmin_token)
    store = get_saas_store()
    return {
        "default_slug": store.state.get("default_slug", "deicy-yuliana"),
        "tenants": store.list_tenants_summary(),
    }


@router.post("/tenants", status_code=201)
async def create_tenant(
    payload: TenantCreatePayload,
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_superadmin(x_superadmin_token)
    store = get_saas_store()
    return store.create_tenant(payload.model_dump())


def _read_active_public_url() -> Optional[str]:
    from pathlib import Path
    url_file = Path(__file__).resolve().parents[2] / "data" / "public_url.txt"
    if not url_file.exists():
        return None
    val = url_file.read_text(encoding="utf-8").strip().rstrip("/")
    return val if val.startswith("https://") else None


@router.get("/public/tenants/{slug}/bootstrap")
async def public_tenant_bootstrap(
    slug: str,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
    x_visitor_id: Optional[str] = Header(default=None, alias="X-Visitor-Id"),
):
    store = get_saas_store()
    data = store.get_bootstrap(slug, token=x_client_token, visitor_id=x_visitor_id)
    pub = _read_active_public_url()
    if pub:
        data["public_base_url"] = pub
    return data


@router.get("/public/tenants/{slug}/tryon-quota")
async def public_tryon_quota(
    slug: str,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
    x_visitor_id: Optional[str] = Header(default=None, alias="X-Visitor-Id"),
):
    store = get_saas_store()
    return store.get_tryon_quota_status(slug, token=x_client_token, visitor_id=x_visitor_id)


@router.post("/public/tenants/{slug}/availability")
async def public_tenant_availability(slug: str, payload: AvailabilityPayload):
    store = get_saas_store()
    return store.get_availability(
        slug=slug,
        target_date_iso=payload.date,
        service_ids=payload.service_ids,
        professional_id=payload.professional_id,
        extra_minutes=payload.extra_minutes,
        extra_price_cop=payload.extra_price_cop,
    )


@router.post("/public/tenants/{slug}/appointments", status_code=201)
async def public_create_appointment(
    slug: str,
    payload: AppointmentCreatePayload,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    data = payload.model_dump()
    if x_client_token:
        _, client = store._require_client_session(slug, x_client_token)
        data["client_id"] = client["client_id"]
    return store.create_appointment(slug, data)


@router.post("/public/tenants/{slug}/clients/register", status_code=201)
async def public_client_register(slug: str, payload: ClientRegisterPayload):
    store = get_saas_store()
    return store.register_client(slug, payload.model_dump())


@router.post("/public/tenants/{slug}/clients/session")
async def public_client_login(slug: str, payload: ClientLoginPayload):
    store = get_saas_store()
    return store.login_client(slug, payload.model_dump())


@router.get("/public/tenants/{slug}/clients/me")
async def public_client_me(
    slug: str,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return store.get_client_profile(slug, x_client_token)


@router.get("/public/tenants/{slug}/clients/me/appointments")
async def public_client_appointments(
    slug: str,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return {"appointments": store.get_client_appointments(slug, x_client_token)}


@router.post("/public/tenants/{slug}/clients/me/appointments/{appointment_id}/design-decision")
async def public_client_design_decision(
    slug: str,
    appointment_id: str,
    payload: ClientDesignDecisionPayload,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return store.client_design_decision(slug, x_client_token, appointment_id, payload.decision, payload.comment)


@router.post("/public/tenants/{slug}/clients/me/appointments/{appointment_id}/reschedule")
async def public_client_reschedule(
    slug: str,
    appointment_id: str,
    payload: ClientReschedulePayload,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return store.client_reschedule_appointment(
        slug, x_client_token, appointment_id, payload.date, payload.start_time, payload.professional_id
    )


@router.get("/public/tenants/{slug}/clients/me/appointments/{appointment_id}/messages")
async def public_client_get_messages(
    slug: str,
    appointment_id: str,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return {"messages": store.get_appointment_messages(slug, x_client_token, appointment_id)}


@router.post("/public/tenants/{slug}/clients/me/appointments/{appointment_id}/messages", status_code=201)
async def public_client_post_message(
    slug: str,
    appointment_id: str,
    payload: AppointmentMessagePayload,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return store.post_appointment_message(
        slug, appointment_id, sender_role="CLIENT", body=payload.body, token=x_client_token
    )


@router.post("/public/tenants/{slug}/schedule-requests", status_code=201)
async def public_client_create_schedule_request(
    slug: str,
    payload: ClientScheduleRequestPayload,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return store.create_client_schedule_request(slug, x_client_token, payload.model_dump())


@router.get("/public/tenants/{slug}/clients/me/schedule-requests")
async def public_client_list_schedule_requests(
    slug: str,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return {"schedule_requests": store.get_client_schedule_requests(slug, x_client_token)}


@router.post("/public/tenants/{slug}/clients/me/schedule-requests/{req_id}/messages", status_code=201)
async def public_client_post_schedule_request_message(
    slug: str,
    req_id: str,
    payload: AppointmentMessagePayload,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return store.post_schedule_request_message(
        slug, req_id, sender_role="CLIENT", body=payload.body, token=x_client_token
    )


@router.post("/public/tenants/{slug}/clients/me/arco", status_code=201)
async def public_client_arco(
    slug: str,
    payload: ClientArcoPayload,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    store = get_saas_store()
    return store.file_client_arco(slug, x_client_token, payload.request_type, payload.reason)


@router.post("/public/tenants/{slug}/tryon-analyze")
async def public_tryon_analyze(slug: str, payload: TryOnAnalyzePayload):
    store = get_saas_store()
    return store.analyze_tryon_photo(
        slug=slug,
        vertical_code=payload.vertical_code,
        image_base64=payload.image_base64,
        consent_biometric=payload.consent_biometric,
        consent_ephemeral=payload.consent_ephemeral,
        consent_zdr=payload.consent_zdr,
    )


@router.get("/public/designs/search")
async def public_designs_search(vertical: str = "NAIL_STUDIO", q: str = "", zone: str = ""):
    return search_designs_for_vertical(vertical, q, zone=zone)


class ImportDesignUrlPayload(BaseModel):
    url: str = Field(..., min_length=8, max_length=1500)


class IsolateBackdropPayload(BaseModel):
    image_base64: str = Field(..., min_length=20)
    zone_hint: str = Field(default="hand")


@router.get("/public/designs/image-proxy")
async def public_designs_image_proxy(url: str):
    data, ctype = fetch_verified_image_bytes(url)
    return Response(
        content=data,
        media_type=ctype,
        headers={"Cache-Control": "public, max-age=3600"},
    )


class GenerateAiDesignsPayload(BaseModel):
    vertical_code: str = Field(default="NAIL_STUDIO")
    theme: str = Field(default="", max_length=120)
    count: int = Field(default=4, ge=1, le=4)
    zone: str = Field(default="")


@router.post("/public/designs/import-url")
async def public_designs_import_url(payload: ImportDesignUrlPayload):
    return import_design_image_from_url(payload.url)


@router.post("/public/designs/generate-ai")
async def public_designs_generate_ai(payload: GenerateAiDesignsPayload):
    return generate_ai_designs_for_vertical(payload.vertical_code, payload.theme, payload.count, zone=payload.zone)


@router.post("/public/designs/isolate-studio-backdrop")
async def public_designs_isolate_backdrop(payload: IsolateBackdropPayload):
    return isolate_subject_to_studio_backdrop(payload.image_base64, zone_hint=payload.zone_hint)


@router.post("/public/tenants/{slug}/tryon-hd")
async def public_tryon_hd(
    slug: str,
    payload: TryOnHdPayload,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
    x_visitor_id: Optional[str] = Header(default=None, alias="X-Visitor-Id"),
):
    store = get_saas_store()
    data = payload.model_dump()
    if x_visitor_id and (not data.get("turnstile_token") or data.get("turnstile_token") == "public-session"):
        data["turnstile_token"] = x_visitor_id
    return store.run_hd_tryon(slug, data, token=x_client_token)


@router.post("/admin/tenants/{slug}/verify-pin")
async def admin_verify_pin(slug: str, payload: PinVerifyPayload):
    store = get_saas_store()
    tok = store.issue_owner_token(slug, payload.pin)
    if not tok:
        raise HTTPException(status_code=401, detail="PIN incorrecto. Verifica e intenta de nuevo.")
    return {"authenticated": True, "role": "OWNER", "slug": slug, "admin_token": tok}


@router.get("/admin/tenants/{slug}/dashboard")
async def admin_dashboard(
    slug: str,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    role = _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    data = store.get_admin_dashboard(slug, include_all_tenants=(role == "SUPERADMIN"))
    pub = _read_active_public_url()
    if pub:
        data.setdefault("share_info", {})["public_base_url"] = pub
    return data


@router.put("/admin/tenants/{slug}/brand")
async def admin_update_brand(
    slug: str,
    payload: BrandUpdatePayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.update_brand(slug, payload.model_dump(exclude_none=True))


@router.post("/admin/tenants/{slug}/services", status_code=201)
async def admin_create_service(
    slug: str,
    payload: ServiceCreatePayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.create_service(slug, payload.model_dump(exclude_none=True))


@router.put("/admin/tenants/{slug}/services/{service_id}")
async def admin_update_service(
    slug: str,
    service_id: str,
    payload: ServiceUpdatePayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.update_service(slug, service_id, payload.model_dump(exclude_none=True))


@router.delete("/admin/tenants/{slug}/services/{service_id}")
async def admin_delete_service(
    slug: str,
    service_id: str,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    store.delete_service(slug, service_id)
    return {"deleted": True, "service_id": service_id}


@router.get("/admin/tenants/{slug}/calendar")
async def admin_get_calendar(
    slug: str,
    date: str,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.get_owner_calendar(slug, date)


@router.put("/admin/tenants/{slug}/calendar")
async def admin_update_calendar(
    slug: str,
    payload: OwnerCalendarUpdatePayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.update_owner_calendar(slug, payload.model_dump(exclude_none=True))


@router.post("/admin/tenants/{slug}/schedule-requests/{req_id}/messages", status_code=201)
async def admin_post_schedule_request_message(
    slug: str,
    req_id: str,
    payload: AppointmentMessagePayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.post_schedule_request_message(slug, req_id, sender_role="SALON", body=payload.body)


@router.post("/admin/tenants/{slug}/schedule-requests/{req_id}/confirm")
async def admin_confirm_schedule_request(
    slug: str,
    req_id: str,
    payload: ConfirmScheduleRequestPayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.confirm_schedule_request_as_appointment(slug, req_id, payload.model_dump(exclude_none=True))


@router.post("/admin/tenants/{slug}/professionals", status_code=201)
async def admin_create_professional(
    slug: str,
    payload: ProfessionalCreatePayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.create_professional(slug, payload.model_dump(exclude_none=True))


@router.post("/admin/tenants/{slug}/appointments/{appointment_id}/action")
async def admin_appointment_action(
    slug: str,
    appointment_id: str,
    payload: AppointmentActionPayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.apply_appointment_action(
        slug,
        appointment_id,
        payload.action,
        extra_minutes=payload.extra_minutes,
        extra_price_cop=payload.extra_price_cop,
        tech_note=payload.tech_note,
    )


@router.post("/admin/tenants/{slug}/appointments/{appointment_id}/messages", status_code=201)
async def admin_post_appointment_message(
    slug: str,
    appointment_id: str,
    payload: AppointmentMessagePayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.post_appointment_message(slug, appointment_id, sender_role="SALON", body=payload.body)


@router.post("/admin/tenants/{slug}/arco", status_code=201)
async def admin_create_arco(
    slug: str,
    payload: ArcoCreatePayload,
    x_admin_token: Optional[str] = Header(default=None, alias="X-Admin-Token"),
    x_superadmin_token: Optional[str] = Header(default=None, alias="X-Superadmin-Token"),
):
    _require_salon_admin(slug, x_admin_token, x_superadmin_token)
    store = get_saas_store()
    return store.create_arco_request(slug, payload.client_name, payload.request_type)
