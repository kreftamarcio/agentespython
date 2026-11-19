"""
agentespython.models
====================
⚡ CATÁLOGO MESTRE DE MODELOS E ENUMS PARA O HUB SOBERANO AGENTES PYTHON
"""

from __future__ import annotations

from enum import StrEnum


class GitLensModels(StrEnum):
    # Google Gemini (11 modelos)
    GEMINI_3_8_FLASH = "gemini:gemini-3.8-flash"
    GEMINI_3_7_FLASH = "gemini:gemini-3.7-flash"
    GEMINI_3_6_FLASH = "gemini:gemini-3.6-flash"
    GEMINI_3_5_FLASH_LITE = "gemini:gemini-3.5-flash-lite"
    GEMINI_2_5_PRO = "gemini:gemini-2.5-pro"
    GEMINI_3_5_FLASH = "gemini:gemini-3.5-flash"
    GEMINI_3_1_FLASH_LITE = "gemini:gemini-3.1-flash-lite"
    GEMINI_3_1_PRO_PREVIEW = "gemini:gemini-3.1-pro-preview"
    GEMINI_2_5_FLASH_LITE = "gemini:gemini-2.5-flash-lite"
    GEMINI_3_FLASH_PREVIEW = "gemini:gemini-3-flash-preview"
    GEMINI_2_5_FLASH = "gemini:gemini-2.5-flash"

    # OpenAI (13 modelos)
    GPT_6_1_SOL = "openai:gpt-6.1-sol"
    GPT_6_ASTRA = "openai:gpt-6-astra"
    GPT_6_LUNA = "openai:gpt-6-luna"
    GPT_6_SOL = "openai:gpt-6-sol"
    GPT_5_6_LUNA = "openai:gpt-5.6-luna"
    GPT_5_6_SOL = "openai:gpt-5.6-sol"
    GPT_5_6_TERRA = "openai:gpt-5.6-terra"
    GPT_5_4 = "openai:gpt-5.4"
    GPT_5_4_MINI = "openai:gpt-5.4-mini"
    GPT_5_4_NANO = "openai:gpt-5.4-nano"
    GPT_5_5 = "openai:gpt-5.5"
    GPT_5_MINI = "openai:gpt-5-mini"
    GPT_5_NANO = "openai:gpt-5-nano"

    # Anthropic (12 modelos)
    CLAUDE_HAIKU_5_5 = "anthropic:claude-haiku-5-5"
    CLAUDE_SONNET_5_5 = "anthropic:claude-sonnet-5-5"
    CLAUDE_OPUS_5_5 = "anthropic:claude-opus-5-5"
    CLAUDE_FABLE_5_1 = "anthropic:claude-fable-5-1"
    CLAUDE_FABLE_5 = "anthropic:claude-fable-5"
    CLAUDE_OPUS_5 = "anthropic:claude-opus-5"
    CLAUDE_OPUS_4_7 = "anthropic:claude-opus-4-7"
    CLAUDE_OPUS_4_8 = "anthropic:claude-opus-4-8"
    CLAUDE_SONNET_5 = "anthropic:claude-sonnet-5"
    CLAUDE_SONNET_4_6 = "anthropic:claude-sonnet-4-6"
    CLAUDE_HAIKU_4_5 = "anthropic:claude-haiku-4-5"
    CLAUDE_SONNET_4_5 = "anthropic:claude-sonnet-4-5"


class BrainModels(StrEnum):
    OPUS = "clickup-brain-opus"
    SONNET = "clickup-brain-sonnet"
    HAIKU = "clickup-brain-haiku"
    CLAUDE_3_5_SONNET = "claude-3-5-sonnet-20241022"
    CLAUDE_3_7_SONNET = "claude-3-7-sonnet-20250219"
    CLAUDE_3_OPUS = "claude-3-opus-20240229"
    O1 = "clickup-brain-o1"
    O3_MINI = "clickup-brain-o3-mini"
    GPT_4O = "clickup-brain-gpt-4o"
    GPT_4O_MINI = "clickup-brain-gpt-4o-mini"
    GPT_4_TURBO = "clickup-brain-gpt-4-turbo"
    GEMINI_2_5_PRO = "clickup-brain-gemini-2-5-pro"
    GEMINI_1_5_PRO = "clickup-brain-gemini-1-5-pro"
    GEMINI_1_5_FLASH = "clickup-brain-gemini-1-5-flash"
    GEMINI_3_FLASH = "clickup-brain-gemini-3-flash"
    CODER = "clickup-brain-coder"
    WORKSPACE = "clickup-brain-workspace"
    DEEP_RESEARCH = "clickup-brain-deep-research"
    ENTERPRISE_UNLIMITED = "clickup-brain-enterprise-unlimited"
    MOBILE_ROCKET = "clickup-brain-mobile-rocket"
    INSTANT = "clickup-brain-instant"
    GROQ_QWEN = "clickup-brain-groq-qwen"
    SOTA = "clickup-brain-sota"


