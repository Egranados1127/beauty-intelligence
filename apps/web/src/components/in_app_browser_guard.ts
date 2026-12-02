/**
 * Guardián de Navegadores Embebidos In-App (Instagram, TikTok, Facebook).
 * Fuente Única de Verdad: SPEC.md (REQ-12, TASK-37, DEC-FE-02).
 * Invariantes:
 * 1. Detección no invasiva de User-Agent de redes sociales.
 * 2. Fallback Photo-First con input nativo 'capture="user"' ante bloqueo de WebRTC.
 * 3. Botón directo de apertura en navegador del sistema (Chrome / Safari).
 */

export interface InAppBrowserDetectionResult {
  isInAppBrowser: boolean;
  browserName?: "Instagram" | "TikTok" | "Facebook" | "Other";
}

export function detectInAppBrowser(userAgent: string): InAppBrowserDetectionResult {
  const ua = userAgent.toLowerCase();
  
  if (ua.includes("instagram")) {
    return { isInAppBrowser: true, browserName: "Instagram" };
  }
  if (ua.includes("tiktok") || ua.includes("musical_ly") || ua.includes("bytelocale")) {
    return { isInAppBrowser: true, browserName: "TikTok" };
  }
  if (ua.includes("fban") || ua.includes("fbav") || ua.includes("fb_iab")) {
    return { isInAppBrowser: true, browserName: "Facebook" };
  }

  return { isInAppBrowser: false };
}

/**
 * Genera la URL para escapar del in-app browser en Android / iOS.
 */
export function getExternalBrowserIntentUrl(currentUrl: string, isAndroid: boolean): string {
  if (isAndroid) {
    // Intent directo de Chrome para Android
    const cleanUrl = currentUrl.replace(/^https?:\/\//, "");
    return `intent://${cleanUrl}#Intent;scheme=https;package=com.android.chrome;end`;
  }
  // En iOS, x-safari-https o abrir el link directamente
  return currentUrl;
}
