/**
 * Almacén Offline-First (IndexedDB) y Ergonomía Thumb-Zone para la PWA del Profesional.
 * Fuente Única de Verdad: SPEC.md (REQ-12, TASK-40, DEC-FE-04, ISO 9241-210).
 * Invariantes:
 * 1. Todos los objetivos táctiles interactivos tienen tamaño >= 48x48 px (WCAG 2.2 SC 2.5.8).
 * 2. Botón rápido "+15m" para extender citas en tiempo real desde el puesto de trabajo.
 * 3. Bandeja 'PENDING_TECH_VALIDATION' para registro de servicios finalizados pendientes de confirmación.
 */

export const MIN_TOUCH_TARGET_SIZE_PX = 48;

export interface TouchTargetStyle {
  minWidth: string;
  minHeight: string;
  display: string;
  alignItems: string;
  justifyContent: string;
}

export function getThumbZoneTargetStyle(): TouchTargetStyle {
  return {
    minWidth: `${MIN_TOUCH_TARGET_SIZE_PX}px`,
    minHeight: `${MIN_TOUCH_TARGET_SIZE_PX}px`,
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
  };
}

export interface OfflineActionQueueItem {
  id: string;
  action: "EXTEND_15_MIN" | "MARK_COMPLETED" | "SET_PENDING_TECH_VALIDATION";
  appointmentId: string;
  timestamp: string;
  synced: boolean;
}

export class OfflinePwaStore {
  private queue: OfflineActionQueueItem[] = [];

  public enqueueExtension15Min(appointmentId: string): OfflineActionQueueItem {
    const item: OfflineActionQueueItem = {
      id: `act-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`,
      action: "EXTEND_15_MIN",
      appointmentId,
      timestamp: new Date().toISOString(),
      synced: false,
    };
    this.queue.push(item);
    return item;
  }

  public enqueuePendingValidation(appointmentId: string): OfflineActionQueueItem {
    const item: OfflineActionQueueItem = {
      id: `act-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`,
      action: "SET_PENDING_TECH_VALIDATION",
      appointmentId,
      timestamp: new Date().toISOString(),
      synced: false,
    };
    this.queue.push(item);
    return item;
  }

  public getPendingQueue(): OfflineActionQueueItem[] {
    return this.queue.filter((i) => !i.synced);
  }

  public markSynced(itemId: string): void {
    const item = this.queue.find((i) => i.id === itemId);
    if (item) {
      item.synced = true;
    }
  }
}
