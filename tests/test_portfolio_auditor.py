"""Testes do auditor de portfolio (scripts/auditoria_portfolio_repos.py).

Cada teste monta um "repositorio" minimo em diretorio temporario e confere o
veredito L9. Roda com unittest, sem rede e sem dependencias externas.
"""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

_AUDITOR = Path(__file__).resolve().parents[1] / "scripts" / "auditoria_portfolio_repos.py"


def _load_auditor():
    spec = importlib.util.spec_from_file_location("auditoria_portfolio_repos", _AUDITOR)
    module = importlib.util.module_from_spec(spec)
    # dataclasses exige o modulo registrado em sys.modules
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class AuditorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.auditor = _load_auditor()
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _repo(self, name: str) -> Path:
        repo = self.root / name
        repo.mkdir()
        return repo

    def _file(self, repo: Path, name: str, content: str) -> None:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_repo_limpo_passa(self):
        repo = self._repo("limpo")
        self._file(repo, "src/app.py", "def soma(a, b):\n    return a + b\n")
        self._file(repo, "pyproject.toml", '[project]\nname = "limpo"\n')
        report = self.auditor.audit_repo(repo, run_ruff=False, run_pytest=False)
        self.assertEqual(report.verdict, "auditoria-passa")
        self.assertEqual(report.python_files, 1)
        self.assertTrue(report.has_pyproject)

    def test_sintaxe_quebrada_reprova(self):
        repo = self._repo("quebrado")
        self._file(repo, "bad.py", "def x(:\n    return 1\n")
        report = self.auditor.audit_repo(repo, run_ruff=False, run_pytest=False)
        self.assertEqual(report.verdict, "auditoria-reprova")
        self.assertEqual(report.python_files, 0)
        self.assertTrue(any("sintaxe" in f.rule for f in report.findings))

    def test_segredo_reprova(self):
        repo = self._repo("vazado")
        fake = "sk-" + "a" * 32
        self._file(repo, "config.py", f'KEY = "{fake}"\n')
        report = self.auditor.audit_repo(repo, run_ruff=False, run_pytest=False)
        self.assertEqual(report.verdict, "auditoria-reprova")
        self.assertTrue(any(f.crivo == 4 for f in report.findings))

    def test_stub_vira_retrabalho(self):
        repo = self._repo("stub")
        self._file(repo, "core.py", 'def futuro(x):\n    """Ainda nao."""\n    pass\n')
        report = self.auditor.audit_repo(repo, run_ruff=False, run_pytest=False)
        self.assertEqual(report.verdict, "auditoria-retrabalho")
        self.assertTrue(any(f.rule == "placeholder" for f in report.findings))

    def test_repo_sem_python(self):
        repo = self._repo("so-ts")
        self._file(repo, "src/App.tsx", "export function App() {\n  return null;\n}\n")
        self._file(repo, "package.json", '{"name": "so-ts"}\n')
        report = self.auditor.audit_repo(repo, run_ruff=False, run_pytest=False)
        self.assertEqual(report.verdict, "sem-python")
        self.assertEqual(report.stack, "TS")

    def test_stack_soma_python_e_cpp(self):
        repo = self._repo("hibrido")
        self._file(repo, "app.py", "x = 1\n")
        self._file(repo, "native.cpp", "int main() { return 0; }\n")
        report = self.auditor.audit_repo(repo, run_ruff=False, run_pytest=False)
        self.assertEqual(report.stack, "Python+C/C++")

    def test_ignora_node_modules(self):
        repo = self._repo("com-lixo")
        self._file(repo, "app.py", "x = 1\n")
        self._file(repo, "node_modules/pacote/index.py", "def x(:\n    pass\n")
        report = self.auditor.audit_repo(repo, run_ruff=False, run_pytest=False)
        self.assertEqual(report.python_files, 1)
        self.assertEqual(report.findings, [])

    def test_markdown_lista_vereditos(self):
        limpo = self._repo("a-limpo")
        self._file(limpo, "app.py", "x = 1\n")
        sujo = self._repo("b-sujo")
        self._file(sujo, "bad.py", "def x(:\n    return 1\n")
        reports = [
            self.auditor.audit_repo(p, run_ruff=False, run_pytest=False)
            for p in sorted(self.root.iterdir())
        ]
        markdown = self.auditor.render_markdown(reports)
        self.assertIn("Auditoria de portfolio", markdown)
        self.assertIn("auditoria-reprova", markdown)
        self.assertIn("b-sujo", markdown.split("auditoria-reprova")[0])


if __name__ == "__main__":
    unittest.main()
