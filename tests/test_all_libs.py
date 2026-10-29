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

