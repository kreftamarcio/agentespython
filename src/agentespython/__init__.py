"""
agentespython
=============
⚡ BIBLIOTECA SOBERANA DE MULTIAGENTES E LLMS DE FRONTEIRA ("CIENTISTA DE GARAGEM DE IA")
Consolidação Unificada de 18 Motores Auditados (200 OK), 321+ Skills do Hub e
Diretor Geral Supervisor L9 com Evidence-First Gate & Zero Alucinação:

- /agentes-power (Orquestrador MoA Mestre Tier-4 Concatenado)
- /diretor-geral-supervisor (Diretor Geral & Supervisor Supremo L9 AST & Anti-Loop Gate)
- /agentes1 (Tier 1: Raciocínio Profundo, CoT Rigoroso, Provas Formais)
- /agentes2 (Tier 2: Engenharia de Código Ultra-Rápida & Groq LPUs 800+ tok/s)
- /agentes3 (Tier 3: ModelScope Fleet 4-Token Pool, Gemini 1M+ ctx & Grounding Web)
- /claude-opus, /claude-sonnet, /claude-haiku (ClickUp Brain :8123 & ZenMux AI)
- /brain-ai, /brain-sota, /brain-coder (Staff Coder & Systems Architect)
- GitLens Pro & GitKraken AI Suite (36 Modelos + 31 Ferramentas MCP Stdio)
- ZenMux AI Mesh (214 Modelos: Whitelist Free $0.00 & Modelos Chineses)
- Chinese AI Sovereign Vault (:8124: DeepSeek V3/R1, Qwen 2.5/3.8, GLM-4/5.3, Kimi, MiniMax)
- OpenRouter Pool (Rotação Tri-Key + 12 Modelos SOTA 100% Gratuitos)
- GitHub AI Engine (PAT-driven AST Verification & Semantic Intelligence)
- Concorrentes do Ollama (vLLM, SGLang, llama.cpp, LocalAI, TGI)
- Ollama Free Mesh (Nós Comunitários Distribuídos)
- Perplexity Computer MCP (OAuth Bearer, Zero API Key Required)
- Hub Skills Registry (321+ Skills Indexadas e Injetáveis em Código Python)
"""

from __future__ import annotations

import sys
from pathlib import Path

# Garante path de importação
HUB_ROOT = Path(__file__).resolve().parent.parent
if str(HUB_ROOT) not in sys.path:
    sys.path.insert(0, str(HUB_ROOT))

# Modelos e Enums
from agentes_power import AgentesPowerOrchestrator, AgentResult
from agentes_python_hub import SovereignGarageMesh, TokenEconomyOptimizer
from agentespython.audit import SovereignAuditor, run_full_audit
from agentespython.autodidact_scientist_lab import (
    AutodidactScientistLab,
    HypothesisTestResult,
    ScientificExperimentDossier,
    SymbolicDerivationResult,
    TensorValidationResult,
)

# Módulos Especializados
from agentespython.brain import BrainAIClient, BrainResult
from agentespython.chinese_free_models import CHINESE_FREE_CATALOG, ChineseFreeMesh
from agentespython.chinese_vault import ChineseResult, ChineseVaultClient
from agentespython.concatenated_dag_engine import (
    ArchitecturalBottleneck,
    CompiledDFABitmaskTable,
    ConcatenatedDAGOrchestrator,
    IncrementalJSONArrayStreamExtractor,
    RemediationPatch,
    TwistedSMCGrammarDecoder,
    calibrate_conformal_chain_threshold,
    compute_semantic_entropy_bits,
    execute_speculative_pipelined_links,
    hoeffding_bentkus_ucb,
    jensen_shannon_divergence_bits,
)
from agentespython.coronel_orchestrator import (
    CoronelAuditor,
    HomologationVerdict,
    MultiAgentPipeline,
    run_coronel_pipeline,
)

