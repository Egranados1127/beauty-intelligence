"""Ergonomía Thumb-Zone y Almacén Offline PWA (TASK-40).
"""
from typing import Dict, Any, List

MIN_TOUCH_TARGET_SIZE_PX = 48


def get_thumb_zone_target_style() -> Dict[str, str]:
    return {
        "minWidth": f"{MIN_TOUCH_TARGET_SIZE_PX}px",
        "minHeight": f"{MIN_TOUCH_TARGET_SIZE_PX}px",
    }


class OfflinePwaStore:
    def __init__(self) -> None:
        self.queue: List[Dict[str, Any]] = []

    def enqueue_extension_15_min(self, appointment_id: str) -> Dict[str, Any]:
        item = {
            "id": f"act-15m-{len(self.queue) + 1}",
            "action": "EXTEND_15_MIN",
            "appointment_id": appointment_id,
            "synced": False,
        }
        self.queue.append(item)
        return item

    def get_pending_queue(self) -> List[Dict[str, Any]]:
        return [i for i in self.queue if not i["synced"]]

    def mark_synced(self, item_id: str) -> None:
        for i in self.queue:
            if i["id"] == item_id:
                i["synced"] = True
