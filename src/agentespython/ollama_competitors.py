"""
agentespython.ollama_competitors
================================
⚡ CLIENTE E ORQUESTRADOR DOS SERVIDORES CONCORRENTES DO OLLAMA & SELF-HOST VAULT
Consolida e detecta 12+ motores de inferência e stacks self-host mineradas:
- vLLM (PagedAttention, Continuous Batching, KV-Cache <4% fragmentação) -> :8000
- SGLang (RadixAttention, Reutilização de Árvore de Prefixos KV) -> :30000
- llama.cpp / llama-server (GGUF puro, C++, CPU/Metal/Vulkan/CUDA) -> :8080
- LocalAI (Drop-in OpenAI-compatible com backends de áudio/visão) -> :8081/:8080
- Aphrodite Engine (High-Throughput ExLlamaV2/AWQ para agentes) -> :2242
- Exo (Cluster Mesh P2P Descentralizado para modelos 70B+) -> :52415
- Tabby (AI Coding Assistant & Copilot Self-Host) -> :8082
- Hugging Face TGI (Text Generation Inference em Rust) -> :8080
- Open WebUI (Interface Unificada & Reverse Proxy Router) -> :3000
- Cortex.cpp / Jan.ai (C++ Local AI Engine) -> :39281
- GPT4All (CPU-optimized Local LLM Serving) -> :4891
- Ollama Local & Free Mesh Nodes -> :11434
- Chinese AI Sovereign Vault Local -> :8124

Armazenamento e catálogos homologados no SSD SATA de 500 GB (/media/doido/DADOS/05_SSD_OFFLOAD/ai_servers_vault).
"""

from __future__ import annotations

import json
import logging
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

logger = logging.getLogger("agentespython.ollama_competitors")

VAULT_SSD_PATH = Path("/media/doido/DADOS/05_SSD_OFFLOAD/ai_servers_vault")


@dataclass
class EngineSpec:
    name: str
    port: int
    default_endpoint: str
    kv_cache_tech: str
    quantization_formats: list[str]
    ideal_use_case: str
    launch_command: str


COMPETITORS_SPECS: dict[str, EngineSpec] = {
    "vllm": EngineSpec(
        name="vLLM (UC Berkeley)",
        port=8000,
        default_endpoint="http://127.0.0.1:8000/v1",
        kv_cache_tech="PagedAttention (Virtual Memory paging for KV cache)",
        quantization_formats=["AWQ", "GPTQ", "FP8", "INT4", "SqueezeLLM", "Marlin"],
        ideal_use_case="Alta concorrência corporativa, throughput massivo multi-GPU",
        launch_command="vllm serve <model_id> --port 8000 --gpu-memory-utilization 0.90",
    ),
    "sglang": EngineSpec(
        name="SGLang (LMSYS)",
        port=30000,
        default_endpoint="http://127.0.0.1:30000/v1",
        kv_cache_tech="RadixAttention (Prefix Tree reuse across multi-turn and agent trees)",
        quantization_formats=["FP8", "AWQ", "GPTQ", "BitsAndBytes"],
        ideal_use_case="Fluxos multi-turnos de agentes, MoA, cadeias de raciocínio encadeadas",
        launch_command="python -m sglang.launch_server --model-path <model_id> --port 30000",
    ),
    "llama_cpp": EngineSpec(
        name="llama.cpp / llama-server",
        port=8080,
        default_endpoint="http://127.0.0.1:8080/v1",
        kv_cache_tech="Ring-Buffer KV Cache / FlashAttention C++",
        quantization_formats=["GGUF (Q4_K_M, Q5_K_M, Q8_0, IQ3_M, IQ4_XS)"],
        ideal_use_case="Hardware modesto, execução puramente em CPU ou GPUs compartilhadas",
        launch_command="llama-server -m <model.gguf> -c 4096 --port 8080",
    ),
    "localai": EngineSpec(
        name="LocalAI",
        port=8081,
        default_endpoint="http://127.0.0.1:8081/v1",
        kv_cache_tech="Modular Backend Dispatcher",
        quantization_formats=["GGUF", "GGML", "ONNX", "Diffusers"],
        ideal_use_case="Substituição drop-in completa da API OpenAI com suporte multimodal",
        launch_command="local-ai --address :8081",
    ),
    "aphrodite": EngineSpec(
        name="Aphrodite Engine (PygmalionAI)",
        port=2242,
        default_endpoint="http://127.0.0.1:2242/v1",
        kv_cache_tech="PagedAttention & ExLlamaV2 Kernel Acceleration",
        quantization_formats=["AWQ", "GPTQ", "ExLlamaV2", "FP8"],
        ideal_use_case="Geração criativa, roleplay e throughput de tokens para agentes",
        launch_command="aphrodite run <model_id> --port 2242",
    ),
    "exo": EngineSpec(
        name="Exo P2P Cluster Mesh",
        port=52415,
        default_endpoint="http://127.0.0.1:52415/v1",
        kv_cache_tech="Distributed Ring / Tensor Parallel over Local Mesh",
        quantization_formats=["Dynamic Sharding Across Devices"],
        ideal_use_case="Executar modelos gigantes (70B+) divididos em dispositivos domésticos",
        launch_command="exo run <model_id>",
    ),
    "tabby": EngineSpec(
        name="Tabby (Coding Assistant)",
        port=8082,
        default_endpoint="http://127.0.0.1:8082/v1",
        kv_cache_tech="Lightweight Code Context Caching",
        quantization_formats=["CTranslate2", "GGUF"],
        ideal_use_case="Autocompletação local e Copilot privativo em IDEs",
        launch_command="tabby serve --model <model_id> --port 8082",
    ),
    "tgi": EngineSpec(
        name="Hugging Face TGI",
        port=8080,
        default_endpoint="http://127.0.0.1:8080/v1",
        kv_cache_tech="Continuous Batching FlashAttention-2",
        quantization_formats=["AWQ", "EETQ", "FP8", "BitsAndBytes"],
        ideal_use_case="Inferência em produção Kubernetes com observabilidade Prometheus",
        launch_command="text-generation-launcher --model-id <model_id> --port 8080",
    ),
    "open_webui": EngineSpec(
        name="Open WebUI",
        port=3000,
        default_endpoint="http://127.0.0.1:3000/api",
        kv_cache_tech="Universal Reverse Proxy Cache",
        quantization_formats=["All (Gateway)"],
        ideal_use_case="Interface unificada de chat, RAG local e orquestração de múltiplos nós",
        launch_command="open-webui serve --port 3000",
    ),
    "cortex": EngineSpec(
        name="Cortex.cpp (Jan.ai)",
        port=39281,
        default_endpoint="http://127.0.0.1:39281/v1",
        kv_cache_tech="C++ High Performance Tensor Engine",
        quantization_formats=["GGUF", "ONNX"],
        ideal_use_case="Runtime local multi-plataforma embarcado",
        launch_command="cortex run <model_id>",
    ),
    "gpt4all": EngineSpec(
        name="GPT4All (Nomic AI)",
        port=4891,
        default_endpoint="http://127.0.0.1:4891/v1",
        kv_cache_tech="CPU AVX2 Optimization Engine",
        quantization_formats=["GGUF"],
        ideal_use_case="Desktop local offline sem necessidade de GPU",
        launch_command="gpt4all-api-server --port 4891",
    ),
    "ollama": EngineSpec(
        name="Ollama Local & Mesh",
        port=11434,
        default_endpoint="http://127.0.0.1:11434/v1",
        kv_cache_tech="Modelfile GGUF Runner",
        quantization_formats=["GGUF"],
        ideal_use_case="Facilidade de uso, download de modelos e CLI rápida",
        launch_command="ollama serve",
    ),
}