# Diretor Geral & Governança L9
from agentespython.director_supervisor import (
    AstSyntaxAuditor,
    CodeReviewReport,
    DeliveryVerificationResult,
    DiretorGeralSupervisor,
    ExecutiveBriefing,
    LoopBreakerCircuit,
)
from agentespython.ecosystem import GLOBAL_PYTHON_AI_STACK, PythonGlobalEcosystem
from agentespython.frontier_agent import (
    FrontierExecutionResult,
    FrontierLLMAgent,
)
from agentespython.gemini_trio_pool import (
    GEMINI_ARGON_MODEL,
    GEMINI_CARBON_MODEL,
    GEMINI_HYDROGEN_MODEL,
    GeminiSlotMetrics,
    GeminiTrioPool,
    TrioGenerationResult,
)
from agentespython.github_ai import GitHubAIClient, GitHubAIResult
from agentespython.global_free_models_miner import (
    GlobalFreeModelsMiner,
    GlobalFreeModelSpec,
)
from agentespython.l9_ast_auditor import (
    ASTAuditVerdict,
    DuckDBCheckpoint,
    L9DeterministicAuditor,
)
from agentespython.l9_fsm_engine import (
    ColumnarCheckpointManager,
    FSMState,
    FSMTransitionEvent,
    L9PreFlightAuditor,
    SovereignFSMOrchestrator,
)
from agentespython.masterclass_scientific_core import (
    AgentToolProtocol,
    AutonomousScientificAgent,
    CognitiveExecutionTrace,
    CognitivePlanStep,
    MasterclassScientistValidator,
    MCPToolRegistry,
    ReciprocalRankFusionEngine,
    SearchDocument,
    SimpleBM25Ranker,
    StrictlyBoundedMetric,
)
from agentespython.models import (
    BrainModels,
    ChineseVaultModels,
    GitLensModels,
    OllamaCompetitorServers,
    OllamaModels,
    OmniRouteModels,
    OpenRouterFreeModels,
    TierModels,
    ZenMuxModels,
)
from agentespython.neuro_symbolic_solver import (
    AttentionBitmaskResult,
    NeuroSymbolicSolver,
    SMTVerificationResult,
)
from agentespython.neurodivergent_ai_architect import (
    AssociativeSemanticMemory,
    CognitiveNode,
    NeurodivergentAIArchitect,
    ReflectionCycleResult,
    SpecContract,
)
from agentespython.news_clipping import NewsClippingHub, NewsItem, clip_news
from agentespython.ollama_competitors import CompetitorResult, OllamaCompetitorsClient
from agentespython.openrouter import OpenRouterPoolClient, OpenRouterResult
from agentespython.phd_human_rights_shield import (
    CanonicalJobRecord,
    CryptographicCustodySeal,
    CryptographicDomainAudit,
    DuckDBForensicVault,
    HumanRightsAndSecurityVerdict,
    Link1LegalForensicMapping,
    Link2PericialDossierOutput,
    MultiATSCanonicalHarvester,
    PsychosocialHumanRightsAudit,
    SecurityForensicVerdict,
    StatutoryViolationItem,
    audit_urls_for_github_oauth_phishing,
    calculate_shannon_entropy_bits_per_byte,
    canonicalize_json_rfc8785,
    compute_merkle_root_sha512,
    detect_unicode_homograph_spoofing,
    format_markdown_dossier,
    generate_custody_seal,
    run_autonomous_daemon_cycle,
    scan_text_for_explicit_ableist_slurs,
    send_linux_desktop_notification,
    synthesize_deterministic_dossier,
    verify_domain_cryptography,
)
from agentespython.phd_journalistic_engine import (
    Journalistic5W1H,
    Journalistic5W1HExtractor,
    JournalisticArticle,
    JournalisticDuckDBFeed,
    MinHashDeduplicator,
    PhdJournalisticEngine,
)
from agentespython.phd_scientific_engine import (
    CodeComplexityMetrics,
    PhdScientificEngine,
    SymbolicProofResult,
)
from agentespython.python_sota_today import (
    ASTStructuredValidator,
    RadixAttentionRouter,
    TaskGroupPool,
)
from agentespython.security_audit import CyberSecurityAuditor, run_security_audit

