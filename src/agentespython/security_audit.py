"""
agentespython.security_audit
============================
Auditoria automatizada de Cibersegurança Python & AppSec do Hub:
  - SAST estático (`bandit`)
  - Supply-Chain CVE Scan (`pip-audit`)
  - Zero-Leak Secret Scan (`CoronelAuditor.check_secret_leaks`)
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from agentespython.coronel_orchestrator import CoronelAuditor

HUB_ROOT = Path(__file__).resolve().parent.parent.parent


class CyberSecurityAuditor:
    """Auditor de AppSec, SAST e Supply-Chain para o ecossistema /agentespython."""

    def __init__(self, target_dir: Path = HUB_ROOT / "src/agentespython") -> None:
        self.target_dir = target_dir
        self.venv_bin = Path(sys.executable).parent

    def run_bandit(self) -> dict[str, Any]:
        bandit_bin = self.venv_bin / "bandit"
        if not bandit_bin.exists():
            return {"ok": False, "error": "bandit binary not found"}
        proc = subprocess.run(
            [str(bandit_bin), "-r", str(self.target_dir), "-f", "json", "-q"],
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            data = json.loads(proc.stdout or "{}")
        except json.JSONDecodeError:
            return {"ok": False, "error": proc.stderr[:200]}
        results = data.get("results", [])
        high = [r for r in results if r.get("issue_severity") == "HIGH"]
        medium = [r for r in results if r.get("issue_severity") == "MEDIUM"]
        return {
            "ok": len(high) == 0,
            "total_issues": len(results),
            "high": len(high),
            "medium": len(medium),
            "low": len(results) - len(high) - len(medium),
            "high_details": [
                {
                    "file": Path(r["filename"]).name,
                    "line": r["line_number"],
                    "test_id": r["test_id"],
                    "text": r["issue_text"],
                }
                for r in high
            ],
        }

    def run_secret_scan(self) -> dict[str, Any]:
        hits: list[str] = []
        files = sorted(self.target_dir.rglob("*.py"))
        for pf in files:
            txt = pf.read_text(encoding="utf-8", errors="replace")
            if CoronelAuditor.check_secret_leaks(txt):
                hits.append(str(pf.relative_to(HUB_ROOT)))
        return {"ok": len(hits) == 0, "files_scanned": len(files), "secret_hits": hits}

    def run_pip_audit(self) -> dict[str, Any]:
        pip_audit_bin = self.venv_bin / "pip-audit"
        if not pip_audit_bin.exists():
            return {"ok": False, "error": "pip-audit binary not found"}
        proc = subprocess.run(
            [str(pip_audit_bin), "--format", "json", "--progress-spinner", "off"],
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            data = json.loads(proc.stdout or "{}")
            deps = data.get("dependencies", [])
            vulns = [
                {"pkg": d["name"], "version": d["version"], "vulns": len(d.get("vulns", []))}
                for d in deps
                if d.get("vulns")
            ]
            return {"ok": True, "packages_checked": len(deps), "vulnerable_packages": vulns}
        except json.JSONDecodeError:
            return {"ok": False, "error": (proc.stderr or proc.stdout)[:200]}

    def audit_all(self, include_pip_audit: bool = True) -> dict[str, Any]:
        bandit_res = self.run_bandit()
        secret_res = self.run_secret_scan()
        pip_res = self.run_pip_audit() if include_pip_audit else {"skipped": True}
        return {
            "sast_bandit": bandit_res,
            "secret_scan": secret_res,
            "supply_chain_pip_audit": pip_res,
            "overall_secure": bool(bandit_res.get("ok") and secret_res.get("ok")),
        }


def run_security_audit(include_pip_audit: bool = True) -> dict[str, Any]:
    """Atalho síncrono para executar a auditoria de cibersegurança no /agentespython."""
    return CyberSecurityAuditor().audit_all(include_pip_audit=include_pip_audit)

