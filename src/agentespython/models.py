"""
agentespython.models
====================
⚡ CATÁLOGO MESTRE DE MODELOS E ENUMS PARA O HUB SOBERANO AGENTES PYTHON
"""

from __future__ import annotations
from enum import Enum


class GitLensModels(str, Enum):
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


class BrainModels(str, Enum):
    OPUS = "clickup-brain-opus"
    SONNET = "clickup-brain-sonnet"
    HAIKU = "clickup-brain-haiku"
    GPT_4O = "clickup-brain-gpt-4o"
    GPT_4O_MINI = "clickup-brain-gpt-4o-mini"
    CODER = "clickup-brain-coder"
    SOTA = "clickup-brain-sota"
    WORKSPACE = "clickup-brain-workspace"


class OllamaModels(str, Enum):
    LLAMA_3_2_3B = "llama3.2:3b"
    LLAMA_3_2_LATEST = "llama3.2:latest"
    DEEPSEEK_R1 = "deepseek-r1:latest"
    GPT_OSS_20B = "gpt-oss:20b"
    MISTRAL = "mistral:latest"
    MISTRAL_NEMO = "mistral-nemo:custom"
    BAKLLAVA = "bakllava:latest"
    SMOLLM2_135M = "smollm2:135m"


class TierModels(str, Enum):
    GROQ_QWEN_3_8 = "qwen/qwen3.8-27b"
    MISTRAL_CODESTRAL = "codestral-latest"
    CLOUDFLARE_DEEPSEEK_R1 = "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b"
    CLOUDFLARE_LLAMA_3_3 = "@cf/meta/llama-3.3-70b-instruct-fp8-fast"
    OPENROUTER_GROK = "x-ai/grok-2-1212"
    MODELSCOPE_QWEN_CODER = "qwen-2.5-coder-32b"
    KAGGLE_LLAMA_405B = "meta/llama-3.1-405b"

