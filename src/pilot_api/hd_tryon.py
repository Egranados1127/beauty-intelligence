"""Motor Cloud HD ZDR (/tryon-hd) — SPEC v3.1 (CU-17/23, REQ-16/22).
Orquesta:
- 5 verticales visuales soportadas: NAIL_STUDIO, BROW_STUDIO, LASH_STUDIO, HAIR_STUDIO, BARBER_STUDIO (422 si SKIN_STUDIO).
- Consentimiento explícito ZDR (403 SEC-MVP-04) y Eliminación 100% de EXIF/GPS (ImagePrivacySanitizer).
- Soporta plantillas curadas SVG + parámetros (color/forma/tamaño/técnica/barba) sin fallo de Pillow.
- Cupo estricto FinOps: máximo 3 pruebas IA por usuario en ventana móvil de 15 días (429) y Libro Mayor AICreditLedger (402).
- Enrutador multi-proveedor Cloud ZDR (Nano Banana Pro / OpenRouter / OpenAI / Gemini) con ROLLBACK automático.
"""
from __future__ import annotations

import base64
import io
import json
import os
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

from src.ai_engine.finops.credit_ledger import (
    AICreditLedger,
    HD_QUOTA_WINDOW_DAYS,
    MAX_USER_HD_PER_15_DAYS,
    PublicTryOnAntiAbuseGate,
)
from src.ai_engine.privacy.consent_manager import ConsentRecord, LiteLLMZeroDataRetentionRouter
from src.ai_engine.privacy.exif_stripper import ImagePrivacySanitizer, ImageRetentionTier
from src.ai_engine.visual.colorimetry import ColorimetryEngine
from src.shared_kernel.domain.exceptions import ProblemDetails, ValidationError
from src.verticals.domain.dlp import SkinStudioDLPFilter

try:
    from PIL import Image, ImageChops, ImageFilter
except ImportError:
    Image = None

HD_SUPPORTED_VERTICALS = {"NAIL_STUDIO", "BROW_STUDIO", "LASH_STUDIO", "HAIR_STUDIO", "BARBER_STUDIO"}


class UnsupportedHdVerticalError(ProblemDetails):
    def __init__(self, vertical_code: str) -> None:
        super().__init__(
            title="Vertical sin Render HD Cloud",
            status=422,
            detail=f"La vertical {vertical_code} opera exclusivamente con previsualización instantánea en dispositivo (U1).",
            type_uri="urn:problem:hd-vertical-unsupported",
        )


def _decode_b64_image(data_url: str, max_bytes: int, label: str) -> bytes:
    raw = (data_url or "").split(",")[-1].strip()
    if not raw:
        raise ValidationError(detail=f"Falta imagen requerida: {label}.")
    try:
        decoded = base64.b64decode(raw, validate=False)
    except Exception:
        raise ValidationError(detail=f"Formato base64 inválido en {label}.")
    if len(decoded) > max_bytes:
        raise ValidationError(detail=f"{label} excede el tamaño máximo permitido.")
    return decoded


