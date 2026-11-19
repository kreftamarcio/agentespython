#!/usr/bin/env python3
"""⚡ Kaggle Hub Extractor & Multi-Platform Competitive Harvester (Agentes Power 2026 SOTA).

Extrai de forma 100% legal, cirúrgica e sem desperdício de tokens:
1. Kaggle Models SOTA (Gemma 4, Qwen 3, Llama 3.1, DINOv2)
2. Kaggle Metrics Suite (Implementação pura de métricas de avaliação oficial)
3. Kaggle Datasets & Winning Code Templates
4. Hub Integrador de Plataformas Concorrentes (Hugging Face, AICrowd, Zindi, Colab, ModelScope)
"""

from __future__ import annotations

import argparse
import math
import subprocess
from pathlib import Path
from typing import Any

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
VENV_KAGGLE = HUB_ROOT / ".venv" / "bin" / "kaggle"
EXTRACTED_DIR = HUB_ROOT / "extracted_kaggle_assets"
MODELS_DIR = EXTRACTED_DIR / "models"
METRICS_DIR = EXTRACTED_DIR / "metrics"
DATASETS_DIR = EXTRACTED_DIR / "datasets"

for d in (MODELS_DIR, METRICS_DIR, DATASETS_DIR):
    d.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# 1. Kaggle Official Evaluation Metrics Engine (Extração Pura em Python)
# ==============================================================================
class KaggleEvaluationMetrics:
    """Implementação canônica das principais funções de perda e avaliação do Kaggle."""

    @staticmethod
    def quadratic_weighted_kappa(y_true: list[int], y_pred: list[int], min_rating: int = 0, max_rating: int = 4) -> float:
        """Calcula QWK (usado em competições de scoring de redações e diagnóstico clínico)."""
        num_ratings = max_rating - min_rating + 1
        conf_mat = [[0] * num_ratings for _ in range(num_ratings)]
        for t, p in zip(y_true, y_pred, strict=False):
            t_idx = int(max(min_rating, min(max_rating, t))) - min_rating
            p_idx = int(max(min_rating, min(max_rating, p))) - min_rating
            conf_mat[t_idx][p_idx] += 1

        n = len(y_true)
        if n == 0:
            return 0.0

        hist_true = [sum(conf_mat[i][j] for j in range(num_ratings)) for i in range(num_ratings)]
        hist_pred = [sum(conf_mat[i][j] for i in range(num_ratings)) for j in range(num_ratings)]

        expected = [[(hist_true[i] * hist_pred[j]) / n for j in range(num_ratings)] for i in range(num_ratings)]
        weights = [[((i - j) ** 2) / ((num_ratings - 1) ** 2) for j in range(num_ratings)] for i in range(num_ratings)]

        num = sum(weights[i][j] * conf_mat[i][j] for i in range(num_ratings) for j in range(num_ratings))
        den = sum(weights[i][j] * expected[i][j] for i in range(num_ratings) for j in range(num_ratings))

        return 1.0 - (num / den) if den != 0 else 0.0

    @staticmethod
    def mean_average_precision_at_k(actual: list[list[Any]], predicted: list[list[Any]], k: int = 5) -> float:
        """Calcula MAP@K para competições de recomendação e busca."""
        def apk(act: list[Any], pred: list[Any], k: int) -> float:
            if not act:
                return 0.0
            if len(pred) > k:
                pred = pred[:k]
            score = 0.0
            num_hits = 0.0
            for i, p in enumerate(pred):
                if p in act and p not in pred[:i]:
                    num_hits += 1.0
                    score += num_hits / (i + 1.0)
            return score / min(len(act), k)

        return sum(apk(a, p, k) for a, p in zip(actual, predicted, strict=False)) / max(1, len(actual))

    @staticmethod
    def log_loss(y_true: list[int], y_prob: list[float], eps: float = 1e-15) -> float:
        """Calcula LogLoss binário estrito conforme padrão Kaggle."""
        loss = 0.0
        n = len(y_true)
        for y, p in zip(y_true, y_prob, strict=False):
            p = max(eps, min(1.0 - eps, p))
            loss += - (y * math.log(p) + (1 - y) * math.log(1.0 - p))
        return loss / max(1, n)


def export_metrics_library():
    """Gera o módulo extraído de métricas prontas para qualquer competição."""
    target_file = METRICS_DIR / "kaggle_metrics.py"
    code = '''"""⚡ Canonical Kaggle Metrics Library (Extracted for Agentes Power Monorepo)."""
import math
from typing import List, Any

''' + Path(__file__).read_text().split("# 1. Kaggle Official Evaluation Metrics Engine")[1].split("def export_metrics_library():")[0]

    target_file.write_text(code)
    print(f"✅ Módulo de métricas Kaggle extraído com sucesso: {target_file}")


def list_sota_models(search: str = ""):
    """Consulta os modelos de IA de ponta hospedados no Kaggle Models Hub."""
    cmd = [str(VENV_KAGGLE) if VENV_KAGGLE.exists() else "kaggle", "models", "list", "--page-size", "15"]
    if search:
        cmd.extend(["-s", search])

    print("=" * 72)
    print(f"📦 KAGGLE MODELS SOTA HUB — PESQUISA: [{search or 'TODOS'}]")
    print("=" * 72)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print(res.stdout)
    else:
        print(f"Erro: {res.stderr}")


