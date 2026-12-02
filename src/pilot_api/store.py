"""Almacén Multi-Tenant Escalable (White-Label SaaS) para BEAUTY INTELLIGENCE.
Soporta múltiples empresas/salones independientes, cada uno con:
- Su propio slug y URL compartible por WhatsApp (/s/{slug})
- Su propio logo subido por el dueño, nombre, eslogan, colores (Brand Kit), ubicación y WhatsApp
- Sus propias verticales activas, catálogo editable de servicios, equipo de especialistas y agenda aislada
- Motores reales: ColombiaCalendarService, MultiResourceAvailabilitySolver, BiosafetyGate,
  SkinStudioDLPFilter, DepositCalculator, BreBQRGenerator, WompiBYOAdapter,
  ImagePrivacySanitizer, ColorimetryEngine, ConsentRecord y WormAuditLedger.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import socket
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID, uuid4

from src.ai_engine.finops.credit_ledger import AICreditLedger, PublicTryOnAntiAbuseGate
from src.ai_engine.privacy.consent_manager import ConsentRecord, LiteLLMZeroDataRetentionRouter
from src.ai_engine.privacy.exif_stripper import ImagePrivacySanitizer, ImageRetentionTier
from src.ai_engine.visual.colorimetry import ColorimetryEngine
from src.pilot_api.hd_tryon import detect_configured_hd_provider, run_hd_tryon_pipeline
from src.booking_ops.domain.availability import MultiResourceAvailabilitySolver, ProfessionalProfile
from src.booking_ops.domain.biosafety import BiosafetyGate
from src.booking_ops.domain.models import (
    AppointmentStageAllocation,
    AppointmentStatus,
    ResourceStation,
    StageType,
    TimeSlot,
)
from src.core.iam.infrastructure.worm_audit import WormAuditLedger
from src.crm_growth.domain.arco import ArcoRequest, ArcoRequestType
from src.experience_web.brand_kit import calculate_wcag_contrast_ratio
from src.finance_saas.domain.deposit import DepositCalculator
from src.integrations.payments.wompi import BreBQRGenerator, WompiBYOAdapter
from src.shared_kernel.domain.calendar import COLOMBIA_TZ, ColombiaCalendarService
from src.shared_kernel.domain.exceptions import (
    ConcurrencyConflictError,
    CrossTenantAccessError,
    ValidationError,
)
from src.shared_kernel.domain.money import MoneyCOP
from src.verticals.domain.dlp import SkinStudioDLPFilter
from src.verticals.domain.registry import get_vertical_registry
from src.pilot_api.studio_catalog import get_studio_catalog_for_verticals

try:
    from PIL import Image
except ImportError:
    Image = None


LOOK_ALTERNATIVES_CATALOG: Dict[str, List[Dict[str, Any]]] = {
    "NAIL_STUDIO": [
        {
            "id": "nail-glazed-pearl",
            "name": "Glazed Perla Luminosa",
            "tagline": "Brillo nacarado efecto espejo, limpio y elegante.",
            "hex": "#F2E2DC",
            "accent_hex": "#E8CFC8",
            "finish": "Efecto Glazed / Perla",
            "shape_recommended": "Almendra Corta",
            "undertone": "TODOS",
            "overlay_mode": "glow",
        },
        {
            "id": "nail-vino-velvet",
            "name": "Vino Borgoña Velvet",
            "tagline": "Clásico intenso y elegante con acabado gel cristal.",
            "hex": "#7A1C32",
            "accent_hex": "#521020",
            "finish": "Brillo Gel Cristal",
            "shape_recommended": "Almendra Media",
            "undertone": "CALIDO",
            "overlay_mode": "tint",
        },
        {
            "id": "nail-milky-french",
            "name": "Francés Milky Delicado",
            "tagline": "Base lechosa suave con punta micro-francesa.",
            "hex": "#F7EFEA",
            "accent_hex": "#FFFFFF",
            "finish": "Natural Brillante",
            "shape_recommended": "Cuadrada Suave",
            "undertone": "TODOS",
            "overlay_mode": "soft",
        },
        {
            "id": "nail-rose-quartz",
            "name": "Cuarzo Rosado Baby Boomer",
            "tagline": "Difuminado rosa pálido a blanco crema.",
            "hex": "#E8B4BC",
            "accent_hex": "#FBF3F4",
            "finish": "Degradado Suave",
            "shape_recommended": "Coffin Media",
            "undertone": "FRIO",
            "overlay_mode": "tint",
        },
        {
            "id": "nail-terracota-oro",
            "name": "Terracota & Detalle Oro",
            "tagline": "Tono tierra cálido con acento dorado sutil.",
            "hex": "#B5654D",
            "accent_hex": "#D4A373",
            "finish": "Satinado con Oro",
            "shape_recommended": "Almendra Media",
            "undertone": "CALIDO",
            "overlay_mode": "tint",
        },
        {
            "id": "nail-cherry-gloss",
            "name": "Cereza Espresso Gloss",
            "tagline": "Tendencia intensa de alto brillo efecto vidrio.",
            "hex": "#5C1624",
            "accent_hex": "#A8324A",
            "finish": "Alto Brillo Vidrio",
            "shape_recommended": "Cuadrada Corta",
            "undertone": "NEUTRO",
            "overlay_mode": "tint",
        },
    ],
    "BROW_STUDIO": [
        {
            "id": "brow-laminado-pluma",
            "name": "Laminado Orgánico Efecto Pluma",
            "tagline": "Cejas peinadas, elevadas y con acabado natural.",
            "hex": "#5B4334",
            "accent_hex": "#8B6C58",
            "finish": "Orgánico Definido",
            "shape_recommended": "Arco Suave",
            "undertone": "TODOS",
            "overlay_mode": "warm",
        },
        {
            "id": "brow-henna-suave",
            "name": "Visagismo + Henna Castaño Medio",
            "tagline": "Relleno suave que enmarca la mirada sin endurecerla.",
            "hex": "#6B4E3D",
            "accent_hex": "#9C7B65",
            "finish": "Sombreado Polvo Suave",
            "shape_recommended": "Visagismo a Medida",
            "undertone": "CALIDO",
            "overlay_mode": "warm",
        },
        {
            "id": "brow-henna-intenso",
            "name": "Definición Espresso Profundo",
            "tagline": "Mayor estructura ideal para cabello oscuro.",
            "hex": "#3B2B23",
            "accent_hex": "#624A3E",
            "finish": "Definido Elegante",
            "shape_recommended": "Arco Estilizado",
            "undertone": "FRIO",
            "overlay_mode": "contrast",
        },
        {
            "id": "brow-clean-natural",
            "name": "Diseño Limpio Natural",
            "tagline": "Depilación de precisión respetando tu grosor natural.",
            "hex": "#7D6252",
            "accent_hex": "#B59A89",
            "finish": "100% Natural",
            "shape_recommended": "Natural Armónico",
            "undertone": "TODOS",
            "overlay_mode": "soft",
        },
    ],
    "LASH_STUDIO": [
        {
            "id": "lash-lifting-natural",
            "name": "Lifting Curva Natural + Tinte",
            "tagline": "Realza tus propias pestañas desde la raíz.",
            "hex": "#231F20",
            "accent_hex": "#595052",
            "finish": "Natural Elevado",
            "shape_recommended": "Curva C Natural",
            "undertone": "TODOS",
            "overlay_mode": "contrast",
        },
        {
            "id": "lash-wet-effect",
            "name": "Efecto Wet (Húmedo) Tendencia",
            "tagline": "Puntas estilizadas ligeras que iluminan la mirada.",
            "hex": "#181516",
            "accent_hex": "#4B3F42",
            "finish": "Definición Estilizada",
            "shape_recommended": "Curva CC · Cat-Eye",
            "undertone": "TODOS",
            "overlay_mode": "contrast",
        },
        {
            "id": "lash-pelo-clasico",
            "name": "Clásicas 1:1 Elegancia Diaria",
            "tagline": "Una extensión ultraligera por pestaña.",
            "hex": "#2C2425",
            "accent_hex": "#665558",
            "finish": "Clásico Suave",
            "shape_recommended": "Curva C · Natural",
            "undertone": "TODOS",
            "overlay_mode": "soft",
        },
        {
            "id": "lash-foxy-brown",
            "name": "Foxy Café Espresso",
            "tagline": "Alargamiento suave hacia el extremo en tono chocolate.",
            "hex": "#4A352A",
            "accent_hex": "#7D5D4B",
            "finish": "Suave Sofisticado",
            "shape_recommended": "Curva L · Foxy",
            "undertone": "CALIDO",
            "overlay_mode": "warm",
        },
    ],
    "HAIR_STUDIO": [
        {
            "id": "hair-balayage-miel",
            "name": "Balayage Miel Dorado",
            "tagline": "Iluminación cálida con transición suave y natural.",
            "hex": "#C89B5B",
            "accent_hex": "#E2C28E",
            "finish": "Brillo Seda Cálido",
            "shape_recommended": "Ondas Suaves",
            "undertone": "CALIDO",
            "overlay_mode": "warm",
        },
        {
            "id": "hair-avellana-gloss",
            "name": "Castaño Avellana Luminoso",
            "tagline": "Baño de color + brillo espejo saludable.",
            "hex": "#7A5238",
            "accent_hex": "#A97D5D",
            "finish": "Gloss Espejo",
            "shape_recommended": "Cepillado con Movimiento",
            "undertone": "NEUTRO",
            "overlay_mode": "warm",
        },
        {
            "id": "hair-beige-perlado",
            "name": "Rubio Beige Perla",
            "tagline": "Matización fría elegante libre de reflejos amarillos.",
            "hex": "#D5C4A8",
            "accent_hex": "#EAE0CE",
            "finish": "Matizado Frío",
            "shape_recommended": "Liso Pulido o Waves",
            "undertone": "FRIO",
            "overlay_mode": "glow",
        },
        {
            "id": "hair-chocolate-seda",
            "name": "Chocolate Profundo Hidratado",
            "tagline": "Nutrición profunda que devuelve cuerpo y brillo.",
            "hex": "#4A2E20",
            "accent_hex": "#734B36",
            "finish": "Seda Natural",
            "shape_recommended": "Cepillado Clásico",
            "undertone": "TODOS",
            "overlay_mode": "contrast",
        },
    ],
    "SKIN_STUDIO": [
        {
            "id": "skin-glass-glow",
            "name": "Piel Glass Glow Luminosa",
            "tagline": "Limpieza profunda cosmética + hidratación revitalizante.",
            "hex": "#F3DFD3",
            "accent_hex": "#FCEEE6",
            "finish": "Luminosidad Natural",
            "shape_recommended": "Limpieza Profunda",
            "undertone": "TODOS",
            "overlay_mode": "glow",
        },
        {
            "id": "skin-detox-poros",
            "name": "Detox Poros & Frescura",
            "tagline": "Higiene cosmética suave + mascarilla equilibrante.",
            "hex": "#E3E9E2",
            "accent_hex": "#C2D3C0",
            "finish": "Mate Fresco",
            "shape_recommended": "Protocolo Equilibrante",
            "undertone": "TODOS",
            "overlay_mode": "soft",
        },
        {
            "id": "skin-calma-sensible",
            "name": "Ritual Calma Piel Sensible",
            "tagline": "Hidratación descongestiva gentil y confortable.",
            "hex": "#EFE2E5",
            "accent_hex": "#DEC5CB",
            "finish": "Suave Confort",
            "shape_recommended": "Protocolo Calmante",
            "undertone": "TODOS",
            "overlay_mode": "soft",
        },
    ],
    "BARBER_STUDIO": [
        {
            "id": "barber-mid-fade",
            "name": "Mid Fade + Perfilado Barba",
            "tagline": "Degradado medio limpio con contorno definido.",
            "hex": "#3A3532",
            "accent_hex": "#78716C",
            "finish": "Textura Mate Natural",
            "shape_recommended": "Contorno Definido",
            "undertone": "TODOS",
            "overlay_mode": "contrast",
        },
        {
            "id": "barber-low-classic",
            "name": "Low Fade Clásico",
            "tagline": "Transición baja discreta y pulida.",
            "hex": "#4D453F",
            "accent_hex": "#8C827A",
            "finish": "Acabado Pulido",
            "shape_recommended": "Clásico Limpio",
            "undertone": "TODOS",
            "overlay_mode": "soft",
        },
        {
            "id": "barber-skin-fade",
            "name": "Skin Fade Moderno",
            "tagline": "Contraste fresco al ras con toalla tibia.",
            "hex": "#292524",
            "accent_hex": "#57534E",
            "finish": "Alto Contraste",
            "shape_recommended": "Moderno",
            "undertone": "TODOS",
            "overlay_mode": "contrast",
        },
    ],
}


def slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9\s-]", "", text.lower().strip())
    clean = re.sub(r"[\s_-]+", "-", clean).strip("-")
    return clean or f"salon-{uuid4().hex[:6]}"


def detect_lan_ip() -> str:
    """Detecta la IP local de red Wi-Fi para poder abrir el link desde el celular en pruebas locales."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def _now_bogota() -> datetime:
    return datetime.now(COLOMBIA_TZ)