@dataclass
class CompetitorResult:
    engine: str
    endpoint: str
    content: str
    latency_ms: float
    success: bool
    error: str | None = None


class OllamaCompetitorsClient:
    """Cliente soberano de abstração para todos os 12 concorrentes do Ollama e Self-Host Vault."""

    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout
        self.vault_path = VAULT_SSD_PATH

    @staticmethod
    def is_port_open(host: str, port: int, timeout: float = 0.4) -> bool:
        """Verifica se uma porta de rede está escutando."""
        try:
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except (TimeoutError, ConnectionRefusedError, OSError):
            return False

    def detect_active_servers(self) -> dict[str, dict[str, Any]]:
        """Varre e identifica quais servidores de inferência locais estão ativos."""
        results = {}
        targets = [
            ("vLLM", "127.0.0.1", 8000, "http://127.0.0.1:8000/v1"),
            ("SGLang", "127.0.0.1", 30000, "http://127.0.0.1:30000/v1"),
            ("llama.cpp / TGI", "127.0.0.1", 8080, "http://127.0.0.1:8080/v1"),
            ("LocalAI", "127.0.0.1", 8081, "http://127.0.0.1:8081/v1"),
            ("Aphrodite Engine", "127.0.0.1", 2242, "http://127.0.0.1:2242/v1"),
            ("Tabby Assistant", "127.0.0.1", 8082, "http://127.0.0.1:8082/v1"),
            ("Exo P2P Mesh", "127.0.0.1", 52415, "http://127.0.0.1:52415/v1"),
            ("Open WebUI", "127.0.0.1", 3000, "http://127.0.0.1:3000/api"),
            ("Cortex.cpp", "127.0.0.1", 39281, "http://127.0.0.1:39281/v1"),
            ("GPT4All", "127.0.0.1", 4891, "http://127.0.0.1:4891/v1"),
            ("Ollama Local", "127.0.0.1", 11434, "http://127.0.0.1:11434/v1"),
            ("Chinese AI Vault", "127.0.0.1", 8124, "http://127.0.0.1:8124/v1"),
            ("ClickUp Brain Proxy", "127.0.0.1", 8123, "http://127.0.0.1:8123/v1"),
        ]

        for name, host, port, ep in targets:
            active = self.is_port_open(host, port)
            results[name] = {
                "active": active,
                "port": port,
                "endpoint": ep,
                "status": "OPERATIONAL" if active else "OFFLINE",
            }
        return results

    def list_mined_catalog(self) -> list[dict[str, Any]]:
        """Carrega o catálogo minerado no SSD SATA de 500 GB."""
        catalog_file = self.vault_path / "servers_catalog" / "self_hosted_servers_catalog.json"
        if catalog_file.exists():
            try:
                return json.loads(catalog_file.read_text(encoding="utf-8"))
            except Exception as e:
                logger.error("Erro ao ler catálogo minerado: %s", e)
        return []

    def list_free_mesh_nodes(self) -> list[dict[str, Any]]:
        """Retorna lista de nós comunitários e endpoints gratuitos confiáveis."""
        nodes_file = self.vault_path / "free_mesh_nodes" / "active_free_nodes_registry.json"
        if nodes_file.exists():
            try:
                return json.loads(nodes_file.read_text(encoding="utf-8"))
            except Exception as e:
                logger.error("Erro ao ler nós free mesh: %s", e)
        return []

    def get_docker_compose_path(self) -> Path:
        """Retorna o caminho do arquivo docker-compose unificado no SSD de 500 GB."""
        return self.vault_path / "docker_stacks" / "docker-compose-all-competitors.yml"

    def get_python_extractions(self) -> dict[str, str]:
        """Lê os códigos Python minerados hoje no SSD de 500 GB."""
        py_dir = self.vault_path / "python_extraction_2026_11_08"
        results = {}
        if py_dir.exists():
            for f in py_dir.glob("*.py"):
                results[f.name] = f.read_text(encoding="utf-8")
        return results

    def ask(
        self,
        prompt: str,
        engine: str = "auto",
        model: str | None = None,
        system: str | None = None,
        max_tokens: int = 2048,
    ) -> CompetitorResult:
        """
        Executa inferência no concorrente selecionado ou faz roteamento automático
        para o primeiro servidor ativo com failover para o Chinese Vault (:8124).
        """
        t0 = time.perf_counter()
        active_map = self.detect_active_servers()

        target_ep = None
        target_name = engine

        if engine != "auto":
            for spec_key, spec in COMPETITORS_SPECS.items():
                if engine.lower() in spec_key or spec_key in engine.lower():
                    target_ep = spec.default_endpoint
                    target_name = spec.name
                    break

        candidates = []
        if target_ep:
            candidates.append((target_name, target_ep))

        # Adiciona motores operacionais por ordem de eficiência
        if active_map.get("vLLM", {}).get("active"):
            candidates.append(("vLLM", "http://127.0.0.1:8000/v1"))
        if active_map.get("SGLang", {}).get("active"):
            candidates.append(("SGLang", "http://127.0.0.1:30000/v1"))
        if active_map.get("Aphrodite Engine", {}).get("active"):
            candidates.append(("Aphrodite Engine", "http://127.0.0.1:2242/v1"))
        if active_map.get("LocalAI", {}).get("active"):
            candidates.append(("LocalAI", "http://127.0.0.1:8081/v1"))
        if active_map.get("Chinese AI Vault", {}).get("active"):
            candidates.append(("Chinese AI Vault (:8124)", "http://127.0.0.1:8124/v1"))
        if active_map.get("Ollama Local", {}).get("active"):
            candidates.append(("Ollama Local", "http://127.0.0.1:11434/v1"))

        # Fallback garantido sempre ativo
        candidates.append(("Chinese AI Vault (:8124)", "http://127.0.0.1:8124/v1"))

        chosen_model = model or "qwen-2.5-coder-32b"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": chosen_model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.2,
        }
        data_bytes = json.dumps(payload).encode("utf-8")

        last_error = ""
        for name, ep in candidates:
            url = f"{ep}/chat/completions"
            req = urllib.request.Request(
                url,
                data=data_bytes,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    dt = (time.perf_counter() - t0) * 1000.0
                    choices = data.get("choices", [])
                    if choices:
                        content = choices[0].get("message", {}).get("content", "")
                        return CompetitorResult(
                            engine=name,
                            endpoint=ep,
                            content=content,
                            latency_ms=dt,
                            success=True,
                        )
                    last_error = f"{name}: Choices vazio"
            except Exception as exc:
                last_error = f"{name}: {exc}"
                continue

        dt = (time.perf_counter() - t0) * 1000.0
        return CompetitorResult(
            engine="Failover Exhausted",
            endpoint="None",
            content="",
            latency_ms=dt,
            success=False,
            error=last_error,
        )

    @staticmethod
    def get_engine_specs() -> dict[str, EngineSpec]:
        """Retorna as especificações de engenharia de todos os concorrentes."""
        return COMPETITORS_SPECS
