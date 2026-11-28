#!/usr/bin/env python3
"""Auditoria de portfolio de repositorios no padrao L9 (Q1 Digital).

Varre uma pasta com clones de repositorios e aplica os 5 crivos do Coronel
Revisor L9, alem de medir a maturidade Python de cada repo:

  1. ast.parse em todo .py
  2. ruff check (quando instalado e --ruff)
  3. placeholders (TODO/FIXME no codigo, pass ou ... como unico corpo)
  4. segredos expostos (sk-, ghp_, tvly-, AIza, AWS, JWT, private key)
  5. recibo de execucao (pytest, quando --pytest)

Saida: relatorio Markdown + JSON, veredito por repo
(auditoria-passa / auditoria-retrabalho / auditoria-reprova / sem-python).

Uso:
    python3 scripts/auditoria_portfolio_repos.py --root ~/repos
    python3 scripts/auditoria_portfolio_repos.py --root . --out relatorio --ruff --pytest
    python3 scripts/auditoria_portfolio_repos.py --root . --json-only

Sem dependencias externas: roda em Termux, CI e workstation.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Iterable

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "venv", ".venv", "env", "__pycache__",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", "dist", "build", ".next",
    ".turbo", "coverage", "htmlcov", ".idea", ".vscode", "site-packages",
    ".pnpm-store", "bun.lock", "target", "obj",
}

TEXT_EXT = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".md", ".json", ".yml", ".yaml", ".toml",
    ".env", ".sh", ".sql", ".html", ".css", ".c", ".h", ".cpp", ".hpp", ".cc",
    ".txt", ".cfg", ".ini", ".envrc",
}

SKIP_FILE_NAMES = {
    "package-lock.json", "bun.lock", "bun.lockb", "yarn.lock", "pnpm-lock.yaml",
    "uv.lock", "poetry.lock", "composer.lock", "auditoria_portfolio_repos.py",
}

SECRET_PATTERNS = [
    ("openai", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
    ("github_pat", re.compile(r"\bghp_[A-Za-z0-9]{30,}")),
    ("github_fine_grained", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}")),
    ("tavily", re.compile(r"\btvly-[A-Za-z0-9]{20,}")),
    ("google_api", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}")),
    ("aws_access", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private_key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("supabase_service", re.compile(r"service_role[^\n]{0,40}eyJ[A-Za-z0-9_\-]{20,}")),
]
# Linhas que apenas documentam o padrao (regex, exemplos, docs) nao contam como vazamento.
SECRET_ALLOW = re.compile(r"(SECRET_PATTERNS|regex|exemplo|example|placeholder|<your|xxx|\*\*\*)", re.I)

MAX_FILE_BYTES = 2_000_000


@dataclass
class Finding:
    crivo: int
    rule: str
    path: str
    line: int
    detail: str


@dataclass
class RepoReport:
    name: str
    path: str
    python_files: int = 0
    python_lines: int = 0
    ts_files: int = 0
    js_files: int = 0
    cpp_files: int = 0
    c_files: int = 0
    html_files: int = 0
    has_tests: bool = False
    has_pyproject: bool = False
    has_requirements: bool = False
    has_node_package: bool = False
    findings: list[Finding] = field(default_factory=list)
    ruff: str = "nao-executado"
    pytest: str = "nao-executado"
    notes: list[str] = field(default_factory=list)

    @property
    def blocking(self) -> list[Finding]:
        return [f for f in self.findings if f.crivo in (1, 4)]

    @property
    def verdict(self) -> str:
        if self.blocking:
            return "auditoria-reprova"
        if self.findings or self.ruff == "falhou" or self.pytest == "falhou":
            return "auditoria-retrabalho"
        if self.python_files == 0:
            return "sem-python"
        return "auditoria-passa"

    @property
    def stack(self) -> str:
        parts = []
        if self.python_files or self.python_lines:
            parts.append("Python")
        if self.cpp_files or self.c_files:
            parts.append("C/C++")
        if self.ts_files:
            parts.append("TS")
        if self.js_files:
            parts.append("JS")
        if self.html_files and not parts:
            parts.append("HTML")
        return "+".join(parts) or "vazio"


def iter_text_files(root: Path) -> Iterable[Path]:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name in SKIP_FILE_NAMES:
                continue
            p = Path(dirpath) / name
            if p.suffix.lower() not in TEXT_EXT and not name.startswith(".env"):
                continue
            try:
                if p.stat().st_size > MAX_FILE_BYTES:
                    continue
            except OSError:
                continue
            yield p


def is_placeholder_body(node: ast.AST) -> str | None:
    body = list(getattr(node, "body", []) or [])
    # Docstring nao conta como implementacao.
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    if not body or len(body) != 1:
        return None
    only = body[0]
    if isinstance(only, ast.Pass):
        return "pass"
    if isinstance(only, ast.Expr) and isinstance(only.value, ast.Constant) and only.value.value is Ellipsis:
        return "..."
    return None


def check_python_syntax(path: Path, report: RepoReport) -> tuple[int, int]:
    try:
        source = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        report.findings.append(Finding(1, "leitura", str(path), 0, f"nao foi possivel ler: {exc}"))
        return 0, 0
    lines = source.count("\n") + 1
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        report.findings.append(
            Finding(1, "sintaxe", str(path), exc.lineno or 0, f"{exc.msg}")
        )
        return 0, lines

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bad = is_placeholder_body(node)
            if bad:
                report.findings.append(
                    Finding(3, "placeholder", str(path), getattr(node, "lineno", 0),
                            f"{type(node).__name__} '{node.name}' tem apenas {bad}")
                )
    for i, line in enumerate(source.splitlines(), start=1):
        if re.search(r"#\s*(TODO|FIXME|XXX)\b", line):
            report.findings.append(Finding(3, "todo", str(path), i, line.strip()[:120]))
    return 1, lines


def check_secrets(path: Path, report: RepoReport, root: Path) -> None:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return
    rel = str(path.relative_to(root))
    for lineno, line in enumerate(text.splitlines(), start=1):
        if SECRET_ALLOW.search(line):
            continue
        for name, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                report.findings.append(
                    Finding(4, f"segredo:{name}", rel, lineno, "credencial com cara de real no arquivo")
                )
                break


def run(cmd: list[str], cwd: Path, timeout: int = 900) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False
        )
        return proc.returncode, (proc.stdout + proc.stderr).strip()
    except FileNotFoundError:
        return 127, f"comando ausente: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"timeout de {timeout}s"


def audit_repo(repo: Path, run_ruff: bool, run_pytest: bool) -> RepoReport:
    report = RepoReport(name=repo.name, path=str(repo))
    report.has_pyproject = (repo / "pyproject.toml").is_file()
    report.has_requirements = any(
        (repo / n).is_file() for n in ("requirements.txt", "requirements-dev.txt")
    )
    report.has_node_package = (repo / "package.json").is_file()
    report.has_tests = any(
        (repo / n).exists() for n in ("tests", "test", "__tests__", "src/test")
    )

    for path in iter_text_files(repo):
        suffix = path.suffix.lower()
        if suffix == ".py":
            ok, lines = check_python_syntax(path, report)
            report.python_files += ok
            report.python_lines += lines
        elif suffix in (".ts", ".tsx"):
            report.ts_files += 1
        elif suffix in (".js", ".jsx"):
            report.js_files += 1
        elif suffix in (".cpp", ".cc", ".hpp"):
            report.cpp_files += 1
        elif suffix in (".c", ".h"):
            report.c_files += 1
        elif suffix == ".html":
            report.html_files += 1
        check_secrets(path, report, repo)

    if report.python_files == 0:
        report.notes.append("nenhum .py valido: repo nao tem nucleo Python")

    if run_ruff:
        if shutil.which("ruff"):
            code, out = run(["ruff", "check", "."], repo)
            report.ruff = "passou" if code == 0 else "falhou"
            if code != 0:
                report.findings.append(
                    Finding(2, "ruff", ".", 0, out.splitlines()[-1][:160] if out else "ruff falhou")
                )
        else:
            report.ruff = "ruff-ausente"

    if run_pytest and report.python_files:
        if shutil.which("pytest"):
            code, out = run([sys.executable, "-m", "pytest", "-q"], repo)
            report.pytest = "passou" if code == 0 else "falhou"
            if code != 0:
                tail = out.splitlines()[-1][:160] if out else "pytest falhou"
                report.findings.append(Finding(5, "pytest", ".", 0, tail))
        else:
            report.pytest = "pytest-ausente"

    return report


def render_markdown(reports: list[RepoReport]) -> str:
    order = {"auditoria-reprova": 0, "auditoria-retrabalho": 1, "auditoria-passa": 2, "sem-python": 3}
    reports = sorted(reports, key=lambda r: (order.get(r.verdict, 9), r.name))
    lines = [
        "# Auditoria de portfolio (L9)",
        "",
        "| Repo | Stack | .py | .py linhas | Veredito | Crivos |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in reports:
        crivos = ", ".join(sorted({f"c{f.crivo}" for f in r.findings})) or "-"
        lines.append(
            f"| {r.name} | {r.stack} | {r.python_files} | {r.python_lines} | "
            f"{r.verdict} | {crivos} |"
        )
    lines.append("")
    for r in reports:
        if not r.findings and r.verdict == "auditoria-passa":
            continue
        lines.append(f"## {r.name} ({r.verdict})")
        if r.notes:
            lines.extend(f"- {n}" for n in r.notes)
        for f in r.findings[:40]:
            lines.append(f"- c{f.crivo} {f.rule}: `{f.path}:{f.line}` {f.detail}")
        if len(r.findings) > 40:
            lines.append(f"- ... mais {len(r.findings) - 40} achados no JSON")
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Auditoria L9 do portfolio de repositorios")
    parser.add_argument("--root", default=".", help="pasta que contem os clones")
    parser.add_argument("--out", default="relatorio_auditoria", help="prefixo dos arquivos de saida")
    parser.add_argument("--ruff", action="store_true", help="rodar ruff check (crivo 2)")
    parser.add_argument("--pytest", action="store_true", help="rodar pytest (crivo 5)")
    parser.add_argument("--json-only", action="store_true", help="nao escrever Markdown")
    parser.add_argument("--only", nargs="*", default=None, help="repos especificos")
    args = parser.parse_args(argv)

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        print(f"pasta inexistente: {root}", file=sys.stderr)
        return 2

    repos = [p for p in sorted(root.iterdir()) if p.is_dir() and not p.name.startswith(".")]
    if args.only:
        wanted = set(args.only)
        repos = [p for p in repos if p.name in wanted]
    if not repos:
        print(f"nenhum repositorio em {root}", file=sys.stderr)
        return 2

    reports = [audit_repo(p, args.ruff, args.pytest) for p in repos]

    payload = {
        "root": str(root),
        "total": len(reports),
        "resumo": {v: sum(1 for r in reports if r.verdict == v)
                   for v in ("auditoria-passa", "auditoria-retrabalho", "auditoria-reprova", "sem-python")},
        "repos": [
            {**asdict(r), "verdict": r.verdict, "stack": r.stack}
            for r in reports
        ],
    }
    out_json = Path(f"{args.out}.json")
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"JSON: {out_json}")

    if not args.json_only:
        out_md = Path(f"{args.out}.md")
        out_md.write_text(render_markdown(reports), encoding="utf-8")
        print(f"Markdown: {out_md}")

    for verdict, count in payload["resumo"].items():
        print(f"{verdict}: {count}")

    hard = [r for r in reports if r.verdict == "auditoria-reprova"]
    if hard:
        print("reprovados: " + ", ".join(r.name for r in hard), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
