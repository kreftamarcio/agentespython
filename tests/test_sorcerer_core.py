"""
TESTES UNITÁRIOS PARA SORCERER-CORE (MÉTODOS GLOBAIS DE IA 2026)
================================================================
"""

import pytest
from sorcerer_core import (
    AntiHallucinationEngine,
    AsyncComputeStream,
    EpistemicGrade,
    MultiHeadLatentAttention,
    RadixAttentionCache,
    fast_shannon_entropy,
    fp8_dequantize_vector,
    fp8_quantize_vector,
    fused_online_softmax,
    fused_rope_embedding,
)


def test_radix_attention_prefix_reuse():
    cache = RadixAttentionCache()
    prompt1 = ["Você", "é", "um", "PhD", "em", "Engenharia", "de", "IA", "e", "Software"]
    cache.insert(prompt1, kv_state={"cached_layers": 32})

    # Consulta com mesmo prefixo longo + continuação
    prompt2 = [
        "Você",
        "é",
        "um",
        "PhD",
        "em",
        "Engenharia",
        "de",
        "IA",
        "analise",
        "este",
        "código",
    ]
    node, matched_count, remaining = cache.match_prefix(prompt2)

    assert matched_count == 8  # "Você é um PhD em Engenharia de IA"
    assert remaining == ("analise", "este", "código")
    assert node.node_id != "root"
    assert cache.total_hits == 1

    telemetry = cache.get_telemetry()
    assert telemetry["total_tokens_saved"] == 8
    assert telemetry["hit_rate_pct"] == 100.0


def test_mla_memory_compression():
    mla = MultiHeadLatentAttention(hidden_dim=512, num_heads=8, head_dim=64, latent_dim=64)
    stats = mla.calculate_memory_stats(seq_len=4096, dtype_bytes=2)

    # Verificação de redução de VRAM comprovada
    assert stats.memory_savings_pct > 90.0
    assert "menor" in stats.vram_reduction_factor

    # Compressão de vetor
    hidden = [0.1] * 512
    latent = mla.compress_kv(hidden)
    assert len(latent) == 64

    # Descompressão on-the-fly
    k_heads, v_heads = mla.decompress_to_heads(latent)
    assert len(k_heads) == 8
    assert len(k_heads[0]) == 64


def test_fused_ops_numerical_stability():
    logits = [2.0, 1.0, 0.1, -1.0, 5.0]
    probs = fused_online_softmax(logits, temperature=1.0)

    # Soma das probabilidades deve ser exatamente 1.0
    assert abs(sum(probs) - 1.0) < 1e-6
    assert probs[4] > probs[0] > probs[1]

    # Entropia de Shannon
    entropy = fast_shannon_entropy(probs)
    assert entropy > 0.0

    # RoPE Rotary
    vec = [1.0, 0.5, 0.2, 0.8]
    rotated = fused_rope_embedding(vec, position=10, dim=4)
    assert len(rotated) == 4
    assert rotated != vec


def test_fp8_quantization_cycle():
    original = [0.12, -0.45, 0.89, -0.99, 0.0]
    quantized, scale = fp8_quantize_vector(original)
    recovered = fp8_dequantize_vector(quantized, scale)

    assert len(quantized) == len(original)
    for orig, rec in zip(original, recovered, strict=False):
        assert abs(orig - rec) < 0.02


@pytest.mark.asyncio
async def test_async_compute_stream():
    stream = AsyncComputeStream(max_workers=2, stream_name="test-stream")

    def heavy_math(n: int) -> int:
        return sum(i * i for i in range(n))

    result = await stream.execute_async(heavy_math, 10_000)
    assert result > 0

    telemetry = stream.get_stream_telemetry()
    assert telemetry["tasks_dispatched"] == 1
    assert telemetry["gil_block_eliminated"] is True
    stream.shutdown(wait=False)


def test_anti_hallucination_tri_factor():
    corpus = "O DeepSeek-V3 utiliza Multi-Head Latent Attention (MLA) com compressão de KV-cache para o espaço latente c_t^{KV} reduzindo a VRAM."
    engine = AntiHallucinationEngine()

    assertions = [
        "O DeepSeek-V3 utiliza Multi-Head Latent Attention para reduzir a VRAM.",  # Fato confirmado
        "O modelo comprime o KV-cache para um espaço latente.",  # Fato derivado/confirmado
        "O imperador romano Júlio César utilizava PyTorch no coliseu.",  # Ruído sintético / alucinação
    ]

    report = engine.verify_against_ground_truth(assertions, corpus)
    assert report.total_assertions == 3
    assert report.verified_facts >= 1
    assert report.pruned_hallucinations >= 1
    assert any(item.grade == EpistemicGrade.CONFIRMED_FACT for item in report.grounded_items)
    # A alucinação do Júlio César deve ter sido podada
    assert not any("Júlio César" in item.statement for item in report.grounded_items)
