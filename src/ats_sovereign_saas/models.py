#!/usr/bin/env python3
"""
⚡ Enterprise Pydantic v2 Domain Models
Strict typed contracts for ATS Scoring, Job Mining, Gap Remediation, and Application Tracking.
"""
from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    return datetime.now(UTC)


class ApplicationStage(StrEnum):
    DISCOVERED = "DISCOVERED"
    ANALYZED = "ANALYZED"
    TAILORED = "TAILORED"
    APPLIED = "APPLIED"
    INTERVIEWING = "INTERVIEWING"
    OFFER = "OFFER"
    REJECTED = "REJECTED"


class CurrencyType(StrEnum):
    USD = "USD"
    EUR = "EUR"
    BRL = "BRL"
    GBP = "GBP"


class JobPosting(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: str
    source: str
    title: str
    company: str
    location: str
    job_type: str = "Full-time / Remote Contractor"
    salary: str = "Competitive"
    currency: CurrencyType = CurrencyType.USD
    url: str
    description: str
    ease_score: int = Field(default=85, ge=0, le=100)
    ease_reason: str = ""
    tags: list[str] = Field(default_factory=list)
    badge: str = "GLOBAL REMOTE"
    ats_match_score: float | None = None
    scraped_at: datetime = Field(default_factory=utc_now)


class ScoreBreakdownCategory(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    score: float
    max: float
    percentage: float
    details: str = ""


class ATSScoreReport(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    total_score: float
    grade: str
    verdict: str
    breakdown: dict[str, ScoreBreakdownCategory]
    matched_keywords: list[str]
    missing_keywords: list[str]
    total_keywords_found: int
    recommendations: list[str] = Field(default_factory=list)


class RemediationPlan(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    current_score: float
    target_score: float = 98.5
    missing_keywords_count: int
    priority_keywords_to_inject: list[str]
    linkedin_skills_to_add: list[str]
    remedial_phrases: list[str]
    optimized_recruiter_pitch: str
    cover_letter_markdown: str = ""


class ApplicationRecord(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int | None = None
    job_id: str
    title: str
    company: str
    url: str
    salary: str = ""
    currency: str = "USD"
    stage: ApplicationStage = ApplicationStage.DISCOVERED
    ats_score: float = 0.0
    notes: str = ""
    tailored_pdf_path: str = ""
    cover_letter_path: str = ""
    created_at: datetime = Field(default_factory=utc_now)
    applied_at: datetime | None = None
    interview_date: str | None = None


class TrackerSummary(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    total_applications: int
    by_stage: dict[str, int]
    avg_ats_score: float
    interviews_count: int
    offers_count: int


class AutoSnipeRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    jd_text: str
    job_title: str | None = "Desenvolvedor Python Especialista"
    company_name: str | None = "Tech Enterprise"
    job_url: str | None = ""
    salary_amount: float | None = 3500.0
    currency: str | None = "USD"
    save_to_crm: bool = True


class AutoSnipeResponse(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    status: str = "success"
    job_title: str
    company_name: str
    ats_score: float
    ats_eval: dict[str, Any]
    cover_letter: str
    application_answers: list[dict[str, str]]
    interview_prep: dict[str, Any]
    financial_simulation: dict[str, Any]
    pdf_1page_ready: bool
    pdf_2page_ready: bool
    application_crm_id: int | None = None
    kit_download_url: str