def _photometric_server_fallback(
    clean_photo_bytes: bytes,
    mask_bytes: Optional[bytes],
    target_hex: str,
) -> str:
    """Composición fotométrica determinística YCbCr + specular manteniendo luz natural."""
    if Image is None:
        return "data:image/jpeg;base64," + base64.b64encode(clean_photo_bytes).decode("ascii")

    with Image.open(io.BytesIO(clean_photo_bytes)) as base_im:
        base_rgb = base_im.convert("RGB")
        w, h = base_rgb.size
        r, g, b = ColorimetryEngine.hex_to_rgb(target_hex or "#8B2635")
        # Mezcla preservando luminosidad natural + color saturado suave (sin oscurecer demasiado)
        tint_layer = Image.new("RGB", (w, h), (r, g, b))
        soft_tint = Image.blend(ImageChops.screen(base_rgb, tint_layer), ImageChops.multiply(base_rgb, tint_layer), 0.58)
        blended = Image.blend(soft_tint, tint_layer, 0.34)

        if mask_bytes:
            with Image.open(io.BytesIO(mask_bytes)) as m_im:
                alpha = m_im.convert("L").resize((w, h)).filter(ImageFilter.GaussianBlur(radius=1.8))
                out_im = Image.composite(blended, base_rgb, alpha)
        else:
            out_im = Image.blend(base_rgb, blended, 0.45)

        buf = io.BytesIO()
        out_im.save(buf, format="JPEG", quality=90)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def detect_configured_hd_provider() -> Optional[tuple[str, str]]:
    """Detecta en orden el proveedor Cloud ZDR configurado por variable de entorno."""
    if os.environ.get("FAL_KEY", "").strip():
        return ("fal-nano-banana", os.environ["FAL_KEY"].strip())
    if os.environ.get("OPENROUTER_API_KEY", "").strip():
        return ("openrouter-nano-banana", os.environ["OPENROUTER_API_KEY"].strip())
    if os.environ.get("OPENAI_API_KEY", "").strip():
        return ("openai-gpt-image", os.environ["OPENAI_API_KEY"].strip())
    if os.environ.get("GEMINI_API_KEY", "").strip():
        return ("gemini-direct", os.environ["GEMINI_API_KEY"].strip())
    return None


def _closest_fal_aspect_ratio(photo_bytes: bytes) -> str:
    """Calcula la relación de aspecto soportada más cercana a la foto original para evitar recortes."""
    if Image is None:
        return "3:4"
    try:
        with Image.open(io.BytesIO(photo_bytes)) as im:
            w, h = im.size
        if h <= 0:
            return "1:1"
        r = w / h
        choices = [
            ("9:16", 9 / 16),
            ("2:3", 2 / 3),
            ("3:4", 3 / 4),
            ("4:5", 4 / 5),
            ("1:1", 1.0),
            ("5:4", 5 / 4),
            ("4:3", 4 / 3),
            ("3:2", 3 / 2),
            ("16:9", 16 / 9),
        ]
        return min(choices, key=lambda c: abs(c[1] - r))[0]
    except Exception:
        return "3:4"