class OmniRouteModels(StrEnum):
    AUTO = "auto"
    AUTO_CODING = "auto/coding"
    AUTO_FAST = "auto/fast"
    AUTO_CHEAP = "auto/cheap"
    AUTO_SUBSCRIPTION = "auto/subscription"
    AUTO_THRIFTY = "auto/thrifty"
    AUTO_SMART = "auto/smart"
    AUTO_CHAOS = "auto/chaos"


class ZenMuxModels(StrEnum):
    GLM_4_7_FLASH_FREE = "z-ai/glm-4.7-flash-free"
    ATRIA_DAWN = "atria-asi/atria-dawn"
    GLM_4_6V_FLASH_FREE = "z-ai/glm-4.6v-flash-free"
    DEEPSEEK_V4_1_FLASH = "deepseek/deepseek-v4.1-flash"
    KIMI_K3_1_PRO_HIGHSPEED = "moonshotai/kimi-k3.1-pro-highspeed"
    MINIMAX_H3_HIGHSPEED = "minimax/minimax-h3-highspeed"
    TENCENT_HY4 = "tencent/hy4"
    CLAUDE_OPUS_5_5 = "anthropic/claude-opus-5.5"
    CLAUDE_SONNET_5_5 = "anthropic/claude-sonnet-5.5"
    CLAUDE_HAIKU_5_5 = "anthropic/claude-haiku-5.5"
    GPT_6_1_TERRA = "openai/gpt-6.1-terra"
    GEMINI_4_ARGON = "google/gemini-4-argon"


class ChineseVaultModels(StrEnum):
    DEEPSEEK_R1_32B = "deepseek-r1-distill-qwen-32b"
    QWEN_3_8_27B = "qwen-3.8-27b"
    QWEN_2_5_CODER_32B = "qwen-2.5-coder-32b"
    DEEPSEEK_V3_MOE = "deepseek-v3-moe"
    GLM_4_FLASH = "glm-4-flash"


class OpenRouterFreeModels(StrEnum):
    GEMMA_4_26B = "google/gemma-4-26b-a4b-it:free"
    NEMOTRON_3_5_LIGHTNING = "nvidia/nemotron-3.5-lightning:free"
    NEMOTRON_3_5_SUPER_VL = "nvidia/nemotron-3.5-super-vl:free"
    NEMOTRON_3_NANO_OMNI = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"
    COHERE_NORTH_MINI_CODE = "cohere/north-mini-code:free"
    GEMMA_4_31B = "google/gemma-4-31b-it:free"
    XINGCHEN_4_0 = "xingchen-agi/xing4.0-29b-a4b:free"
    LIQUID_LFM_3 = "liquid/lfm-3-1.7b:free"


class OllamaCompetitorServers(StrEnum):
    VLLM = "vllm"
    SGLANG = "sglang"
    LLAMA_CPP = "llama_cpp"
    LOCALAI = "localai"
    TGI = "tgi"


class OllamaModels(StrEnum):
    LLAMA_3_2_3B = "llama3.2:3b"
    LLAMA_3_2_LATEST = "llama3.2:latest"
    DEEPSEEK_R1 = "deepseek-r1:latest"
    GPT_OSS_20B = "gpt-oss:20b"
    MISTRAL = "mistral:latest"
    MISTRAL_NEMO = "mistral-nemo:custom"
    BAKLLAVA = "bakllava:latest"
    SMOLLM2_135M = "smollm2:135m"


class TierModels(StrEnum):
    GROQ_QWEN_3_8 = "qwen/qwen3.8-27b"
    MISTRAL_CODESTRAL = "codestral-latest"
    CLOUDFLARE_DEEPSEEK_R1 = "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b"
    CLOUDFLARE_LLAMA_3_3 = "@cf/meta/llama-3.3-70b-instruct-fp8-fast"
    CLOUDFLARE_QWEN_3_8 = "@cf/qwen/qwen3.8-27b"
    CLOUDFLARE_QWEN_CODER_32B = "@cf/qwen/qwen2.5-coder-32b-instruct"
    CLOUDFLARE_GPT_OSS_120B = "@cf/openai/gpt-oss-120b"
    CLOUDFLARE_LLAMA_4_SCOUT = "@cf/meta/llama-4-scout-17b-16e-instruct"
    CLOUDFLARE_BGE_M3 = "@cf/baai/bge-m3"
    OPENROUTER_GROK = "x-ai/grok-2-1212"
    MODELSCOPE_QWEN_CODER = "qwen-2.5-coder-32b"
    KAGGLE_LLAMA_405B = "meta/llama-3.1-405b"
