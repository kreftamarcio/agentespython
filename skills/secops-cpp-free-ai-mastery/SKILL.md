---
name: secops-cpp-free-ai-mastery
description: "Master Class Ph.D. em SecOps com C/C++, eBPF, Hardening de Binários (ASLR, Full RELRO, Clang CFI) e Modelos de IA Free Tier (Qwen 2.5 Coder 32B, DeepSeek-R1 Distill, Llama 3.3 70B, Mistral NeMo 128k, AgentGG e Garak)."
---

# 🛡️ SecOps com C/C++ & Modelos de IA Free Tier

Skill de engenharia de segurança avançada cobrindo desenvolvimento seguro em C/C++, mitigação de vulnerabilidades de corrupção de memória, telemetria de kernel via eBPF e integração de modelos open-weight gratuitos para análise estática e resposta a incidentes.

## Pilares de Operação

1. **Modern C/C++ Memory Safety:**
   - Adoção de `std::span<const std::byte>` para erradicar buffer overflows (CWE-120/121).
   - Semântica de propriedade exclusiva via `std::unique_ptr` eliminando use-after-free (CWE-416).
   - Invariantes de pré e pós-condições usando C++23 Contracts (`[[pre: ...]]`).

2. **Hardening de Compilador e Linker:**
   - Full Position Independent Executable (`-fPIE -pie`) ativando máxima entropia ASLR.
   - Full RELRO (`-Wl,-z,relro -Wl,-z,now`) e pilha não-executável (`-Wl,-z,noexecstack`).
   - Control Flow Integrity com Clang (`-fsanitize=cfi`) e Shadow Stacks de hardware (`-fcf-protection=full`).
   - Stack protector agressivo (`-fstack-protector-strong`) e `-D_FORTIFY_SOURCE=3`.

3. **Análise Dinâmica e Fuzzing Automatizado:**
   - Shadow memory do AddressSanitizer (ASan) e UndefinedBehaviorSanitizer (UBSan).
   - ThreadSanitizer (TSan) para depuração de concorrência em kernels multiagente.
   - Fuzzing guiado por cobertura com libFuzzer e AFL++.

4. **Observabilidade em Kernel com eBPF:**
   - Inspeção de syscalls de alto risco (`execve`, `openat`, `connect`) via Cilium Tetragon e Falco.
   - Proteção de kernel contra escape de containers através de hooks LSM BPF.
   - Filtragem de pacotes em velocidade de silício na NIC com XDP wire-speed anti-DDoS.

5. **Modelos de IA Free Tier Integrados ($0.00):**
   - **Qwen 2.5 Coder 32B (Groq / Ollama):** Triagem SAST de vulnerabilidades cross-file e mapeamento CWE.
   - **DeepSeek-R1 Distill (Groq / ModelScope):** Prova formal de explorabilidade lógica (PoC verification).
   - **Llama 3.3 70B (Cloudflare Workers AI):** Síntese de playbooks SOAR e relatórios executivos NIST CSF.
   - **Mistral NeMo 128k (Mistral Free API):** Correlação e análise de anomalias em streams massivos de logs.
   - **AgentGG & Garak:** Scanners abertos de SAST agêntico e red-teaming de modelos de IA.

