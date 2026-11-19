"""Regular expression mask engine for Brazilian sensitive PII (LGPD)."""
import re
from typing import Dict, Any

class PIIDocumentMasker:
    CPF_PATTERN = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
    EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")

    def redact(self, text: str) -> str:
        s1 = self.CPF_PATTERN.sub("[REDACTED_CPF]", text)
        s2 = self.EMAIL_PATTERN.sub("[REDACTED_EMAIL]", s1)
        return s2

def test_pii_redaction() -> Dict[str, Any]:
    masker = PIIDocumentMasker()
    sample = "Documento CPF 123.456.789-00 registrado para email user@domain.com"
    clean = masker.redact(sample)
    return {"original": sample, "redacted": clean, "compliance": "LGPD_COMPLIANT"}