# Registro de 321+ Skills do Hub
from agentespython.skills_registry import (
    SkillDefinition,
    SkillRegistry,
    get_skill_registry,
)
from agentespython.sovereign_efficiency_core import (
    CompactTaskPayload,
    FastLinUCBArm,
    MilitaryClearance,
    MilitaryIntegrity,
    Sovereign100Core,
    SovereignErr,
    SovereignOk,
    SovereignResult,
    SovereignSecurityLattice,
    SovereignStrictModel,
    TripleBarrierL9Guard,
    compute_entropy_shannon,
    zeroize_physical_memory,
)
from agentespython.spec_graph_engine import (
    AgentNode,
    FormalSpec,
    GraphState,
    LoopBreakerEngine,
    MultiAgentDAG,
    NodeStatus,
    SpecDrivenCompiler,
)
from agentespython.frontier_agent import (
    FrontierExecutionResult,
    FrontierLLMAgent,
)
from agentespython.gemini_trio_pool import (
    GEMINI_ARGON_MODEL,
    GEMINI_CARBON_MODEL,
    GEMINI_HYDROGEN_MODEL,
    GeminiSlotMetrics,
    GeminiTrioPool,
    TrioGenerationResult,
)
from agentespython.global_free_models_miner import (
    GlobalFreeModelSpec,
    GlobalFreeModelsMiner,
)
from agentespython.tiers import AgentesTier1, AgentesTier2, AgentesTier3, TierResult
from agentespython.zenmux import ZenMuxClient, ZenMuxResult
from agentespython.zero_cost_global import (
    CLAUDE_FABLE_MODELS,
    CLAUDE_ZERO_COST_MODELS,
    CODEX_GPT_ZERO_COST_MODELS,
    DEEPSEEK_ZERO_COST_MODELS,
    GEMINI_ARGON_ZERO_COST_MODELS,
    GROK_ZERO_COST_MODELS,
    HUGGINGFACE_WARM_TOP_MODELS,
    KIMI_ZERO_COST_MODELS,
    NVIDIA_ZERO_COST_MODELS,
    PERPLEXITY_MCP_MODELS,
    XIAOMI_MIMO_MODELS,
    ZAI_ZERO_COST_MODELS,
    ZERO_COST_WORLD_CATALOG,
    ZeroCostWorldMesh,
)
from clickup_mcp_omni_llm import CLICKUP_BRAIN_MODELS, ClickUpMCPOmniClient
from free_llm_python_hub import FreeLLMHub

# Clientes de Raiz
from gitlens_ai_client import GitKrakenMCPClient, GitLensAIClient, GitLensModel, GitLensQuota
from ollama_free_client import OllamaFreeClient, OllamaFreeResult
from perplexity_computer_client import PerplexityComputerClient, PerplexityTaskResult
from sovereign_llm_hub import SovereignLLMHub

