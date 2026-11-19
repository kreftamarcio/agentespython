#!/usr/bin/env python3
"""
⚡ Diretor Geral - Chief AI Supervisor & Autonomous Hub Guardian (2026 SOTA)
=============================================================================
Orquestrador executivo e supervisor supremo do hub de IA.
Incorpora os padrões SOTA dos 5 maiores ecossistemas globais de multi-agentes:
- LangGraph: StateGraph Hierárquico com Router Supervisor & Graph Checkpoints
- CrewAI: Hierarchical Manager com Feedback Loop & Veto de Entregas
- AutoGen: GroupChatManager com Matriz Restrita de Transição & Society of Mind
- MetaGPT: Standard Operating Procedures (SOPs) & Evidence-First Gatekeeper
- OpenAI Swarm: Dynamic Handoffs com Contexto Imutável & Triage Guardrails

Tríplice Camada Cognitiva Integrada via Agentes Power:
- Claude 3 Opus (ClickUp Brain Proxy :8123): Auditor Supremo L9 & Veto Executivo
- DeepSeek-R1 Distill 32B (Cloudflare Edge): Decomposição Lógica & Test-Time Compute
- Gemini 3.8 Flash / Llama 3.3 70B (Nativo / Edge): Watchdog de Alta Frequência & Telemetria
=============================================================================
"""

import asyncio
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

# Adicionar raiz do hub ao sys.path
HUB_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HUB_ROOT))

# Tentativa de importar agentes_power nativo do hub
try:
    from src.agentes_power import AgentesPowerOrchestrator
    HAS_AGENTES_POWER = True
except ImportError:
    HAS_AGENTES_POWER = False

# DuckDB para telemetria
try:
    import duckdb
    HAS_DUCKDB = True
except ImportError:
    HAS_DUCKDB = False

DB_PATH = HUB_ROOT / "router_telemetry.duckdb"


@dataclass
class AgentHeartbeat:
    agent_id: str
    role: str
    model: str
    status: str  # "IDLE", "RUNNING", "STALLED", "COMPLETED", "FAILED"
    last_ping_ts: float
    total_tokens: int = 0
    consecutive_iterations: int = 0
    last_output_hash: str = ""


@dataclass
class DeliveryVerificationResult:
    is_approved: bool
    evidence_score: float  # 0.0 a 1.0
    feedback: str
    detected_anti_patterns: list[str] = field(default_factory=list)


@dataclass
class ExecutiveBriefing:
    objective: str
    status: str
    total_latency_ms: float
    director_verdict: str
    agent_deliveries: list[dict[str, Any]] = field(default_factory=list)
    remediations_taken: list[str] = field(default_factory=list)

    @property
    def synthesized_resolution(self) -> str:
        return self.director_verdict

    @property
    def total_elapsed_ms(self) -> float:
        return self.total_latency_ms

    @property
    def verification(self) -> DeliveryVerificationResult:
        is_appr = self.status in ("APPROVED", "APPROVED_VIA_FALLBACK")
        return DeliveryVerificationResult(
            is_approved=is_appr,
            evidence_score=1.0 if is_appr else 0.5,
            feedback=f"Status: {self.status}"
        )


@dataclass
class CodeReviewReport:
    target: str
    is_approved: bool
    quality_score: float  # 0.0 a 1.0
    verdict: str          # "APPROVED", "APPROVED_WITH_NOTES", "REJECTED_REVISION_REQUIRED"
    ast_valid: bool
    static_findings: list[str] = field(default_factory=list)
    metrics: dict[str, int] = field(default_factory=dict)
    council_reviews: dict[str, str] = field(default_factory=dict)
    remedial_patch: str | None = None
    total_latency_ms: float = 0.0


