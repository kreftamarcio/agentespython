"""Antibot gate detector enforcing ethical stop conditions."""
from typing import Tuple

class AntibotGateDetector:
    CHALLENGE_SIGNATURES = [
        "cf-turnstile",
        "challenges.cloudflare.com",
        "hcaptcha.com",
        "recaptcha/api.js",
        "g-recaptcha",
    ]

    def inspect_html(self, html_content: str) -> Tuple[bool, str]:
        for sig in self.CHALLENGE_SIGNATURES:
            if sig in html_content:
                return True, f"GATE_DETECTED: {sig}"
        return False, "CLEAN_PUBLIC_SURFACE"

def audit_html_for_gates(html_body: str) -> Tuple[bool, str]:
    detector = AntibotGateDetector()
    return detector.inspect_html(html_body)
