from __future__ import annotations

import duckdb
import polars as pl
from loguru import logger


class DuckDBAnalyticsTool:
    """Ultra-fast in-memory SQL analytics over Polars DataFrames, CSVs, Parquet and JSON files."""

    @staticmethod
    def query(sql: str, params: list | dict | tuple | None = None) -> str:
        conn = duckdb.connect()
        try:
            logger.debug(f"[DuckDBTool] Executing SQL: {sql} with params: {params}")
            rel = conn.sql(sql, params=params) if params is not None else conn.sql(sql)
            if rel is None:
                return "Empty query relation"
            return str(rel.pl())
        except Exception as e:
            logger.error(f"[DuckDBTool] Query failed: {e}")
            return f"DuckDB SQL Error: {str(e)}"
        finally:
            conn.close()

    @staticmethod
    def query_polars(sql: str, **tables: pl.DataFrame) -> pl.DataFrame:
        """Query directly against Polars DataFrames in memory with zero serialization overhead."""
        conn = duckdb.connect()
        try:
            for name, df in tables.items():
                conn.register(name, df)
            rel = conn.query(sql)
            if rel is None:
                return pl.DataFrame()
            return rel.pl()
        finally:
            conn.close()


class StealthScrapeTool:
    """Tool for scraping clean markdown without Cloudflare bot triggers."""

    @staticmethod
    def scrape(url: str) -> str:
        from extreme_stealth_crawl import StealthCrawler

        crawler = StealthCrawler()
        page = crawler.fetch(url)
        return page.markdown