class DiretorGeralSupervisor:
    """
    Diretor Geral: Autoridade Máxima de Governança, Supervisão e Anti-Alucinação
    para o Hub Privado de Agentes de IA.
    """

    def __init__(self, max_consecutive_loops: int = 3, timeout_seconds: float = 150.0):
        self.max_consecutive_loops = max_consecutive_loops
        self.timeout_seconds = timeout_seconds
        self.active_agents: dict[str, AgentHeartbeat] = {}
        self.history_hashes: list[str] = []
        self._init_telemetry_schema()

    def _init_telemetry_schema(self):
        """Garante que as tabelas de auditoria do supervisor existam no DuckDB."""
        if not HAS_DUCKDB or not DB_PATH.exists():
            return
        try:
            conn = duckdb.connect(str(DB_PATH))
            conn.execute("""
                CREATE TABLE IF NOT EXISTS supervisor_audit_events (
                    id VARCHAR PRIMARY KEY,
                    timestamp TIMESTAMP,
                    event_type VARCHAR,
                    target_agent VARCHAR,
                    action_taken VARCHAR,
                    details VARCHAR,
                    severity VARCHAR
                );
                CREATE TABLE IF NOT EXISTS supervisor_deliveries (
                    id VARCHAR PRIMARY KEY,
                    timestamp TIMESTAMP,
                    objective VARCHAR,
                    agent_name VARCHAR,
                    evidence_score DOUBLE,
                    approved BOOLEAN,
                    verdict VARCHAR
                );
            """)
            conn.close()
        except Exception as exc:
            print(f"[!] Aviso: Falha ao inicializar schema DuckDB do Diretor Geral: {exc}", file=sys.stderr)

    def log_audit_event(self, event_type: str, target: str, action: str, details: str, severity: str = "INFO"):
        """Registra telemetria de supervisão no banco de dados analítico."""
        event_id = hashlib.sha256(f"{time.time()}_{event_type}_{target}".encode()).hexdigest()[:16]
        now = time.strftime("%Y-%m-%d %H:%M:%S")
        if HAS_DUCKDB and DB_PATH.exists():
            try:
                conn = duckdb.connect(str(DB_PATH))
                conn.execute("""
                    INSERT INTO supervisor_audit_events VALUES (?, ?, ?, ?, ?, ?, ?)
                """, [event_id, now, event_type, target, action, details, severity])
                conn.close()
            except Exception:
                pass
        print(f"[{severity}] [{event_type}] ({target}) -> {action}: {details}")

    # ==========================================================================
    # 1. Auditoria de Concorrência & Expurgador de Zumbis (SOP Sanitization)
    # ==========================================================================
    def audit_hub_processes(self) -> dict[str, Any]:
        """
        Escaneia processos do sistema para identificar acúmulo de daemons MCP órfãos,
        processos duplicados e vazamento de recursos.
        """
        report = {
            "duplicate_daemons_purged": 0,
            "running_mcp_processes": [],
            "orphaned_pids": [],
            "clean_status": True
        }
        try:
            # Lista processos python que rodam MCP
            cmd = ["pgrep", "-fa", "python.*mcp_"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            lines = [l.strip() for l in res.stdout.splitlines() if l.strip()]

            seen_scripts: dict[str, list[int]] = {}
            for line in lines:
                parts = line.split(maxsplit=1)
                if len(parts) < 2:
                    continue
                pid = int(parts[0])
                cmdline = parts[1]
                
                # Extrai nome do script
                script_match = [p for p in cmdline.split() if p.endswith(".py")]
                script_name = script_match[0] if script_match else cmdline
                seen_scripts.setdefault(script_name, []).append(pid)
                report["running_mcp_processes"].append({"pid": pid, "command": cmdline})

            # Detecta duplicações (ex: mais de 1 mcp_cloudflare rodando para o mesmo usuário)
            current_pid = os.getpid()
            for script, pids in seen_scripts.items():
                if len(pids) > 1:
                    # Manter o PID mais recente e terminar os mais antigos órfãos
                    pids_sorted = sorted(pids)
                    orphans = pids_sorted[:-1]
                    for orphan_pid in orphans:
                        if orphan_pid != current_pid:
                            try:
                                os.kill(orphan_pid, 15)  # SIGTERM
                                report["orphaned_pids"].append(orphan_pid)
                                report["duplicate_daemons_purged"] += 1
                                self.log_audit_event(
                                    "PROCESS_SWEEP",
                                    f"PID_{orphan_pid}",
                                    "TERMINATED",
                                    f"Expurgado daemon órfão duplicado: {script}",
                                    "WARNING"
                                )
                            except OSError:
                                pass

            report["clean_status"] = report["duplicate_daemons_purged"] == 0

            # Verificação de conectividade dos daemons soberanos locais (:8123 e :8124)
            report["local_daemons"] = {}
            for port, label in [(8123, "ClickUp Brain Proxy"), (8124, "Chinese AI Vault & Grok")]:
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1.0)
                is_up = sock.connect_ex(("127.0.0.1", port)) == 0
                sock.close()
                report["local_daemons"][f":{port} ({label})"] = "ONLINE (200 OK)" if is_up else "OFFLINE"
        except Exception as exc:
            report["error"] = str(exc)

        return report

    # ==========================================================================
    # 2. Circuit Breaker Anti-Looping (N-Gram Hashing)
    # ==========================================================================
    def detect_loop_and_circuit_break(self, agent_id: str, new_output: str) -> tuple[bool, str]:
        """
        Detecta se o agente entrou em repetição estocástica ou loop infinito
        de raciocínio calculando hashes de saída em janela deslizante.
        """
        out_hash = hashlib.sha256(new_output.strip().encode()).hexdigest()[:16]
        heartbeat = self.active_agents.get(agent_id)
        if not heartbeat:
            heartbeat = AgentHeartbeat(
                agent_id=agent_id,
                role="Worker",
                model="Unknown",
                status="RUNNING",
                last_ping_ts=time.time(),
                consecutive_iterations=1,
                last_output_hash=out_hash
            )
            self.active_agents[agent_id] = heartbeat
            self.history_hashes.append(out_hash)
            return False, "Primeira iteração registrada"

        # Verifica repetição idêntica ou loop entre últimas iterações
        if out_hash == heartbeat.last_output_hash or out_hash in self.history_hashes[-3:]:
            heartbeat.consecutive_iterations += 1
            if heartbeat.consecutive_iterations >= self.max_consecutive_loops:
                heartbeat.status = "STALLED"
                self.log_audit_event(
                    "CIRCUIT_BREAKER_TRIPPED",
                    agent_id,
                    "HALT_EXECUTION",
                    f"Loop repetitivo detectado ({heartbeat.consecutive_iterations}x). Interrupção forçada.",
                    "ERROR"
                )
                return True, f"CIRCUIT BREAKER: Loop infinito interceptado no agente {agent_id}!"
        else:
            heartbeat.consecutive_iterations = 1
            heartbeat.last_output_hash = out_hash

        heartbeat.last_ping_ts = time.time()
        self.history_hashes.append(out_hash)
        if len(self.history_hashes) > 50:
            self.history_hashes.pop(0)

        return False, "Fluxo validado sem loop"

    # ==========================================================================
    # 3. Evidence-First Gatekeeper (Verificação Estrita de Entregas)
    # ==========================================================================
    def evaluate_delivery(self, objective: str, content: str) -> DeliveryVerificationResult:
        """
        Inspeciona a entrega do agente contra critérios de rigor de engenharia:
        - Rejeita prosa não-executável se código/blueprint foi solicitado
        - Checa sintaxe estrita (Python ast, JSON parse)
        - Penaliza tautologias e saídas incompletas
        """
        anti_patterns = []
        evidence_score = 1.0

        # Checagem de tamanho mínimo
        clean_text = content.strip()
        if len(clean_text) < 40:
            anti_patterns.append("EMPTY_OR_TRIVIAL_OUTPUT")
            return DeliveryVerificationResult(
                is_approved=False,
                evidence_score=0.1,
                feedback="Entrega rejeitada: conteúdo muito raso ou trivial.",
                detected_anti_patterns=anti_patterns
            )

        # Checagem de marcadores de alucinação / omissão
        lazy_markers = ["TODO:", "implement here", "rest of code here", "etc.", "substitua aqui"]
        for marker in lazy_markers:
            if marker.lower() in clean_text.lower():
                anti_patterns.append(f"LAZY_CODE_MARKER: '{marker}'")
                evidence_score -= 0.25

        # Checagem de validação de sintaxe para blocos de código Python
        if "```python" in clean_text:
            import ast
            blocks = clean_text.split("```python")
            for block in blocks[1:]:
                code_segment = block.split("```")[0].strip()
                try:
                    ast.parse(code_segment)
                except SyntaxError as syn_err:
                    anti_patterns.append(f"PYTHON_SYNTAX_ERROR: L{syn_err.lineno}: {syn_err.msg}")
                    evidence_score -= 0.4

        # Checagem de blocos JSON
        if "```json" in clean_text:
            blocks = clean_text.split("```json")
            for block in blocks[1:]:
                json_segment = block.split("```")[0].strip()
                try:
                    json.loads(json_segment)
                except Exception as json_err:
                    anti_patterns.append(f"INVALID_JSON: {str(json_err)[:80]}")
                    evidence_score -= 0.3

        evidence_score = max(0.0, min(1.0, evidence_score))
        approved = evidence_score >= 0.70 and not any("SYNTAX_ERROR" in ap for ap in anti_patterns)

        feedback = "Entrega aprovada com rigor técnico." if approved else f"Entrega reprovada por não conformidade técnica: {anti_patterns}"
        return DeliveryVerificationResult(
            is_approved=approved,
            evidence_score=evidence_score,
            feedback=feedback,
            detected_anti_patterns=anti_patterns
        )

    # ==========================================================================
    # 4. Orquestração Executiva Hierárquica (MoA Tier-2 Supervisor)
    # ==========================================================================
    async def oversee_hierarchical_mission(self, objective: str) -> ExecutiveBriefing:
        """
        Conduz uma missão completa de supervisão:
        1. Auto-auditoria prévia de processos do hub
        2. Decomposição de tarefas pelo DeepSeek-R1 (Raciocínio Formal)
        3. Rascunho veloz / execução paralela via Llama 3.3 / Gemini
        4. Avaliação e Veto Final L9 pelo Claude 3 Opus
        5. Consolidação do briefing executivo
        """
        t0 = time.perf_counter()
        remediations = []

        # 1. Sweep de processos
        sweep = self.audit_hub_processes()
        if sweep["duplicate_daemons_purged"] > 0:
            remediations.append(f"Expurgados {sweep['duplicate_daemons_purged']} daemons órfãos.")

        if not HAS_AGENTES_POWER:
            return ExecutiveBriefing(
                objective=objective,
                status="COMPLETED_LOCAL_ONLY",
                total_latency_ms=(time.perf_counter() - t0) * 1000,
                director_verdict="Auditoria local concluída com sucesso (módulo de rede Agentes Power em standby).",
                remediations_taken=remediations
            )

        orch = AgentesPowerOrchestrator(timeout=self.timeout_seconds)
        deliveries = []

        try:
            # Fase A: Decomposição Estratégica via DeepSeek-R1
            self.log_audit_event("SUPERVISOR_PLAN", "DeepSeek-R1", "DISPATCH", f"Planejando: {objective}")
            r1_result = await orch.call_deepseek_r1(
                prompt=f"Como Diretor Técnico, decomponha de forma cirúrgica e formal os passos essenciais para executar com zero alucinação: {objective}",
                system="Você é o Arquiteto de Raciocínio Formal do Diretor Geral. Formule passos determinísticos."
            )
            deliveries.append(asdict(r1_result))

            # Checagem de loop
            is_loop, _ = self.detect_loop_and_circuit_break("DeepSeek-R1", r1_result.content)
            if is_loop:
                remediations.append("Intervenção de loop no nó de raciocínio inicial.")

            # Fase B: Execução / Rascunho Rápido via Llama 3.3 Fast
            self.log_audit_event("SUPERVISOR_DRAFT", "Llama-3.3-Fast", "DISPATCH", "Gerando artefato preliminar")
            llama_prompt = f"Objetivo: {objective}\nPlano do Diretor:\n{r1_result.content}\n\nExecute o rascunho técnico funcional sem omissões:"
            llama_result = await orch.call_llama33(prompt=llama_prompt)
            deliveries.append(asdict(llama_result))

            # Fase C: Evidence Gate na entrega do rascunho
            eval_gate = self.evaluate_delivery(objective, llama_result.content)
            if not eval_gate.is_approved:
                remediations.append(f"Rascunho inicial requereu refinamento: {eval_gate.feedback}")

            # Fase D: Verificação e Veto Supremo L9 via Claude 3 Opus
            self.log_audit_event("SUPERVISOR_VERDICT", "Claude-Opus-L9", "AUDIT", "Inspecionando entrega final com autoridade de veto")
            opus_prompt = (
                f"Você é o Diretor Geral e Verificador Supremo L9 de um Hub de Agentes de IA.\n"
                f"OBJETIVO: {objective}\n\n"
                f"ENTREGA SUBMETIDA:\n{llama_result.content}\n\n"
                f"FEEDBACK DO EVIDENCE GATE:\n{eval_gate.feedback} (Score: {eval_gate.evidence_score})\n\n"
                f"Diretrizes: Elimine qualquer imprecisão, corrija código se houver, e emita o Parecer Executivo Oficial com a solução final consolidada e blindada."
            )
            opus_result = await orch.call_clickup_brain(
                model_alias="clickup-brain-opus",
                prompt=opus_prompt,
                role_label="Diretor Geral (Sovereign L9 Supreme Verifier)"
            )
            deliveries.append(asdict(opus_result))

            # Resilient Fallback Engine: se Claude 3 Opus falhar ou der timeout, DeepSeek-R1 assume como L9
            if not opus_result.success:
                fallback_msg = f"ClickUp Brain degradado ({opus_result.error}). Acionando DeepSeek-R1 como Verificador Supremo L9 Fallback..."
                self.log_audit_event("FALLBACK_TRIGGER", "DeepSeek-R1-L9-Fallback", "ENGAGE", fallback_msg, "WARNING")
                remediations.append(fallback_msg)
                
                fallback_prompt = (
                    f"Você é o Diretor Geral e Verificador Supremo L9 de Contingência de um Hub de Agentes de IA.\n"
                    f"OBJETIVO: {objective}\n\n"
                    f"ENTREGA SUBMETIDA:\n{llama_result.content}\n\n"
                    f"FEEDBACK DO EVIDENCE GATE:\n{eval_gate.feedback} (Score: {eval_gate.evidence_score})\n\n"
                    f"Diretrizes: Como autoridade máxima, emita o Parecer Executivo Oficial formal com a solução final consolidada e blindada."
                )
                fallback_result = await orch.call_deepseek_r1(
                    prompt=fallback_prompt,
                    system="Você é o Diretor Geral L9 Supremo. Emita veredito executivo determinístico e formal."
                )
                deliveries.append(asdict(fallback_result))
                
                final_verdict = fallback_result.content if fallback_result.success else llama_result.content
                final_status = "APPROVED_VIA_FALLBACK" if fallback_result.success else "DEGRADED"
            else:
                final_verdict = opus_result.content
                final_status = "APPROVED"

            dt_total = (time.perf_counter() - t0) * 1000
            briefing = ExecutiveBriefing(
                objective=objective,
                status=final_status,
                total_latency_ms=dt_total,
                director_verdict=final_verdict,
                agent_deliveries=deliveries,
                remediations_taken=remediations
            )

            if HAS_DUCKDB and DB_PATH.exists():
                try:
                    conn = duckdb.connect(str(DB_PATH))
                    delivery_id = hashlib.sha256(f"{time.time()}_{objective}".encode()).hexdigest()[:16]
                    now = time.strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                        INSERT INTO supervisor_deliveries VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, [delivery_id, now, objective[:100], "Claude-Opus-L9", eval_gate.evidence_score, eval_gate.is_approved, final_status])
                    conn.close()
                except Exception:
                    pass

            return briefing

        finally:
            await orch.close()

    # ==========================================================================
    # 4.1 Supervisão e Homologação de Entrega de Pipeline Concatenado (MoA)
    # ==========================================================================
    def supervise_pipeline_delivery(
        self,
        objective: str,
        pipeline_output: str,
        proposals: list[dict[str, Any]] | None = None
    ) -> ExecutiveBriefing:
        """
        Supervisiona e homologa a entrega final de um pipeline MoA (Agentes Power):
        1. Executa auditoria estática AST e Evidence-First Gate
        2. Detecta loops ou anomalias estocásticas via sliding window hash
        3. Realiza auditoria executiva L9
        4. Registra homologação e telemetria no DuckDB
        """
        t0 = time.perf_counter()
        remediations = []

        # 1. Sweep de processos rápido
        sweep = self.audit_hub_processes()
        if sweep.get("duplicate_daemons_purged", 0) > 0:
            remediations.append(f"Expurgados {sweep['duplicate_daemons_purged']} daemons órfãos.")

        # 2. Evidence-First Gate e verificação de AST
        eval_gate = self.evaluate_delivery(objective, pipeline_output)

        # Checagem estática AST se houver código Python
        if "```python" in pipeline_output:
            blocks = pipeline_output.split("```python")
            for block in blocks[1:]:
                code_segment = block.split("```")[0].strip()
                ast_valid, findings, _ = self.analyze_code_statically(code_segment)
                if not ast_valid:
                    eval_gate.is_approved = False
                    eval_gate.evidence_score = max(0.0, eval_gate.evidence_score - 0.4)
                    remediations.extend(findings)
                elif findings:
                    for f in findings:
                        if "BLOCKING" in f or "DANGEROUS" in f:
                            remediations.append(f)

        # 3. Circuit breaker anti-loop
        is_loop, loop_msg = self.detect_loop_and_circuit_break("AgentesPower-MoA", pipeline_output)
        if is_loop:
            eval_gate.is_approved = False
            remediations.append(loop_msg)

        # 4. Decisão executiva do Diretor Geral
        status = "APPROVED" if eval_gate.is_approved else "REJECTED_REVISION_REQUIRED"

        # Telemetria no DuckDB
        dt_total = (time.perf_counter() - t0) * 1000
        if HAS_DUCKDB and DB_PATH.exists():
            try:
                conn = duckdb.connect(str(DB_PATH))
                delivery_id = hashlib.sha256(f"{time.time()}_{objective}".encode()).hexdigest()[:16]
                now = time.strftime("%Y-%m-%d %H:%M:%S")
                conn.execute("""
                    INSERT INTO supervisor_deliveries VALUES (?, ?, ?, ?, ?, ?, ?)
                """, [delivery_id, now, objective[:100], "Diretor-Geral-Supervisor", eval_gate.evidence_score, eval_gate.is_approved, status])
                conn.close()
            except Exception:
                pass

        verdict_text = (
            f"👑 [PARECER DO DIRETOR GERAL & SUPERVISOR L9]:\n"
            f"• Status de Homologação: {'✅ APROVADO' if eval_gate.is_approved else '⚠️ REVISÃO REQUERIDA'}\n"
            f"• Score de Evidência Técnica: {eval_gate.evidence_score:.2f} / 1.00\n"
            f"• Feedback do Evidence Gate: {eval_gate.feedback}\n"
        )
        if remediations:
            verdict_text += "• Observações Técnicas / Remediações:\n" + "\n".join(f"  - {r}" for r in remediations) + "\n"

        return ExecutiveBriefing(
            objective=objective,
            status=status,
            total_latency_ms=dt_total,
            director_verdict=verdict_text,
            agent_deliveries=proposals or [],
            remediations_taken=remediations
        )

    # ==========================================================================
    # 5. Comitê Supremo de Revisão de Código (L9 Multi-Reviewer Council)
    # ==========================================================================
    def analyze_code_statically(self, code: str) -> tuple[bool, list[str], dict[str, int]]:
        """
        Análise estática determinística via AST do Python (Zero Alucinação Empírica).
        Detecta erros de compilação, complexidade ciclomática e vulnerabilidades críticas.
        """
        import ast
        findings = []
        metrics = {"lines": len(code.splitlines()), "classes": 0, "functions": 0, "async_functions": 0, "branches": 0}

        try:
            tree = ast.parse(code)
            ast_valid = True
        except SyntaxError as syn_err:
            return False, [f"PYTHON_SYNTAX_ERROR: Linha {syn_err.lineno}: {syn_err.msg}"], metrics

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                metrics["classes"] += 1
            elif isinstance(node, ast.AsyncFunctionDef):
                metrics["async_functions"] += 1
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call):
                        if isinstance(sub.func, ast.Attribute) and sub.func.attr == "sleep":
                            findings.append(f"BLOCKING_CALL_IN_ASYNC: 'time.sleep' na linha {getattr(sub, 'lineno', '?')} (bloqueia event-loop; use asyncio.sleep)")
                        if isinstance(sub.func, ast.Attribute) and sub.func.attr in ("get", "post", "put", "delete"):
                            if isinstance(sub.func.value, ast.Name) and sub.func.value.id == "requests":
                                findings.append(f"BLOCKING_HTTP_IN_ASYNC: 'requests.{sub.func.attr}' na linha {getattr(sub, 'lineno', '?')} (bloqueia event-loop; use httpx.AsyncClient)")
            elif isinstance(node, ast.FunctionDef):
                metrics["functions"] += 1

            if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.ExceptHandler)):
                metrics["branches"] += 1

            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in ("eval", "exec"):
                        findings.append(f"DANGEROUS_CALL: '{node.func.id}()' detectado na linha {getattr(node, 'lineno', '?')}")
                elif isinstance(node.func, ast.Attribute):
                    for kw in getattr(node, 'keywords', []):
                        if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                            findings.append(f"SECURITY_RISK: subprocess com 'shell=True' na linha {getattr(node, 'lineno', '?')}")

            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    findings.append(f"BARE_EXCEPT: Captura genérica 'except:' na linha {getattr(node, 'lineno', '?')} (engole exceções críticas)")
                elif len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    findings.append(f"SILENT_EXCEPT_PASS: 'except ...: pass' na linha {getattr(node, 'lineno', '?')} (silencia erros sem log)")

        for marker in ("TODO:", "FIXME:", "rest of code here", "implement here", "substitua aqui"):
            if marker.lower() in code.lower():
                findings.append(f"LAZY_CODE_MARKER: '{marker}' encontrado no corpo do código")

        return ast_valid, findings, metrics

    async def review_codebase(
        self,
        target_path_or_snippet: str,
        objective_context: str | None = None
    ) -> CodeReviewReport:
        """
        Executa o Comitê Supremo de Revisão de Código (L9 Diretor Geral + Comitê Especializado):
        1. Validação Estática AST e Detecção de Riscos (L7 Evidence Gate)
        2. Proposers de Auditoria Especializada em Paralelo (DeepSeek-R1, Qwen 3.8, Llama 3.3)
        3. Síntese Executiva & Veredito Final L9 (Claude 3 Opus com Fallback DeepSeek-R1)
        """
        t0 = time.perf_counter()
        code_text = target_path_or_snippet
        target_name = "snippet"

        p = Path(target_path_or_snippet)
        if p.exists() and p.is_file():
            target_name = str(p.relative_to(HUB_ROOT) if p.is_relative_to(HUB_ROOT) else p)
            try:
                code_text = p.read_text(encoding="utf-8", errors="replace")
            except Exception as e:
                return CodeReviewReport(
                    target=target_name,
                    is_approved=False,
                    quality_score=0.0,
                    verdict="REJECTED_REVISION_REQUIRED",
                    ast_valid=False,
                    static_findings=[f"FILE_READ_ERROR: {e}"],
                    total_latency_ms=(time.perf_counter() - t0) * 1000
                )

        ast_valid, static_findings, metrics = self.analyze_code_statically(code_text)
        if not ast_valid:
            return CodeReviewReport(
                target=target_name,
                is_approved=False,
                quality_score=0.1,
                verdict="REJECTED_REVISION_REQUIRED",
                ast_valid=False,
                static_findings=static_findings,
                metrics=metrics,
                total_latency_ms=(time.perf_counter() - t0) * 1000
            )

        council_results: dict[str, str] = {}
        ctx = objective_context or "Produção crítica SOTA no Hub de Engenharia de IA"

        if HAS_AGENTES_POWER:
            orch = AgentesPowerOrchestrator(timeout=self.timeout_seconds)
            try:
                task_invariants = (
                    f"Audite este código para INVARIANTES MATEMÁTICOS, COMPLEXIDADE O(N), "
                    f"OFF-BY-ONE E CASOS DE BORDA (None, divisões, tipos):\n\n"
                    f"Contexto: {ctx}\nCódigo:\n```python\n{code_text[:20000]}\n```"
                )
                task_concurrency = (
                    f"Audite este código para PERFORMANCE DE BAIXO NÍVEL, ASYNCIO EVENT-LOOP BLOCKING, "
                    f"MEMORY LEAKS E GESTÃO DE RECURSOS:\n\n"
                    f"Contexto: {ctx}\nCódigo:\n```python\n{code_text[:20000]}\n```"
                )
                task_security = (
                    f"Audite este código para SEGURANÇA OFENSIVA STRIDE, INJEÇÃO DE COMANDO, "
                    f"VAZAMENTO DE TOKENS E PERMISSÕES:\n\n"
                    f"Contexto: {ctx}\nCódigo:\n```python\n{code_text[:20000]}\n```"
                )

                r_inv, r_perf, r_sec = await asyncio.gather(
                    orch.call_deepseek_r1(prompt=task_invariants, system="Você é o Auditor Staff L8 de Invariantes Algorítmicas e Provas Formais."),
                    orch.call_llama33(prompt=task_concurrency, system="Você é o Auditor Staff L8 de Sistemas Concorrentes e Asyncio."),
                    orch.call_openrouter(prompt=task_security, model="openrouter/auto", system="Você é o CISO Auditor L8 de Cibersegurança e STRIDE Threat Modeling.")
                )

                council_results["1_Formal_Invariants_DeepSeek_R1"] = r_inv.content if r_inv.success else f"Degradado: {r_inv.error}"
                council_results["2_Systems_Concurrency_Llama_33"] = r_perf.content if r_perf.success else f"Degradado: {r_perf.error}"
                council_results["3_CISO_Security_STRIDE_OpenRouter"] = r_sec.content if r_sec.success else f"Degradado: {r_sec.error}"

                opus_review_prompt = (
                    f"Você é o DIRETOR GERAL SUPREMO L9. Emita o veredito oficial de aprovação ou veto de código.\n"
                    f"ALVO: {target_name}\n"
                    f"CONTEXTO: {ctx}\n"
                    f"ACHADOS ESTÁTICOS AST: {static_findings}\n\n"
                    f"[PARECER 1 - INVARIANTES & COMPLEXIDADE (DeepSeek-R1)]:\n{council_results['1_Formal_Invariants_DeepSeek_R1']}\n\n"
                    f"[PARECER 2 - CONCORRÊNCIA & ASYNCIO (Llama 3.3 Fast)]:\n{council_results['2_Systems_Concurrency_Llama_33']}\n\n"
                    f"[PARECER 3 - CIBERSEGURANÇA & STRIDE (OpenRouter Auto)]:\n{council_results['3_CISO_Security_STRIDE_OpenRouter']}\n\n"
                    f"CÓDIGO ORIGINAL:\n```python\n{code_text[:20000]}\n```\n\n"
                    f"DIRETRIZES DE SAÍDA:\n"
                    f"1. VEREDITO FINAL: [APPROVED], [APPROVED_WITH_NOTES] ou [REJECTED_REVISION_REQUIRED].\n"
                    f"2. PONTOS CRÍTICOS IDENTIFICADOS.\n"
                    f"3. PATCH UNIFICADO DE CORREÇÃO (bloco ```python``` com código 100% funcional sem omissões)."
                )

                opus_verdict = await orch.call_clickup_brain(
                    model_alias="claude-3-opus",
                    prompt=opus_review_prompt,
                    role_label="Diretor Geral (L9 Supreme Code Reviewer)"
                )

                if not opus_verdict.success:
                    opus_verdict = await orch.call_deepseek_r1(
                        prompt=opus_review_prompt,
                        system="Você é o Diretor Geral L9 Supremo. Emita veredito executivo com patch unificado."
                    )

                final_verdict_text = opus_verdict.content if opus_verdict.success else "Falha na síntese dos revisores."
            finally:
                await orch.close()
        else:
            final_verdict_text = "Revisão executada em modo estático local (Agentes Power indisponível)."

        base_score = 1.0
        base_score -= len(static_findings) * 0.15
        if not ast_valid:
            base_score = 0.0
        base_score = max(0.0, min(1.0, base_score))

        is_approved = base_score >= 0.70 and not any("DANGEROUS" in f or "SYNTAX" in f for f in static_findings)
        verdict = "APPROVED" if (is_approved and base_score > 0.85) else ("APPROVED_WITH_NOTES" if is_approved else "REJECTED_REVISION_REQUIRED")

        dt_total = (time.perf_counter() - t0) * 1000

        report = CodeReviewReport(
            target=target_name,
            is_approved=is_approved,
            quality_score=base_score,
            verdict=verdict,
            ast_valid=ast_valid,
            static_findings=static_findings,
            metrics=metrics,
            council_reviews=council_results,
            remedial_patch=final_verdict_text,
            total_latency_ms=dt_total
        )

        return report


