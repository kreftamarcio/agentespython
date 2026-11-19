"""
agentespython.news_clipping
===========================
Hub em tempo real de extração de notícias, clipagens jornalísticas e raspagem
de alta velocidade em Python (RSS/Atom + Google News RSS + Tavily News +
Trafilatura + Selectolax + YAKE).
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import feedparser
import httpx
import trafilatura
import yake
from dotenv import dotenv_values
from selectolax.lexbor import LexborHTMLParser as HTMLParser

HUB_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH = HUB_ROOT / ".env"

DEFAULT_RSS_FEEDS: dict[str, str] = {
    "hacker_news": "https://hnrss.org/frontpage",
    "bbc_tech": "https://feeds.bbci.co.uk/news/technology/rss.xml",
    "g1_tech": "https://g1.globo.com/rss/g1/tecnologia/",
}


@dataclass
class NewsItem:
    """Registro estruturado de notícia/clipagem extraída."""

    title: str
    url: str
    source: str
    published: str = ""
    summary: str = ""
    keywords: list[str] = field(default_factory=list)


class NewsClippingHub:
    """Motor assíncrono de clipagem jornalística e extração de artigos em tempo real."""

    def __init__(self, env_path: Path = ENV_PATH) -> None:
        env = dotenv_values(env_path) if env_path.exists() else {}
        self.tavily_key = env.get("TAVILY_API_KEY", "")
        self.kw_extractor = yake.KeywordExtractor(lan="pt", n=2, top=5)

    def extract_keywords(self, text: str) -> list[str]:
        if not text.strip():
            return []
        return [kw for kw, _score in self.kw_extractor.extract_keywords(text[:3000])]

    async def fetch_rss(
        self,
        feed_url: str,
        source_name: str = "rss",
        limit: int = 5,
    ) -> list[NewsItem]:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            resp = await client.get(feed_url, headers={"User-Agent": "AgentesPythonNewsHub/1.0"})
            resp.raise_for_status()
        parsed = feedparser.parse(resp.text)
        items: list[NewsItem] = []
        for entry in parsed.entries[:limit]:
            title = str(entry.get("title", "")).strip()
            link = str(entry.get("link", "")).strip()
            published = str(entry.get("published", "")).strip()
            summary = HTMLParser(str(entry.get("summary", ""))).text(strip=True)[:300]
            items.append(
                NewsItem(
                    title=title,
                    url=link,
                    source=source_name,
                    published=published,
                    summary=summary,
                    keywords=self.extract_keywords(f"{title}. {summary}"),
                )
            )
        return items

    async def search_google_news_rss(
        self,
        query: str,
        lang: str = "pt-BR",
        country: str = "BR",
        limit: int = 5,
    ) -> list[NewsItem]:
        q = quote_plus(query)
        url = f"https://news.google.com/rss/search?q={q}&hl={lang}&gl={country}&ceid={country}:{lang.split('-')[0]}"
        return await self.fetch_rss(url, source_name=f"google_news:{query}", limit=limit)

    async def search_tavily_news(self, query: str, limit: int = 5) -> list[NewsItem]:
        if not self.tavily_key:
            return []
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": self.tavily_key,
                    "query": query,
                    "topic": "news",
                    "max_results": limit,
                },
            )
            if resp.status_code != 200:
                return []
            data = resp.json()
        items: list[NewsItem] = []
        for r in data.get("results", [])[:limit]:
            title = str(r.get("title", "")).strip()
            snippet = str(r.get("content", "")).strip()[:300]
            items.append(
                NewsItem(
                    title=title,
                    url=str(r.get("url", "")),
                    source="tavily_news",
                    published=str(r.get("published_date", "")),
                    summary=snippet,
                    keywords=self.extract_keywords(f"{title}. {snippet}"),
                )
            )
        return items

    async def extract_article(self, url: str) -> dict[str, Any]:
        """Extrai texto limpo e metadados de uma URL jornalística via Trafilatura + Selectolax."""
        async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            html = resp.text
        text = trafilatura.extract(html, include_comments=False, include_tables=True) or ""
        if not text:
            text = HTMLParser(html).text(strip=True)[:4000]
        return {
            "url": url,
            "status_code": resp.status_code,
            "chars": len(text),
            "text": text,
            "keywords": self.extract_keywords(text),
        }

    async def clip_realtime(self, query: str, limit_per_source: int = 5) -> dict[str, Any]:
        """Executa clipagem paralela (Google News RSS + Tavily News) com deduplicação por URL."""
        gnews_task = self.search_google_news_rss(query, limit=limit_per_source)
        tavily_task = self.search_tavily_news(query, limit=limit_per_source)
        gnews_items, tavily_items = await asyncio.gather(gnews_task, tavily_task, return_exceptions=True)

        combined: list[NewsItem] = []
        seen_urls: set[str] = set()
        for batch in (gnews_items, tavily_items):
            if isinstance(batch, BaseException):
                continue
            for item in batch:
                if item.url and item.url not in seen_urls:
                    seen_urls.add(item.url)
                    combined.append(item)

        return {
            "query": query,
            "total_clipped": len(combined),
            "items": combined,
        }


def clip_news(query: str, limit_per_source: int = 5) -> dict[str, Any]:
    """Atalho síncrono para clipagem jornalística em tempo real no /agentespython."""
    return asyncio.run(NewsClippingHub().clip_realtime(query=query, limit_per_source=limit_per_source))
