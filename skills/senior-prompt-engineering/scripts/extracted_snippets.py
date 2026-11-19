#!/usr/bin/env python3
"""Snippets Python extraídos da skill senior-prompt-engineering"""

# --- Snippet #1 ---
from pydantic import BaseModel, HttpUrl
from typing import List

class LegalScrapedArtifact(BaseModel):
    url: HttpUrl
    license: str  # ex: MIT, Apache-2.0, BSD-3-Clause
    digest_sha256: str
    tokens_compressed: int
    core_insights: List[str]