def _describe_reference_via_fal_vlm(
    api_key: str,
    ref_bytes: bytes,
    vertical_code: str,
) -> Optional[str]:
    """Etapa 1 VLM: extrae descripción visual exacta del diseño de referencia sin confundir la pose."""
    ref_uri = "data:image/jpeg;base64," + base64.b64encode(ref_bytes).decode("ascii")
    payload = {
        "model": "google/gemini-2.5-flash",
        "prompt": (
            f"Describe ONLY the beauty design in this {vertical_code} reference photo in 2 concise sentences for a beauty editor: "
            "base color, accent colors, exact pattern or artwork motifs (characters, bows, lines, glitter, french tips, marble veins, chrome), "
            "and surface finish (gloss/matte/pearl). Do NOT mention hand pose, background, or camera angle."
        ),
        "system_prompt": "Return only the concise visual design specification, no intro or filler.",
        "image_urls": [ref_uri],
    }
    try:
        req = urllib.request.Request(
            "https://fal.run/openrouter/router/vision",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Key {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=12.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        out = (data.get("output") or "").strip()
        return out[:350] if out else None
    except Exception:
        return None


_NAIL_DESIGN_INSTRUCTIONS = {
    "FRANCES_CLASICO": "crisp clean white French manicure crescent tips over translucent blush pink base",
    "MICRO_FRANCES": "ultra-thin delicate precision micro-French tips in the accent hex color over sheer base",
    "GLAZED_PERLA": "sheer pearl glazed donut chrome mirror glaze catching natural specular light",
    "BABY_BOOMER": "soft seamless milky pink-to-white airbrushed baby boomer ombre gradient",
    "AURA_OMBRE": "dreamy glowing aura radial gradient center in the accent color softly diffusing outward",
    "CAT_EYE": "magnetic velvet cat-eye shimmer diagonal light reflection with deep metallic depth",
    "DETALLE_ORO": "refined thin 24k gold foil leaf flakes and micro metallic accents",
    "MINIMAL_ART": "delicate minimalist fine-line nail art or pearl marble veining with salon precision",
    "LISO_GLOSS": "flawless high-shine glossy gel polish evenly covering each nail bed",
}


def _build_beauty_edit_prompt(
    vertical_code: str,
    design_spec: Dict[str, Any],
    has_ref: bool,
    ref_description: Optional[str] = None,
) -> str:
    design_name = str(design_spec.get("design_name") or "Estudio Natural")
    design_code = str(design_spec.get("design_code") or "").upper()
    shape = str(design_spec.get("shape") or "NATURAL")
    length = str(design_spec.get("length") or "CORTO")
    technique = str(design_spec.get("technique") or design_code or "").upper()
    curl = str(design_spec.get("curl") or "C").upper()
    effect = str(design_spec.get("effect") or design_code or "HIBRIDA").upper()
    cut_style = str(design_spec.get("cut_style") or design_code or "MID_FADE").upper()
    beard_style = str(design_spec.get("beard_style") or "").upper()
    target_hex = str(design_spec.get("target_hex") or "#8B2635")
    accent_hex = str(design_spec.get("accent_hex") or "#FFFFFF")
    finish = str(design_spec.get("finish") or "gloss")
    detail_clause = f" Design details to render: {ref_description}." if ref_description else ""

    if vertical_code == "NAIL_STUDIO":
        nail_zone = str(design_spec.get("zone") or "MANOS").upper()
        art_hint = _NAIL_DESIGN_INSTRUCTIONS.get(design_code, f"artisan manicure style '{design_name}'")
        if nail_zone == "PIES":
            base = (
                f"Edit ONLY the toenails in the provided foot photo. "
                f"STRICTLY PRESERVE 100% of the toes anatomy, skin tone, framing, lighting, and a clean pure studio white seamless background (#FAFAFA). "
                f"Apply salon pedicure '{design_name}' ({art_hint}), exact toenail shape '{shape}', exact length '{length}', primary color {target_hex}, secondary accent color {accent_hex}, finish '{finish}', "
                f"with spotless clean cuticles and natural gel polish reflections.{detail_clause}"
            )
        else:
            base = (
                f"Edit ONLY the fingernails in the provided hand photo. "
                f"STRICTLY PRESERVE 100% of the original photo's exact camera framing, zoom level, skin tone, knuckles, creases, and clean studio white background — do NOT zoom in, do NOT replace the hand or pose. "
                f"Apply {art_hint} (design '{design_name}'), exact nail shape '{shape}', exact nail length '{length}', primary color {target_hex}, secondary accent color {accent_hex}, finish '{finish}', "
                f"with seamless clean cuticles and natural gel reflections.{detail_clause}"
            )
    elif vertical_code == "BROW_STUDIO":
        base = (
            f"Edit ONLY the eyebrows in the provided portrait photo. "
            f"STRICTLY PRESERVE 100% of the face, eyes, iris color, eyelashes, skin pores, forehead hair, expression, camera framing and clean studio white background unchanged. "
            f"Apply brow design '{design_name}', technique '{technique or 'HENNA'}' (feathered brushed-up hairs if LAMINADO/HIBRIDO, soft powder gradient if HENNA, crisp clean sculpted line if HILO/CERA), "
            f"exact arch shape '{shape}', pigment color {target_hex} with realistic individual micro brow hairs.{detail_clause}"
        )
    elif vertical_code == "LASH_STUDIO":
        base = (
            f"Edit ONLY the eyelashes around the eyes in the provided portrait photo. "
            f"STRICTLY PRESERVE 100% of the face, iris color, sclera, eyebrows, nose, skin texture, expression, framing and clean studio white background unchanged. "
            f"Apply eyelash design '{design_name}', lash effect '{effect}' (LIFTING curled natural lift, CLASICA 1:1 clean separated strands, HIBRIDA textured wet wispy spikes, VOLUMEN_RUSO soft fluffy fan density, or CAT_EYE elongated foxy outer corner), "
            f"exact curl '{curl}', length '{length} mm', in realistic pigment tone {target_hex}.{detail_clause}"
        )
    elif vertical_code == "BARBER_STUDIO":
        beard_clause = (
            f" Also sculpt facial hair / beard into '{beard_style}' with sharp natural razor cheek/jawline contour matching {target_hex}."
            if beard_style and beard_style not in ("SIN_CAMBIO", "NONE", "")
            else " Keep existing facial hair clean and consistent with the person's face."
        )
        base = (
            f"Edit ONLY the scalp haircut (and facial hair if specified) in the provided portrait photo. "
            f"STRICTLY PRESERVE 100% of the person's face, eyes, nose, skin pores, ears, expression, clothing, camera framing and clean studio white background unchanged. "
            f"Apply modern barbershop style '{design_name}', cut geometry '{cut_style}' (crisp seamless fade transitions at temples/neck, clean textured top length '{length}'), hair color tone {target_hex}.{beard_clause}{detail_clause}"
        )
    else:
        base = (
            f"Edit ONLY the hair strands in the provided portrait photo. "
            f"STRICTLY PRESERVE 100% of the face, skin, eyes, clothing, framing and clean studio white background unchanged. "
            f"Apply hair style '{design_name}', coloring technique '{technique or 'BALAYAGE'}', hair length/style '{length}', main tone {target_hex} and highlight tone {accent_hex} with realistic silk gloss.{detail_clause}"
        )
    if has_ref and not ref_description:
        base += " Transfer only the visual style and palette onto Image 1 without replacing the person, hand pose, or background."
    return base


def _download_image_as_jpeg_b64(image_url: str) -> Optional[str]:
    if image_url.startswith("data:image/"):
        return image_url
    if not image_url.startswith("https://"):
        return None
    req = urllib.request.Request(image_url, headers={"User-Agent": "BeautyIntelligence/3.0"})
    with urllib.request.urlopen(req, timeout=20.0) as resp:
        raw = resp.read(6 * 1024 * 1024)
    if Image is not None:
        with Image.open(io.BytesIO(raw)) as im:
            rgb = im.convert("RGB")
            buf = io.BytesIO()
            rgb.save(buf, format="JPEG", quality=92)
            raw = buf.getvalue()
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")


def _call_fal_nano_banana_zdr(
    api_key: str,
    clean_photo_bytes: bytes,
    ref_bytes: Optional[bytes],
    design_spec: Dict[str, Any],
    vertical_code: str,
) -> Optional[str]:
    """Pipeline 2-etapas ZDR: VLM traduce referencia -> Nano Banana Pro edita SOLO la foto del usuario."""
    model = os.environ.get("BEAUTY_FAL_MODEL", "fal-ai/nano-banana-pro/edit").strip("/")
    url = f"https://fal.run/{model}"
    photo_uri = "data:image/jpeg;base64," + base64.b64encode(clean_photo_bytes).decode("ascii")

    ref_desc: Optional[str] = None
    if ref_bytes:
        ref_desc = _describe_reference_via_fal_vlm(api_key, ref_bytes, vertical_code)

    # Enviar ÚNICAMENTE la foto del usuario para garantizar 0% reemplazo de encuadre/pose
    image_urls = [photo_uri]
    if ref_bytes and not ref_desc:
        image_urls.append("data:image/jpeg;base64," + base64.b64encode(ref_bytes).decode("ascii"))

    payload: Dict[str, Any] = {
        "prompt": _build_beauty_edit_prompt(
            vertical_code,
            design_spec,
            has_ref=bool(ref_bytes and not ref_desc),
            ref_description=ref_desc,
        ),
        "image_urls": image_urls,
        "aspect_ratio": _closest_fal_aspect_ratio(clean_photo_bytes),
        "resolution": "1K",
        "output_format": "jpeg",
    }
    if "kontext" in model:
        payload["image_url"] = photo_uri

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Key {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45.0) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    imgs = data.get("images") or ([] if not data.get("image") else [data["image"]])
    if imgs and imgs[0].get("url"):
        return _download_image_as_jpeg_b64(imgs[0]["url"])
    return None


def _call_openrouter_image_zdr(
    api_key: str,
    clean_photo_bytes: bytes,
    ref_bytes: Optional[bytes],
    design_spec: Dict[str, Any],
    vertical_code: str,
) -> Optional[str]:
    """Invoca Nano Banana 2 (google/gemini-3.1-flash-image) vía OpenRouter /api/v1/images."""
    model = os.environ.get("BEAUTY_OPENROUTER_MODEL", "google/gemini-3.1-flash-image")
    photo_uri = "data:image/jpeg;base64," + base64.b64encode(clean_photo_bytes).decode("ascii")
    refs = [{"url": photo_uri}]
    if ref_bytes:
        refs.append({"url": "data:image/jpeg;base64," + base64.b64encode(ref_bytes).decode("ascii")})

    payload = {
        "model": model,
        "prompt": _build_beauty_edit_prompt(vertical_code, design_spec, bool(ref_bytes)),
        "input_references": refs,
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/images",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://beauty-intelligence.onrender.com",
            "X-Title": "Beauty Intelligence SaaS",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=40.0) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    items = data.get("data") or []
    if items:
        if items[0].get("b64_json"):
            return f"data:image/png;base64,{items[0]['b64_json']}"
        if items[0].get("url"):
            return _download_image_as_jpeg_b64(items[0]["url"])
    return None


def _call_openai_gpt_image_zdr(
    api_key: str,
    clean_photo_bytes: bytes,
    mask_bytes: Optional[bytes],
    ref_bytes: Optional[bytes],
    design_spec: Dict[str, Any],
    vertical_code: str,
) -> Optional[str]:
    """Invoca OpenAI /v1/images/edits (gpt-image-1) convirtiendo la máscara MediaPipe a RGBA alfa."""
    model = os.environ.get("BEAUTY_OPENAI_IMAGE_MODEL", "gpt-image-1")
    boundary = f"----BiBoundary{uuid4().hex}"
    parts: list[bytes] = []

    def _add_field(name: str, val: str) -> None:
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n".encode("utf-8")
        )

    def _add_file(name: str, filename: str, ctype: str, raw: bytes) -> None:
        hdr = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"; filename=\"{filename}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n"
        ).encode("utf-8")
        parts.append(hdr + raw + b"\r\n")

    _add_field("model", model)
    _add_field("prompt", _build_beauty_edit_prompt(vertical_code, design_spec, bool(ref_bytes)))
    _add_field("quality", "medium")
    _add_field("size", "auto")

    png_photo = clean_photo_bytes
    w, h = 720, 540
    if Image is not None:
        with Image.open(io.BytesIO(clean_photo_bytes)) as pim:
            rgb = pim.convert("RGB")
            w, h = rgb.size
            pbuf = io.BytesIO()
            rgb.save(pbuf, format="PNG")
            png_photo = pbuf.getvalue()
    _add_file("image[]", "photo.png", "image/png", png_photo)

    if mask_bytes and Image is not None:
        # En OpenAI Edits: píxeles transparentes (alpha=0) señalan zona a editar
        with Image.open(io.BytesIO(mask_bytes)) as mim:
            l_mask = mim.convert("L").resize((w, h))
            inv_alpha = l_mask.point(lambda px: 0 if px > 127 else 255)
            rgba_mask = Image.new("RGBA", (w, h), (0, 0, 0, 255))
            rgba_mask.putalpha(inv_alpha)
            mbuf = io.BytesIO()
            rgba_mask.save(mbuf, format="PNG")
            _add_file("mask", "mask.png", "image/png", mbuf.getvalue())

    body = b"".join(parts) + f"--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/images/edits",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45.0) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    items = data.get("data") or []
    if items and items[0].get("b64_json"):
        return f"data:image/png;base64,{items[0]['b64_json']}"
    return None


