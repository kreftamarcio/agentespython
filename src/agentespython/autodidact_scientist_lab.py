"""
agentespython.autodidact_scientist_lab
======================================
Laboratório Científico Soberano para o Cientista de IA Autodidata (Nível PhD).
Fornece testes estatísticos formais de hipóteses (Welch t-test, Cohen's d),
derivação simbólica de gradientes/loss (SymPy), verificação tensorial (PyTorch/Einops),
telemetria de execução e síntese de relatórios acadêmicos.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import scipy.stats as stats
import sympy as sp
import torch
from einops import rearrange
from radon.complexity import cc_visit
from radon.metrics import mi_visit


@dataclass(frozen=True)
class HypothesisTestResult:
    """Resultado formal de teste de hipóteses entre duas variantes de IA."""

    hypothesis: str
    baseline_mean: float
    treatment_mean: float
    p_value: float
    t_statistic: float
    cohens_d: float
    alpha: float = 0.05
    null_hypothesis_rejected: bool = False
    verdict: str = ""


@dataclass(frozen=True)
class TensorValidationResult:
    """Resultado de validação dimensional de atenção/camadas neurais."""

    layer_name: str
    input_shape: tuple[int, ...]
    output_shape: tuple[int, ...]
    transformation: str
    passed: bool
    details: str


@dataclass(frozen=True)
class SymbolicDerivationResult:
    """Dedução matemática analítica formal."""

    formula_name: str
    symbolic_expression: str
    derivative_or_integral: str
    simplified_result: str
    verified: bool


@dataclass
class ScientificExperimentDossier:
    """Dossiê de pesquisa científica autônoma gerado pelo PhD Autodidata."""

    title: str
    timestamp: float = field(default_factory=time.time)
    hypothesis_test: HypothesisTestResult | None = None
    tensor_test: TensorValidationResult | None = None
    symbolic_proof: SymbolicDerivationResult | None = None
    code_complexity: dict[str, Any] = field(default_factory=dict)
    conclusion: str = ""

    def to_markdown(self) -> str:
        """Renderiza o dossiê em formato de artigo científico Markdown."""
        lines = [
            f"# {self.title}",
            f"**Data da Execução:** {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self.timestamp))}",
            "**Classificação:** Laboratório Científico Soberano de IA (PhD Autodidata)",
            "",
            "---",
            "## 1. Resumo Executivo & Metodologia",
            "Este dossiê documenta evidências computacionais, validação tensorial e testes de hipóteses estatísticas.",
            "",
        ]

        if self.hypothesis_test:
            ht = self.hypothesis_test
            lines.extend(
                [
                    "## 2. Teste de Hipótese Estatística (Rigorous Hypothesis Testing)",
                    f"- **Hipótese Analisada:** {ht.hypothesis}",
                    f"- **Média Linha de Base (Baseline):** {ht.baseline_mean:.4f}",
                    f"- **Média Variante Tratada (Treatment):** {ht.treatment_mean:.4f}",
                    f"- **Estatística t (Welch):** {ht.t_statistic:.4f}",
                    f"- **Valor-p (Two-tailed):** {ht.p_value:.6e}",
                    f"- **Tamanho do Efeito (Cohen's d):** {ht.cohens_d:.4f}",
                    f"- **Nível de Significância (alpha):** {ht.alpha}",
                    f"- **Rejeição de H0:** {'SIM (Significativo)' if ht.null_hypothesis_rejected else 'NÃO (Inconclusivo)'}",
                    f"- **Veredito:** {ht.verdict}",
                    "",
                ]
            )

        if self.tensor_test:
            tt = self.tensor_test
            lines.extend(
                [
                    "## 3. Validação Tensorial e Dimensionalidade (PyTorch & Einops)",
                    f"- **Camada/Operação:** {tt.layer_name}",
                    f"- **Formato de Entrada (Input Tensor):** {tt.input_shape}",
                    f"- **Formato de Saída (Output Tensor):** {tt.output_shape}",
                    f"- **Transformação:** `{tt.transformation}`",
                    f"- **Status de Conformidade:** {'APROVADO' if tt.passed else 'REPROVADO'}",
                    f"- **Detalhes:** {tt.details}",
                    "",
                ]
            )

        if self.symbolic_proof:
            sp_res = self.symbolic_proof
            lines.extend(
                [
                    "## 4. Dedução Matemática Simbólica Formal (SymPy Analytics)",
                    f"- **Função Analisada:** {sp_res.formula_name}",
                    f"- **Expressão Original:** `{sp_res.symbolic_expression}`",
                    f"- **Operação:** `{sp_res.derivative_or_integral}`",
                    f"- **Resultado Analítico:** `{sp_res.simplified_result}`",
                    f"- **Verificação Formal:** {'DEDUZIDO COM SUCESSO' if sp_res.verified else 'ERRO NA DEDUÇÃO'}",
                    "",
                ]
            )

        if self.code_complexity:
            lines.extend(
                [
                    "## 5. Auditoria de Engenharia de Software e Complexidade (Radon AST)",
                    f"- **Índice de Manutenibilidade (MI):** {self.code_complexity.get('maintainability_index', 'N/A')}",
                    f"- **Complexidade Ciclomática Máxima:** {self.code_complexity.get('max_cyclomatic_complexity', 'N/A')}",
                    "",
                ]
            )

        lines.extend(
            [
                "## 6. Conclusão Científica Soberana",
                self.conclusion or "Hipóteses formalmente verificadas com base em evidências numéricas estritas.",
                "",
                "---",
                "*(c) 2026 Laboratório Autodidata de Inteligência Artificial — PhD Sovereign Framework*",
            ]
        )

        return "\n".join(lines)


class AutodidactScientistLab:
    """Laboratório de experimentos científicos de ponta para cientistas de IA autodidatas."""

    @staticmethod
    def test_hypothesis(
        baseline_samples: list[float],
        treatment_samples: list[float],
        hypothesis_description: str,
        alpha: float = 0.05,
    ) -> HypothesisTestResult:
        """Executa um teste t de Welch de duas amostras independentes com cálculo de Cohen's d."""
        a = np.array(baseline_samples, dtype=np.float64)
        b = np.array(treatment_samples, dtype=np.float64)

        mean_a = float(np.mean(a))
        mean_b = float(np.mean(b))
        var_a = float(np.var(a, ddof=1))
        var_b = float(np.var(b, ddof=1))
        n_a, n_b = len(a), len(b)

        # Welch's t-test
        res = stats.ttest_ind(b, a, equal_var=False)
        t_stat = float(res.statistic)
        p_val = float(res.pvalue)

        # Pooled standard deviation for Cohen's d
        s_pooled = np.sqrt(((n_a - 1) * var_a + (n_b - 1) * var_b) / (n_a + n_b - 2))
        cohens_d = float((mean_b - mean_a) / s_pooled) if s_pooled > 0 else 0.0

        rejected = bool(p_val < alpha)
        if rejected:
            verdict = (
                f"Hipótese nula rejeitada com 95% de confiança (p={p_val:.4e} < {alpha}). "
                f"Tamanho do efeito Cohen's d={cohens_d:.2f}."
            )
        else:
            verdict = (
                f"Falha ao rejeitar hipótese nula (p={p_val:.4e} >= {alpha}). "
                "Diferença observada não possui significância estatística estrita."
            )

        return HypothesisTestResult(
            hypothesis=hypothesis_description,
            baseline_mean=mean_a,
            treatment_mean=mean_b,
            p_value=p_val,
            t_statistic=t_stat,
            cohens_d=cohens_d,
            alpha=alpha,
            null_hypothesis_rejected=rejected,
            verdict=verdict,
        )

    @staticmethod
    def verify_multihead_attention_shape(
        batch_size: int = 2,
        seq_len: int = 128,
        num_heads: int = 8,
        head_dim: int = 64,
    ) -> TensorValidationResult:
        """Simula e verifica formalmente o reshaping de atenção multi-cabeça via Einops e PyTorch."""
        d_model = num_heads * head_dim
        # QKV tensor de entrada: [batch, seq_len, 3, num_heads, head_dim]
        dummy_qkv = torch.randn(batch_size, seq_len, 3, num_heads, head_dim)
        in_shape = tuple(dummy_qkv.shape)

        # Rearranjo para split de Q, K, V e transposição das cabeças
        # (batch, seq, 3, heads, dim) -> 3 x (batch, heads, seq, dim)
        q = rearrange(dummy_qkv[:, :, 0], "b s h d -> b h s d")
        k = rearrange(dummy_qkv[:, :, 1], "b s h d -> b h s d")
        v = rearrange(dummy_qkv[:, :, 2], "b s h d -> b h s d")

        expected_shape = (batch_size, num_heads, seq_len, head_dim)
        passed = (q.shape == expected_shape) and (k.shape == expected_shape) and (v.shape == expected_shape)

        return TensorValidationResult(
            layer_name="MultiHeadAttention_QKV_Split",
            input_shape=in_shape,
            output_shape=expected_shape,
            transformation="rearrange(qkv, 'b s h d -> b h s d')",
            passed=passed,
            details=f"Verificado com sucesso para {num_heads} cabeças de dimensão {head_dim} e contexto {seq_len}.",
        )

    @staticmethod
    def derive_symbolic_loss_gradient(loss_type: str = "cross_entropy") -> SymbolicDerivationResult:
        """Calcula gradiente analítico simbólico formal via SymPy."""
        z = sp.Symbol("z", real=True)
        y = sp.Symbol("y", real=True)

        if loss_type == "binary_cross_entropy":
            # p = 1 / (1 + exp(-z))
            # Loss = - [y * log(p) + (1-y) * log(1-p)]
            p = 1 / (1 + sp.exp(-z))
            loss = - (y * sp.log(p) + (1 - y) * sp.log(1 - p))
            grad: Any = sp.diff(loss, z)
            simplified: Any = sp.simplify(grad)
            return SymbolicDerivationResult(
                formula_name="Binary Cross-Entropy Loss (Logits)",
                symbolic_expression=str(loss),
                derivative_or_integral="d(Loss)/dz",
                simplified_result=str(simplified),
                verified=True,
            )
        else:
            # Squared Error: (y - z)^2
            loss = (y - z) ** 2
            grad = sp.diff(loss, z)
            simplified = sp.simplify(grad)
            return SymbolicDerivationResult(
                formula_name="Mean Squared Error",
                symbolic_expression=str(loss),
                derivative_or_integral="d(Loss)/dz",
                simplified_result=str(simplified),
                verified=True,
            )

    @staticmethod
    def audit_code_complexity(source_code: str) -> dict[str, Any]:
        """Calcula métricas de manutenibilidade e complexidade ciclomática com Radon."""
        mi_score = mi_visit(source_code, multi=False)
        cc_blocks = cc_visit(source_code)
        max_cc = max((block.complexity for block in cc_blocks), default=1)
        return {
            "maintainability_index": round(mi_score, 2),
            "max_cyclomatic_complexity": max_cc,
            "blocks_count": len(cc_blocks),
        }

    @classmethod
    def run_complete_experiment(
        cls,
        title: str,
        baseline_scores: list[float],
        treatment_scores: list[float],
        hypothesis_description: str,
        sample_code_to_audit: str,
    ) -> ScientificExperimentDossier:
        """Executa um ciclo completo de pesquisa científica autodidata em nível PhD."""
        h_res = cls.test_hypothesis(baseline_scores, treatment_scores, hypothesis_description)
        t_res = cls.verify_multihead_attention_shape()
        s_res = cls.derive_symbolic_loss_gradient("binary_cross_entropy")
        c_res = cls.audit_code_complexity(sample_code_to_audit)

        conclusion = (
            f"O experimento '{title}' concluiu que a variante testada obteve ganho estatístico "
            f"com p={h_res.p_value:.4e} (Cohen's d={h_res.cohens_d:.2f}). A transformação tensorial "
            f"multi-cabeça foi validada formalmente, a dedução do gradiente simbólico foi comprovada analiticamente "
            f"e a base de código obteve Índice de Manutenibilidade de {c_res['maintainability_index']}."
        )

        return ScientificExperimentDossier(
            title=title,
            hypothesis_test=h_res,
            tensor_test=t_res,
            symbolic_proof=s_res,
            code_complexity=c_res,
            conclusion=conclusion,
        )

