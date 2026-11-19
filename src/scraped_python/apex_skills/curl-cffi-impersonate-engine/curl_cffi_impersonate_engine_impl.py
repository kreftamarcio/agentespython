"""TLS impersonation configuration generator for curl_cffi."""
from typing import Dict, Any

class TLSFingerprintManager:
    SUPPORTED_TARGETS = ["chrome124", "chrome120", "safari17_0", "edge122"]

    def build_session_options(self, target_browser: str = "chrome124") -> Dict[str, Any]:
        if target_browser not in self.SUPPORTED_TARGETS:
            target_browser = "chrome124"
        return {"impersonate": target_browser, "http_version": "HTTP/2", "enable_alpn": True, "timeout_seconds": 10.0}

def get_sovereign_client_options() -> Dict[str, Any]:
    mgr = TLSFingerprintManager()
    return mgr.build_session_options("chrome124")
