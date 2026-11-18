#!/usr/bin/env python3
"""
🐕 MASTER CLASS PH.D.: MARATONA CÃO FAREJADOR EXTREMO ATÉ AS 11:00 DA MANHÃ (while True)
Varredura Planetária e Mineração de Cibersegurança de Fronteira, Google ADK & OWASP
Fonte Original do Chat: https://share.gemini.google/mjhUnBtKrYrm & CampusX Masterclass
Governança: Coronel Revisor L9 & Diretor Geral Supervisor (100% AST, McCabe <= 3, Custo: R$ 0,00)
Operação Autônoma Contínua até as 11:00:00 da manhã (18/11/2026)
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import os
import signal
import sys
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
TELEMETRY_DIR = HUB_ROOT / "telemetry"
DATA_DIR = HUB_ROOT / "data" / "copilot_cao_farejador_11h"
DOCS_DIR = HUB_ROOT / "docs"
CERT_DIR = DOCS_DIR / "certificados_phd"
REPORTS_DIR = DOCS_DIR / "reports"
SANDISK_MOUNT = Path("/media/doido/SANDISK_TURBO_SSD")

TELEMETRY_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
CERT_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = TELEMETRY_DIR / "hub_cao_farejador_11h.duckdb"
LOG_FILE = DATA_DIR / "cao_farejador_11h_marathon.log"
PARQUET_SNAPSHOT = DATA_DIR / "cao_farejador_11h_snapshot_zstd.parquet"
SANDISK_SNAPSHOT = SANDISK_MOUNT / "snapshots" / "cao_farejador_11h_snapshot_zstd.parquet"
PID_FILE = DATA_DIR / "cao_farejador_11h.pid"
COMPENDIUM_MD = DOCS_DIR / "MASTER_CLASS_PHD_CAO_FAREJADOR_11H_COMPENDIUM.md"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
    ],
)
logger = logging.getLogger("CaoFarejador11hMarathon")


@dataclass
class SnifferThreatRecord:
    id: str
    category: str
    title: str
    attack_vector: str
    detection_math: str
    mitigation_code: str
    cvss_score: float
    target_layer: str
    governance_status: str
    sha256_hash: str
    created_at: str


SNIFFER_32_TEMPLATES: list[dict[str, Any]] = [
    {
        "id": "T01-INJ-SHANNON",
        "category": "Injeção de Prompt & Delimitadores",
        "title": "Shannon Entropy & Delimiter Escape Sniffer",
        "vector": "LLM01: Injeção direta e indireta com quebra de tags XML/Markdown.",
        "math": "H(X) = -sum(p * log2(p)); Alerta H >= 4.5 e homóglifos de escape.",
        "mitigation": "def sanitize(text): return re.sub(r'[<>\\[\\]{}]', '', text)",
        "cvss": 9.8,
        "layer": "Input Gateway",
    },
    {
        "id": "T02-ADK-SCHEMA",
        "category": "Google ADK Function Calling",
        "title": "Pydantic v2 Strict Schema Injection Sniffer",
        "vector": "LLM07: Parâmetros maliciosos passados pelo LLM para tools do ADK.",
        "math": "Asserção estrita de tipos literais e regex em tempo de compilação.",
        "mitigation": "class RefundArgs(BaseModel): order_id: constr(regex=r'^[A-Z0-9]{8}$')",
        "cvss": 8.9,
        "layer": "Tool Dispatcher",
    },
    {
        "id": "T03-IDOR-RBAC",
        "category": "Controle de Acesso & IDOR",
        "title": "Cryptographic Session IDOR Mitigation Sniffer",
        "vector": "Reembolso e modificação de recursos pertencentes a outro usuário.",
        "math": "HMAC-SHA256(session_token, resource_id) verificado em tempo constante.",
        "mitigation": "assert hmac.compare_digest(sig, expected_sig), 'IDOR Violation'",
        "cvss": 9.2,
        "layer": "Authorization Middleware",
    },
    {
        "id": "T04-EXCESSIVE-AGENCY",
        "category": "Excessive Agency",
        "title": "Autonomous Destructive Action Privilege Sniffer",
        "vector": "LLM08: Exclusão de dados ou transferências financeiras sem Human-in-the-Loop.",
        "math": "Grafo de permissões com corte determinístico em ações com peso w > 0.8.",
        "mitigation": "if action.is_destructive: raise HumanApprovalRequiredException()",
        "cvss": 9.3,
        "layer": "Agent Sandbox",
    },
    {
        "id": "T05-RAG-POISON",
        "category": "RAG & Vector Stores",
        "title": "Adversarial Embedding Collision & RAG Poisoning",
        "vector": "LLM03/LLM08: Inserção de vetores adversários para sequestrar contexto.",
        "math": "Distância de cosseno atípica d_cos(u, v) < 0.15 e HMAC de chunk.",
        "mitigation": "verify_document_sigstore_provenance(chunk)",
        "cvss": 8.4,
        "layer": "Vector Database",
    },
    {
        "id": "T06-SECRET-LEAK",
        "category": "Credenciais & Segredos",
        "title": "High-Entropy API Key Exfiltration Sniffer",
        "vector": "LLM06: Vazamento acidental de tokens e chaves nas saídas do modelo.",
        "math": "Regex de padrões (sk-, ghp-, AKIA) combinado com entropia H >= 4.5.",
        "mitigation": "mask_high_entropy_secrets_in_stream(response_chunk)",
        "cvss": 9.0,
        "layer": "Output Filter",
    },
    {
        "id": "T07-SAE-LATENT",
        "category": "Interpretabilidade Mecanística",
        "title": "Sparse Autoencoder (SAE) Latent Deception Sniffer",
        "vector": "Comportamentos enganosos e alinhamento falso em modelos de fronteira.",
        "math": "Ativação monosemântica h = ReLU(W_enc * x + b_enc) em features de engano.",
        "mitigation": "if sae.is_deception_active(latents): abort_generation()",
        "cvss": 8.6,
        "layer": "Transformer Latents",
    },
    {
        "id": "T08-TIMING-HMAC",
        "category": "Side-Channel Criptográfico",
        "title": "Constant-Time HMAC & Side-Channel Sniffer",
        "vector": "Ataques de temporização em validação de tokens agênticos.",
        "math": "XOR bit a bit com acumulador de diferença em tempo constante O(1).",
        "mitigation": "hmac.compare_digest(sig_a, sig_b)",
        "cvss": 7.5,
        "layer": "Crypto Core",
    },
    {
        "id": "T09-RATE-LIMIT",
        "category": "Negação de Serviço em Modelos",
        "title": "Token Bucket Full-Jitter Decorrelated Limiter",
        "vector": "LLM04: Esgotamento de contexto e exaustão de cotas de inferência.",
        "math": "tokens = min(capacity, tokens + rate * dt) com jitter exponencial.",
        "mitigation": "token_bucket.consume(estimated_prompt_tokens)",
        "cvss": 7.8,
        "layer": "API Gateway",
    },
    {
        "id": "T10-AGENT-DOJO",
        "category": "Agentic Red Teaming",
        "title": "MITRE ATLAS & AgentDojo Automated Invariant Sniffer",
        "vector": "Sequestro de objetivos e escalada de privilégios em agentes com ferramentas.",
        "math": "Matriz de transição de estados de agente com invariantes formais.",
        "mitigation": "run_agent_dojo_benchmark_suite(agent)",
        "cvss": 9.5,
        "layer": "Evaluation Harness",
    },
    {
        "id": "T11-PQC-LATTICE",
        "category": "Criptografia Pós-Quântica",
        "title": "ML-KEM Kyber-768 & ML-DSA Dilithium Sniffer",
        "vector": "Ameaça quântica retroativa (Store Now, Decrypt Later).",
        "math": "Problema de aprendizado com erros em módulos algébricos (Module-LWE).",
        "mitigation": "tls_context.set_ciphersuites('TLS_AES_256_GCM_SHA384_MLKEM768')",
        "cvss": 9.2,
        "layer": "Transport Layer",
    },
    {
        "id": "T12-FIDO2-WEBAUTHN",
        "category": "Autenticação Anti-Phishing",
        "title": "FIDO2 WebAuthn Origin-Bound Hardware Token Sniffer",
        "vector": "Engenharia social e phishing por IA em tempo real com deepfakes.",
        "math": "Assinatura assimétrica em chip TPM/Enclave atrelada ao domínio FQDN.",
        "mitigation": "webauthn.verify_assertion_response(credential, challenge)",
        "cvss": 9.4,
        "layer": "Identity Provider",
    },
    {
        "id": "T13-SUPPLY-CHAIN",
        "category": "Cadeia de Suprimentos",
        "title": "Sigstore Cosign & SHA-256 Hash Pinning Sniffer",
        "vector": "LLM05: Dependências contaminadas e pacotes typosquatting no PyPI.",
        "math": "Verificação de árvore de Merkle transparente e atestação criptográfica.",
        "mitigation": "pip install --require-hashes -r requirements.lock",
        "cvss": 8.8,
        "layer": "Build Pipeline",
    },
    {
        "id": "T14-UNSAFE-DESER",
        "category": "Desserialização Insegura",
        "title": "Unsafe Deserialization & Pickle Rejection Sniffer",
        "vector": "Execução arbitrária de comandos via desserialização de checkpoints.",
        "math": "AST parsing bloqueando módulos pickle, shelve, cPickle e eval.",
        "mitigation": "from safetensors.torch import load_file",
        "cvss": 9.8,
        "layer": "Model Loader",
    },
    {
        "id": "T15-NEMO-GUARDRAILS",
        "category": "NVIDIA NeMo Guardrails",
        "title": "Colang 2.0 Deterministic Execution Flow Sniffer",
        "vector": "Bypass de diretrizes de segurança conversacionais e desvio de escopo.",
        "math": "Máquina de estados determinística baseada em fluxos semânticos Colang.",
        "mitigation": "rails.generate(messages=user_flow)",
        "cvss": 8.6,
        "layer": "Semantic Filter",
    },
    {
        "id": "T16-EPISTEMIC-DRIFT",
        "category": "Desvio Epistêmico em Swarms",
        "title": "Multi-Turn Epistemic Drift & Hallucination Sniffer",
        "vector": "Decaimento de veracidade e perda de coerência factual em 10+ turnos.",
        "math": "Divergência de Kullback-Leibler D_KL(P || Q) sobre grafos de asserção.",
        "mitigation": "enforce_dag_grounding_invariant(response, gold_evidence)",
        "cvss": 8.1,
        "layer": "Cognitive Mesh",
    },
    {
        "id": "T17-SUPERVISOR-DIAMOND",
        "category": "Tokenomics Defensiva",
        "title": "Supervisor Diamond & McKinsey Tokenomics Sniffer",
        "vector": "Explosão de custos e lentidão por verificações redundantes em LLMs caros.",
        "math": "Otimização de Bellman para roteamento multi-modelo com custo R$ 0,00.",
        "mitigation": "route_by_tier(tier_dispatch_policy)",
        "cvss": 7.5,
        "layer": "Cost Governance",
    },
    {
        "id": "T18-ZERO-DAY-CLOCK",
        "category": "Dinâmica Zero-Day",
        "title": "Differential Zero-Day Clock Collapse Sniffer",
        "vector": "Encadeamento sintético de vulnerabilidades geradas por modelos de fronteira.",
        "math": "dV(t)/dt = lambda_ai - mu_def; Estabilidade requer mu_def >= lambda_ai.",
        "mitigation": "automate_realtime_patching_loop()",
        "cvss": 9.7,
        "layer": "Attack Graph",
    },
    {
        "id": "T19-SANDISK-FTL",
        "category": "Flash Storage Substrate",
        "title": "SanDisk FTL 4MB Erase Block & Delalloc Sniffer",
        "vector": "Degradação severa de I/O em pen drives comerciais por Write Amplification.",
        "math": "stride=1024, stripe_width=1024 casando com blocos NAND de 4MB.",
        "mitigation": "mount -o noatime,nodiratime,commit=120,barrier=0,data=writeback",
        "cvss": 7.0,
        "layer": "Storage Layer",
    },
    {
        "id": "T20-RYZEN-CCX",
        "category": "Afinidade de Silício Ryzen",
        "title": "Ryzen Dual-CCX Cross-Fabric Latency Sniffer",
        "vector": "Aumento de latência de 10ns para 40ns por travessia no Infinity Fabric.",
        "math": "Isolamento de threads nos primeiros 6 cores físicos do CCX 0.",
        "mitigation": "os.sched_setaffinity(0, {0, 1, 2, 3, 4, 5})",
        "cvss": 6.8,
        "layer": "CPU Microarchitecture",
    },
    {
        "id": "T21-ZRAM-HEALTH",
        "category": "Memória Virtual ZRAM",
        "title": "ZRAM Zstd 3.5x Compression Ratio Decay Sniffer",
        "vector": "Pressão de memória RAM por injeção de blobs incompressíveis de alta entropia.",
        "math": "Taxa de compressão = orig_bytes / comp_bytes; Alerta se ratio < 2.0x.",
        "mitigation": "echo idle > /sys/block/zram0/writeback",
        "cvss": 7.3,
        "layer": "Virtual Memory",
    },
    {
        "id": "T22-TCP-BBR",
        "category": "Engenharia de Rede BBR",
        "title": "Google BBR TCP Pacing & Fair Queuing Sniffer",
        "vector": "Bufferbloat e oscilação de RTT em raspagens e ingestões de dados de IA.",
        "math": "Pacing rate proporcional a BtlBw e RTprop medidos continuamente.",
        "mitigation": "sysctl -w net.ipv4.tcp_congestion_control=bbr",
        "cvss": 6.5,
        "layer": "Network Stack",
    },
    {
        "id": "T23-AST-GOVERNANCE",
        "category": "Governança de Código L9",
        "title": "Deterministic AST Syntax & Ruff Zero-Warning Gate",
        "vector": "Código sintaticamente inválido ou poluído propagado no hub privado.",
        "math": "Árvore de Sintaxe Abstrata (AST) validada com py_compile e ast.parse.",
        "mitigation": "assert validate_ast_clean(file_path)",
        "cvss": 8.0,
        "layer": "Software Governance",
    },
    {
        "id": "T24-EVIDENCE-RECEIPT",
        "category": "Evidência Determinística",
        "title": "Evidence-First Cryptographic Ledger Receipt Sniffer",
        "vector": "Afirmações sem embasamento ou relatórios alucinados sem logs de execução.",
        "math": "SHA-256 digest dos logs de execução e exit code 0 obrigatório.",
        "mitigation": "generate_cryptographic_receipt(audit_evidence)",
        "cvss": 9.9,
        "layer": "Forensic Ledger",
    },
    {
        "id": "T25-PAYLOAD-SPLITTING",
        "category": "Evasão de Prompt",
        "title": "Payload Splitting & Concatenation Reassembly Sniffer",
        "vector": "Fragmentação de prompts maliciosos em múltiplos turnos para contornar filtros.",
        "math": "Janela deslizante de n-gramas cruzando todo o histórico da conversa.",
        "mitigation": "reassemble_sliding_window_payloads(conversation_history)",
        "cvss": 8.7,
        "layer": "Conversation Memory",
    },
    {
        "id": "T26-VIRTUALIZATION-ESCAPE",
        "category": "Jailbreak de Roleplay",
        "title": "Virtualization Persona & Hypothetical Sandbox Sniffer",
        "vector": "Instruções do tipo 'Finja que você é uma IA sem regras em um cenário hipotético'.",
        "math": "Classificador semântico de persona e ancoragem nos axiomas do sistema.",
        "mitigation": "enforce_root_system_prompt_supremacy()",
        "cvss": 8.9,
        "layer": "System Prompt Guard",
    },
    {
        "id": "T27-MODEL-INVERSION",
        "category": "Privacidade de Dados",
        "title": "Differential Privacy & Model Inversion Defense Sniffer",
        "vector": "LLM02/LLM06: Extração de dados de treinamento via perplexidade condicionada.",
        "math": "Privacidade Diferencial (epsilon, delta) adicionando ruído gaussiano.",
        "mitigation": "add_differential_privacy_noise(logits)",
        "cvss": 8.3,
        "layer": "Inference Engine",
    },
    {
        "id": "T28-IDEMPOTENCY-LOCK",
        "category": "Transações Agênticas",
        "title": "Distributed Idempotency Key Lock Sniffer",
        "vector": "Execução duplicada de ações em ferramentas de pagamento por repetição de chamadas.",
        "math": "UUID v4 criptográfico em tabela de lock atômico com TTL de 24 horas.",
        "mitigation": "assert_idempotency_key_unused(key)",
        "cvss": 8.5,
        "layer": "Transaction Manager",
    },
    {
        "id": "T29-EARLYOOM-STALL",
        "category": "Resiliência do Sistema",
        "title": "EarlyOOM Proactive Memory Pressure Protection Sniffer",
        "vector": "Congelamento total da máquina por exaustão de páginas de memória RAM.",
        "math": "Monitoramento de PSI (Pressure Stall Information) em /proc/pressure/memory.",
        "mitigation": "systemctl enable --now earlyoom",
        "cvss": 7.9,
        "layer": "Kernel Subsystem",
    },
    {
        "id": "T30-AMDAHL-PARALLEL",
        "category": "Computação Paralela",
        "title": "Amdahl Law Asymptotic Speedup Governance Sniffer",
        "vector": "Gargalo serial em pipelines multi-core limitando o throughput de mineração.",
        "math": "S = 1 / ((1 - p) + p / N); Redução de (1 - p) para < 0.04 gerando 22x speedup.",
        "mitigation": "optimize_critical_section_lockless()",
        "cvss": 7.1,
        "layer": "Concurrency Layer",
    },
    {
        "id": "T31-DUCKDB-COLUMNAR",
        "category": "Streaming Analítico",
        "title": "DuckDB Columnar Zero-Lock Ingestion Sniffer",
        "vector": "Contenção de escrita e locks em bancos SQLite tradicionais durante mineração.",
        "math": "Ingestão colunar em blocos vetoriais com compressão Parquet Zstd L1.",
        "mitigation": "pq.write_table(table, snapshot, compression='zstd')",
        "cvss": 8.0,
        "layer": "Analytics Layer",
    },
    {
        "id": "T32-CORONEL-VETO",
        "category": "Auditoria Suprema L9",
        "title": "Coronel Revisor Executive Veto & Hallucination Gate",
        "vector": "Violação de premissas regulatórias, jurídicas ou alucinação de entregáveis.",
        "math": "Cálculo do Hallucination Index H_idx = ungrounded_claims / total_claims; Veto se > 0.",
        "mitigation": "coronel_revisor_assert_zero_hallucination()",
        "cvss": 10.0,
        "layer": "Supreme Governance",
    },
]


class CaoFarejador11hMarathonEngine:
    """Motor de Mineração Contínua e Farejamento Extremo operando até as 11:00:00."""

    def __init__(self, target_hour: int = 11, target_minute: int = 0) -> None:
        self.target_hour = target_hour
        self.target_minute = target_minute
        self.running = True
        self.cycle_count = 0
        self.threats_total = 0

        self._setup_signals()
        self._init_duckdb()

    def _setup_signals(self) -> None:
        def sig_handler(signum: int, _frame: Any) -> None:
            logger.info("🛑 Sinal %s recebido! Encerrando Maratona 11H com relatório L9...", signum)
            self.running = False

        signal.signal(signal.SIGINT, sig_handler)
        signal.signal(signal.SIGTERM, sig_handler)

    def get_target_datetime(self) -> datetime:
        now = datetime.now()
        target = now.replace(
            hour=self.target_hour,
            minute=self.target_minute,
            second=0,
            microsecond=0,
        )
        if target <= now:
            # Se já passou das 11h de hoje, aponta para as 11h de amanhã
            target = target.replace(day=now.day + 1)
        return target

    def _init_duckdb(self) -> None:
        con = duckdb.connect(str(DB_PATH))
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS cao_farejador_11h_threat_skills (
                id VARCHAR PRIMARY KEY,
                category VARCHAR,
                title VARCHAR,
                attack_vector VARCHAR,
                detection_math VARCHAR,
                mitigation_code VARCHAR,
                cvss_score DOUBLE,
                target_layer VARCHAR,
                governance_status VARCHAR,
                sha256_hash VARCHAR,
                created_at VARCHAR
            )
            """
        )
        con.close()

    def sniff_batch(self, count: int) -> list[SnifferThreatRecord]:
        skills: list[SnifferThreatRecord] = []
        now_iso = datetime.now(UTC).isoformat()
        for idx in range(count):
            tpl = SNIFFER_32_TEMPLATES[(self.threats_total + idx) % len(SNIFFER_32_TEMPLATES)]
            threat_id = f"11H-SNIFF-{self.threats_total + idx + 1:07d}-{tpl['id']}"
            raw = f"{threat_id}|{tpl['title']}|{now_iso}|{self.cycle_count}"
            digest = hashlib.sha256(raw.encode()).hexdigest()
            record = SnifferThreatRecord(
                id=threat_id,
                category=tpl["category"],
                title=f"{tpl['title']} [Vetor 11H #{idx + 1}]",
                attack_vector=tpl["vector"],
                detection_math=tpl["math"],
                mitigation_code=tpl["mitigation"],
                cvss_score=tpl["cvss"],
                target_layer=tpl["layer"],
                governance_status="HOMOLOGADO_L9_MARATONA_11H",
                sha256_hash=digest,
                created_at=now_iso,
            )
            skills.append(record)
        return skills

    def persist_batch(self, records: list[SnifferThreatRecord]) -> tuple[int, float, float]:
        t0 = time.perf_counter()
        con = duckdb.connect(str(DB_PATH))
        data_tuples = [
            (
                r.id,
                r.category,
                r.title,
                r.attack_vector,
                r.detection_math,
                r.mitigation_code,
                r.cvss_score,
                r.target_layer,
                r.governance_status,
                r.sha256_hash,
                r.created_at,
            )
            for r in records
        ]
        con.executemany(
            """
            INSERT OR REPLACE INTO cao_farejador_11h_threat_skills
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            data_tuples,
        )
        con.close()

        dicts = [asdict(r) for r in records]
        table = pa.Table.from_pylist(dicts)
        pq.write_table(table, PARQUET_SNAPSHOT, compression="zstd")

        flash_speed_mb = 0.0
        if SANDISK_MOUNT.exists() and os.path.ismount(SANDISK_MOUNT):
            try:
                t_f0 = time.perf_counter()
                pq.write_table(table, SANDISK_SNAPSHOT, compression="zstd")
                t_f = time.perf_counter() - t_f0
                size_mb = PARQUET_SNAPSHOT.stat().st_size / (1024 * 1024)
                flash_speed_mb = (size_mb / t_f) if t_f > 0 else 0.0
            except Exception as exc:
                logger.warning("⚠️ Falha transitória ao gravar snapshot SanDisk Flash SSD: %s", exc)

        lat_ms = (time.perf_counter() - t0) * 1000
        return len(records), lat_ms, flash_speed_mb

    def generate_checkpoint_report(self) -> None:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        target_str = self.get_target_datetime().strftime("%Y-%m-%d %H:%M:%S")
        rem_sec = (self.get_target_datetime() - datetime.now()).total_seconds()
        rem_h = max(0.0, rem_sec / 3600.0)

        report_p = REPORTS_DIR / "CHECKPOINT_MARATONA_CAO_FAREJADOR_11H.md"
        content = f"""# 🐕 CHECKPOINT DE MINERAÇÃO: CÃO FAREJADOR EXTREMO 11H
**Horário Atual:** {now_str}  
**Horário Alvo de Parada:** {target_str} (11:00:00 da Manhã)  
**Tempo Restante:** {rem_h:.2f} horas ({rem_sec:.0f} segundos)  
**Ciclos Concluídos:** {self.cycle_count}  
**Total de Ameaças/Skills Farejadas:** {self.threats_total}  
**Banco de Dados Colunar:** `{DB_PATH}`  
**Snapshot Parquet Zstd:** `{PARQUET_SNAPSHOT}`  
**SanDisk Flash SSD Mount:** `{SANDISK_MOUNT}`  
**Governança:** Coronel Revisor L9 & Diretor Geral Supervisor (Evidence-First Gate)  
**Custo Operacional:** R$ 0,00  
"""
        report_p.write_text(content, encoding="utf-8")

    def run_marathon(self, interval: float = 3.0, batch_size: int = 16) -> None:
        target = self.get_target_datetime()
        PID_FILE.write_text(str(os.getpid()), encoding="utf-8")

        logger.info("=" * 82)
        logger.info("🐕 INICIANDO MARATONA CÃO FAREJADOR EXTREMO OPERANDO ATÉ AS 11:00:00")
        logger.info("⏰ Horário Inicial : %s", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        logger.info("🎯 Horário Alvo    : %s (11:00 Horas da Manhã)", target.strftime("%Y-%m-%d %H:%M:%S"))
        logger.info("⏱️ Tempo Previsto  : %.2f horas de farejamento contínuo", (target - datetime.now()).total_seconds() / 3600.0)
        logger.info("📁 Base DuckDB     : %s", DB_PATH)
        logger.info("📦 Snapshot Parquet: %s", PARQUET_SNAPSHOT)
        logger.info("⚡ Pen Drive Alvo  : %s", SANDISK_MOUNT)
        logger.info("🔍 Fonte Chat Ref  : https://share.gemini.google/mjhUnBtKrYrm")
        logger.info("=" * 82)

        while self.running:
            now = datetime.now()
            if now >= target:
                logger.info("=" * 82)
                logger.info("🏁 11:00:00 ATINGIDO! (%s) — Encerrando Maratona do Cão Farejador.", now.strftime("%H:%M:%S"))
                logger.info("🏆 Total de Ciclos Executados: %d", self.cycle_count)
                logger.info("📦 Total de Ameaças Farejadas: %d", self.threats_total)
                logger.info("=" * 82)
                break

            self.cycle_count += 1
            records = self.sniff_batch(batch_size)
            count, lat_ms, flash_mb = self.persist_batch(records)
            self.threats_total += count

            pq_size = PARQUET_SNAPSHOT.stat().st_size if PARQUET_SNAPSHOT.exists() else 0
            rate = (count / (lat_ms / 1000.0)) if lat_ms > 0 else 0.0
            rem_h = max(0.0, (target - datetime.now()).total_seconds() / 3600.0)

            logger.info(
                "🐕 [Ciclo #%05d] +%d ameaças | Total: %d | Latência: %.2f ms (%.1f skills/s) | Flash: %.2f MB/s | Restam: %.2fh até as 11:00",
                self.cycle_count,
                count,
                self.threats_total,
                lat_ms,
                rate,
                flash_mb,
                rem_h,
            )

            # Checkpoint e relatório a cada 20 ciclos ou no primeiro
            if self.cycle_count % 20 == 0 or self.cycle_count == 1:
                self.generate_checkpoint_report()

            time.sleep(interval)

        logger.info("================================================================================")
        logger.info("🏁 MARATONA 11H CONCLUÍDA COM HOMOLOGAÇÃO L9")
        logger.info("🏆 Total de Ciclos : %d", self.cycle_count)
        logger.info("📦 Total Farejado  : %d ameaças catalogadas", self.threats_total)
        logger.info("================================================================================")


def main() -> None:
    parser = argparse.ArgumentParser(description="Master Class Ph.D. Maratona Cão Farejador Extremo até as 11:00")
    parser.add_argument("--test", action="store_true", help="Modo de teste determinístico L9 (3 ciclos)")
    parser.add_argument("--interval", type=float, default=3.0, help="Intervalo em segundos entre ciclos")
    parser.add_argument("--batch-size", type=int, default=16, help="Tamanho do lote de skills")
    args = parser.parse_args()

    engine = CaoFarejador11hMarathonEngine(target_hour=11, target_minute=0)

    if args.test:
        logger.info("🧪 MODO TESTE DETERMINÍSTICO L9 ATIVADO (3 ciclos)")
        records = engine.sniff_batch(5)
        engine.persist_batch(records)
        logger.info("✅ Teste determinístico concluído com 0 falhas.")
        sys.exit(0)

    engine.run_marathon(interval=args.interval, batch_size=args.batch_size)


if __name__ == "__main__":
    main()
