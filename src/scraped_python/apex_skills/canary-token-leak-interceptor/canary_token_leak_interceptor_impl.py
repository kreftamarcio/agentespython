"""Canary token injection and output interception gate."""
import hashlib
import hmac
from typing import Tuple

class CanarySecurityVault:
    def __init__(self, secret_salt: str) -> None:
        self.salt = secret_salt.encode("utf-8")

    def generate_token(self, session_id: str) -> str:
        token = hmac.new(self.salt, session_id.encode("utf-8"), hashlib.sha256).hexdigest()[:16]
        return f"CANARY_TOKEN_{token}"

    def inspect_stream_for_leak(self, stream_chunk: str, active_token: str) -> Tuple[bool, str]:
        if active_token in stream_chunk:
            sanitized = stream_chunk.replace(active_token, "[REDACTED_SECURITY_CANARY]")
            return True, sanitized
        return False, stream_chunk

def create_and_audit_canary(session_key: str, text_output: str) -> Tuple[str, bool]:
    vault = CanarySecurityVault("SOVEREIGN_GARAGE_2026")
    token = vault.generate_token(session_key)
    leaked, clean = vault.inspect_stream_for_leak(text_output, token)
    return clean, leaked