def list_competing_platforms():
    """Exibe o ecossistema das plataformas concorrentes ao Kaggle com computação gratuita e medalhas."""
    platforms = [
        {
            "name": "Hugging Face (Spaces & Hub)",
            "url": "https://huggingface.co",
            "tier": "Global Tier 1 (Open Source AI)",
            "compute_free": "ZeroGPU (A100/H100 dinâmico), CPU Spaces ilimitados",
            "assets": "Mais de 1M modelos, 200k datasets, Open LLM Leaderboards",
            "competitions": "Hugging Face Community Challenges & Grants",
            "synergy": "Pode publicar os mesmos modelos e datasets do Kaggle no HF!"
        },
        {
            "name": "Google Colab",
            "url": "https://colab.research.google.com",
            "tier": "Global Compute Leader",
            "compute_free": "12h contínuas com GPU Nvidia T4 e TPU v2/v3",
            "assets": "Integração nativa com Google Drive e GitHub Gists",
            "competitions": "Execução de kernels e baselines com exportação direta",
            "synergy": "Complementa suas 150h semanais do Kaggle com mais 12h diárias!"
        },
        {
            "name": "AICrowd",
            "url": "https://www.aicrowd.com",
            "tier": "Elite Research & Enterprise Competitions",
            "compute_free": "Ambientes de submissão via Git / Docker",
            "assets": "Desafios com OpenAI, NeurIPS, Sony, Meta, ESA",
            "competitions": "Premiações em dinheiro ($50k - $200k) e papers de pesquisa",
            "synergy": "Excelente para o perfil de cientista autodidata e publicações!"
        },
        {
            "name": "Zindi Africa",
            "url": "https://zindi.africa",
            "tier": "Emerging Markets Data Science Powerhouse",
            "compute_free": "Parcerias com Google Cloud e Microsoft for Startups",
            "assets": "Medalhas de Ouro/Prata/Bronze, Ranking de Cientistas de Dados",
            "competitions": "Desafios reais com governos, ONGs e multinacionais",
            "synergy": "Menor concorrência que o Kaggle -> Rota rápida para o Top 10 Mundial!"
        },
        {
            "name": "DrivenData",
            "url": "https://www.drivendata.org",
            "tier": "Social Impact & Applied Science",
            "compute_free": "Créditos AWS / Azure em competições selecionadas",
            "assets": "Desafios com NASA, Harvard University, Gates Foundation",
            "competitions": "Competições de IA para impacto social, saúde e clima",
            "synergy": "Perfeito para alinhar com editais públicos de fomento (FINEP/FAPESC)!"
        },
        {
            "name": "ModelScope (Alibaba Cloud)",
            "url": "https://modelscope.cn",
            "tier": "Chinese Sovereign AI Hub",
            "compute_free": "GPUs gratuitas para desenvolvedores na nuvem da Alibaba",
            "assets": "Ecossistema completo dos modelos Qwen 2.5, Qwen 3, Wanxiang",
            "competitions": "Desafios com grandes premiações no ecossistema asiático",
            "synergy": "Integração direta com nosso vault de IAs Chinesas (:8124)!"
        },
        {
            "name": "Lightning AI (Studios)",
            "url": "https://lightning.ai",
            "tier": "Next-Gen Reproducible ML Cloud",
            "compute_free": "22 créditos mensais gratuitos para GPUs T4 / A10G / L4",
            "assets": "Ambientes persistentes multi-agente e compartilhamento de Studios",
            "competitions": "Hackathons e benchmarks de modelos de linguagem abertos",
            "synergy": "Ambiente IDE na nuvem completo com terminal Linux root!"
        }
    ]

    print("=" * 75)
    print("🌐 MAPA ESTRATÉGICO DE PLATAFORMAS CONCORRENTES AO KAGGLE")
    print("=" * 75)
    for p in platforms:
        print(f"🚀 \033[1;36m{p['name']}\033[0m ({p['url']})")
        print(f"   • Categoria: {p['tier']}")
        print(f"   • Computação Grátis: \033[1;32m{p['compute_free']}\033[0m")
        print(f"   • Ativos & Comunidade: {p['assets']}")
        print(f"   • Competições: {p['competitions']}")
        print(f"   • Sinergia com o Hub: \033[1;33m{p['synergy']}\033[0m")
        print("-" * 75)


def main():
    parser = argparse.ArgumentParser(description="Kaggle Hub Extractor & Multi-Platform Harvester")
    subparsers = parser.add_subparsers(dest="action", help="Ação")

    # Metrics
    subparsers.add_parser("metrics", help="Exporta biblioteca pura de métricas de avaliação Kaggle")

    # Models
    parser_models = subparsers.add_parser("models", help="Lista e consulta modelos no Kaggle Models Hub")
    parser_models.add_argument("-s", "--search", default="", help="Termo de pesquisa (ex: gemma, qwen, llama)")

    # Rivals
    subparsers.add_parser("rivals", help="Lista plataformas concorrentes ao Kaggle com computação grátis")

    args = parser.parse_args()

    if args.action == "metrics":
        export_metrics_library()
    elif args.action == "models":
        list_sota_models(args.search)
    elif args.action == "rivals":
        list_competing_platforms()
    else:
        list_competing_platforms()


if __name__ == "__main__":
    main()