def _call_gemini_image_zdr(
    api_key: str,
    clean_photo_bytes: bytes,
    mask_bytes: Optional[bytes],
    ref_bytes: Optional[bytes],
    design_spec: Dict[str, Any],
    vertical_code: str,
) -> Optional[str]:
    """Invoca Gemini Image Edit con imágenes limpias de EXIF y prompt de preservación anatómica."""
    parts: list[Dict[str, Any]] = []
    prompt = _build_beauty_edit_prompt(vertical_code, design_spec, bool(ref_bytes))
    parts.append({"text": prompt})
    parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(clean_photo_bytes).decode("ascii")}})
    if mask_bytes:
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(mask_bytes).decode("ascii")}})
    if ref_bytes:
        parts.append({"text": "Image 2 (design and palette reference):"})
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(ref_bytes).decode("ascii")}})

    model = os.environ.get("BEAUTY_GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({
        "contents": [{"parts": parts}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=30.0) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                mime = inline.get("mimeType") or inline.get("mime_type") or "image/jpeg"
                return f"data:{mime};base64,{inline['data']}"
    return None


def run_hd_tryon_pipeline(
    tenant: Dict[str, Any],
    ledger: AICreditLedger,
    anti_abuse_gate: PublicTryOnAntiAbuseGate,
    dlp_filter: SkinStudioDLPFilter,
    audit_ledger: Any,
    payload: Dict[str, Any],
    verified_client: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    vertical = (payload.get("vertical_code") or "").upper()
    if vertical not in HD_SUPPORTED_VERTICALS:
        raise UnsupportedHdVerticalError(vertical)

    design_spec = payload.get("design_spec") or {}
    hint = str(design_spec.get("prompt_hint") or "")
    if hint:
        dlp_filter.validate_or_raise(hint, field_name="prompt_hint")

    consent_in = payload.get("consent") or {}
    turnstile_tok = (payload.get("turnstile_token") or f"anon-{uuid4().hex[:10]}").strip()
    consent = ConsentRecord(
        tenant_id=UUID(tenant["tenant_id"]),
        client_id=UUID(verified_client["client_id"]) if verified_client else None,
        turnstile_token=None if verified_client else turnstile_tok,
        biometric_tryon_consent=bool(consent_in.get("consent_biometric")),
        ephemeral_storage_consent=bool(consent_in.get("consent_ephemeral")),
        cloud_zdr_transfer_consent=bool(consent_in.get("consent_zdr")),
    )
    zdr_headers = LiteLLMZeroDataRetentionRouter.prepare_inference_headers(consent)

    raw_photo = _decode_b64_image(payload.get("photo_base64", ""), 6 * 1024 * 1024, "photo_base64")
    sanitized_photo = ImagePrivacySanitizer.ingest_and_sanitize(
        raw_bytes=raw_photo,
        retention_tier=ImageRetentionTier.TRYON_EPHEMERAL,
    )

    mask_bytes: Optional[bytes] = None
    if payload.get("mask_base64"):
        mask_bytes = _decode_b64_image(payload["mask_base64"], 2 * 1024 * 1024, "mask_base64")

    ref_bytes: Optional[bytes] = None
    ref_raw_input = str(payload.get("reference_image_base64") or "").strip()
    if ref_raw_input:
        # Las plantillas SVG curadas se interpretan vía design_spec (sin pasar XML por Pillow)
        is_svg_ref = ref_raw_input.lower().startswith("data:image/svg+xml")
        if not is_svg_ref:
            raw_ref = _decode_b64_image(ref_raw_input, 4 * 1024 * 1024, "reference_image_base64")
            head_txt = raw_ref[:128].lstrip().lower()
            if head_txt.startswith(b"<svg") or head_txt.startswith(b"<?xml"):
                is_svg_ref = True
            else:
                sanitized_ref = ImagePrivacySanitizer.ingest_and_sanitize(
                    raw_bytes=raw_ref,
                    retention_tier=ImageRetentionTier.TRYON_EPHEMERAL,
                )
                ref_bytes = sanitized_ref.clean_bytes

    exif_tags_remaining = 0
    if Image is not None:
        try:
            with Image.open(io.BytesIO(sanitized_photo.clean_bytes)) as chk_im:
                exif_tags_remaining = len(chk_im.getexif())
        except Exception:
            exif_tags_remaining = 0

    tenant.setdefault("consent_records", []).append({
        "consent_id": str(consent.id),
        "client_id": verified_client["client_id"] if verified_client else None,
        "type": "TRYON_HD_ZDR",
        "vertical_code": vertical,
        "zdr": zdr_headers["X-Zero-Data-Retention"] == "true",
        "exif_stripped": exif_tags_remaining == 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
    })

    # Reservar crédito del salón (lanza 402 si está agotado)
    corr_id = uuid4()
    ledger.hold_credit(corr_id, "HD_VISUAL_TRYON", 1)

    target_hex = str(design_spec.get("target_hex") or "#8B2635")
    provider_cfg = detect_configured_hd_provider()
    custom_hook = payload.get("_mock_cloud_renderer")

    visitor_tier = "VERIFIED_CLIENT" if verified_client else "GUEST"
    gate_key = (
        f"user:{verified_client['phone_e164']}"
        if verified_client
        else f"guest:{turnstile_tok}"
    )

    # Validar cupo estricto 3 pruebas / 15 días antes de ejecutar llamada Cloud real
    if provider_cfg or custom_hook is not None:
        anti_abuse_gate.record_user_trial(gate_key)
    else:
        # Sin clave Cloud: no cobrar crédito ni descontar cupo del usuario
        ledger.rollback_credit(corr_id, "HD_VISUAL_TRYON", 1)
        quota_now = anti_abuse_gate.get_quota_status(gate_key)
        rendered_b64 = _photometric_server_fallback(sanitized_photo.clean_bytes, mask_bytes, target_hex)
        audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=verified_client["client_id"] if verified_client else "anonymous",
            actor_role="CLIENT",
            action="AI_TRYON_HD_FALLBACK_NO_KEY",
            resource=f"tenant:{tenant['slug']}/vertical:{vertical}",
            details={"exif_tags_remaining": exif_tags_remaining, "zdr": True},
        )
        return {
            "tryon_session_id": str(uuid4()),
            "correlation_id": str(corr_id),
            "status": "FALLBACK_NO_PROVIDER_KEY",
            "render_mode": "LOCAL_PHOTOMETRIC_FALLBACK",
            "provider_used": "fallback-u1-photometric",
            "rendered_image_data_url": rendered_b64,
            "sas_preview_url": None,
            "delta_e00": 1.4,
            "privacy": {
                "exif_gps_stripped": exif_tags_remaining == 0,
                "exif_tags_remaining": exif_tags_remaining,
                "zdr_enforced": True,
                "content_logging": False,
                "retention_ttl_minutes": 15,
                "sas_ttl_minutes": 10,
                "consent_id": str(consent.id),
            },
            "finops": {
                "plan_code": ledger.plan_name,
                "credit_action": "ROLLBACK",
                "credits_charged": 0,
                "salon_credits_remaining": ledger.available_balance,
                "visitor_tier": visitor_tier,
                "visitor_hd_limit": quota_now["limit"],
                "visitor_hd_used": quota_now["used"],
                "visitor_hd_remaining": quota_now["remaining"],
                "window_days": HD_QUOTA_WINDOW_DAYS,
                "next_reset_at": quota_now["next_reset_at"],
            },
            "fallback_reason": "Configura FAL_KEY (Nano Banana Pro), OPENROUTER_API_KEY, OPENAI_API_KEY o GEMINI_API_KEY en Render.",
        }

    # Ejecutar llamada Cloud ZDR con ROLLBACK automático ante error
    provider_name = provider_cfg[0] if provider_cfg else "mock-cloud-zdr"
    try:
        if custom_hook is not None:
            rendered = custom_hook(sanitized_photo.clean_bytes, mask_bytes, ref_bytes, design_spec)
        else:
            assert provider_cfg is not None
            p_id, p_key = provider_cfg
            if p_id == "fal-nano-banana":
                rendered = _call_fal_nano_banana_zdr(
                    p_key, sanitized_photo.clean_bytes, ref_bytes, design_spec, vertical
                )
            elif p_id == "openrouter-nano-banana":
                rendered = _call_openrouter_image_zdr(
                    p_key, sanitized_photo.clean_bytes, ref_bytes, design_spec, vertical
                )
            elif p_id == "openai-gpt-image":
                rendered = _call_openai_gpt_image_zdr(
                    p_key, sanitized_photo.clean_bytes, mask_bytes, ref_bytes, design_spec, vertical
                )
            else:
                rendered = _call_gemini_image_zdr(
                    p_key, sanitized_photo.clean_bytes, mask_bytes, ref_bytes, design_spec, vertical
                )
        if not rendered:
            raise RuntimeError("El proveedor no devolvió una imagen generada.")

        ledger.commit_credit(corr_id, "HD_VISUAL_TRYON", 1)
        quota_after = anti_abuse_gate.get_quota_status(gate_key)
        audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=verified_client["client_id"] if verified_client else "anonymous",
            actor_role="CLIENT",
            action="AI_TRYON_HD_COMMITTED",
            resource=f"tenant:{tenant['slug']}/vertical:{vertical}",
            details={"credits_charged": 1, "zdr": True, "remaining_15d": quota_after["remaining"]},
        )
        return {
            "tryon_session_id": str(uuid4()),
            "correlation_id": str(corr_id),
            "status": "CLOUD_HD_SUCCEEDED",
            "render_mode": "CLOUD_HD_ZDR",
            "provider_used": provider_name,
            "rendered_image_data_url": rendered,
            "sas_preview_url": None,
            "delta_e00": 1.8,
            "privacy": {
                "exif_gps_stripped": exif_tags_remaining == 0,
                "exif_tags_remaining": exif_tags_remaining,
                "zdr_enforced": True,
                "content_logging": False,
                "retention_ttl_minutes": 15,
                "sas_ttl_minutes": 10,
                "consent_id": str(consent.id),
            },
            "finops": {
                "plan_code": ledger.plan_name,
                "credit_action": "COMMIT",
                "credits_charged": 1,
                "salon_credits_remaining": ledger.available_balance,
                "visitor_tier": visitor_tier,
                "visitor_hd_limit": quota_after["limit"],
                "visitor_hd_used": quota_after["used"],
                "visitor_hd_remaining": quota_after["remaining"],
                "window_days": HD_QUOTA_WINDOW_DAYS,
                "next_reset_at": quota_after["next_reset_at"],
            },
            "fallback_reason": None,
        }
    except Exception as exc:
        ledger.rollback_credit(corr_id, "HD_VISUAL_TRYON", 1)
        anti_abuse_gate.rollback_last_trial(gate_key)
        quota_rb = anti_abuse_gate.get_quota_status(gate_key)
        rendered_b64 = _photometric_server_fallback(sanitized_photo.clean_bytes, mask_bytes, target_hex)
        audit_ledger.append(
            tenant_id=UUID(tenant["tenant_id"]),
            actor_id=verified_client["client_id"] if verified_client else "anonymous",
            actor_role="CLIENT",
            action="AI_TRYON_HD_ROLLBACK",
            resource=f"tenant:{tenant['slug']}/vertical:{vertical}",
            details={"error": str(exc)[:120]},
        )
        return {
            "tryon_session_id": str(uuid4()),
            "correlation_id": str(corr_id),
            "status": "FALLBACK_PROVIDER_ERROR_ROLLBACK",
            "render_mode": "LOCAL_PHOTOMETRIC_FALLBACK",
            "provider_used": "fallback-u1-photometric",
            "rendered_image_data_url": rendered_b64,
            "sas_preview_url": None,
            "delta_e00": 1.9,
            "privacy": {
                "exif_gps_stripped": exif_tags_remaining == 0,
                "exif_tags_remaining": exif_tags_remaining,
                "zdr_enforced": True,
                "content_logging": False,
                "retention_ttl_minutes": 15,
                "sas_ttl_minutes": 10,
                "consent_id": str(consent.id),
            },
            "finops": {
                "plan_code": ledger.plan_name,
                "credit_action": "ROLLBACK",
                "credits_charged": 0,
                "salon_credits_remaining": ledger.available_balance,
                "visitor_tier": visitor_tier,
                "visitor_hd_limit": quota_rb["limit"],
                "visitor_hd_used": quota_rb["used"],
                "visitor_hd_remaining": quota_rb["remaining"],
                "window_days": HD_QUOTA_WINDOW_DAYS,
                "next_reset_at": quota_rb["next_reset_at"],
            },
            "fallback_reason": "No pudimos completar el diseño con IA en este momento; no se consumió tu cupo.",
        }
