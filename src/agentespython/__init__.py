"""
agentespython
=============
⚡ BIBLIOTECA SOBERANA DE MULTIAGENTES E LLMS DE FRONTEIRA ("CIENTISTA DE GARAGEM DE IA")
Consolidação Unificada de:
- /agentes-power (Orquestrador MoA Mestre Tier-4 Concatenado)
- /agentes1 (Tier 1: Raciocínio Profundo, CoT Rigoroso, Provas Formais)
- /agentes2 (Tier 2: Engenharia de Código Ultra-Rápida & Groq LPUs 800+ tok/s)
- /agentes3 (Tier 3: ModelScope Fleet 4-Token Pool, Gemini 1M+ ctx & Grounding Web)
- /claude-opus (Claude 3 Opus & Claude Opus 5.5)
- /claude-sonnet (Claude 3.5 Sonnet & Claude Sonnet 5.5)
- /claude-haiku (Claude 3.5 Haiku & Claude Haiku 5.5)
- /brain-ai (ClickUp Brain Multi-Model Suite :8123)
- /brain-sota (Roteador Universal Automático)
- /brain-coder (Staff Coder & Systems Architect com AST Validation)
- GitLens Pro / GitKraken AI Suite (36 Modelos Hospedados + 31 Ferramentas MCP Stdio)
- Ollama Free Mesh (Nós Distribuídos Sem Chave de API: LLaMA 3.2, DeepSeek-R1, SmolLM2)
- Diretor Geral Supremo (AST Validation, Invariantes, Evidence-First Gate)
"""

from __future__ import annotations

import sys
from pathlib import Path

# Garante path de importação
HUB_ROOT = Path(__file__).resolve().parent.parent
if str(HUB_ROOT) not in sys.path:
    sys.path.insert(0, str(HUB_ROOT))

# Importação dos módulos do pacote
from agentespython.models import (
    GitLensModels,
    BrainModels,
    OllamaModels,
    TierModels
)
from agentespython.brain import BrainAIClient, BrainResult
from agentespython.tiers import AgentesTier1, AgentesTier2, AgentesTier3, TierResult

# Importação dos clientes de raiz
from gitlens_ai_client import GitLensAIClient, GitKrakenMCPClient, GitLensQuota, GitLensModel
from ollama_free_client import OllamaFreeClient, OllamaFreeResult
from perplexity_computer_client import PerplexityComputerClient, PerplexityTaskResult
from agentes_power import AgentesPowerOrchestrator, AgentResult
from agentes_python_hub import SovereignGarageMesh, TokenEconomyOptimizer

__version__ = "2.2.0"
__all__ = [
    # Orquestradores Principais
    "SovereignGarageMesh",
    "AgentesPowerOrchestrator",
    "TokenEconomyOptimizer",
    # Tiers de Execução
    "AgentesTier1",
    "AgentesTier2",
    "AgentesTier3",
    "TierResult",
    # Módulos Brain & Claude
    "BrainAIClient",
    "BrainResult",
    # Motores GitLens & MCP
    "GitLensAIClient",
    "GitKrakenMCPClient",
    "GitLensQuota",
    "GitLensModel",
    # Motores Gratuitos & Pesquisa
    "OllamaFreeClient",
    "OllamaFreeResult",
    "PerplexityComputerClient",
    "PerplexityTaskResult",
    # Catálogo de Modelos
    "GitLensModels",
    "BrainModels",
    "OllamaModels",
    "TierModels",
    "AgentResult"
]

