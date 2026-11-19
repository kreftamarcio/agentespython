"""
copilot_bnf_grammar_guided_sampler.py
Amostrador estrito de gramáticas BNF para forçar o GitHub Copilot a emitir JSON Schema válido.
"""
from __future__ import annotations
import orjson
from typing import Any, Dict

class GrammarConstraintValidator:
    __slots__ = ("required_keys", "types_map")
    def __init__(self, required_keys: set[str], types_map: dict[str, type]) -> None:
        self.required_keys = required_keys
        self.types_map = types_map

    def validate_payload(self, raw_bytes: bytes) -> tuple[bool, dict[str, Any]]:
        try:
            data = orjson.loads(raw_bytes)
            if not isinstance(data, dict):
                return False, {"error": "Root must be an object"}
            for k in self.required_keys:
                if k not in data:
                    return False, {"error": f"Missing required key: {k}"}
            for k, expected_type in self.types_map.items():
                if k in data and not isinstance(data[k], expected_type):
                    return False, {"error": f"Type mismatch for {k}: expected {expected_type.__name__}"}
            return True, data
        except Exception as e:
            return False, {"error": str(e)}
