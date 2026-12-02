"""Guardián de Navegadores Embebidos In-App (TASK-37).
"""
from typing import Dict, Any


def detect_in_app_browser(user_agent: str) -> Dict[str, Any]:
    ua = user_agent.lower()
    if "instagram" in ua:
        return {"is_in_app_browser": True, "browser_name": "Instagram"}
    if "tiktok" in ua or "musical_ly" in ua or "bytelocale" in ua:
        return {"is_in_app_browser": True, "browser_name": "TikTok"}
    if "fban" in ua or "fbav" in ua or "fb_iab" in ua:
        return {"is_in_app_browser": True, "browser_name": "Facebook"}
    return {"is_in_app_browser": False, "browser_name": None}
