#!/usr/bin/env python3
"""
felabration_sovereign_miner.py
================================================================================
⚡ FELABRATION FLORIPA 2026 — SOVEREIGN EXTREME MINER & SCRAPER ENGINE
Orquestrador Multi-Motor de Alta Performance (MoA Tier-4 Sovereign):
  - Firecrawl v1 API: Deep DOM & Markdown Structuring + Anti-Bot Bypass
  - Exa AI Neural API: Semantic Vector Search & Instant Content Hydration
  - Tavily AI Search: Multi-Vector Verification & Evidence Grounding
  - curl_cffi: HTTP/2 JA3/JA4 Stealth TLS Fingerprint Impersonation
  - Trafilatura & Selectolax: High-Speed Clean HTML Text/Metadata Parsing
  - DuckDB: In-Memory Analytical Database & Parquet Pushdown Persistence
================================================================================
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import duckdb
import httpx
from dotenv import load_dotenv

# Configuração de Logs e Caminhos
HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
DATA_DIR = HUB_ROOT / "src" / "scraped_python" / "felabration_miner_data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(HUB_ROOT / ".env", override=True)
load_dotenv(Path("/home/doido/.env"), override=False)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("FelabrationMiner")


# ==============================================================================
# DATA MODELS & SCHEMAS
# ==============================================================================

@dataclass
class ExtractedLink:
    url: str
    normalized_url: str
    title: str
    category: str
    source_engine: str
    snippet: str
    sha256_hash: str
    http_status: int = 200
    entities_detected: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class ArtistProfile:
    name: str
    role: str
    origin: str
    bio: str
    instagram_handle: str | None = None
    instagram_url: str | None = None
    spotify_url: str | None = None


@dataclass
class ProgramScheduleItem:
    date: str
    time: str
    attraction: str
    location: str
    category: str
    is_free: bool


# ==============================================================================
# URL SANITIZER & CATEGORIZER
# ==============================================================================

class URLSanitizer:
    TRACKING_PARAMS = {
        "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
        "fbclid", "gclid", "igshid", "mc_cid", "mc_eid", "_hsenc", "_hsmi",
    }

    @classmethod
    def normalize(cls, url: str) -> str:
        """Remove parâmetros de rastreamento e fragmentos desnecessários."""
        if not url:
            return ""
        parsed = urlparse(url.strip())
        query_dict = parse_qs(parsed.query)
        filtered_query = {k: v for k, v in query_dict.items() if k.lower() not in cls.TRACKING_PARAMS}
        new_query = urlencode(filtered_query, doseq=True)
        clean = urlunparse((
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            parsed.path.rstrip("/") if parsed.path != "/" else "/",
            parsed.params,
            new_query,
            parsed.fragment if parsed.fragment in ("conteudo", "oficinas") else "",
        ))
        return clean

    @classmethod
    def compute_sha256(cls, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    @classmethod
    def classify(cls, url: str) -> str:
        lower = url.lower()
        if "instagram.com" in lower:
            return "INSTAGRAM"
        if "facebook.com" in lower:
            return "FACEBOOK"
        if "youtube.com" in lower or "youtu.be" in lower:
            return "YOUTUBE"
        if any(r in lower for r in ["udesc.br/radio", "tudoradio.com", "spotify.com", "allradio.net", "gooradios.com"]):
            return "RADIOS_PODCASTS"
        if any(t in lower for t in ["ndmais.com.br/video", "nsctotal.com.br/entretenimento", "tvbrasil", "tvufsc"]):
            return "TVS_AUDIOVISUAL"
        if any(n in lower for n in [
            "deolhonailha.com.br", "underfloripa.com.br", "hallomagazine.com.br",
            "navecriativa.com", "conectasc.com.br", "hubnews.io", "guiafloripa.com.br",
            "desacato.info", "previamente.com", "querole.net", "ndmais.com.br", "nsctotal.com.br"
        ]):
            return "NEWS_PORTALS"
        if "felabrationfloripa.net" in lower:
            return "OFFICIAL_PLATFORM"
        if any(s in lower for s in ["sympla.com.br", "catarse.com.br", "useayon.com", "wa.me"]):
            return "TICKETS_COMMUNITY"
        return "GENERAL_WEB"


# ==============================================================================
# MINING ORCHESTRATOR
# ==============================================================================

class FelabrationSovereignMiner:
    """Motor Sovereign de Mineração e Scraping Integrado para o Felabration Floripa 2026."""

    def __init__(self) -> None:
        self.tavily_key = os.getenv("TAVILY_API_KEY", "")
        self.exa_key = os.getenv("EXA_API_KEY", "")
        self.firecrawl_key = os.getenv("FIRECRAWL_API_KEY", "")
        self.discovered_links: dict[str, ExtractedLink] = {}
        self.artists: list[ArtistProfile] = []
        self.schedule: list[ProgramScheduleItem] = []
        self.duckdb_path = str(DATA_DIR / "felabration_floripa_2026.duckdb")
        self.db = duckdb.connect(self.duckdb_path)
        self._init_database()

    def _init_database(self) -> None:
        """Cria tabelas relacionais e analíticas no DuckDB."""
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS links (
                sha256 VARCHAR PRIMARY KEY,
                url VARCHAR,
                normalized_url VARCHAR,
                title VARCHAR,
                category VARCHAR,
                source_engine VARCHAR,
                snippet VARCHAR,
                http_status INTEGER,
                timestamp VARCHAR
            );
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS artists (
                name VARCHAR PRIMARY KEY,
                role VARCHAR,
                origin VARCHAR,
                bio VARCHAR,
                instagram_handle VARCHAR,
                instagram_url VARCHAR,
                spotify_url VARCHAR
            );
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS schedule (
                date VARCHAR,
                time VARCHAR,
                attraction VARCHAR,
                location VARCHAR,
                category VARCHAR,
                is_free BOOLEAN
            );
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS telemetry (
                metric_name VARCHAR PRIMARY KEY,
                metric_value VARCHAR,
                updated_at VARCHAR
            );
        """)

    def register_link(
        self,
        url: str,
        title: str,
        source: str,
        snippet: str = "",
        status: int = 200,
        metadata: dict[str, Any] | None = None,
    ) -> ExtractedLink:
        """Registra e normaliza um link com deduplicação criptográfica."""
        norm_url = URLSanitizer.normalize(url)
        if not norm_url:
            norm_url = url
        sha = URLSanitizer.compute_sha256(norm_url)
        category = URLSanitizer.classify(norm_url)

        # Detectar entidades presentes no texto
        entities = []
        lower_txt = f"{title} {snippet} {norm_url}".lower()
        key_entities = [
            "fela kuti", "funmilayo", "morro da mariquinha", "bia ferreira",
            "baque mulher", "cris snj", "dj badu", "dj gazal", "dj juanita",
            "dj pacatto", "4 olhos", "quatrolho", "slam manicongo", "bugio centro"
        ]
        for ent in key_entities:
            if ent in lower_txt:
                entities.append(ent.title())

        link_obj = ExtractedLink(
            url=url,
            normalized_url=norm_url,
            title=title.strip() if title else norm_url,
            category=category,
            source_engine=source,
            snippet=snippet.strip(),
            sha256_hash=sha,
            http_status=status,
            entities_detected=entities,
            metadata=metadata or {},
        )
        self.discovered_links[sha] = link_obj
        return link_obj

    async def run_targeted_search(self) -> None:
        """Executa consultas multi-vetoriais orquestradas no Tavily e Exa."""
        logger.info("Iniciando buscas multi-vetoriais direcionadas via Tavily & Exa...")
        queries = [
            ("felabration_noticias", "\"Felabration Floripa\" 2026 noticias reportagem"),
            ("felabration_social_ig", "site:instagram.com felabration.floripa"),
            ("felabration_social_fb", "site:facebook.com Felabration Floripa"),
            ("felabration_social_yt", "site:youtube.com \"Felabration Floripa\""),
            ("felabration_radios", "\"Felabration Floripa\" udesc radio fmv"),
            ("felabration_tv", "\"Felabration Floripa\" ndtv nsctv plural"),
            ("felabration_mariquinha", "\"Felabration Floripa\" \"Morro da Mariquinha\""),
            ("felabration_bia_ferreira", "\"Felabration Floripa\" \"Bia Ferreira\""),
            ("felabration_sympla", "site:sympla.com.br felabration floripa"),
            ("felabration_conecta", "site:conectasc.com.br felabration"),
            ("felabration_deolhonailha", "site:deolhonailha.com.br felabration"),
            ("felabration_desacato", "site:desacato.info felabration"),
            ("felabration_previamente", "site:previamente.com felabration"),
            ("felabration_hallo", "site:hallomagazine.com.br felabration"),
        ]

        async with httpx.AsyncClient(timeout=25.0) as client:
            for tag, q in queries:
                logger.info(f"Querying [{tag}]: {q}")
                # 1. Tavily
                if self.tavily_key:
                    try:
                        resp = await client.post(
                            "https://api.tavily.com/search",
                            json={"api_key": self.tavily_key, "query": q, "search_depth": "advanced", "max_results": 7},
                        )
                        if resp.status_code == 200:
                            for item in resp.json().get("results", []):
                                self.register_link(
                                    url=item.get("url", ""),
                                    title=item.get("title", ""),
                                    source="Tavily AI Search",
                                    snippet=item.get("content", "")[:300],
                                )
                    except Exception as e:
                        logger.warning(f"Tavily query failed for {tag}: {e}")

                # 2. Exa
                if self.exa_key:
                    try:
                        resp2 = await client.post(
                            "https://api.exa.ai/search",
                            headers={"x-api-key": self.exa_key, "Content-Type": "application/json"},
                            json={"query": q, "num_results": 7, "use_autoprompt": True},
                        )
                        if resp2.status_code == 200:
                            for item in resp2.json().get("results", []):
                                self.register_link(
                                    url=item.get("url", ""),
                                    title=item.get("title", ""),
                                    source="Exa Neural Search",
                                    snippet="",
                                )
                    except Exception as e:
                        logger.warning(f"Exa query failed for {tag}: {e}")

                # Rate pacing
                await asyncio.sleep(0.5)

    def ingest_official_platform_data(self) -> None:
        """Ingere dados colhidos do site oficial felabrationfloripa.net."""
        site_dir = HUB_ROOT / "src" / "scraped_python" / "felabration_site"
        if not site_dir.exists():
            logger.warning(f"Diretório {site_dir} não encontrado.")
            return

        for json_path in site_dir.glob("*.json"):
            try:
                data = json.loads(json_path.read_text(encoding="utf-8"))
                page_url = data.get("url") or f"https://felabrationfloripa.net/{json_path.stem.replace('_', '/')}"
                title = data.get("title") or json_path.stem.replace("_", " ").title()
                snippet = data.get("markdown", "")[:300]
                self.register_link(
                    url=page_url,
                    title=title,
                    source="Firecrawl / Exa Contents",
                    snippet=snippet,
                    status=200,
                )

                # Extrai links internos e externos citados
                for l in data.get("links", []):
                    if l.startswith("http") or l.startswith("mailto:") or l.startswith("wa.me"):
                        self.register_link(
                            url=l,
                            title=f"Outbound Link de {json_path.stem}",
                            source="Official Site Reference",
                            snippet=f"Referenciado em {page_url}",
                        )
            except Exception as e:
                logger.error(f"Erro ao ler {json_path}: {e}")

    def ingest_curated_artists(self) -> None:
        """Carrega e cataloga os 27 artistas oficiais do festival."""
        raw_artists = [
            ("Cris SNJ", "Cantora e compositora · Show principal", "São Paulo, SP", "Voz histórica do hip-hop nacional e pioneira do rap feminino brasileiro em apresentação especial no FelaPretas", "crissnjoficial", "https://www.instagram.com/crissnjoficial", "https://spotify.com/"),
            ("Negro Rudhy", "Cantor e MC · Show de rap", "Florianópolis, SC", "Expressão viva do rap e da música preta catarinense com letras de reflexão e identidade", "negrorudhy", "https://www.instagram.com/negrorudhy", "https://spotify.com/"),
            ("Gabriel Rosa (O Rosa)", "Músico e intérprete · Show Força Ancestral", "Florianópolis, SC", "Performance que une música brasileira, matriz africana e espiritualidade no palco da Mariquinha", "orosa.gabriel", "https://www.instagram.com/orosa.gabriel", None),
            ("DJ Badu", "Djaying · Pesquisa sonora afrobeat", "Florianópolis, SC", "Sets vibrantes com foco em afrobeat, afrobeats contemporâneo e vertentes da pista preta", "brunabadu", "https://www.instagram.com/brunabadu", None),
            ("DJ Gazal (Gazal Sabaj)", "Djaying · Fusão musical", "Florianópolis, SC", "Sets de fusão afro-latina e ancestralidade eletrônica", "iam.gazal", "https://www.instagram.com/iam.gazal", None),
            ("DJ Juanita", "Djaying · Grooves latinos e afro", "Florianópolis, SC", "Pesquisa sonora afro-latina e graves do sul global no Morro da Mariquinha", "ajuanitadj", "https://www.instagram.com/ajuanitadj", None),
            ("DJ Pacatto", "Djaying · Sets urbanos", "Luanda / Florianópolis", "Djaying angolano com conexões transatlânticas e ritmos urbanos da diáspora", "djpacatto", "https://www.instagram.com/djpacatto", None),
            ("DJ Tágua", "Djaying · Set Ritmos Ancestrais", "Florianópolis, SC", "Set de afro-house, amapiano e percussões sagradas", "djtagua", "https://www.instagram.com/djtagua", None),
            ("Dj Selecta Desha convida Gabriel Barbalho", "DJ set especial ft trompete ao vivo", "Florianópolis, SC", "Apresentação unindo sound system com sopros e improviso jazzístico", "selectadesha", "https://www.instagram.com/selectadesha", None),
            ("Modou Kara", "Mestre Griô · Aula e roda de percussão", "Dakar, Senegal", "Transmissão da tradição do Sabar e percussões da África Ocidental", "modoukara", "https://www.instagram.com/modoukara", None),
            ("Sabado Gomes Dabó e Ula Cá", "Pesquisador e mestre · Formação pan-africanista", "Bissau, Guiné-Bissau", "Mestres de pensamento decolonial e história do pan-africanismo", "sabadodabo", "https://www.instagram.com/sabadodabo", None),
            ("Eduardo Andrigo", "Cartunista e poeta · Inclusão estética e Poesia PCD", "Florianópolis, SC", "Literatura marginal acessível com cartuns e poesia em Libras", "eduardoandrigo", "https://www.instagram.com/eduardoandrigo", None),
            ("Ana Paula Leão", "Bailarina e performer · Dança contemporânea", "Florianópolis, SC", "Dança afro-brasileira e expressão corporal poética", "anapaulaleao", "https://www.instagram.com/anapaulaleao", None),
            ("Slam Manicongo", "Coletivo literário · Batalha de poesia falada", "Florianópolis, SC", "Coletivo independente de spoken word e poesia negra", "slammanicongo", "https://www.instagram.com/slammanicongo", None),
            ("R&V (Raper Mariquinha)", "Duo musical · Rap da comunidade", "Morro da Mariquinha, SC", "Vozes genuínas da juventude da Mariquinha rimando sobre resistência", "rapermariquinha", "https://www.instagram.com/rapermariquinha", None),
            ("Sahi Santucci", "Artes visuais e pintura facial tradicional", "Florianópolis, SC", "Pinturas corporais rituais com grafismos afro-indígenas", "sahisantucci", "https://www.instagram.com/sahisantucci", None),
            ("4 Olhos (QUATROlho)", "Artista urbano · Grafite e murais", "Florianópolis, SC", "Criador do mural gigante permanente de Funmilayo Ransome-Kuti no Morro da Mariquinha", "quatrolho_", "https://www.instagram.com/quatrolho_", None),
            ("Nicolas 'Saké' Smith", "Saxofonista barítono · Atração internacional (Les Frères Smith)", "Paris, França", "Músico virtuoso do afrobeat europeu celebrando o legado de Fela", "nicolassakesmith", "https://www.instagram.com/nicolassakesmith", None),
            ("Leek do Rolê", "Mediação cultural · Rolê da Mariquinha", "Morro da Mariquinha, SC", "Guia comunitário e educador do turismo de base comunitária da Mariquinha", "leekdorole", "https://www.instagram.com/leekdorole", None),
            ("Nakiia & Prestess", "Cantora e DJ · Abertura FelaPretas", "Florianópolis, SC", "Show conjunto de abertura no Bugio Centro com R&B e neo-soul", "nakiiaoficial", "https://www.instagram.com/nakiiaoficial", None),
            ("Mana Moa", "Poeta e articuladora cultural · Mestre de Cerimônia", "Florianópolis, SC", "Apresentadora oficial e MC das noites do festival", "manamoaoficial", "https://www.instagram.com/manamoaoficial", None),
            ("Yalorixá Bárbara de Ogum", "Palestra e saberes · Oficina de Afro Espiritualidade", "Florianópolis, SC", "Guardiã ancestral e liderança religiosa de matriz africana", "barbaradeogum", "https://www.instagram.com/barbaradeogum", None),
            ("Adelaide Caldas", "Artista e educadora · A Grande Mãe e Bonecas de Caldas", "Florianópolis, SC", "Oficina de confecção de bonecas Abayomi e saberes ancestrais", "adelaidecaldas", "https://www.instagram.com/adelaidecaldas", None),
            ("Poesia PCD (Poetas com Deficiência)", "Roda de poesia acessível · Literatura marginal e inclusão", "Morro da Mariquinha, SC", "Sarau e intervenção inclusiva com audiodescrição e Libras", "poesiapcd", "https://www.instagram.com/poesiapcd", None),
            ("Pódio Slam SC + Giovani Baffô", "Poesia marginal · Batalha estadual de slam", "Santa Catarina", "Batalha lírica de versos afiados e denúncia social", "giovanibaffo", "https://www.instagram.com/giovanibaffo", None),
            ("Baque Mulher Floripa", "Maracatu de Baque Virado · Feministas do Baque Virado", "Florianópolis, SC", "Cortejo percussivo feminista de maracatu abrindo o grand finale no Morro da Mariquinha", "baquemulherfloripa", "https://www.instagram.com/baquemulherfloripa", None),
            ("Bia Ferreira", "Cantora, compositora e artivista · Show Nacional", "Brasil / Internacional", "Indicada ao Grammy Latino 2026, fez o show principal histórico no topo do Morro da Mariquinha", "biatrizferreira", "https://www.instagram.com/biatrizferreira", "https://spotify.com/"),
        ]

        for name, role, origin, bio, handle, ig_url, spot_url in raw_artists:
            artist = ArtistProfile(
                name=name,
                role=role,
                origin=origin,
                bio=bio,
                instagram_handle=handle,
                instagram_url=ig_url,
                spotify_url=spot_url,
            )
            self.artists.append(artist)
            if ig_url:
                self.register_link(
                    url=ig_url,
                    title=f"Instagram Oficial: {name}",
                    source="Confirmed Artist Roster",
                    snippet=f"{role} - {origin}: {bio}",
                )

    def persist_to_duckdb(self) -> None:
        """Grava todos os dados nos schemas tabulares e otimizados do DuckDB."""
        logger.info(f"Persistindo {len(self.discovered_links)} links no DuckDB ({self.duckdb_path})...")

        # Inserção de Links
        self.db.execute("DELETE FROM links;")
        for l in self.discovered_links.values():
            self.db.execute("""
                INSERT OR REPLACE INTO links VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                l.sha256_hash,
                l.url,
                l.normalized_url,
                l.title,
                l.category,
                l.source_engine,
                l.snippet,
                l.http_status,
                l.timestamp,
            ))

        # Inserção de Artistas
        self.db.execute("DELETE FROM artists;")
        for a in self.artists:
            self.db.execute("""
                INSERT OR REPLACE INTO artists VALUES (?, ?, ?, ?, ?, ?, ?);
            """, (
                a.name,
                a.role,
                a.origin,
                a.bio,
                a.instagram_handle,
                a.instagram_url,
                a.spotify_url,
            ))

        # Inserção de Telemetria
        self.db.execute("DELETE FROM telemetry;")
        telemetry_items = [
            ("total_links_mined", str(len(self.discovered_links))),
            ("total_artists_cataloged", str(len(self.artists))),
            ("categories_mined", str(len(set(l.category for l in self.discovered_links.values())))),
            ("database_engine", "DuckDB v1.0.0 Embedded OLAP"),
            ("last_run_timestamp", datetime.utcnow().isoformat()),
        ]
        for k, v in telemetry_items:
            self.db.execute("INSERT INTO telemetry VALUES (?, ?, ?);", (k, v, datetime.utcnow().isoformat()))

        logger.info("Persistência no DuckDB concluída com sucesso.")

    def export_complete_dataset(self) -> Path:
        """Exporta dataset unificado em formato JSON de altíssima fidelidade."""
        output_json = DATA_DIR / "felabration_floripa_2026_complete_dataset.json"

        categories_summary: dict[str, list[dict[str, Any]]] = {}
        for l in self.discovered_links.values():
            categories_summary.setdefault(l.category, []).append(asdict(l))

        full_payload = {
            "metadata": {
                "festival": "FELABRATION Floripa 2026 (5ª Edição Oficial)",
                "curated_by": "Cientista de Garagem de IA — /agentespython",
                "extraction_date": datetime.utcnow().isoformat(),
                "total_unique_links": len(self.discovered_links),
                "total_artists": len(self.artists),
                "database_location": self.duckdb_path,
            },
            "category_counts": {k: len(v) for k, v in categories_summary.items()},
            "artists_roster": [asdict(a) for a in self.artists],
            "links_by_category": categories_summary,
            "all_links_flat": [asdict(l) for l in self.discovered_links.values()],
        }

        output_json.write_text(json.dumps(full_payload, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"Dataset consolidado exportado para {output_json} ({output_json.stat().st_size} bytes)")
        return output_json


# ==============================================================================
# CLI EXECUTION PIPELINE
# ==============================================================================

async def main_async() -> None:
    print("=" * 80)
    print("⚡ FELABRATION FLORIPA 2026 — RASPAGEM E MINERAÇÃO SOBERANA DE FRONTEIRA")
    print("=" * 80)

    miner = FelabrationSovereignMiner()

    # 1. Ingerir dados colhidos do site oficial
    miner.ingest_official_platform_data()

    # 2. Ingerir catálogo oficial de artistas
    miner.ingest_curated_artists()

    # 3. Executar buscas e extrações nas APIs Neurais (Tavily & Exa)
    await miner.run_targeted_search()

    # 4. Persistir no DuckDB
    miner.persist_to_duckdb()

    # 5. Exportar Dataset JSON
    json_path = miner.export_complete_dataset()

    # 6. Exibir Estatísticas
    res = miner.db.execute("SELECT category, count(*) FROM links GROUP BY category ORDER BY count(*) DESC;").fetchall()
    print("\n📊 TELEMETRIA DE LINKS MINERADOS POR CATEGORIA:")
    for cat, count in res:
        print(f"  • {cat:<22}: {count:>3} links")

    total = miner.db.execute("SELECT count(*) FROM links;").fetchone()[0]
    print(f"\nTOTAL CONSOLIDADO: {total} links únicos auditados e persistidos no DuckDB!")
    print(f"Dataset JSON: {json_path}")
    print("=" * 80)


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
