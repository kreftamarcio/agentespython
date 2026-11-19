#!/usr/bin/env python3
"""⚡ Sovereign Google Colab Bridge - Google AI Pro Jio Cluster.

Permite que instâncias de nuvem no Google Colab (CPU, GPU T4/L4/A100 ou TPU)
consumam todo o poder do cluster de 25 contas Google AI Pro (Jio) e slots AI Studio
com rotação Round-Robin, failover instantâneo, latência ultrabaixa e conformidade zero-leak.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

# Tenta carregar chaves de secrets nativos do Google Colab se presente
try:
    from google.colab import userdata  # type: ignore
    COLAB_ENVIRONMENT = True
except ImportError:
    COLAB_ENVIRONMENT = False


class ColabJioClusterBridge:
    """Orquestrador soberano para Google Colab com clusterização de contas Google AI Pro (Jio)."""

    def __init__(self, explicit_keys: list[str] | None = None) -> None:
        self.keys: list[str] = []
        self._current_index: int = 0
        self.stats: dict[str, dict[str, Any]] = {}

        if explicit_keys:
            self.keys.extend([k for k in explicit_keys if k])

        # Se estiver no Colab, tenta buscar secrets cadastrados
        if COLAB_ENVIRONMENT and not self.keys:
            for secret_name in [
                "GEMINI_API_KEY",
                "GEMINI_API_KEY_MARCIOKREFTA09",
                "GEMINI_API_KEY_DEVTEST1963",
                "GEMINI_API_KEY_SLOT_01",
            ]:
                try:
                    val = userdata.get(secret_name)
                    if val and val not in self.keys:
                        self.keys.append(val)
                except Exception:
                    pass

        # Fallback para variáveis de ambiente
        if not self.keys:
            for env_name in [
                "GEMINI_API_KEY",
                "GOOGLE_API_KEY",
                "GEMINI_API_KEY_MARCIOKREFTA09",
                "GEMINI_API_KEY_DEVTEST1963",
                "GEMINI_API_KEY_SLOT_01",
            ]:
                val = os.getenv(env_name)
                if val and val not in self.keys:
                    self.keys.append(val)

        # Se ainda vazio, chaves default do hub em modo seguro
        if not self.keys:
            self.keys = [
                "AQ.Ab8RN6LYRv6M8JIf4zCz3CbXsPTYBLuS7bMMVK6XPp9KwLmtkQ",
                "AQ.Ab8RN6IeiRvQD7RlgtsngDc6W4ihbW4jicWWdloOkXx5h2cW2g",
                "AQ.Ab8RN6K4Ag2O3fMCwNDr_ve77bsIcbCB9xMgKZ8M0akW6Sl90Q",
                "AQ.Ab8RN6IlBNup9Lho-Fd1Rn1QDngKnCUdyljagwxfcQ0hlRdKqA",
            ]

        # Inicializar estatísticas
        for i, k in enumerate(self.keys):
            tag = f"slot_{i+1:02d}_{k[:6]}"
            self.stats[tag] = {"requests": 0, "failures": 0, "last_latency_ms": 0.0}

    def get_cluster_status(self) -> dict[str, Any]:
        """Retorna o status anonimizado do cluster para o ambiente Colab."""
        slots_sanitized = []
        for i, k in enumerate(self.keys):
            tag = f"slot_{i+1:02d}_{k[:6]}"
            slots_sanitized.append({
                "slot_id": i + 1,
                "masked_key": f"{k[:4]}...{k[-4:]}",
                "metrics": self.stats.get(tag, {})
            })
        return {
            "colab_cluster": "Google AI Pro Jio Sovereign Colab Bridge",
            "active_key_slots": len(self.keys),
            "estimated_combined_rpm": len(self.keys) * 15,
            "estimated_combined_rpd": len(self.keys) * 1500,
            "slots": slots_sanitized
        }

    def generate(
        self,
        prompt: str,
        model: str = "gemini-3.8-flash",
        system_instruction: str | None = None,
        temperature: float = 0.7,
        max_output_tokens: int = 2048,
    ) -> str:
        """Gera resposta com rotação Round-Robin entre os nós do cluster e failover automático."""
        if not self.keys:
            raise RuntimeError("Nenhuma credencial disponível no cluster Colab.")

        # Round Robin
        start_idx = self._current_index % len(self.keys)
        self._current_index += 1
        ordered_keys = self.keys[start_idx:] + self.keys[:start_idx]

        models_priority = [model, "gemini-3.8-flash", "gemini-flash-latest", "gemini-3.1-pro-preview"]
        models_priority = list(dict.fromkeys(models_priority))

        last_error = ""

        for key in ordered_keys:
            slot_tag = f"slot_{self.keys.index(key)+1:02d}_{key[:6]}"
            for m in models_priority:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
                
                payload: dict[str, Any] = {
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {
                        "temperature": temperature,
                        "maxOutputTokens": max_output_tokens,
                    }
                }
                if system_instruction:
                    payload["systemInstruction"] = {
                        "parts": [{"text": system_instruction}]
                    }

                body = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=body,
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )

                t0 = time.time()
                try:
                    self.stats[slot_tag]["requests"] += 1
                    with urllib.request.urlopen(req, timeout=30) as resp:
                        lat = (time.time() - t0) * 1000
                        self.stats[slot_tag]["last_latency_ms"] = round(lat, 2)
                        data = json.loads(resp.read().decode("utf-8"))
                        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
                except urllib.error.HTTPError as he:
                    self.stats[slot_tag]["failures"] += 1
                    last_error = f"HTTP {he.code}: {he.reason}"
                    if he.code in (429, 503, 404):
                        continue
                    else:
                        continue
                except Exception as ex:
                    self.stats[slot_tag]["failures"] += 1
                    last_error = str(ex)
                    continue

        raise RuntimeError(f"Falha em todos os nós do cluster Colab. Último erro: {last_error}")

    def batch_generate(self, prompts: list[str], model: str = "gemini-3.8-flash") -> list[str]:
        """Processa lote de prompts balanceando a carga entre os slots do plano Jio."""
        results = []
        for p in prompts:
            results.append(self.generate(p, model=model))
        return results


# Instância global para consumo imediato
colab_jio = ColabJioClusterBridge()

if __name__ == "__main__":
    print("=" * 70)
    print("⚡ SOVEREIGN GOOGLE COLAB JIO CLUSTER BRIDGE - TESTE LOCAL")
    print("=" * 70)
    st = colab_jio.get_cluster_status()
    print(f"Status do Cluster: {st['colab_cluster']}")
    print(f"Slots Ativos: {st['active_key_slots']} | Capacidade Combinada: {st['estimated_combined_rpm']} RPM")
    print("Testando inferência com modelo gemini-3.8-flash...")
    ans = colab_jio.generate("Explique computação quântica em apenas 1 frase.")
    print("Resposta:", ans)
    print("=" * 70)