__version__ = "3.0.0"
__all__ = [
    # Suprassumo Científico Masterclass Python + Agentic AI
    "AgentToolProtocol",
    "AutonomousScientificAgent",
    "CognitiveExecutionTrace",
    "CognitivePlanStep",
    "MasterclassScientistValidator",
    "MCPToolRegistry",
    "ReciprocalRankFusionEngine",
    "SearchDocument",
    "SimpleBM25Ranker",
    "StrictlyBoundedMetric",
    # Orquestradores Principais & Governança L9
    "SovereignGarageMesh",
    "DiretorGeralSupervisor",
    "AstSyntaxAuditor",
    "LoopBreakerCircuit",
    "DeliveryVerificationResult",
    "ExecutiveBriefing",
    "CodeReviewReport",
    "AgentesPowerOrchestrator",
    "TokenEconomyOptimizer",
    "SovereignLLMHub",
    "FreeLLMHub",
    "ClickUpMCPOmniClient",
    "CLICKUP_BRAIN_MODELS",
    "SovereignAuditor",
    "run_full_audit",
    "CoronelAuditor",
    "HomologationVerdict",
    "MultiAgentPipeline",
    "run_coronel_pipeline",
    "GLOBAL_PYTHON_AI_STACK",
    "PythonGlobalEcosystem",
    "PhdScientificEngine",
    "CodeComplexityMetrics",
    "SymbolicProofResult",
    "AutodidactScientistLab",
    "HypothesisTestResult",
    "TensorValidationResult",
    "SymbolicDerivationResult",
    "ScientificExperimentDossier",
    "MultiAgentDAG",
    "AgentNode",
    "NodeStatus",
    "GraphState",
    "LoopBreakerEngine",
    "FormalSpec",
    "SpecDrivenCompiler",
    "NeurodivergentAIArchitect",
    "AssociativeSemanticMemory",
    "CognitiveNode",
    "SpecContract",
    "ReflectionCycleResult",
    "NeuroSymbolicSolver",
    "SMTVerificationResult",
    "AttentionBitmaskResult",
    "L9DeterministicAuditor",
    "ASTAuditVerdict",
    "DuckDBCheckpoint",
    "FSMState",
    "FSMTransitionEvent",
    "L9PreFlightAuditor",
    "ColumnarCheckpointManager",
    "SovereignFSMOrchestrator",
    "CyberSecurityAuditor",
    "run_security_audit",
    "NewsClippingHub",
    "NewsItem",
    "clip_news",
    "CompiledDFABitmaskTable",
    "TwistedSMCGrammarDecoder",
    "IncrementalJSONArrayStreamExtractor",
    "execute_speculative_pipelined_links",
    "compute_semantic_entropy_bits",
    "hoeffding_bentkus_ucb",
    "calibrate_conformal_chain_threshold",
    "jensen_shannon_divergence_bits",
    "ConcatenatedDAGOrchestrator",
    "ArchitecturalBottleneck",
    "RemediationPatch",
    "PhdJournalisticEngine",
    "JournalisticArticle",
    "Journalistic5W1H",
    "MinHashDeduplicator",
    "Journalistic5W1HExtractor",
    "JournalisticDuckDBFeed",
    "CanonicalJobRecord",
    "CryptographicDomainAudit",
    "SecurityForensicVerdict",
    "HumanRightsAndSecurityVerdict",
    "PsychosocialHumanRightsAudit",
    "CryptographicCustodySeal",
    "StatutoryViolationItem",
    "Link1LegalForensicMapping",
    "Link2PericialDossierOutput",
    "calculate_shannon_entropy_bits_per_byte",
    "audit_urls_for_github_oauth_phishing",
    "detect_unicode_homograph_spoofing",
    "verify_domain_cryptography",
    "scan_text_for_explicit_ableist_slurs",
    "canonicalize_json_rfc8785",
    "generate_custody_seal",
    "compute_merkle_root_sha512",
    "MultiATSCanonicalHarvester",
    "DuckDBForensicVault",
    "format_markdown_dossier",
    "synthesize_deterministic_dossier",
    "send_linux_desktop_notification",
    "run_autonomous_daemon_cycle",
    "CHINESE_FREE_CATALOG",
    "ChineseFreeMesh",
    "CLAUDE_FABLE_MODELS",
    "CLAUDE_ZERO_COST_MODELS",
    "PERPLEXITY_MCP_MODELS",
    "GEMINI_ARGON_ZERO_COST_MODELS",
    "CODEX_GPT_ZERO_COST_MODELS",
    "DEEPSEEK_ZERO_COST_MODELS",
    "GROK_ZERO_COST_MODELS",
    "KIMI_ZERO_COST_MODELS",
    "NVIDIA_ZERO_COST_MODELS",
    "ZAI_ZERO_COST_MODELS",
    "XIAOMI_MIMO_MODELS",
    "HUGGINGFACE_WARM_TOP_MODELS",
    "ZERO_COST_WORLD_CATALOG",
    "ZeroCostWorldMesh",
    # Registro de 321+ Skills
    "SkillRegistry",
    "SkillDefinition",
    "get_skill_registry",
    # Tiers de Execução
    "AgentesTier1",
    "AgentesTier2",
    "AgentesTier3",
    "TierResult",
    # Módulos de Fronteira e Provedores
    "BrainAIClient",
    "BrainResult",
    "ZenMuxClient",
    "ZenMuxResult",
    "ChineseVaultClient",
    "ChineseResult",
    "GitHubAIClient",
    "GitHubAIResult",
    "OpenRouterPoolClient",
    "OpenRouterResult",
    "OllamaCompetitorsClient",
    "CompetitorResult",
    # Extrações Python SOTA de Hoje
    "TaskGroupPool",
    "ASTStructuredValidator",
    "RadixAttentionRouter",
    # GitLens & MCP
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
    "OmniRouteModels",
    "ZenMuxModels",
    "ChineseVaultModels",
    "OpenRouterFreeModels",
    "OllamaCompetitorServers",
    "OllamaModels",
    "TierModels",
    "AgentResult",
    # Núcleo de 100% Eficácia e 100% Eficiência
    "Sovereign100Core",
    "TripleBarrierL9Guard",
    "SovereignSecurityLattice",
    "MilitaryClearance",
    "MilitaryIntegrity",
    "CompactTaskPayload",
    "FastLinUCBArm",
    "SovereignOk",
    "SovereignErr",
    "SovereignResult",
    "SovereignStrictModel",
    "compute_entropy_shannon",
    "zeroize_physical_memory",
    # Frontier LLM Agent & Gemini Trio Pool & Global Free Models Miner (+20.000% SOTA)
    "FrontierLLMAgent",
    "FrontierExecutionResult",
    "GeminiTrioPool",
    "GeminiSlotMetrics",
    "TrioGenerationResult",
    "GEMINI_ARGON_MODEL",
    "GEMINI_CARBON_MODEL",
    "GEMINI_HYDROGEN_MODEL",
    "GlobalFreeModelsMiner",
    "GlobalFreeModelSpec",
]
