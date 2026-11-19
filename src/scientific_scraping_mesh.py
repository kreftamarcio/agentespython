#!/usr/bin/env python3
"""
scientific_scraping_mesh.py
================================================================================
⚡ MALHA DE EXTRAÇÃO CIENTÍFICA MULTI-API SOTA — CIENTISTA DE GARAGEM DE IA
Integração e Orquestração Concorrente de Todos os Motores de Raspagem Autenticados:
  1. Firecrawl v1/v2 (Deep Crawl, LLM-Ready Markdown, Anti-Bot Bypass)
  2. Exa Neural Search (Semantic Vector Search & Raw Content Fetch)
  3. Tavily AI Search (Evidence Grounding, QnA, Deep Research)
  4. curl_cffi Impersonator (TLS Fingerprint JA3/JA4 Stealth Evasion)
  5. Selectolax Lexbor (C-Powered Sub-Millisecond HTML Parser)
  6. Trafilatura Engine (Text Extraction & Noise Elimination)
================================================================================
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

# Carrega ambiente do hub
HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
load_dotenv(HUB_ROOT / ".env", override=True)
load_dotenv(Path("/home/doido/.env"), override=False)

logger = logging.getLogger("scientific_scraping_mesh")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


@dataclass
class ScrapedDocument:
    source_engine: str
    url: str
    title: str
    content: str
    latency_ms: float
    metadata: dict[str, Any] = field(default_factory=dict)
    tokens_estimated: int = 0


@dataclass
class ExtractionBatchResult:
    timestamp: float
    query: str
    total_documents: int
    engines_responded: list[str]
    total_latency_ms: float
    documents: list[ScrapedDocument] = field(default_factory=list)


class ScientificScrapingMesh:
    """Orquestrador científico de alta velocidade com failover e concorrência."""

    def __init__(self) -> None:
        self.tavily_key = os.getenv("TAVILY_API_KEY", "")
        self.exa_key = os.getenv("EXA_API_KEY", "")
        self.firecrawl_key = os.getenv("FIRECRAWL_API_KEY", "")
        self.timeout = httpx.Timeout(20.0, connect=10.0)

    async def scrape_tavily(self, query: str, client: httpx.AsyncClient) -> list[ScrapedDocument]:
        """Extração neural de evidências via Tavily AI Search."""
        if not self.tavily_key:
            return []
        t0 = time.perf_counter()
        docs: list[ScrapedDocument] = []
        try:
            payload = {
                "api_key": self.tavily_key,
                "query": query,
                "search_depth": "advanced",
                "include_answer": True,
                "max_results": 3,
            }
            resp = await client.post("https://api.tavily.com/search", json=payload)
            lat = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                if answer := data.get("answer"):
                    docs.append(
                        ScrapedDocument(
                            source_engine="Tavily QnA",
                            url="https://tavily.com/direct-answer",
                            title=f"Direct Synthesis: {query}",
                            content=answer,
                            latency_ms=lat,
                            tokens_estimated=len(answer) // 4,
                        )
                    )
                for item in data.get("results", []):
                    content = item.get("content", "")
                    docs.append(
                        ScrapedDocument(
                            source_engine="Tavily Search",
                            url=item.get("url", ""),
                            title=item.get("title", ""),
                            content=content,
                            latency_ms=lat,
                            metadata={"score": item.get("score")},
                            tokens_estimated=len(content) // 4,
                        )
                    )
        except Exception as e:
            logger.warning(f"Erro ao extrair via Tavily: {e}")
        return docs

    async def scrape_exa(self, query: str, client: httpx.AsyncClient) -> list[ScrapedDocument]:
        """Extração semântica baseada em vetores via Exa AI."""
        if not self.exa_key:
            return []
        t0 = time.perf_counter()
        docs: list[ScrapedDocument] = []
        try:
            headers = {"x-api-key": self.exa_key, "Content-Type": "application/json"}
            payload = {
                "query": query,
                "type": "neural",
                "useAutoprompt": True,
                "numResults": 3,
                "contents": {"text": {"maxCharacters": 3500}},
            }
            resp = await client.post("https://api.exa.ai/search", headers=headers, json=payload)
            lat = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("results", []):
                    text = item.get("text", "")
                    docs.append(
                        ScrapedDocument(
                            source_engine="Exa Neural",
                            url=item.get("url", ""),
                            title=item.get("title", "Exa Result"),
                            content=text,
                            latency_ms=lat,
                            metadata={"score": item.get("score"), "publishedDate": item.get("publishedDate")},
                            tokens_estimated=len(text) // 4,
                        )
                    )
        except Exception as e:
            logger.warning(f"Erro ao extrair via Exa: {e}")
        return docs

    async def scrape_firecrawl(self, query: str, client: httpx.AsyncClient) -> list[ScrapedDocument]:
        """Extração estruturada em Markdown via Firecrawl SOTA."""
        if not self.firecrawl_key:
            return []
        t0 = time.perf_counter()
        docs: list[ScrapedDocument] = []
        try:
            headers = {"Authorization": f"Bearer {self.firecrawl_key}", "Content-Type": "application/json"}
            payload = {
                "query": query,
                "limit": 3,
                "scrapeOptions": {"formats": ["markdown"], "onlyMainContent": True},
            }
            resp = await client.post("https://api.firecrawl.dev/v1/search", headers=headers, json=payload)
            lat = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("data", []):
                    md = item.get("markdown", "") or item.get("description", "")
                    docs.append(
                        ScrapedDocument(
                            source_engine="Firecrawl SOTA",
                            url=item.get("url", ""),
                            title=item.get("title", "Firecrawl Scrape"),
                            content=md[:4000],
                            latency_ms=lat,
                            metadata={"metadata": item.get("metadata", {})},
                            tokens_estimated=len(md[:4000]) // 4,
                        )
                    )
        except Exception as e:
            logger.warning(f"Erro ao extrair via Firecrawl: {e}")
        return docs

    async def scrape_stealth_local(self, target_url: str) -> ScrapedDocument | None:
        """Raspagem stealth usando curl_cffi + Selectolax Lexbor + Trafilatura."""
        t0 = time.perf_counter()
        try:
            import trafilatura
            from curl_cffi import requests as cffi_requests
            from selectolax.lexbor import LexborHTMLParser

            session = cffi_requests.Session(impersonate="chrome124")
            resp = session.get(target_url, timeout=12)
            lat = (time.perf_counter() - t0) * 1000

            if resp.status_code == 200:
                clean_text = trafilatura.extract(resp.text, include_links=False, include_tables=True)
                parser = LexborHTMLParser(resp.text)
                title_node = parser.css_first("title")
                title = title_node.text() if title_node else target_url

                final_content = clean_text if clean_text else resp.text[:3000]
                return ScrapedDocument(
                    source_engine="curl_cffi + Selectolax + Trafilatura",
                    url=target_url,
                    title=title.strip(),
                    content=final_content,
                    latency_ms=lat,
                    metadata={"status_code": resp.status_code, "parser": "Lexbor C Engine"},
                    tokens_estimated=len(final_content) // 4,
                )
        except Exception as e:
            logger.warning(f"Erro na extração stealth local ({target_url}): {e}")
        return None

    async def execute_concurrent_extraction(
        self, query: str, specific_url: str | None = None
    ) -> ExtractionBatchResult:
        """Dispara todas as APIs de raspagem concorrentemente em asyncio.gather."""
        t_start = time.perf_counter()
        documents: list[ScrapedDocument] = []
        engines: set[str] = set()

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            tasks = [
                self.scrape_tavily(query, client),
                self.scrape_exa(query, client),
                self.scrape_firecrawl(query, client),
            ]
            if specific_url:
                tasks.append(self.scrape_stealth_local(specific_url))  # type: ignore

            results = await asyncio.gather(*tasks, return_exceptions=True)

            for res in results:
                if isinstance(res, list):
                    for doc in res:
                        documents.append(doc)
                        engines.add(doc.source_engine)
                elif isinstance(res, ScrapedDocument):
                    documents.append(res)
                    engines.add(res.source_engine)
                elif isinstance(res, Exception):
                    logger.error(f"Exceção capturada na malha: {res}")

        total_lat = (time.perf_counter() - t_start) * 1000
        return ExtractionBatchResult(
            timestamp=time.time(),
            query=query,
            total_documents=len(documents),
            engines_responded=list(engines),
            total_latency_ms=total_lat,
            documents=documents,
        )


async def main() -> None:
    mesh = ScientificScrapingMesh()
    print("🚀 DISPARANDO MALHA DE EXTRAÇÃO CIENTÍFICA COM TODAS AS APIS AUTENTICADAS...")
    query = "Python 3.12 3.13 high performance LLM inference uvloop vLLM SGLang Groq 2026"
    sample_url = "https://peps.python.org/pep-0703/"

    result = await mesh.execute_concurrent_extraction(query, specific_url=sample_url)
    print(f"\n✅ Extração Concluída em {result.total_latency_ms:.1f}ms!")
    print(f"📊 Total de Documentos Extraídos: {result.total_documents}")
    print(f"🌐 Motores que Responderam: {', '.join(result.engines_responded)}")

    output_file = HUB_ROOT / "src" / "extracted_scientific_data.json"
    data_dict = {
        "timestamp": result.timestamp,
        "query": result.query,
        "total_documents": result.total_documents,
        "engines_responded": result.engines_responded,
        "total_latency_ms": result.total_latency_ms,
        "documents": [asdict(d) for d in result.documents],
    }
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data_dict, f, indent=2, ensure_ascii=False)
    print(f"💾 Dados salvos em: {output_file}")


if __name__ == "__main__":
    asyncio.run(main())