def _today_bogota() -> date:
    return _now_bogota().date()


def _hex_to_luminance(hex_color: str) -> float:
    r, g, b = ColorimetryEngine.hex_to_rgb(hex_color)
    def ch(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def hex_contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = _hex_to_luminance(fg_hex)
    l2 = _hex_to_luminance(bg_hex)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def build_starter_tenant(
    slug: str,
    brand_name: str,
    owner_name: str,
    municipality: str,
    slogan: str = "",
    address: str = "",
    whatsapp_e164: str = "",
    primary_color: str = "#8B2635",
    accent_color: str = "#C8A27A",
    bg_color: str = "#FCF9F6",
    active_verticals: Optional[List[str]] = None,
    admin_pin: str = "1234",
) -> Dict[str, Any]:
    """Crea la estructura limpia y 100% personalizable de un nuevo negocio/tenant en la plataforma."""
    tenant_uuid = str(uuid4())
    branch_uuid = str(uuid4())
    owner_pro_id = str(uuid4())
    initials = "".join([w[0].upper() for w in brand_name.split()[:2] if w]) or "BI"
    verticals = active_verticals or ["NAIL_STUDIO", "BROW_STUDIO", "LASH_STUDIO"]

    return {
        "tenant_id": tenant_uuid,
        "branch_id": branch_uuid,
        "slug": slug,
        "brand_name": brand_name,
        "slogan": slogan or "Reserva tu cita en línea y prueba tu look antes de llegar.",
        "owner_name": owner_name,
        "municipality": municipality,
        "address": address,
        "whatsapp_e164": whatsapp_e164,
        "instagram_handle": "",
        "business_hours": "Lunes a Sábado · 8:00 AM a 7:00 PM",
        "logo_data_url": "",  # El dueño sube su propio logo real
        "monogram": initials,
        "theme": {
            "primary_color": primary_color,
            "accent_color": accent_color,
            "bg_color": bg_color,
            "font_style": "editorial",  # editorial | modern | minimalist
        },
        "admin_pin": admin_pin,
        "active_verticals": verticals,
        "professionals": [
            {
                "id": owner_pro_id,
                "display_name": owner_name,
                "role": "Especialista Principal",
                "bio": "",
                "avatar_initials": "".join([w[0].upper() for w in owner_name.split()[:2] if w]) or "ES",
                "skills": ["NAIL_STUDIO", "BROW_STUDIO", "LASH_STUDIO", "HAIR_STUDIO", "SKIN_STUDIO", "BARBER_STUDIO"],
                "alpha_p": 1.0,
                "shift_start": "08:00",
                "shift_end": "19:00",
            }
        ],
        "stations": [
            {"id": str(uuid4()), "resource_type": "NAIL_DESK", "label": "Estación Uñas #1"},
            {"id": str(uuid4()), "resource_type": "LASH_BED", "label": "Camilla Cejas & Pestañas #1"},
            {"id": str(uuid4()), "resource_type": "HAIR_STATION", "label": "Estación Cabello #1"},
            {"id": str(uuid4()), "resource_type": "FACIAL_BED", "label": "Cabina Facial #1"},
            {"id": str(uuid4()), "resource_type": "BARBER_CHAIR", "label": "Sillón Barbería #1"},
        ],
        "services": [
            {
                "id": f"srv-{uuid4().hex[:6]}",
                "vertical_code": "NAIL_STUDIO",
                "name": "Manicura Semipermanente",
                "description": "Limpieza de cutícula y esmaltado semipermanente (editable en tu panel).",
                "price_cop": 45000,
                "work_duration_min": 50,
                "cleanup_buffer_min": 10,
                "resource_type": "NAIL_DESK",
            },
            {
                "id": f"srv-{uuid4().hex[:6]}",
                "vertical_code": "NAIL_STUDIO",
                "name": "Manicura Rusa + Nivelación",
                "description": "Técnica de precisión + refuerzo y diseño sencillo.",
                "price_cop": 65000,
                "work_duration_min": 75,
                "cleanup_buffer_min": 15,
                "resource_type": "NAIL_DESK",
            },
            {
                "id": f"srv-{uuid4().hex[:6]}",
                "vertical_code": "BROW_STUDIO",
                "name": "Diseño de Cejas + Henna",
                "description": "Visagismo personalizado, depilación y sombreado natural.",
                "price_cop": 35000,
                "work_duration_min": 35,
                "cleanup_buffer_min": 10,
                "resource_type": "LASH_BED",
            },
            {
                "id": f"srv-{uuid4().hex[:6]}",
                "vertical_code": "LASH_STUDIO",
                "name": "Lifting de Pestañas",
                "description": "Elevación natural desde la raíz con nutrición.",
                "price_cop": 75000,
                "work_duration_min": 60,
                "cleanup_buffer_min": 15,
                "resource_type": "LASH_BED",
            },
        ],
        "appointments": [],
        "clients": {},
        "client_sessions": {},
        "arco_requests": [],
        "consent_records": [],
        "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
    }


class MultiTenantStudioStore:
    """Almacén multi-tenant persistente para múltiples salones white-label."""

    def __init__(self, state_path: Optional[Path] = None) -> None:
        self.state_path = state_path or (
            Path(__file__).resolve().parents[2] / "data" / "beauty_saas_state.json"
        )
        self.registry = get_vertical_registry()
        self.dlp_filter = SkinStudioDLPFilter()
        self.audit_ledger = WormAuditLedger()
        self._tenant_ledgers: Dict[str, AICreditLedger] = {}
        self.state: Dict[str, Any] = {"default_slug": "deicy-yuliana", "tenants": {}, "hd_user_windows": {}}
        self._load_or_seed()
        self.anti_abuse_gate = PublicTryOnAntiAbuseGate(self.state.setdefault("hd_user_windows", {}))

    def get_tenant_ledger(self, tenant: Dict[str, Any]) -> AICreditLedger:
        tid = tenant["tenant_id"]
        if tid not in self._tenant_ledgers:
            plan = tenant.get("plan_code", "BOUTIQUE_PRO")
            self._tenant_ledgers[tid] = AICreditLedger(UUID(tid), plan_name=plan)
        return self._tenant_ledgers[tid]

    def run_hd_tryon(self, slug: str, payload: Dict[str, Any], token: Optional[str] = None) -> Dict[str, Any]:
        verified_client: Optional[Dict[str, Any]] = None
        if token:
            tenant, verified_client = self._require_client_session(slug, token)
        else:
            tenant = self.get_tenant_or_404(slug)

        result = run_hd_tryon_pipeline(
            tenant=tenant,
            ledger=self.get_tenant_ledger(tenant),
            anti_abuse_gate=self.anti_abuse_gate,
            dlp_filter=self.dlp_filter,
            audit_ledger=self.audit_ledger,
            payload=payload,
            verified_client=verified_client,
        )
        self._save()
        return result

    def _load_or_seed(self) -> None:
        if self.state_path.exists():
            try:
                loaded = json.loads(self.state_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict) and loaded.get("tenants"):
                    self.state = loaded
                    first_t = next(iter(self.state["tenants"].values()))
                    self.audit_ledger.append(
                        tenant_id=UUID(first_t["tenant_id"]),
                        actor_id="system",
                        actor_role="SYSTEM",
                        action="SAAS_STATE_LOADED",
                        resource="platform:multi_tenant",
                        details={"tenants_count": len(self.state["tenants"])},
                    )
                    return
            except Exception:
                pass

        # Espacio inicial personalizable para arrancar con Deicy Yuliana en Caldas, Antioquia
        starter = build_starter_tenant(
            slug="deicy-yuliana",
            brand_name="Deicy Yuliana",
            owner_name="Deicy Yuliana",
            municipality="Caldas, Antioquia",
            slogan="Tu espacio de belleza en Caldas, Antioquia. Personaliza tu look y agenda fácil.",
            address="",  # Se deja limpio para que Deicy ponga su dirección exacta sin inventar nada
            whatsapp_e164="",  # Se deja limpio para que Deicy ponga su WhatsApp real
            primary_color="#8B2635",
            accent_color="#C8A27A",
            bg_color="#FCF9F6",
            active_verticals=["NAIL_STUDIO", "BROW_STUDIO", "LASH_STUDIO"],
            admin_pin="1234",
        )
        self.state = {
            "default_slug": starter["slug"],
            "tenants": {starter["slug"]: starter},
        }
        self.audit_ledger.append(
            tenant_id=UUID(starter["tenant_id"]),
            actor_id="system",
            actor_role="SYSTEM",
            action="SAAS_INITIAL_TENANT_CREATED",
            resource=f"tenant:{starter['slug']}",
            details={"municipality": starter["municipality"]},
        )
        self._save()

    def _save(self) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(
            json.dumps(self.state, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def get_tenant_or_404(self, slug: str) -> Dict[str, Any]:
        key = slug.strip().lower()
        if key == "default":
            key = self.state.get("default_slug", "deicy-yuliana")
        tenant = self.state["tenants"].get(key)
        if not tenant:
            raise CrossTenantAccessError(resource_type="Salón", resource_id=slug)
        return tenant

    def list_tenants_summary(self) -> List[Dict[str, Any]]:
        result = []
        for slug, t in self.state["tenants"].items():
            result.append({
                "slug": slug,
                "brand_name": t["brand_name"],
                "owner_name": t["owner_name"],
                "municipality": t["municipality"],
                "slogan": t["slogan"],
                "logo_data_url": t.get("logo_data_url", ""),
                "primary_color": t["theme"]["primary_color"],
                "services_count": len(t["services"]),
                "appointments_count": len(t["appointments"]),
            })
        return result

    def create_tenant(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        brand_name = payload["brand_name"].strip()
        if len(brand_name) < 2:
            raise ValidationError(detail="El nombre del negocio debe tener al menos 2 caracteres.")
        raw_slug = payload.get("slug") or slugify(brand_name)
        slug = slugify(raw_slug)
        if slug in self.state["tenants"]:
            raise ValidationError(detail=f"Ya existe un salón registrado con el enlace '/s/{slug}'. Elige otro nombre o enlace.")

        tenant = build_starter_tenant(
            slug=slug,
            brand_name=brand_name,
            owner_name=(payload.get("owner_name") or brand_name).strip(),
            municipality=(payload.get("municipality") or "Colombia").strip(),
            slogan=(payload.get("slogan") or "").strip(),
            address=(payload.get("address") or "").strip(),
            whatsapp_e164=(payload.get("whatsapp_e164") or "").strip(),
            primary_color=payload.get("primary_color") or "#8B2635",
            accent_color=payload.get("accent_color") or "#C8A27A",
            bg_color=payload.get("bg_color") or "#FCF9F6",
            active_verticals=payload.get("active_verticals") or ["NAIL_STUDIO", "BROW_STUDIO", "LASH_STUDIO"],
            admin_pin=(payload.get("admin_pin") or "1234").strip(),
        )
        if payload.get("logo_data_url"):
            tenant["logo_data_url"] = payload["logo_data_url"]

        self.state["tenants"][slug] = tenant
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=tenant["owner_name"],
            actor_role="TENANT_OWNER",
            action="TENANT_PROVISIONED",
            resource=f"tenant:{slug}",
            details={"brand_name": brand_name, "municipality": tenant["municipality"]},
        )
        self._save()
        return self._public_tenant_view(tenant)

    def _public_tenant_view(self, tenant: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "tenant_id": tenant["tenant_id"],
            "slug": tenant["slug"],
            "brand_name": tenant["brand_name"],
            "slogan": tenant["slogan"],
            "owner_name": tenant["owner_name"],
            "municipality": tenant["municipality"],
            "address": tenant["address"],
            "whatsapp_e164": tenant["whatsapp_e164"],
            "instagram_handle": tenant.get("instagram_handle", ""),
            "business_hours": tenant.get("business_hours", ""),
            "logo_data_url": tenant.get("logo_data_url", ""),
            "monogram": tenant.get("monogram", "BI"),
            "theme": tenant["theme"],
            "active_verticals": tenant["active_verticals"],
        }

    def get_tryon_quota_status(
        self,
        slug: str,
        token: Optional[str] = None,
        visitor_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        verified_client: Optional[Dict[str, Any]] = None
        if token:
            try:
                _, verified_client = self._require_client_session(slug, token)
            except Exception:
                verified_client = None
        else:
            self.get_tenant_or_404(slug)

        if verified_client:
            key = f"user:{verified_client['phone_e164']}"
        else:
            clean_vid = (visitor_id or "visitor-public-anon").strip() or "visitor-public-anon"
            key = f"guest:{clean_vid}"
        return self.anti_abuse_gate.get_quota_status(key)

    def get_bootstrap(
        self,
        slug: str,
        token: Optional[str] = None,
        visitor_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        active = set(tenant["active_verticals"])
        services = [s for s in tenant["services"] if s["vertical_code"] in active]
        return {
            "tenant": self._public_tenant_view(tenant),
            "professionals": tenant["professionals"],
            "services": services,
            "studio_catalog": get_studio_catalog_for_verticals(list(active)),
            "look_alternatives": {
                k: v for k, v in LOOK_ALTERNATIVES_CATALOG.items() if k in active
            },
            "upcoming_days": self._build_upcoming_days(14, tenant=tenant),
            "hd_cloud_enabled": detect_configured_hd_provider() is not None,
            "hd_provider": (detect_configured_hd_provider() or (None, None))[0],
            "hd_quota": self.get_tryon_quota_status(slug, token=token, visitor_id=visitor_id),
            "share_info": {
                "path": f"/s/{tenant['slug']}",
                "lan_ip": detect_lan_ip(),
            },
        }

    def _get_day_calendar_config(self, tenant: Optional[Dict[str, Any]], target_date: date) -> Dict[str, Any]:
        overrides = (tenant or {}).get("calendar_overrides", {})
        raw = overrides.get(target_date.isoformat(), {}) if isinstance(overrides, dict) else {}
        default_open = target_date.weekday() != 6
        is_open = bool(raw["is_open"]) if "is_open" in raw else default_open
        open_time = str(raw.get("open_time") or "08:00")
        close_time = str(raw.get("close_time") or "19:00")
        blocked_slots = sorted({
            str(s) for s in (raw.get("blocked_slots") or [])
            if isinstance(s, str) and len(s) == 5 and ":" in s
        })
        return {
            "is_open": is_open,
            "open_time": open_time,
            "close_time": close_time,
            "blocked_slots": blocked_slots,
            "note": str(raw.get("note") or ""),
            "has_override": bool(raw),
        }

    def _build_upcoming_days(self, count: int, tenant: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        today = _today_bogota()
        weekdays = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        months = ["", "Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
        days = []
        for i in range(count):
            d = today + timedelta(days=i)
            is_hol = ColombiaCalendarService.is_holiday(d)
            is_sun = d.weekday() == 6
            cfg = self._get_day_calendar_config(tenant, d)
            days.append({
                "iso": d.isoformat(),
                "day_num": d.day,
                "weekday": weekdays[d.weekday()],
                "month": months[d.month],
                "is_today": i == 0,
                "is_holiday": is_hol,
                "is_sunday": is_sun,
                "is_open": cfg["is_open"],
                "open_time": cfg["open_time"],
                "close_time": cfg["close_time"],
                "blocked_count": len(cfg["blocked_slots"]),
                "label": "Hoy" if i == 0 else ("Mañana" if i == 1 else f"{weekdays[d.weekday()]} {d.day} {months[d.month]}"),
            })
        return days

    def _build_solver(self, tenant: Dict[str, Any], target_date: date) -> MultiResourceAvailabilitySolver:
        tid = UUID(tenant["tenant_id"])
        bid = UUID(tenant["branch_id"])
        target_str = target_date.isoformat()

        stations = [
            ResourceStation(
                id=UUID(st["id"]),
                tenant_id=tid,
                branch_id=bid,
                resource_type=st["resource_type"],
                label=st["label"],
                is_active=True,
            )
            for st in tenant["stations"]
        ]
        pros: List[ProfessionalProfile] = []
        day_cfg = self._get_day_calendar_config(tenant, target_date)
        open_h, open_m = map(int, day_cfg["open_time"].split(":"))
        close_h, close_m = map(int, day_cfg["close_time"].split(":"))
        cfg_open_t = time(open_h, open_m)
        cfg_close_t = time(close_h, close_m)
        for p in tenant["professionals"]:
            sh_h, sh_m = map(int, p["shift_start"].split(":"))
            eh_h, eh_m = map(int, p["shift_end"].split(":"))
            pro_start = time(sh_h, sh_m)
            pro_end = time(eh_h, eh_m)
            if day_cfg["has_override"]:
                pro_start = min(pro_start, cfg_open_t)
                pro_end = max(pro_end, cfg_close_t)
            pros.append(
                ProfessionalProfile(
                    id=UUID(p["id"]),
                    display_name=p["display_name"],
                    skills=set(p["skills"]),
                    alpha_p=float(p.get("alpha_p", 1.0)),
                    shift_start=pro_start,
                    shift_end=pro_end,
                )
            )

        active_statuses = {
            AppointmentStatus.HOLD_PENDING_PAYMENT.value,
            AppointmentStatus.PENDING_TECH_VALIDATION.value,
            "PENDING_CLIENT_APPROVAL",
            AppointmentStatus.CONFIRMED.value,
            AppointmentStatus.CHECKED_IN.value,
            AppointmentStatus.IN_PROGRESS.value,
            AppointmentStatus.COMPLETED.value,
        }
        station_by_type = {st["resource_type"]: UUID(st["id"]) for st in tenant["stations"]}
        services_by_id = {s["id"]: s for s in tenant["services"]}
        allocations: List[AppointmentStageAllocation] = []

        # Bloqueos explícitos de la dueña por franja de 30 min (no permiten solapar servicio+limpieza)
        for hhmm in day_cfg["blocked_slots"]:
            try:
                bh, bm = map(int, hhmm.split(":"))
                b_start = datetime.combine(target_date, time(bh, bm), tzinfo=COLOMBIA_TZ)
                b_end = b_start + timedelta(minutes=30)
            except Exception:
                continue
            for p in pros:
                for st in stations:
                    allocations.append(
                        AppointmentStageAllocation(
                            tenant_id=tid,
                            branch_id=bid,
                            time_slot=TimeSlot(b_start, b_end),
                            professional_id=p.id,
                            resource_station_id=st.id,
                            is_active_lock=True,
                        )
                    )

        for apt in tenant["appointments"]:
            if apt["date"] != target_str or apt["status"] not in active_statuses:
                continue
            st_h, st_m = map(int, apt["start_time"].split(":"))
            end_str = apt.get("cleanup_end_time") or apt["end_time"]
            en_h, en_m = map(int, end_str.split(":"))
            start_dt = datetime.combine(target_date, time(st_h, st_m), tzinfo=COLOMBIA_TZ)
            end_dt = datetime.combine(target_date, time(en_h, en_m), tzinfo=COLOMBIA_TZ)
            if end_dt <= start_dt:
                continue
            first_srv = services_by_id.get(apt["service_ids"][0]) if apt["service_ids"] else None
            res_type = first_srv["resource_type"] if first_srv else "NAIL_DESK"
            allocations.append(
                AppointmentStageAllocation(
                    tenant_id=tid,
                    branch_id=bid,
                    time_slot=TimeSlot(start_dt, end_dt),
                    professional_id=UUID(apt["professional_id"]),
                    resource_station_id=station_by_type.get(res_type),
                    is_active_lock=True,
                )
            )

        return MultiResourceAvailabilitySolver(
            existing_allocations=allocations,
            resource_stations=stations,
            professionals=pros,
        )

    def get_availability(
        self,
        slug: str,
        target_date_iso: str,
        service_ids: List[str],
        professional_id: Optional[str] = None,
        extra_minutes: int = 0,
        extra_price_cop: int = 0,
        _include_next_days: bool = True,
    ) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        target_date = date.fromisoformat(target_date_iso)
        services_by_id = {s["id"]: s for s in tenant["services"]}
        selected = [services_by_id[sid] for sid in service_ids if sid in services_by_id]
        if not selected:
            raise ValidationError(detail="Selecciona al menos un servicio válido para consultar horarios.")

        is_holiday = ColombiaCalendarService.is_holiday(target_date)
        total_work = sum(s["work_duration_min"] for s in selected) + max(0, int(extra_minutes))
        cleanup_buf = max(s["cleanup_buffer_min"] for s in selected)
        total_cop = MoneyCOP.from_amount(sum(s["price_cop"] for s in selected) + max(0, int(extra_price_cop)))
        deposit_cop = DepositCalculator.calculate_deposit_amount(total_cop, total_work, 80)

        day_cfg = self._get_day_calendar_config(tenant, target_date)

        def _compute_next_days() -> List[Dict[str, Any]]:
            if not _include_next_days:
                return []
            out: List[Dict[str, Any]] = []
            for d_item in self._build_upcoming_days(10, tenant=tenant):
                if d_item["iso"] <= target_date_iso or not d_item["is_open"]:
                    continue
                sub = self.get_availability(
                    slug,
                    d_item["iso"],
                    service_ids,
                    professional_id=professional_id,
                    extra_minutes=extra_minutes,
                    extra_price_cop=extra_price_cop,
                    _include_next_days=False,
                )
                if sub["slots"]:
                    out.append({
                        "date": d_item["iso"],
                        "label": d_item["label"],
                        "slots_count": len(sub["slots"]),
                        "recommended_slot": sub["slots"][0],
                    })
                    if len(out) >= 3:
                        break
            return out

        if not day_cfg["is_open"]:
            closed_msg = day_cfg["note"] or (
                "Los domingos el estudio descansa. Selecciona otro día o coordina un horario especial con la dueña."
                if target_date.weekday() == 6
                else "Día cerrado por la administración del salón. Prueba otra fecha o coordina un acuerdo en la app."
            )
            next_suggs = _compute_next_days()
            return {
                "date": target_date_iso,
                "is_holiday": is_holiday,
                "is_open": False,
                "closed_reason": closed_msg,
                "total_work_min": total_work,
                "cleanup_buffer_min": cleanup_buf,
                "total_price_cop": int(total_cop.amount),
                "deposit_required_cop": int(deposit_cop.amount),
                "slots": [],
                "smart_suggestions": {
                    "recommended_slot": next_suggs[0]["recommended_slot"] if next_suggs else None,
                    "blocked_by_duration_count": 0,
                    "required_total_min": total_work + cleanup_buf,
                    "next_days_suggestions": next_suggs,
                    "message": (
                        f"El estudio cerró esta fecha. Próximo espacio disponible: {next_suggs[0]['label']} a las {next_suggs[0]['recommended_slot']['label_12h']}."
                        if next_suggs
                        else "El estudio cerró esta fecha. Puedes hablar con la dueña aquí mismo para acordar un espacio."
                    ),
                },
            }

        primary_resource = selected[0]["resource_type"]
        vertical_needed = selected[0]["vertical_code"]
        solver = self._build_solver(tenant, target_date)

        candidate_pros = tenant["professionals"]
        if professional_id and professional_id != "ANY":
            candidate_pros = [p for p in candidate_pros if p["id"] == professional_id]
        else:
            skilled = [p for p in candidate_pros if vertical_needed in p["skills"]]
            if skilled:
                candidate_pros = skilled

        stages = [
            ("WORK_MAIN", StageType.WORK_TIME, total_work, primary_resource),
            ("CLEANUP_BIOSAFETY", StageType.CLEANUP_BUFFER, cleanup_buf, primary_resource),
        ]
        open_h, open_m = map(int, day_cfg["open_time"].split(":"))
        close_h, close_m = map(int, day_cfg["close_time"].split(":"))
        day_start = datetime.combine(target_date, time(open_h, open_m), tzinfo=COLOMBIA_TZ)
        day_end = datetime.combine(target_date, time(close_h, close_m), tzinfo=COLOMBIA_TZ)
        now_dt = _now_bogota()
        blocked_set = set(day_cfg["blocked_slots"])

        slots_map: Dict[str, Dict[str, Any]] = {}
        short_fit_keys = set()
        short_stage = [("WORK_PROBE", StageType.WORK_TIME, 15, primary_resource)]

        for p in candidate_pros:
            # Detectar inicios de franja que tienen algún hueco (>0 min) pero podrían quedar bloqueados por la duración total
            probe_starts = solver.find_available_slots_for_service(
                service_stages=short_stage,
                pro_id=UUID(p["id"]),
                target_date_start=day_start,
                target_date_end=day_end,
                slot_step_min=30,
            )
            for pdt in probe_starts:
                if time(12, 30) <= pdt.time() < time(13, 30):
                    continue
                if target_date == now_dt.date() and pdt < now_dt:
                    continue
                if pdt.strftime("%H:%M") in blocked_set:
                    continue
                short_fit_keys.add(pdt.strftime("%H:%M"))

            starts = solver.find_available_slots_for_service(
                service_stages=stages,
                pro_id=UUID(p["id"]),
                target_date_start=day_start,
                target_date_end=day_end,
                slot_step_min=30,
            )
            for dt_start in starts:
                if time(12, 30) <= dt_start.time() < time(13, 30):
                    continue
                if target_date == now_dt.date() and dt_start < now_dt:
                    continue
                key = dt_start.strftime("%H:%M")
                if key in blocked_set:
                    continue
                dt_end = dt_start + timedelta(minutes=total_work)
                dt_clean = dt_end + timedelta(minutes=cleanup_buf)
                if dt_clean > day_end:
                    continue
                if key not in slots_map:
                    slots_map[key] = {
                        "start_time": key,
                        "end_time": dt_end.strftime("%H:%M"),
                        "cleanup_end_time": dt_clean.strftime("%H:%M"),
                        "label_12h": dt_start.strftime("%I:%M %p").lstrip("0"),
                        "period": "Mañana" if dt_start.hour < 12 else "Tarde",
                        "professional_id": p["id"],
                        "professional_name": p["display_name"],
                    }

        sorted_slots = [slots_map[k] for k in sorted(slots_map.keys())]
        blocked_by_duration_count = max(0, len(short_fit_keys - set(slots_map.keys())))
        next_suggs = _compute_next_days() if (len(sorted_slots) <= 2 or blocked_by_duration_count > 0) else []
        recommended = sorted_slots[0] if sorted_slots else (next_suggs[0]["recommended_slot"] if next_suggs else None)

        req_total = total_work + cleanup_buf
        if not sorted_slots:
            sugg_msg = (
                f"Hoy no cabe completo tu servicio ({req_total} min). Te sugerimos el {next_suggs[0]['label']} a las {next_suggs[0]['recommended_slot']['label_12h']} o hablar con {tenant['brand_name']}."
                if next_suggs
                else f"No hay un bloque libre de {req_total} min este día. Habla directo con {tenant['brand_name']} para acordar un espacio."
            )
        elif blocked_by_duration_count > 0:
            sugg_msg = (
                f"Ocultamos {blocked_by_duration_count} franja(s) cortas que chocaban con otra cita porque este servicio requiere {req_total} min. Primer espacio completo: {sorted_slots[0]['label_12h']}."
            )
        else:
            sugg_msg = f"Primer espacio completo disponible: {sorted_slots[0]['label_12h']} ({req_total} min asegurados)."

        return {
            "date": target_date_iso,
            "is_holiday": is_holiday,
            "is_open": True,
            "total_work_min": total_work,
            "cleanup_buffer_min": cleanup_buf,
            "total_price_cop": int(total_cop.amount),
            "deposit_required_cop": int(deposit_cop.amount),
            "slots": sorted_slots,
            "smart_suggestions": {
                "recommended_slot": recommended,
                "blocked_by_duration_count": blocked_by_duration_count,
                "required_total_min": req_total,
                "next_days_suggestions": next_suggs,
                "message": sugg_msg,
            },
        }

    def create_appointment(
        self, slug: str, payload: Dict[str, Any], allow_owner_override: bool = False
    ) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        target_date_iso = payload["date"]
        start_time_str = payload["start_time"]
        service_ids = payload["service_ids"]
        pro_id = payload.get("professional_id") or "ANY"
        design_brief = payload.get("design_brief") or payload.get("look_reference") or {}
        extra_min = max(0, int(payload.get("extra_minutes") or design_brief.get("extra_minutes") or 0))
        extra_cop = max(0, int(payload.get("extra_price_cop") or design_brief.get("extra_price_cop") or 0))

        services_by_id = {s["id"]: s for s in tenant["services"]}
        selected = [services_by_id[sid] for sid in service_ids if sid in services_by_id]
        if not selected:
            raise ValidationError(detail="Selecciona al menos un servicio válido.")

        total_work = sum(s["work_duration_min"] for s in selected) + extra_min
        cleanup_buf = max(s["cleanup_buffer_min"] for s in selected)

        if allow_owner_override:
            target_date = date.fromisoformat(target_date_iso)
            # Si había bloqueo administrativo de la dueña en esa franja, se libera explícitamente al confirmar acuerdo
            ov_map = tenant.setdefault("calendar_overrides", {})
            if target_date_iso in ov_map and isinstance(ov_map[target_date_iso], dict):
                ov = ov_map[target_date_iso]
                if "blocked_slots" in ov:
                    ov["blocked_slots"] = [b for b in ov["blocked_slots"] if b != start_time_str]
            st_h, st_m = map(int, start_time_str.split(":"))
            dt_start = datetime.combine(target_date, time(st_h, st_m), tzinfo=COLOMBIA_TZ)
            dt_end = dt_start + timedelta(minutes=total_work)
            dt_clean = dt_end + timedelta(minutes=cleanup_buf)
            picked_pro = next(
                (p for p in tenant["professionals"] if pro_id != "ANY" and p["id"] == pro_id),
                tenant["professionals"][0],
            )
            active_statuses = {
                AppointmentStatus.HOLD_PENDING_PAYMENT.value,
                AppointmentStatus.PENDING_TECH_VALIDATION.value,
                "PENDING_CLIENT_APPROVAL",
                AppointmentStatus.CONFIRMED.value,
                AppointmentStatus.CHECKED_IN.value,
                AppointmentStatus.IN_PROGRESS.value,
            }
            for existing in tenant.get("appointments", []):
                if (
                    existing.get("date") != target_date_iso
                    or existing.get("status") not in active_statuses
                    or existing.get("professional_id") != picked_pro["id"]
                ):
                    continue
                eh1, em1 = map(int, existing["start_time"].split(":"))
                eh2, em2 = map(int, (existing.get("cleanup_end_time") or existing["end_time"]).split(":"))
                ex_start = datetime.combine(target_date, time(eh1, em1), tzinfo=COLOMBIA_TZ)
                ex_end = datetime.combine(target_date, time(eh2, em2), tzinfo=COLOMBIA_TZ)
                if dt_start < ex_end and ex_start < dt_clean:
                    raise ConcurrencyConflictError(
                        detail=f"{picked_pro['display_name']} ya tiene la cita {existing['code']} ({existing['start_time']}–{existing['end_time']}) en ese horario.",
                    )
            matching_slot = {
                "start_time": start_time_str,
                "end_time": dt_end.strftime("%H:%M"),
                "cleanup_end_time": dt_clean.strftime("%H:%M"),
                "label_12h": dt_start.strftime("%I:%M %p").lstrip("0"),
                "professional_id": picked_pro["id"],
                "professional_name": picked_pro["display_name"],
            }
        else:
            avail = self.get_availability(
                slug, target_date_iso, service_ids, pro_id,
                extra_minutes=extra_min, extra_price_cop=extra_cop,
            )
            matching_slot = next((s for s in avail["slots"] if s["start_time"] == start_time_str), None)
            if not matching_slot:
                raise ConcurrencyConflictError(
                    detail=f"El horario {start_time_str} del {target_date_iso} ya no está disponible. Elige otra franja.",
                )

        total_int = sum(s["price_cop"] for s in selected) + extra_cop
        total_cop = MoneyCOP.from_amount(total_int)
        deposit_cop = DepositCalculator.calculate_deposit_amount(total_cop, total_work, 80)

        prefix = tenant.get("monogram", "BI")[:2].upper()
        code = f"{prefix}-{1001 + len(tenant['appointments'])}"
        payment_method = payload.get("payment_method", "EN_SEDE")

        initial_status = (
            AppointmentStatus.HOLD_PENDING_PAYMENT.value
            if deposit_cop.amount > 0 and payment_method != "EN_SEDE"
            else AppointmentStatus.CONFIRMED.value
        )
        if payload.get("needs_tech_validation"):
            initial_status = AppointmentStatus.PENDING_TECH_VALIDATION.value

        payment_checkout: Optional[Dict[str, Any]] = None
        amount_to_charge = deposit_cop if deposit_cop.amount > 0 else total_cop
        if payment_method == "BRE_B":
            merchant_key = f"@{tenant['slug']}"
            qr_payload = BreBQRGenerator.generate_qr_payload(
                merchant_key=merchant_key,
                reference=code,
                amount_cop=amount_to_charge,
                merchant_name=tenant["brand_name"][:20].upper(),
                city=(tenant.get("municipality") or "COLOMBIA").split(",")[0].upper(),
            )
            payment_checkout = {
                "method": "BRE_B",
                "amount_cop": int(amount_to_charge.amount),
                "qr_payload": qr_payload,
                "llave_breb": merchant_key,
            }
        elif payment_method == "WOMPI":
            adapter = WompiBYOAdapter(
                public_key=f"pub_test_{tenant['slug'].replace('-', '_')}",
                integrity_secret=f"sec_test_{tenant['slug'].replace('-', '_')}",
            )
            hold_exp = datetime.now(timezone.utc) + timedelta(minutes=30)
            session = adapter.create_checkout_session(
                reference=code,
                amount_cop=amount_to_charge,
                hold_expires_at=hold_exp,
                redirect_url=f"/s/{tenant['slug']}?booking={code}",
            )
            payment_checkout = {
                "method": "WOMPI",
                "amount_cop": int(amount_to_charge.amount),
                "redirect_url": session.redirect_url,
                "expiration_time_iso": session.expiration_time_iso,
            }

        if client_id := payload.get("client_id"):
            client_obj = tenant.get("clients", {}).get(client_id)
            if not client_obj:
                raise CrossTenantAccessError(resource_type="Clienta", resource_id=client_id)
        else:
            client_obj = self._find_client_by_phone(tenant, payload["client_phone"])

        record = {
            "id": str(uuid4()),
            "code": code,
            "date": target_date_iso,
            "start_time": matching_slot["start_time"],
            "end_time": matching_slot["end_time"],
            "cleanup_end_time": matching_slot["cleanup_end_time"],
            "professional_id": matching_slot["professional_id"],
            "professional_name": matching_slot["professional_name"],
            "client_id": client_obj["client_id"] if client_obj else None,
            "client_name": payload["client_name"].strip(),
            "client_phone": payload["client_phone"].strip(),
            "service_ids": [s["id"] for s in selected],
            "service_names": [s["name"] for s in selected],
            "vertical_code": selected[0]["vertical_code"],
            "total_cop": total_int,
            "deposit_required_cop": int(deposit_cop.amount),
            "paid_cop": int(deposit_cop.amount) if payment_method in ("BRE_B", "WOMPI") and deposit_cop.amount > 0 else 0,
            "payment_method": payment_method,
            "status": initial_status,
            "look_reference": payload.get("look_reference"),
            "design_brief": payload.get("design_brief") or payload.get("look_reference"),
            "proposed_adjustment": None,
            "messages": [
                {
                    "id": f"msg-{uuid4().hex[:8]}",
                    "sender_role": "SALON",
                    "sender_name": tenant["brand_name"],
                    "body": (
                        f"Recibimos tu cita {code} y tu diseño. Estamos validando los detalles para confirmarte por aquí mismo."
                        if initial_status == AppointmentStatus.PENDING_TECH_VALIDATION.value
                        else f"¡Tu cita {code} con {matching_slot['professional_name']} quedó confirmada! Todo seguimiento se hará desde tu app."
                    ),
                    "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
                }
            ],
            "notes": payload.get("notes", "").strip(),
            "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
            "payment_checkout": payment_checkout,
        }

        tenant["appointments"].append(record)
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=record["client_name"],
            actor_role="CLIENT",
            action="APPOINTMENT_CREATED",
            resource=f"tenant:{tenant['slug']}/apt:{code}",
            details={"date": target_date_iso, "time": start_time_str, "total_cop": total_int},
        )
        self._save()
        return record

    def analyze_tryon_photo(
        self,
        slug: str,
        vertical_code: str,
        image_base64: Optional[str],
        consent_biometric: bool,
        consent_ephemeral: bool,
        consent_zdr: bool,
    ) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        tid = UUID(tenant["tenant_id"])

        consent = ConsentRecord(
            tenant_id=tid,
            turnstile_token=f"tryon-{uuid4().hex[:12]}",
            biometric_tryon_consent=consent_biometric,
            ephemeral_storage_consent=consent_ephemeral,
            cloud_zdr_transfer_consent=consent_zdr,
        )
        zdr_headers = LiteLLMZeroDataRetentionRouter.prepare_inference_headers(consent)

        detected_rgb: Tuple[int, int, int] = (205, 162, 134)
        sanitized_b64: Optional[str] = None
        exif_stripped = False

        if image_base64:
            raw_b64 = image_base64.split(",")[-1]
            raw_bytes = base64.b64decode(raw_b64)
            sanitized = ImagePrivacySanitizer.ingest_and_sanitize(
                raw_bytes=raw_bytes,
                retention_tier=ImageRetentionTier.TRYON_EPHEMERAL,
            )
            exif_stripped = True
            sanitized_b64 = "data:image/jpeg;base64," + base64.b64encode(sanitized.clean_bytes).decode("ascii")

            if Image is not None:
                try:
                    with Image.open(io.BytesIO(sanitized.clean_bytes)) as img:
                        rgb_img = img.convert("RGB")
                        w, h = rgb_img.size
                        crop = rgb_img.crop((int(w * 0.25), int(h * 0.25), int(w * 0.75), int(h * 0.75))).resize((32, 32))
                        pixels = list(crop.getdata())
                        avg_r = int(sum(p[0] for p in pixels) / len(pixels))
                        avg_g = int(sum(p[1] for p in pixels) / len(pixels))
                        avg_b = int(sum(p[2] for p in pixels) / len(pixels))
                        detected_rgb = (avg_r, avg_g, avg_b)
                except Exception:
                    pass

        skin_lab = ColorimetryEngine.rgb_to_lab(*detected_rgb)
        if skin_lab.b >= 14:
            undertone = "CALIDO"
            undertone_label = "Subtono Cálido / Dorado"
        elif skin_lab.b <= 9:
            undertone = "FRIO"
            undertone_label = "Subtono Frío / Rosado"
        else:
            undertone = "NEUTRO"
            undertone_label = "Subtono Neutro Equilibrado"

        base_looks = LOOK_ALTERNATIVES_CATALOG.get(vertical_code.upper(), LOOK_ALTERNATIVES_CATALOG["NAIL_STUDIO"])
        enriched = []
        for look in base_looks:
            tr, tg, tb = ColorimetryEngine.hex_to_rgb(look["hex"])
            look_lab = ColorimetryEngine.rgb_to_lab(tr, tg, tb)
            contrast_delta = ColorimetryEngine.delta_e_00(skin_lab, look_lab)
            is_best_match = look["undertone"] in (undertone, "TODOS")
            match_score = min(99, int(86 + (8 if is_best_match else 0) + min(5, contrast_delta / 12.0)))
            enriched.append({
                **look,
                "lab": {"L": look_lab.L, "a": look_lab.a, "b": look_lab.b},
                "match_score": match_score,
                "is_recommended": is_best_match,
                "recommendation_reason": (
                    f"Armoniza muy bien con tu {undertone_label.lower()}"
                    if is_best_match
                    else "Contraste moderno y llamativo"
                ),
            })
        enriched.sort(key=lambda x: x["match_score"], reverse=True)

        tenant["consent_records"].append({
            "consent_id": str(consent.id),
            "vertical_code": vertical_code,
            "zdr": zdr_headers["X-Zero-Data-Retention"] == "true",
            "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
        })
        self.audit_ledger.append(
            tenant_id=tid,
            actor_id="client_tryon",
            actor_role="CLIENT",
            action="AI_TRYON_ANALYZED",
            resource=f"tenant:{tenant['slug']}/vertical:{vertical_code}",
            details={"exif_stripped": exif_stripped, "undertone": undertone, "ttl_min": 15},
        )
        self._save()

        return {
            "vertical_code": vertical_code,
            "exif_gps_stripped": exif_stripped,
            "retention_ttl_minutes": 15,
            "skin_analysis": {
                "rgb": list(detected_rgb),
                "lab": {"L": skin_lab.L, "a": skin_lab.a, "b": skin_lab.b},
                "undertone": undertone,
                "undertone_label": undertone_label,
            },
            "sanitized_preview_data_url": sanitized_b64,
            "alternatives": enriched,
        }

    def get_admin_dashboard(self, slug: str, include_all_tenants: bool = False) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        appointments = sorted(tenant["appointments"], key=lambda a: (a["date"], a["start_time"]))
        today_str = _today_bogota().isoformat()

        accrual_total = sum(
            a["total_cop"] for a in appointments
            if a["status"] in (
                AppointmentStatus.CONFIRMED.value,
                AppointmentStatus.CHECKED_IN.value,
                AppointmentStatus.IN_PROGRESS.value,
                AppointmentStatus.COMPLETED.value,
                AppointmentStatus.HOLD_PENDING_PAYMENT.value,
            )
        )
        completed_total = sum(
            a["total_cop"] for a in appointments
            if a["status"] == AppointmentStatus.COMPLETED.value
        )
        cash_collected = sum(a.get("paid_cop", 0) for a in appointments)
        iva_19 = round(completed_total - (completed_total / 1.19))

        contrast = hex_contrast_ratio(tenant["theme"]["primary_color"], tenant["theme"]["bg_color"])
        chain_valid = self.audit_ledger.verify_chain()
        audit_entries = [
            {
                "seq": e.sequence_number,
                "action": e.action,
                "actor": e.actor_id,
                "resource": e.resource,
                "timestamp": e.timestamp_utc,
                "hash_short": e.entry_hash[:16] + "...",
            }
            for e in self.audit_ledger._chain[-15:]
            if str(e.tenant_id) == tenant["tenant_id"]
        ]

        return {
            "tenant": self._public_tenant_view(tenant),
            "role_scope": "SUPERADMIN" if include_all_tenants else "OWNER",
            "all_tenants": self.list_tenants_summary() if include_all_tenants else [],
            "today": today_str,
            "share_info": {
                "path": f"/s/{tenant['slug']}",
                "lan_ip": detect_lan_ip(),
            },
            "wcag_contrast": {
                "ratio": contrast,
                "passes_aa": contrast >= 4.5,
            },
            "professionals": tenant["professionals"],
            "services": tenant["services"],
            "appointments": appointments,
            "upcoming_days": self._build_upcoming_days(14, tenant=tenant),
            "schedule_requests": list(reversed(tenant.get("schedule_requests", []))),
            "metrics": {
                "today_count": sum(1 for a in appointments if a["date"] == today_str and a["status"] != AppointmentStatus.CANCELLED.value),
                "pending_validations_count": sum(1 for a in appointments if a["status"] == AppointmentStatus.PENDING_TECH_VALIDATION.value),
                "open_schedule_requests_count": sum(1 for r in tenant.get("schedule_requests", []) if r.get("status") == "OPEN"),
                "total_appointments": len(appointments),
                "accrual_revenue_cop": accrual_total,
                "completed_revenue_cop": completed_total,
                "cash_collected_cop": cash_collected,
                "iva_19_cop": iva_19,
            },
            "arco_requests": tenant.get("arco_requests", []),
            "worm_audit": {
                "chain_valid": chain_valid,
                "total_blocks": self.audit_ledger.length,
                "entries": list(reversed(audit_entries)),
            },
        }

    def update_brand(self, slug: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        editable_top = [
            "brand_name", "slogan", "owner_name", "municipality",
            "address", "whatsapp_e164", "instagram_handle",
            "business_hours", "logo_data_url", "active_verticals",
        ]
        for field in editable_top:
            if field in payload and payload[field] is not None:
                tenant[field] = payload[field]

        if "brand_name" in payload and payload["brand_name"]:
            words = [w for w in str(payload["brand_name"]).split() if w]
            tenant["monogram"] = "".join(w[0].upper() for w in words[:2]) or "BI"

        if "theme" in payload and isinstance(payload["theme"], dict):
            for tk in ("primary_color", "accent_color", "bg_color", "font_style"):
                if tk in payload["theme"] and payload["theme"][tk]:
                    tenant["theme"][tk] = payload["theme"][tk]

        if "admin_pin" in payload and payload["admin_pin"]:
            tenant["admin_pin"] = str(payload["admin_pin"]).strip()

        # Sincronizar nombre del especialista principal si solo hay 1
        if "owner_name" in payload and payload["owner_name"] and len(tenant["professionals"]) == 1:
            tenant["professionals"][0]["display_name"] = payload["owner_name"].strip()

        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=tenant["owner_name"],
            actor_role="SALON_ADMIN",
            action="BRAND_CUSTOMIZED",
            resource=f"tenant:{tenant['slug']}",
            details={"brand_name": tenant["brand_name"], "municipality": tenant["municipality"]},
        )
        self._save()
        return self._public_tenant_view(tenant)

    def create_service(self, slug: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        vertical_code = payload["vertical_code"].upper()
        manifest = self.registry.get_or_raise(vertical_code)

        # Candado DLP Skin Studio (VETO-06 -> HTTP 422 si incluye términos médicos/invasivos)
        self.dlp_filter.enforce_service_payload(vertical_code, payload)

        # Candado Bioseguridad Res. 2827/2006 (OPS-MVP-07 -> HTTP 422 si buffer < mínimo)
        cleanup_min = int(payload.get("cleanup_buffer_min", manifest.min_cleanup_buffer_min))
        BiosafetyGate.enforce_cleanup_buffer(manifest, cleanup_min)

        resource_defaults = {
            "NAIL_STUDIO": "NAIL_DESK",
            "BROW_STUDIO": "LASH_BED",
            "LASH_STUDIO": "LASH_BED",
            "HAIR_STUDIO": "HAIR_STATION",
            "SKIN_STUDIO": "FACIAL_BED",
            "BARBER_CHAIR": "BARBER_CHAIR",
            "BARBER_STUDIO": "BARBER_CHAIR",
        }
        new_srv = {
            "id": f"srv-{uuid4().hex[:8]}",
            "vertical_code": vertical_code,
            "name": payload["name"].strip(),
            "description": payload.get("description", "").strip(),
            "price_cop": int(payload["price_cop"]),
            "work_duration_min": int(payload["work_duration_min"]),
            "cleanup_buffer_min": cleanup_min,
            "resource_type": resource_defaults.get(vertical_code, "NAIL_DESK"),
        }
        tenant["services"].append(new_srv)
        if vertical_code not in tenant["active_verticals"]:
            tenant["active_verticals"].append(vertical_code)

        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=tenant["owner_name"],
            actor_role="SALON_ADMIN",
            action="SERVICE_CREATED",
            resource=f"tenant:{tenant['slug']}/service:{new_srv['id']}",
            details={"vertical": vertical_code, "price_cop": new_srv["price_cop"]},
        )
        self._save()
        return new_srv

    def update_service(self, slug: str, service_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        srv = next((s for s in tenant["services"] if s["id"] == service_id), None)
        if not srv:
            raise ValidationError(detail="Servicio no encontrado.")
        vertical_code = srv["vertical_code"]
        manifest = self.registry.get_or_raise(vertical_code)

        merged = {
            **srv,
            "name": str(payload.get("name", srv["name"])).strip(),
            "description": str(payload.get("description", srv.get("description", ""))).strip(),
            "price_cop": int(payload.get("price_cop", srv["price_cop"])),
            "work_duration_min": int(payload.get("work_duration_min", srv["work_duration_min"])),
            "cleanup_buffer_min": int(payload.get("cleanup_buffer_min", srv["cleanup_buffer_min"])),
        }
        self.dlp_filter.enforce_service_payload(vertical_code, merged)
        BiosafetyGate.enforce_cleanup_buffer(manifest, merged["cleanup_buffer_min"])

        srv.update({
            "name": merged["name"],
            "description": merged["description"],
            "price_cop": merged["price_cop"],
            "work_duration_min": merged["work_duration_min"],
            "cleanup_buffer_min": merged["cleanup_buffer_min"],
        })
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=tenant["owner_name"],
            actor_role="SALON_ADMIN",
            action="SERVICE_UPDATED",
            resource=f"tenant:{tenant['slug']}/service:{srv['id']}",
            details={"price_cop": srv["price_cop"], "work_duration_min": srv["work_duration_min"]},
        )
        self._save()
        return srv

    def delete_service(self, slug: str, service_id: str) -> bool:
        tenant = self.get_tenant_or_404(slug)
        before = len(tenant["services"])
        tenant["services"] = [s for s in tenant["services"] if s["id"] != service_id]
        if len(tenant["services"]) == before:
            raise ValidationError(detail="Servicio no encontrado.")
        self._save()
        return True

    def get_owner_calendar(self, slug: str, target_date_iso: str) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        target_date = date.fromisoformat(target_date_iso)
        cfg = self._get_day_calendar_config(tenant, target_date)
        open_h, open_m = map(int, cfg["open_time"].split(":"))
        close_h, close_m = map(int, cfg["close_time"].split(":"))
        open_t = time(open_h, open_m)
        close_t = time(close_h, close_m)
        blocked_set = set(cfg["blocked_slots"])

        active_statuses = {
            AppointmentStatus.HOLD_PENDING_PAYMENT.value,
            AppointmentStatus.PENDING_TECH_VALIDATION.value,
            "PENDING_CLIENT_APPROVAL",
            AppointmentStatus.CONFIRMED.value,
            AppointmentStatus.CHECKED_IN.value,
            AppointmentStatus.IN_PROGRESS.value,
            AppointmentStatus.COMPLETED.value,
        }
        day_apts = [
            a for a in tenant.get("appointments", [])
            if a.get("date") == target_date_iso and a.get("status") in active_statuses
        ]

        # Rejilla completa cada 30 min entre 07:00 y 20:30 para edición visual de la dueña
        grid_start = min(time(8, 0), open_t)
        grid_end = max(time(19, 0), close_t)
        cur = datetime.combine(target_date, grid_start, tzinfo=COLOMBIA_TZ)
        end_bound = datetime.combine(target_date, grid_end, tzinfo=COLOMBIA_TZ)
        timeline: List[Dict[str, Any]] = []
        while cur < end_bound:
            hhmm = cur.strftime("%H:%M")
            cur_end = cur + timedelta(minutes=30)
            in_hours = open_t <= cur.time() < close_t
            is_lunch = time(12, 30) <= cur.time() < time(13, 30)
            booked_apt = None
            for apt in day_apts:
                sh, sm = map(int, apt["start_time"].split(":"))
                eh, em = map(int, (apt.get("cleanup_end_time") or apt["end_time"]).split(":"))
                a_start = datetime.combine(target_date, time(sh, sm), tzinfo=COLOMBIA_TZ)
                a_end = datetime.combine(target_date, time(eh, em), tzinfo=COLOMBIA_TZ)
                if cur < a_end and a_start < cur_end:
                    booked_apt = apt
                    break

            if not cfg["is_open"] or not in_hours:
                state = "CLOSED_HOURS"
            elif booked_apt:
                state = "BOOKED"
            elif is_lunch:
                state = "LUNCH"
            elif hhmm in blocked_set:
                state = "BLOCKED"
            else:
                state = "FREE"

            timeline.append({
                "time": hhmm,
                "label_12h": cur.strftime("%I:%M %p").lstrip("0"),
                "state": state,
                "appointment_code": booked_apt["code"] if booked_apt else None,
                "client_name": booked_apt["client_name"] if booked_apt else None,
                "service_summary": ", ".join(booked_apt.get("service_names", [])) if booked_apt else None,
            })
            cur = cur_end

        return {
            "date": target_date_iso,
            "is_holiday": ColombiaCalendarService.is_holiday(target_date),
            "is_open": cfg["is_open"],
            "open_time": cfg["open_time"],
            "close_time": cfg["close_time"],
            "blocked_slots": cfg["blocked_slots"],
            "note": cfg["note"],
            "slots": timeline,
            "schedule_requests": list(reversed(tenant.get("schedule_requests", []))),
        }

    def update_owner_calendar(self, slug: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        target_iso = str(payload["date"])
        target_date = date.fromisoformat(target_iso)
        prev = self._get_day_calendar_config(tenant, target_date)

        is_open = bool(payload["is_open"]) if "is_open" in payload and payload["is_open"] is not None else prev["is_open"]
        open_time = str(payload.get("open_time") or prev["open_time"])
        close_time = str(payload.get("close_time") or prev["close_time"])
        oh, om = map(int, open_time.split(":"))
        ch, cm = map(int, close_time.split(":"))
        if time(oh, om) >= time(ch, cm):
            raise ValidationError(detail="La hora de apertura debe ser menor que la de cierre.")

        blocked_raw = payload.get("blocked_slots")
        blocked_slots = (
            sorted({str(s) for s in blocked_raw if isinstance(s, str) and len(s) == 5})
            if blocked_raw is not None
            else prev["blocked_slots"]
        )
        note = str(payload.get("note")) if payload.get("note") is not None else prev["note"]

        tenant.setdefault("calendar_overrides", {})[target_iso] = {
            "is_open": is_open,
            "open_time": open_time,
            "close_time": close_time,
            "blocked_slots": blocked_slots,
            "note": note.strip(),
        }
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=tenant["owner_name"],
            actor_role="SALON_ADMIN",
            action="OWNER_CALENDAR_UPDATED",
            resource=f"tenant:{tenant['slug']}/cal:{target_iso}",
            details={"is_open": is_open, "blocked_slots_count": len(blocked_slots)},
        )
        self._save()
        return self.get_owner_calendar(slug, target_iso)

    def create_professional(self, slug: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        name = payload["display_name"].strip()
        if len(name) < 2:
            raise ValidationError(detail="Ingresa el nombre de la especialista.")
        pro = {
            "id": str(uuid4()),
            "display_name": name,
            "role": (payload.get("role") or "Especialista").strip(),
            "bio": (payload.get("bio") or "").strip(),
            "avatar_initials": "".join(w[0].upper() for w in name.split()[:2] if w) or "ES",
            "skills": payload.get("skills") or list(tenant["active_verticals"]),
            "alpha_p": float(payload.get("alpha_p", 1.0)),
            "shift_start": payload.get("shift_start") or "08:00",
            "shift_end": payload.get("shift_end") or "19:00",
        }
        tenant["professionals"].append(pro)
        self._save()
        return pro

    def apply_appointment_action(
        self,
        slug: str,
        appointment_id: str,
        action: str,
        extra_minutes: int = 0,
        extra_price_cop: int = 0,
        tech_note: str = "",
    ) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        apt = next((a for a in tenant["appointments"] if a["id"] == appointment_id), None)
        if not apt:
            raise ValidationError(detail="Cita no encontrada en la agenda del estudio.")

        if action == "check_in":
            apt["status"] = AppointmentStatus.CHECKED_IN.value
        elif action == "start":
            apt["status"] = AppointmentStatus.IN_PROGRESS.value
        elif action == "extend_15m":
            d = date.fromisoformat(apt["date"])
            eh, em = map(int, apt["end_time"].split(":"))
            ch, cm = map(int, apt["cleanup_end_time"].split(":"))
            apt["end_time"] = (datetime.combine(d, time(eh, em)) + timedelta(minutes=15)).strftime("%H:%M")
            apt["cleanup_end_time"] = (datetime.combine(d, time(ch, cm)) + timedelta(minutes=15)).strftime("%H:%M")
        elif action == "approve_tech":
            apt["status"] = AppointmentStatus.CONFIRMED.value
            apt.setdefault("messages", []).append({
                "id": f"msg-{uuid4().hex[:8]}",
                "sender_role": "SALON",
                "sender_name": tenant["brand_name"],
                "body": "¡Diseño aprobado tal como lo armaste! Tu cita está 100% confirmada.",
                "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
            })
        elif action == "approve_and_extend_15m":
            d = date.fromisoformat(apt["date"])
            eh, em = map(int, apt["end_time"].split(":"))
            ch, cm = map(int, apt["cleanup_end_time"].split(":"))
            apt["end_time"] = (datetime.combine(d, time(eh, em)) + timedelta(minutes=15)).strftime("%H:%M")
            apt["cleanup_end_time"] = (datetime.combine(d, time(ch, cm)) + timedelta(minutes=15)).strftime("%H:%M")
            apt["status"] = AppointmentStatus.CONFIRMED.value
            apt.setdefault("messages", []).append({
                "id": f"msg-{uuid4().hex[:8]}",
                "sender_role": "SALON",
                "sender_name": tenant["brand_name"],
                "body": "Aprobamos tu diseño y reservamos +15 min extra en tu cita para dejarlo perfecto.",
                "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
            })
        elif action == "propose_adjustment":
            adj_min = max(0, int(extra_minutes or 15))
            adj_cop = max(0, int(extra_price_cop or 0))
            clean_note = tech_note.strip()
            if apt.get("vertical_code") == "SKIN_STUDIO" and clean_note:
                self.dlp_filter.validate_or_raise(clean_note, field_name="tech_note")
            apt["proposed_adjustment"] = {
                "extra_minutes": adj_min,
                "extra_price_cop": adj_cop,
                "tech_note": clean_note or f"Tu diseño requiere +{adj_min} min adicionales de detalle.",
                "proposed_at": datetime.now(COLOMBIA_TZ).isoformat(),
            }
            apt["status"] = "PENDING_CLIENT_APPROVAL"
            apt.setdefault("messages", []).append({
                "id": f"msg-{uuid4().hex[:8]}",
                "sender_role": "SALON",
                "sender_name": tenant["brand_name"],
                "body": f"Propuesta técnica: +{adj_min} min" + (f" (+$ {adj_cop:,} COP)" if adj_cop else "") + f". {apt['proposed_adjustment']['tech_note']}",
                "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
            })
        elif action == "complete":
            apt["status"] = AppointmentStatus.COMPLETED.value
            apt["paid_cop"] = apt["total_cop"]
        elif action == "cancel":
            apt["status"] = AppointmentStatus.CANCELLED.value
            apt["retracto_ley_1480_aplica"] = DepositCalculator.is_eligible_for_retracto(
                payment_date=date.fromisoformat(apt["date"]),
                cancellation_date=_today_bogota(),
            )
        else:
            raise ValidationError(detail=f"Acción no soportada: {action}")

        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=tenant["owner_name"],
            actor_role="SALON_ADMIN",
            action=f"APPOINTMENT_{action.upper()}",
            resource=f"tenant:{tenant['slug']}/apt:{apt['code']}",
            details={"new_status": apt["status"], "end_time": apt["end_time"]},
        )
        self._save()
        return apt

    def verify_admin_pin(self, slug: str, pin: str) -> bool:
        tenant = self.get_tenant_or_404(slug)
        return hmac.compare_digest(pin.strip(), str(tenant.get("admin_pin", "1234")))

    def _auth_hmac_secret(self) -> bytes:
        return os.environ.get("BEAUTY_AUTH_SECRET", "bi-pilot-local-hmac-secret-v32").encode("utf-8")

    def _sign_role_token(self, role: str, scope_slug: str) -> str:
        ts = int(datetime.now(timezone.utc).timestamp())
        payload = f"{role}|{scope_slug}|{ts}"
        sig = hmac.new(self._auth_hmac_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()
        return base64.urlsafe_b64encode(f"{payload}|{sig}".encode("utf-8")).decode("ascii")

    def _parse_role_token(self, token: Optional[str]) -> Optional[Tuple[str, str]]:
        if not token:
            return None
        try:
            raw = base64.urlsafe_b64decode(token.strip().encode("ascii")).decode("utf-8")
            role, scope_slug, ts_str, sig = raw.split("|", 3)
            payload = f"{role}|{scope_slug}|{ts_str}"
            expected = hmac.new(self._auth_hmac_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig, expected):
                return None
            # Token válido 7 días
            if abs(int(datetime.now(timezone.utc).timestamp()) - int(ts_str)) > 7 * 86400:
                return None
            return role, scope_slug
        except Exception:
            return None

    def issue_owner_token(self, slug: str, pin: str) -> Optional[str]:
        if not self.verify_admin_pin(slug, pin):
            return None
        return self._sign_role_token("OWNER", slug.strip().lower())

    def issue_superadmin_token(self, key: str) -> Optional[str]:
        expected = os.environ.get("BEAUTY_SUPERADMIN_PIN", "ADAMO-2026").strip()
        if not hmac.compare_digest((key or "").strip(), expected):
            return None
        return self._sign_role_token("SUPERADMIN", "*")

    def resolve_admin_role(
        self,
        target_slug: Optional[str],
        admin_token: Optional[str] = None,
        superadmin_token: Optional[str] = None,
    ) -> Optional[str]:
        sup = self._parse_role_token(superadmin_token)
        if sup and sup[0] == "SUPERADMIN":
            return "SUPERADMIN"
        adm = self._parse_role_token(admin_token)
        if adm and adm[0] == "SUPERADMIN":
            return "SUPERADMIN"
        if target_slug is not None and adm and adm[0] == "OWNER":
            norm_target = target_slug.strip().lower()
            if adm[1] != norm_target:
                raise CrossTenantAccessError(resource_type="Panel Administración", resource_id=target_slug)
            return "OWNER"
        return None

    # =========================================================================
    # PORTAL DE CLIENTAS IN-APP (REGISTRO PREVIO, SESIÓN, MIS CITAS Y CHAT)
    # =========================================================================

    @staticmethod
    def _normalize_phone(phone: str) -> str:
        digits = re.sub(r"\D", "", phone or "")
        if len(digits) > 10 and digits.startswith("57"):
            digits = digits[2:]
        return digits

    @staticmethod
    def _hash_pin(tenant_id: str, pin: str) -> str:
        return hashlib.sha256(f"{tenant_id}:{pin.strip()}".encode("utf-8")).hexdigest()

    def _find_client_by_phone(self, tenant: Dict[str, Any], phone: str) -> Optional[Dict[str, Any]]:
        norm = self._normalize_phone(phone)
        if not norm:
            return None
        for c in tenant.get("clients", {}).values():
            if self._normalize_phone(c.get("phone_e164", "")) == norm:
                return c
        return None

    def _public_client_view(self, client: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "client_id": client["client_id"],
            "full_name": client["full_name"],
            "phone_e164": client["phone_e164"],
            "email": client.get("email", ""),
            "style_preferences": client.get("style_preferences", ""),
            "accept_ley1581": client.get("accept_ley1581", True),
            "marketing_opt_in": client.get("marketing_opt_in", False),
            "anonymized": client.get("anonymized", False),
            "created_at": client["created_at"],
        }

    def _require_client_session(self, slug: str, token: Optional[str]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        tenant = self.get_tenant_or_404(slug)
        if not token:
            raise CrossTenantAccessError(resource_type="Sesión Clienta", resource_id="missing")
        client_id = tenant.get("client_sessions", {}).get(token.strip())
        if not client_id:
            raise CrossTenantAccessError(resource_type="Sesión Clienta", resource_id="invalid")
        client = tenant.get("clients", {}).get(client_id)
        if not client:
            raise CrossTenantAccessError(resource_type="Clienta", resource_id=client_id)
        return tenant, client

    def _require_client_appointment(
        self, tenant: Dict[str, Any], client: Dict[str, Any], appointment_id: str
    ) -> Dict[str, Any]:
        apt = next((a for a in tenant.get("appointments", []) if a["id"] == appointment_id), None)
        if not apt:
            raise CrossTenantAccessError(resource_type="Cita", resource_id=appointment_id)
        norm_client = self._normalize_phone(client.get("phone_e164", ""))
        norm_apt = self._normalize_phone(apt.get("client_phone", ""))
        owns = (apt.get("client_id") == client["client_id"]) or (norm_client and norm_client == norm_apt)
        if not owns:
            raise CrossTenantAccessError(resource_type="Cita", resource_id=appointment_id)
        return apt

    def register_client(self, slug: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        if not payload.get("accept_ley1581"):
            raise ValidationError(
                detail="Debes aceptar el tratamiento de datos personales (Ley 1581 de 2012) para registrarte.",
            )
        full_name = (payload.get("full_name") or "").strip()
        phone_raw = (payload.get("phone_e164") or "").strip()
        norm_phone = self._normalize_phone(phone_raw)
        pin = (payload.get("client_pin") or "").strip()
        prefs = (payload.get("style_preferences") or "").strip()

        if len(full_name) < 2:
            raise ValidationError(detail="Ingresa tu nombre completo.")
        if len(norm_phone) < 7:
            raise ValidationError(detail="Ingresa un número celular válido.")
        if not re.fullmatch(r"\d{4,6}", pin):
            raise ValidationError(detail="El PIN de acceso debe tener entre 4 y 6 dígitos numéricos.")
        if prefs:
            self.dlp_filter.validate_or_raise(prefs, field_name="style_preferences")

        clients = tenant.setdefault("clients", {})
        sessions = tenant.setdefault("client_sessions", {})
        existing = self._find_client_by_phone(tenant, phone_raw)
        pin_hash = self._hash_pin(tenant["tenant_id"], pin)

        if existing:
            if existing.get("pin_hash") and not hmac.compare_digest(existing["pin_hash"], pin_hash):
                raise ValidationError(
                    detail="Este número ya tiene un PIN registrado. Usa 'Ya tengo cuenta' o verifica tu PIN.",
                )
            client_obj = existing
            client_obj["full_name"] = full_name
            client_obj["email"] = (payload.get("email") or existing.get("email") or "").strip()
            client_obj["style_preferences"] = prefs or existing.get("style_preferences", "")
            client_obj["marketing_opt_in"] = bool(payload.get("marketing_opt_in", False))
            client_obj["pin_hash"] = pin_hash
        else:
            client_id = str(uuid4())
            client_obj = {
                "client_id": client_id,
                "full_name": full_name,
                "phone_e164": phone_raw,
                "email": (payload.get("email") or "").strip(),
                "style_preferences": prefs,
                "accept_ley1581": True,
                "marketing_opt_in": bool(payload.get("marketing_opt_in", False)),
                "pin_hash": pin_hash,
                "anonymized": False,
                "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
            }
            clients[client_id] = client_obj

        # Enlazar citas previas con el mismo celular
        for apt in tenant.get("appointments", []):
            if not apt.get("client_id") and self._normalize_phone(apt.get("client_phone", "")) == norm_phone:
                apt["client_id"] = client_obj["client_id"]

        token = secrets.token_urlsafe(24)
        sessions[token] = client_obj["client_id"]

        tenant.setdefault("consent_records", []).append({
            "consent_id": str(uuid4()),
            "client_id": client_obj["client_id"],
            "type": "CLIENT_LEY_1581_REGISTRATION",
            "accept_ley1581": True,
            "marketing_opt_in": client_obj["marketing_opt_in"],
            "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
        })
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=client_obj["client_id"],
            actor_role="CLIENT",
            action="CLIENT_REGISTERED",
            resource=f"tenant:{tenant['slug']}/client:{client_obj['client_id']}",
            details={"marketing_opt_in": client_obj["marketing_opt_in"]},
        )
        self._save()
        return {"client_session_token": token, "client": self._public_client_view(client_obj)}

    def login_client(self, slug: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        phone_raw = (payload.get("phone_e164") or "").strip()
        pin = (payload.get("client_pin") or "").strip()
        apt_code = (payload.get("appointment_code") or "").strip().upper()

        client_obj = self._find_client_by_phone(tenant, phone_raw)
        if not client_obj:
            raise CrossTenantAccessError(resource_type="Clienta", resource_id="not_found")

        pin_ok = bool(pin) and hmac.compare_digest(
            client_obj.get("pin_hash", ""),
            self._hash_pin(tenant["tenant_id"], pin),
        )
        code_ok = False
        if apt_code:
            norm_phone = self._normalize_phone(phone_raw)
            code_ok = any(
                a.get("code", "").upper() == apt_code
                and self._normalize_phone(a.get("client_phone", "")) == norm_phone
                for a in tenant.get("appointments", [])
            )

        if not (pin_ok or code_ok):
            raise CrossTenantAccessError(resource_type="Sesión Clienta", resource_id="invalid_credentials")

        token = secrets.token_urlsafe(24)
        tenant.setdefault("client_sessions", {})[token] = client_obj["client_id"]
        self._save()
        return {"client_session_token": token, "client": self._public_client_view(client_obj)}

    def get_client_profile(self, slug: str, token: Optional[str]) -> Dict[str, Any]:
        tenant, client = self._require_client_session(slug, token)
        arco = [
            r for r in tenant.get("arco_requests", [])
            if r.get("client_id") == client["client_id"]
        ]
        return {"client": self._public_client_view(client), "arco_requests": arco}

    def get_client_appointments(self, slug: str, token: Optional[str]) -> List[Dict[str, Any]]:
        tenant, client = self._require_client_session(slug, token)
        norm_phone = self._normalize_phone(client.get("phone_e164", ""))
        items = [
            a for a in tenant.get("appointments", [])
            if a.get("client_id") == client["client_id"]
            or (norm_phone and self._normalize_phone(a.get("client_phone", "")) == norm_phone)
        ]
        return sorted(items, key=lambda a: (a["date"], a["start_time"]), reverse=True)

    def client_design_decision(
        self, slug: str, token: Optional[str], appointment_id: str, decision: str, comment: str = ""
    ) -> Dict[str, Any]:
        tenant, client = self._require_client_session(slug, token)
        apt = self._require_client_appointment(tenant, client, appointment_id)
        clean_comment = comment.strip()
        if apt.get("vertical_code") == "SKIN_STUDIO" and clean_comment:
            self.dlp_filter.validate_or_raise(clean_comment, field_name="comment")

        adj = apt.get("proposed_adjustment")
        if decision == "APPROVE_ADJUSTMENT":
            if adj:
                d = date.fromisoformat(apt["date"])
                extra_m = int(adj.get("extra_minutes", 0))
                extra_p = int(adj.get("extra_price_cop", 0))
                if extra_m > 0:
                    eh, em = map(int, apt["end_time"].split(":"))
                    ch, cm = map(int, apt["cleanup_end_time"].split(":"))
                    apt["end_time"] = (datetime.combine(d, time(eh, em)) + timedelta(minutes=extra_m)).strftime("%H:%M")
                    apt["cleanup_end_time"] = (datetime.combine(d, time(ch, cm)) + timedelta(minutes=extra_m)).strftime("%H:%M")
                apt["total_cop"] = int(apt["total_cop"]) + extra_p
                apt["proposed_adjustment"] = {**adj, "resolved": "APPROVED"}
            apt["status"] = AppointmentStatus.CONFIRMED.value
            body = clean_comment or "Acepté el ajuste propuesto. ¡Nos vemos en la cita!"
        elif decision == "REJECT_AND_CANCEL":
            apt["status"] = AppointmentStatus.CANCELLED.value
            if adj:
                apt["proposed_adjustment"] = {**adj, "resolved": "REJECTED"}
            apt["retracto_ley_1480_aplica"] = DepositCalculator.is_eligible_for_retracto(
                payment_date=date.fromisoformat(apt["date"]),
                cancellation_date=_today_bogota(),
            )
            body = clean_comment or "No puedo tomar el ajuste propuesto, cancelo esta cita."
        else:
            raise ValidationError(detail="Decisión no soportada.")

        apt.setdefault("messages", []).append({
            "id": f"msg-{uuid4().hex[:8]}",
            "sender_role": "CLIENT",
            "sender_name": client["full_name"],
            "body": body,
            "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
        })
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=client["client_id"],
            actor_role="CLIENT",
            action=f"CLIENT_DESIGN_{decision}",
            resource=f"tenant:{tenant['slug']}/apt:{apt['code']}",
            details={"status": apt["status"]},
        )
        self._save()
        return apt

    def client_reschedule_appointment(
        self,
        slug: str,
        token: Optional[str],
        appointment_id: str,
        new_date: str,
        new_start_time: str,
        professional_id: Optional[str] = "ANY",
    ) -> Dict[str, Any]:
        tenant, client = self._require_client_session(slug, token)
        apt = self._require_client_appointment(tenant, client, appointment_id)
        if apt["status"] in (AppointmentStatus.COMPLETED.value, AppointmentStatus.CANCELLED.value):
            raise ValidationError(detail="No es posible reprogramar una cita completada o cancelada.")

        prev_status = apt["status"]
        # Liberar temporalmente el bloqueo actual para validar disponibilidad exacta
        apt["status"] = AppointmentStatus.CANCELLED.value
        try:
            brief = apt.get("design_brief") or {}
            extra_min = max(0, int(brief.get("extra_minutes") or 0))
            avail = self.get_availability(
                slug, new_date, apt["service_ids"], professional_id, extra_minutes=extra_min
            )
            slot = next((s for s in avail["slots"] if s["start_time"] == new_start_time), None)
            if not slot:
                raise ConcurrencyConflictError(
                    detail=f"El horario {new_start_time} del {new_date} no está disponible."
                )
            apt["date"] = new_date
            apt["start_time"] = slot["start_time"]
            apt["end_time"] = slot["end_time"]
            apt["cleanup_end_time"] = slot["cleanup_end_time"]
            apt["professional_id"] = slot["professional_id"]
            apt["professional_name"] = slot["professional_name"]
            apt["status"] = prev_status
        except Exception:
            apt["status"] = prev_status
            raise

        apt.setdefault("messages", []).append({
            "id": f"msg-{uuid4().hex[:8]}",
            "sender_role": "CLIENT",
            "sender_name": client["full_name"],
            "body": f"Reprogramé mi cita para el {new_date} a las {slot['label_12h']} con {slot['professional_name']}.",
            "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
        })
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=client["client_id"],
            actor_role="CLIENT",
            action="CLIENT_APPOINTMENT_RESCHEDULED",
            resource=f"tenant:{tenant['slug']}/apt:{apt['code']}",
            details={"date": new_date, "start_time": new_start_time},
        )
        self._save()
        return apt

    def get_appointment_messages(self, slug: str, token: Optional[str], appointment_id: str) -> List[Dict[str, Any]]:
        tenant, client = self._require_client_session(slug, token)
        apt = self._require_client_appointment(tenant, client, appointment_id)
        return apt.get("messages", [])

    def post_appointment_message(
        self, slug: str, appointment_id: str, sender_role: str, body: str, token: Optional[str] = None
    ) -> Dict[str, Any]:
        clean_body = (body or "").strip()
        if not clean_body:
            raise ValidationError(detail="El mensaje no puede estar vacío.")

        if sender_role == "CLIENT":
            tenant, client = self._require_client_session(slug, token)
            apt = self._require_client_appointment(tenant, client, appointment_id)
            sender_name = client["full_name"]
            actor_id = client["client_id"]
        else:
            tenant = self.get_tenant_or_404(slug)
            apt = next((a for a in tenant.get("appointments", []) if a["id"] == appointment_id), None)
            if not apt:
                raise CrossTenantAccessError(resource_type="Cita", resource_id=appointment_id)
            sender_name = tenant["brand_name"]
            actor_id = tenant["owner_name"]

        if apt.get("vertical_code") == "SKIN_STUDIO":
            self.dlp_filter.validate_or_raise(clean_body, field_name="body")

        msg = {
            "id": f"msg-{uuid4().hex[:8]}",
            "sender_role": sender_role,
            "sender_name": sender_name,
            "body": clean_body,
            "created_at": datetime.now(COLOMBIA_TZ).isoformat(),
        }
        apt.setdefault("messages", []).append(msg)
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=actor_id,
            actor_role=sender_role,
            action="IN_APP_MESSAGE_SENT",
            resource=f"tenant:{tenant['slug']}/apt:{apt['code']}",
            details={"sender_role": sender_role},
        )
        self._save()
        return msg

    def create_client_schedule_request(
        self, slug: str, token: Optional[str], payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        tenant, client = self._require_client_session(slug, token)
        service_ids = payload.get("service_ids") or []
        services_by_id = {s["id"]: s for s in tenant["services"]}
        selected = [services_by_id[sid] for sid in service_ids if sid in services_by_id]
        if not selected:
            raise ValidationError(detail="Selecciona al menos un servicio válido para solicitar un acuerdo.")

        clean_msg = (payload.get("message") or "").strip()
        if not clean_msg:
            raise ValidationError(detail="Cuéntale a la dueña qué horario te sirve.")

        vertical_code = selected[0]["vertical_code"]
        if vertical_code == "SKIN_STUDIO":
            self.dlp_filter.validate_or_raise(clean_msg, field_name="message")

        extra_min = max(0, int(payload.get("extra_minutes") or 0))
        extra_cop = max(0, int(payload.get("extra_price_cop") or 0))
        total_work = sum(s["work_duration_min"] for s in selected) + extra_min
        total_int = sum(s["price_cop"] for s in selected) + extra_cop

        pro_id = payload.get("professional_id") or "ANY"
        pro_obj = next(
            (p for p in tenant["professionals"] if pro_id != "ANY" and p["id"] == pro_id),
            tenant["professionals"][0],
        )
        now_iso = _now_bogota().isoformat()
        reqs = tenant.setdefault("schedule_requests", [])
        item = {
            "id": f"sreq-{uuid4().hex[:8]}",
            "code": f"AC-{101 + len(reqs)}",
            "status": "OPEN",
            "client_id": client["client_id"],
            "client_name": client["full_name"],
            "client_phone": client["phone_e164"],
            "requested_date": str(payload.get("requested_date") or _today_bogota().isoformat()),
            "preferred_time_hint": str(payload.get("preferred_time_hint") or "").strip(),
            "service_ids": [s["id"] for s in selected],
            "service_names": [s["name"] for s in selected],
            "vertical_code": vertical_code,
            "total_work_min": total_work,
            "extra_minutes": extra_min,
            "extra_price_cop": extra_cop,
            "total_price_cop": total_int,
            "professional_id": pro_obj["id"],
            "professional_name": pro_obj["display_name"],
            "design_brief": payload.get("design_brief"),
            "appointment_id": None,
            "appointment_code": None,
            "messages": [
                {
                    "id": f"msg-{uuid4().hex[:8]}",
                    "sender_role": "CLIENT",
                    "sender_name": client["full_name"],
                    "body": clean_msg,
                    "created_at": now_iso,
                }
            ],
            "created_at": now_iso,
            "updated_at": now_iso,
        }
        reqs.append(item)
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=client["client_id"],
            actor_role="CLIENT",
            action="SCHEDULE_AGREEMENT_OPENED",
            resource=f"tenant:{tenant['slug']}/sreq:{item['code']}",
            details={"requested_date": item["requested_date"]},
        )
        self._save()
        return item

    def get_client_schedule_requests(self, slug: str, token: Optional[str]) -> List[Dict[str, Any]]:
        tenant, client = self._require_client_session(slug, token)
        items = [
            r for r in tenant.get("schedule_requests", [])
            if r.get("client_id") == client["client_id"]
        ]
        return list(reversed(items))

    def post_schedule_request_message(
        self, slug: str, req_id: str, sender_role: str, body: str, token: Optional[str] = None
    ) -> Dict[str, Any]:
        clean_body = (body or "").strip()
        if not clean_body:
            raise ValidationError(detail="El mensaje no puede estar vacío.")

        if sender_role == "CLIENT":
            tenant, client = self._require_client_session(slug, token)
            req = next(
                (r for r in tenant.get("schedule_requests", []) if r["id"] == req_id and r.get("client_id") == client["client_id"]),
                None,
            )
            if not req:
                raise CrossTenantAccessError(resource_type="Acuerdo Horario", resource_id=req_id)
            sender_name = client["full_name"]
            actor_id = client["client_id"]
        else:
            tenant = self.get_tenant_or_404(slug)
            req = next((r for r in tenant.get("schedule_requests", []) if r["id"] == req_id), None)
            if not req:
                raise CrossTenantAccessError(resource_type="Acuerdo Horario", resource_id=req_id)
            sender_name = tenant["brand_name"]
            actor_id = tenant["owner_name"]

        if req.get("vertical_code") == "SKIN_STUDIO":
            self.dlp_filter.validate_or_raise(clean_body, field_name="body")

        now_iso = _now_bogota().isoformat()
        msg = {
            "id": f"msg-{uuid4().hex[:8]}",
            "sender_role": sender_role,
            "sender_name": sender_name,
            "body": clean_body,
            "created_at": now_iso,
        }
        req.setdefault("messages", []).append(msg)
        req["updated_at"] = now_iso
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=actor_id,
            actor_role=sender_role,
            action="SCHEDULE_AGREEMENT_MESSAGE",
            resource=f"tenant:{tenant['slug']}/sreq:{req['code']}",
            details={"sender_role": sender_role},
        )
        self._save()
        return msg

    def confirm_schedule_request_as_appointment(
        self, slug: str, req_id: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        req = next((r for r in tenant.get("schedule_requests", []) if r["id"] == req_id), None)
        if not req:
            raise CrossTenantAccessError(resource_type="Acuerdo Horario", resource_id=req_id)
        if req.get("status") == "CONFIRMED" and req.get("appointment_id"):
            raise ValidationError(detail="Este acuerdo ya tiene una cita confirmada.")

        agreed_date = str(payload["date"])
        agreed_time = str(payload["start_time"])
        pro_id = str(payload.get("professional_id") or req.get("professional_id") or "ANY")
        owner_note = str(payload.get("owner_note") or "").strip()

        apt = self.create_appointment(
            slug,
            {
                "date": agreed_date,
                "start_time": agreed_time,
                "service_ids": req["service_ids"],
                "professional_id": pro_id,
                "client_id": req["client_id"],
                "client_name": req["client_name"],
                "client_phone": req["client_phone"],
                "payment_method": "EN_SEDE",
                "design_brief": req.get("design_brief"),
                "extra_minutes": req.get("extra_minutes", 0),
                "extra_price_cop": req.get("extra_price_cop", 0),
                "needs_tech_validation": False,
                "notes": owner_note or f"Acuerdo de horario {req['code']} confirmado en la app.",
            },
            allow_owner_override=True,
        )

        now_iso = _now_bogota().isoformat()
        confirm_msg = {
            "id": f"msg-{uuid4().hex[:8]}",
            "sender_role": "SALON",
            "sender_name": tenant["brand_name"],
            "body": (
                f"¡Acuerdo confirmado! Agendamos tu cita {apt['code']} para el {agreed_date} a las {agreed_time}."
                + (f" Nota: {owner_note}" if owner_note else "")
            ),
            "created_at": now_iso,
        }
        req["status"] = "CONFIRMED"
        req["appointment_id"] = apt["id"]
        req["appointment_code"] = apt["code"]
        req["updated_at"] = now_iso
        req.setdefault("messages", []).append(confirm_msg)
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=tenant["owner_name"],
            actor_role="SALON_ADMIN",
            action="SCHEDULE_AGREEMENT_CONFIRMED",
            resource=f"tenant:{tenant['slug']}/sreq:{req['code']}",
            details={"appointment_code": apt["code"], "date": agreed_date, "start_time": agreed_time},
        )
        self._save()
        return {"schedule_request": req, "appointment": apt}

    def file_client_arco(
        self, slug: str, token: Optional[str], request_type: str, reason: str = ""
    ) -> Dict[str, Any]:
        tenant, client = self._require_client_session(slug, token)
        req_enum = ArcoRequestType[request_type]
        req = ArcoRequest.create(
            tenant_id=UUID(tenant["tenant_id"]),
            client_id=UUID(client["client_id"]),
            request_type=req_enum,
            filing_date=_today_bogota(),
        )
        item = {
            "request_id": str(req.request_id),
            "client_id": client["client_id"],
            "client_name": client["full_name"],
            "request_type": req.request_type.value,
            "reason": reason.strip(),
            "filing_date": req.filing_date.isoformat(),
            "due_date": req.due_date.isoformat(),
            "status": req.status.value,
        }
        tenant.setdefault("arco_requests", []).append(item)

        if req_enum in (ArcoRequestType.SUPRESION, ArcoRequestType.REVOCATORIA_CONSENTIMIENTO):
            client["anonymized"] = True
            client["full_name"] = "Clienta Anonimizada (Ley 1581)"
            client["email"] = ""
            client["style_preferences"] = ""
            for apt in tenant.get("appointments", []):
                if apt.get("client_id") == client["client_id"]:
                    apt["client_name"] = "Clienta Anonimizada"
                    apt["client_phone"] = "0000000000"

        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=client["client_id"],
            actor_role="CLIENT",
            action="CLIENT_ARCO_FILED",
            resource=f"tenant:{tenant['slug']}/arco:{req.request_id}",
            details={"type": req.request_type.value, "due_date": req.due_date.isoformat()},
        )
        self._save()
        return item

    def create_arco_request(self, slug: str, client_name: str, request_type: str) -> Dict[str, Any]:
        tenant = self.get_tenant_or_404(slug)
        req_enum = ArcoRequestType[request_type]
        req = ArcoRequest.create(
            tenant_id=UUID(tenant["tenant_id"]),
            client_id=uuid4(),
            request_type=req_enum,
            filing_date=_today_bogota(),
        )
        item = {
            "request_id": str(req.request_id),
            "client_name": client_name,
            "request_type": req.request_type.value,
            "filing_date": req.filing_date.isoformat(),
            "due_date": req.due_date.isoformat(),
            "status": req.status.value,
        }
        tenant.setdefault("arco_requests", []).append(item)
        self.audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=client_name,
            actor_role="CLIENT",
            action="ARCO_REQUEST_FILED",
            resource=f"tenant:{tenant['slug']}/arco:{req.request_id}",
            details={"type": req.request_type.value, "due_date": req.due_date.isoformat()},
        )
        self._save()
        return item


_singleton_store: Optional[MultiTenantStudioStore] = None


def get_saas_store() -> MultiTenantStudioStore:
    global _singleton_store
    if _singleton_store is None:
        _singleton_store = MultiTenantStudioStore()
    return _singleton_store
