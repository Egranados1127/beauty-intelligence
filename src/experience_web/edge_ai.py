"""Evaluador de Capacidades On-Device para Edge AI (TASK-39).
"""
from typing import Dict, Any


def evaluate_device_capabilities(navigator_mock: Dict[str, Any]) -> Dict[str, Any]:
    memory = float(navigator_mock.get("device_memory", 4))
    cores = int(navigator_mock.get("hardware_concurrency", 4))
    should_fallback = (memory <= 3.0) or (cores <= 2)
    return {
        "device_memory_gb": memory,
        "hardware_concurrency": cores,
        "should_fallback_to_photo_first": should_fallback,
    }
