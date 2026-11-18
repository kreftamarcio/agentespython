---
name: cpp-nanobind-duckdb-extreme
description: "Engenharia de alta performance com C++20, Nanobind para interop Python zero-copy, SIMD AVX2/AVX-512 e ingestão colunar massiva no DuckDB Parquet Zstd."
---

# ⚡ C++ Nanobind & DuckDB High-Performance Interop

Skill especializada na aceleração de kernels computacionais e pipelines de dados de inteligência artificial combinando C++20 com Nanobind e análise colunar vetorial com DuckDB.

## Capacidades Técnicas

1. **Nanobind Zero-Copy Interop:**
   - Substituição de pybind11 por Nanobind, reduzindo overhead de runtime em 4x a 10x e tamanho do binário compilado em até 80%.
   - Troca de tensores e buffers de memória direta sem serialização ou cópia no heap via `nb::ndarray`.

2. **Vetorização SIMD de Baixo Nível:**
   - Operações analíticas e de atenção vetorial utilizando intrinsics AVX2 e AVX-512.
   - Redução de latência por token em pipelines de pré-processamento.

3. **Arquitetura Analítica Colunar com DuckDB:**
   - Consultas SQL analíticas em bases DuckDB com particionamento Parquet Zstd nível 19.
   - Cruzamento de métricas de telemetria, logs de modelos e benchmarks em tempo real sem contenção de concorrência.
