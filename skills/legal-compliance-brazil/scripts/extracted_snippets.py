#!/usr/bin/env python3
"""Snippets Python extraídos da skill legal-compliance-brazil"""

# --- Snippet #1 ---
from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from typing import Optional

class BrazilCompliantScrape(BaseModel):
    source_url: HttpUrl
    timestamp_utc: datetime = Field(default_factory=datetime.utcnow)
    legal_basis: str = "LGPD Art. 7, IX (Legítimo Interesse) / Art. 4, II (Pesquisa/Estatística)"
    contains_sensitive_pld: bool = False
    robots_txt_allowed: bool = True
    sha256_integrity: str
    anonymized_payload: dict

