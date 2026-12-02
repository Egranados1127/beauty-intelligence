/**
 * Worker Web para Edge AI On-Device (MediaPipe Face Mesh + ONNX Runtime Web INT8).
 * Fuente Única de Verdad: SPEC.md (REQ-10, TASK-39, DEC-AI-01).
 * Invariantes:
 * 1. Lazy-loading del modelo INT8 cuantizado (tamaño <= 8 MB).
 * 2. Fallback Photo-First si la memoria RAM reportada es <= 3 GB (evitar OOM en smartphones de gama baja).
 * 3. Ejecución hermética en Web Worker aislado.
 */

export interface DeviceCapability {
  deviceMemoryGb: number;
  hardwareConcurrency: number;
  shouldFallbackToPhotoFirst: boolean;
}

export function evaluateDeviceCapabilities(navigatorObj?: any): DeviceCapability {
  const nav = navigatorObj || (typeof navigator !== "undefined" ? navigator : {});
  const memory = Number(nav.deviceMemory || 4); // Default 4GB si no reporta
  const cores = Number(nav.hardwareConcurrency || 4);

  // Umbral de 3GB de RAM para conmutar a Photo-First determinístico
  const shouldFallback = memory <= 3 || cores <= 2;

  return {
    deviceMemoryGb: memory,
    hardwareConcurrency: cores,
    shouldFallbackToPhotoFirst: shouldFallback,
  };
}

export interface EdgeAiWorkerMessage {
  type: "LOAD_MODEL" | "PROCESS_FRAME" | "PROCESS_PHOTO";
  payload?: any;
}

export const WORKER_CSP_HEADER = "script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:;";
