"""Testes do portao L9 (.github/scripts/l9_gate.py).

Cobrem os crivos 1 (sintaxe), 3 (stubs) e 4 (segredos) com arquivos reais
criados em diretorio temporario. Rodam com unittest, sem dependencias.
"""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

_GATE = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "l9_gate.py"


def _load_gate():
    spec = importlib.util.spec_from_file_location("l9_gate", _GATE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.gate = _load_gate()
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _write(self, name: str, content: str) -> str:
        path = self.root / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def test_crivo1_aceita_python_valido(self):
        files = [self._write("ok.py", "def soma(a, b):\n    return a + b\n")]
        self.assertEqual(self.gate.crivo1_python_syntax(files), [])

    def test_crivo1_bloqueia_sintaxe_quebrada(self):
        files = [self._write("bad.py", "def quebrado(:\n    return 1\n")]
        problems = self.gate.crivo1_python_syntax(files)
        self.assertEqual(len(problems), 1)
        self.assertIn("bad.py", problems[0])

    def test_crivo1_ignora_arquivo_que_nao_e_python(self):
        files = [self._write("nota.md", "# titulo\n")]
        self.assertEqual(self.gate.crivo1_python_syntax(files), [])

    def test_crivo3_marca_funcao_sem_corpo(self):
        files = [self._write("stub.py", 'def critico(x):\n    """Doc."""\n    pass\n')]
        problems = self.gate.crivo3_placeholders(files)
        self.assertEqual(len(problems), 1)
        self.assertIn("critico", problems[0])

    def test_crivo3_marca_ellipsis(self):
        files = [self._write("stub2.py", "class Vazio:\n    ...\n")]
        problems = self.gate.crivo3_placeholders(files)
        self.assertEqual(len(problems), 1)
        self.assertIn("Vazio", problems[0])

    def test_crivo3_aceita_corpo_real_com_docstring(self):
        files = [self._write("real.py", 'def soma(a, b):\n    """Soma."""\n    return a + b\n')]
        self.assertEqual(self.gate.crivo3_placeholders(files), [])

    def test_crivo3_aceita_metodo_abstrato(self):
        source = (
            "from abc import abstractmethod\n"
            "class Base:\n"
            "    @abstractmethod\n"
            "    def rodar(self):\n"
            "        pass\n"
        )
        files = [self._write("base.py", source)]
        self.assertEqual(self.gate.crivo3_placeholders(files), [])

    def test_crivo4_detecta_chave_openai(self):
        fake = "sk-" + "a" * 32
        files = [self._write("config.py", f'API_KEY = "{fake}"\n')]
        problems = self.gate.crivo4_secrets(files)
        self.assertEqual(len(problems), 1)
        self.assertIn("openai_or_generic", problems[0])

    def test_crivo4_detecta_chave_google(self):
        fake = "AIza" + "B" * 35
        files = [self._write("g.py", f'key = "{fake}"\n')]
        self.assertEqual(len(self.gate.crivo4_secrets(files)), 1)

    def test_crivo4_ignora_codigo_limpo(self):
        files = [self._write("limpo.py", 'URL = "https://example.com/sk-learn"\n')]
        self.assertEqual(self.gate.crivo4_secrets(files), [])

    def test_crivo4_ignora_o_proprio_guard(self):
        fake = "sk-" + "a" * 32
        files = [self._write("l9_gate.py", f'PATTERN = "{fake}"\n')]
        self.assertEqual(self.gate.crivo4_secrets(files), [])

    def test_main_aprova_arquivo_limpo(self):
        self._write("ok.py", "def soma(a, b):\n    return a + b\n")
        previous = Path.cwd()
        try:
            os.chdir(self.root)
            self.gate.tracked_files = lambda: ["ok.py"]
            self.assertEqual(self.gate.main(), 0)
        finally:
            os.chdir(previous)

    def test_main_reprova_com_segredo(self):
        fake = "sk-" + "a" * 32
        self._write("config.py", f'API_KEY = "{fake}"\n')
        previous = Path.cwd()
        try:
            os.chdir(self.root)
            self.gate.tracked_files = lambda: ["config.py"]
            self.assertEqual(self.gate.main(), 1)
        finally:
            os.chdir(previous)


if __name__ == "__main__":
    unittest.main()