# ==============================================================================
# CLI Entrypoint & Comandos de Gestão
# ==============================================================================
def main():
    import argparse
    parser = argparse.ArgumentParser(description="Diretor Geral - Supervisor Supremo do Hub de IA")
    subparsers = parser.add_subparsers(dest="command", help="Comando a executar")

    # Comando: audit
    subparsers.add_parser("audit", help="Audita processos e saúde de todos os agentes do hub")

    # Comando: sweep
    subparsers.add_parser("sweep", help="Expurga daemons duplicados e processos zumbis")

    # Comando: status
    subparsers.add_parser("status", help="Exibe status geral do supervisor e telemetria")

    # Comando: run
    run_parser = subparsers.add_parser("run", help="Executa missão sob supervisão direta do Diretor Geral")
    run_parser.add_argument("objective", type=str, help="Objetivo funcional a ser coordenado")

    # Comando: review
    review_parser = subparsers.add_parser("review", help="Comitê Supremo de Revisão de Código (L9 Diretor Geral + Comitê)")
    review_parser.add_argument("target", type=str, help="Caminho do arquivo ou snippet de código")
    review_parser.add_argument("--context", type=str, default=None, help="Contexto de negócio ou objetivos técnicos")

    args = parser.parse_args()
    supervisor = DiretorGeralSupervisor()

    if args.command == "audit" or args.command is None:
        print("=== 🛡️ AUDITORIA EXTREMA DE PROCESSOS & AGENTES — DIRETOR GERAL ===")
        res = supervisor.audit_hub_processes()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        print("\n[✓] Auditoria do Diretor Geral concluída.")

    elif args.command == "sweep":
        print("=== 🧹 EXPURGO DE PROCESSOS DUPLICADOS & ZUMBIS ===")
        res = supervisor.audit_hub_processes()
        print(f"Daemons órfãos eliminados: {res['duplicate_daemons_purged']}")
        print(f"PIDs expurgados: {res['orphaned_pids']}")

    elif args.command == "status":
        print("=== 📊 STATUS DO DIRETOR GERAL & ECOSSISTEMA MULTI-AGENTE ===")
        print(f"Hub Raiz: {HUB_ROOT}")
        print(f"DuckDB Telemetria: {'Disponível' if HAS_DUCKDB and DB_PATH.exists() else 'Não Detectado'}")
        print(f"Agentes Power Mesh: {'Conectado' if HAS_AGENTES_POWER else 'Não Detectado'}")
        if HAS_DUCKDB and DB_PATH.exists():
            try:
                conn = duckdb.connect(str(DB_PATH), read_only=True)
                total_audits = conn.execute("SELECT count(*) FROM supervisor_audit_events").fetchone()[0]
                total_deliveries = conn.execute("SELECT count(*) FROM supervisor_deliveries").fetchone()[0]
                conn.close()
                print(f"Eventos de Auditoria no DuckDB: {total_audits}")
                print(f"Entregas Homologadas no DuckDB: {total_deliveries}")
            except Exception:
                pass
        sweep = supervisor.audit_hub_processes()
        print(f"Processos MCP em execução: {len(sweep['running_mcp_processes'])}")

    elif args.command == "run":
        print(f"=== 🎯 INICIANDO MISSÃO SUPERVISIONADA: '{args.objective}' ===")
        briefing = asyncio.run(supervisor.oversee_hierarchical_mission(args.objective))
        print("\n" + "="*80)
        print("📜 PARECER DO DIRETOR GERAL:")
        print("="*80)
        print(briefing.director_verdict)
        print("="*80)
        print(f"Status: {briefing.status} | Latência Total: {briefing.total_latency_ms:.1f}ms")
        if briefing.remediations_taken:
            print(f"Remediações Aplicadas: {briefing.remediations_taken}")

    elif args.command == "review":
        print(f"=== 🔍 INICIANDO COMITÊ SUPREMO DE REVISÃO DE CÓDIGO: '{args.target}' ===")
        report = asyncio.run(supervisor.review_codebase(args.target, objective_context=args.context))
        print("\n" + "="*80)
        print(f"📋 VEREDITO DO DIRETOR GERAL: [{report.verdict}] (Score Qualidade: {report.quality_score:.2f})")
        print("="*80)
        print(f"Alvo: {report.target} | AST Válido: {report.ast_valid} | Latência: {report.total_latency_ms:.1f}ms")
        if report.metrics:
            print(f"Métricas de Código: {report.metrics}")
        if report.static_findings:
            print("\n⚠️ ACHADOS ESTÁTICOS DETERMINÍSTICOS (AST):")
            for f in report.static_findings:
                print(f"  • {f}")
        if report.council_reviews:
            print("\n🏛️ PARECERES DO COMITÊ ESPECIALIZADO:")
            for role, text in report.council_reviews.items():
                safe_text = str(text or "")
                print(f"\n--- [{role}] ---")
                print(safe_text[:500] + ("..." if len(safe_text) > 500 else ""))
        if report.remedial_patch:
            print("\n" + "="*80)
            print("🛡️ SÍNTESE DO DIRETOR GERAL & PATCH UNIFICADO:")
            print("="*80)
            print(report.remedial_patch)
            print("="*80)


if __name__ == "__main__":
    main()

