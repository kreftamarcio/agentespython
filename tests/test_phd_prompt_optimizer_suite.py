"""
test_phd_prompt_optimizer_suite.py
==================================
Validação formal do compilador de prompt PhD 100k% e integridade do arquivo.
"""

from pathlib import Path
from src.phd_prompt_100k_optimizer import PhDPrompt100kCompiler, TARGET_PROMPT_FILE


def test_phd_prompt_compilation():
    compiler = PhDPrompt100kCompiler()
    report = compiler.generate_and_save()

    assert report.total_characters > 5000
    assert report.estimated_tokens > 1000
    assert report.static_prefix_characters > 1000
    assert len(report.sha256_hash) == 64
    assert Path(report.target_path).exists()


def test_target_prompt_file_content():
    assert TARGET_PROMPT_FILE.exists()
    content = TARGET_PROMPT_FILE.read_text(encoding="utf-8")

    assert "<SYSTEM_PHD_MINER_SOTA_2026>" in content
    assert "PEP 703" in content
    assert "PEP 744" in content
    assert "FlashAttention-3" in content
    assert "Borda-Count" in content
    assert "ColPali" in content
    assert "ast.parse()" in content
    assert "</SYSTEM_PHD_MINER_SOTA_2026>" in content

