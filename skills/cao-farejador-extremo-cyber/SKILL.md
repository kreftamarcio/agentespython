---
name: cao-farejador-extremo-cyber
description: "Cão farejador analítico de cibersegurança de fronteira, Google ADK Tools, OWASP LLM01-LLM10, FIDO2 Passkeys, Criptografia Pós-Quântica (Module-LWE ML-KEM/ML-DSA) e NeMo Guardrails Colang 2.0."
---

# 🐕 Cão Farejador Extremo & Cibersegurança de Fronteira

Skill de detecção, contenção e auditoria forense de vulnerabilidades em modelos de IA, agentes autônomos e infraestruturas críticas, sintetizada da Master Class Google ADK Tools & CampusX (Chat Gemini: https://share.gemini.google/mjhUnBtKrYrm).

## Pilares de Operação

1. **OWASP Top 10 for LLMs (2025/2026):**
   - **LLM01 (Prompt Injection):** Detecção estatística de delimitadores por Entropia de Shannon $H(X) \ge 4.5$ e isolamento de contexto.
   - **LLM02 (Insecure Output Handling):** AST parsing determinístico antes de submeter outputs gerados a interpretadores.
   - **LLM03 (Training Data Poisoning):** Análise de integridade de corpora via assinaturas Sigstore cosign e verificação de distância cosseno.
   - **LLM04 (Model Denial of Service):** Algoritmos de Token-Bucket decorrelacionados com full-jitter exponencial contra Context Window Bombing.
   - **LLM06 (Sensitive Information Disclosure):** Mascaramento em streaming com filtros regex de alta entropia para chaves de API e PII.
   - **LLM07 (Insecure Plugin Design):** Function Calling seguro no Google ADK com validação estrita via Pydantic v2.
   - **LLM08 (Excessive Agency):** Veto executivo HITL (Human-in-the-Loop) obrigatório para mutações destrutivas e transações.

2. **Criptografia Pós-Quântica (PQC NIST FIPS 203/204):**
   - **ML-KEM (Kyber):** Estabelecimento seguro de chave simétrica sob dureza matemática de reticulados Module-LWE contra descriptografia retroativa "Harvest Now, Decrypt Later".
   - **ML-DSA (Dilithium):** Assinatura digital inviolável para artefatos e deploys agênticos.

3. **Autenticação Biométrica e FIDO2 WebAuthn:**
   - Eliminação de senhas compartilhadas e credenciais estáticas.
   - Vinculação de credenciais aos silícios Secure Enclave / TPM 2.0.

4. **Guardrails Semânticos & Mecanismos de Alinhamento:**
   - Máquina de estados determinística Colang 2.0 (NVIDIA NeMo Guardrails).
   - Detecção de desalinhamento latente via Sparse Autoencoders (SAEs).
   - Ancoragem em Grafo DAG de Entailment semântico contra alucinações.
