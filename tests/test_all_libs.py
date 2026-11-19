"""
TEST SUITE: 6 BIBLIOTECAS DO UV WORKSPACE (LATAM REFERENCE)
============================================================
"""

from ai_repo_scraper import RepoTokenCompressor
from auth_sentinel import mask_key
from extreme_stealth_crawl import FastHTMLDoc
from gemini_tank_core import DuckDBAnalyticsTool
from sovereign_voice import SovereignVoiceEngine
from tri_engine_router import RouterTelemetryRecorder


def test_extreme_stealth_crawl_parser():
    html = "<html><body><div class='titleline'><a>Notícia 1</a><a>Notícia 2</a></div></body></html>"
    doc = FastHTMLDoc(html)
    titles = doc.css(".titleline > a")
    assert titles == ["Notícia 1", "Notícia 2"]
    assert doc.init_time_ms >= 0.0


def test_duckdb_analytics_tool():
    res = DuckDBAnalyticsTool.query("SELECT 42 as answer, 'latency_ok' as status")
    assert "42" in res
    assert "latency_ok" in res

    # Test parameterized query
    res_param = DuckDBAnalyticsTool.query("SELECT ? as headline, ? as count", ["We're testing", 99])
    assert "We're testing" in res_param
    assert "99" in res_param


def test_ai_repo_scraper_token_estimator():
    text = "Hello world from the Python War Tank AI Hub."
    tokens = RepoTokenCompressor.estimate_tokens(text)
    assert tokens > 0
    assert tokens == len(text) // 4


def test_auth_sentinel_mask_key():
    assert mask_key(None) == "NÃO CONFIGURADO"
    assert mask_key("short") == "sh***rt"
    assert mask_key("supersecretlongkey12345") == "supe...2345"


def test_router_telemetry_recorder(tmp_path):
    db_file = str(tmp_path / "test_telemetry.duckdb")
    recorder = RouterTelemetryRecorder(db_path=db_file)
    recorder.record_call("call-1", "Google", "gemini-3-flash", 10, 20, 150.5)
    df = recorder.get_summary_polars()
    assert df.shape[0] == 1
    assert df["provider"][0] == "Google"
    assert df["total_calls"][0] == 1


def test_sovereign_voice_init():
    engine = SovereignVoiceEngine(groq_api_key="mock_key")
    assert engine.api_key == "mock_key"


def test_fast_html_doc_attributes_and_links():
    html = '<div id="main"><a href="https://example.com" class="link">Clique aqui</a></div>'
    doc = FastHTMLDoc(html)
    assert doc.css_first("#main") == "Clique aqui"
    assert doc.attributes("a", "class") == ["link"]
    assert doc.links() == ["https://example.com"]


def test_shannon_entropy_and_sanitization():
    code = """
    # MIT License
    # Copyright (c) 2026 Test
    def compute_sum(a, b):
        return a + b
    """
    cleaned = RepoTokenCompressor.sanitize_block(code)
    assert "MIT License" not in cleaned
    assert "compute_sum" in cleaned
    entropy = RepoTokenCompressor.compute_shannon_entropy(cleaned)
    assert entropy > 2.0


def test_duckdb_query_polars_zero_copy():
    import polars as pl

    df_input = pl.DataFrame({"id": [1, 2, 3], "val": [10.0, 20.0, 30.0]})
    df_res = DuckDBAnalyticsTool.query_polars(
        "SELECT AVG(val) as avg_val FROM df_input", df_input=df_input
    )
    assert df_res.shape == (1, 1)
    assert df_res["avg_val"][0] == 20.0


def test_tri_engine_router_init():
    from tri_engine_router import TriEngineRouter

    router = TriEngineRouter()
    assert router.primary_provider == "gemini"
    assert router.telemetry is not None


def test_auth_audit_report_generation():
    from auth_sentinel import ServiceHealthResult

    result = ServiceHealthResult(
        service_name="MockService",
        category="LLM",
        key_name="MOCK_KEY",
        masked_key="mo***ey",
        status="ONLINE",
        status_code=200,
        latency_ms=12.5,
        details="Operational",
    )
    assert result.service_name == "MockService"
    assert result.status_code == 200
    assert result.status == "ONLINE"


def test_planetary_world_tier_db():
    from pathlib import Path

    import duckdb

    db_path = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/router_telemetry.duckdb")
    con = duckdb.connect(str(db_path))
    count = con.execute("SELECT count(*) FROM planetary_python_world_tier").fetchone()[0]
    con.close()
    assert count >= 30
