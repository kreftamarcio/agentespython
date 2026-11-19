"""Strict typed schema definition and runtime boundary validation."""
from typing import Dict, Any

class StrictTelemetryData:
    def __init__(self, metric_name: str, value: float, unit: str) -> None:
        if not isinstance(metric_name, str) or not metric_name:
            raise ValueError("Invalid metric_name")
        if not isinstance(value, (int, float)):
            raise TypeError("Value must be numeric")
        self.metric_name = metric_name
        self.value = float(value)
        self.unit = unit

    def to_dict(self) -> Dict[str, Any]:
        return {"metric": self.metric_name, "value": self.value, "unit": self.unit}

def build_telemetry_entry(name: str, val: float, unit: str) -> Dict[str, Any]:
    entry = StrictTelemetryData(name, val, unit)
    return entry.to_dict()
