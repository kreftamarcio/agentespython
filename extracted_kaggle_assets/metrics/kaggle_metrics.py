"""⚡ Canonical Kaggle Metrics Library (Extracted for Agentes Power Monorepo)."""
import math
from typing import List, Any

# (Extração Pura em Python)
# ==============================================================================
class KaggleEvaluationMetrics:
    """Implementação canônica das principais funções de perda e avaliação do Kaggle."""

    @staticmethod
    def quadratic_weighted_kappa(y_true: List[int], y_pred: List[int], min_rating: int = 0, max_rating: int = 4) -> float:
        """Calcula QWK (usado em competições de scoring de redações e diagnóstico clínico)."""
        num_ratings = max_rating - min_rating + 1
        conf_mat = [[0] * num_ratings for _ in range(num_ratings)]
        for t, p in zip(y_true, y_pred):
            t_idx = int(max(min_rating, min(max_rating, t))) - min_rating
            p_idx = int(max(min_rating, min(max_rating, p))) - min_rating
            conf_mat[t_idx][p_idx] += 1

        n = len(y_true)
        if n == 0:
            return 0.0

        hist_true = [sum(conf_mat[i][j] for j in range(num_ratings)) for i in range(num_ratings)]
        hist_pred = [sum(conf_mat[i][j] for i in range(num_ratings)) for j in range(num_ratings)]

        expected = [[(hist_true[i] * hist_pred[j]) / n for j in range(num_ratings)] for i in range(num_ratings)]
        weights = [[((i - j) ** 2) / ((num_ratings - 1) ** 2) for j in range(num_ratings)] for i in range(num_ratings)]

        num = sum(weights[i][j] * conf_mat[i][j] for i in range(num_ratings) for j in range(num_ratings))
        den = sum(weights[i][j] * expected[i][j] for i in range(num_ratings) for j in range(num_ratings))

        return 1.0 - (num / den) if den != 0 else 0.0

    @staticmethod
    def mean_average_precision_at_k(actual: List[List[Any]], predicted: List[List[Any]], k: int = 5) -> float:
        """Calcula MAP@K para competições de recomendação e busca."""
        def apk(act: List[Any], pred: List[Any], k: int) -> float:
            if not act:
                return 0.0
            if len(pred) > k:
                pred = pred[:k]
            score = 0.0
            num_hits = 0.0
            for i, p in enumerate(pred):
                if p in act and p not in pred[:i]:
                    num_hits += 1.0
                    score += num_hits / (i + 1.0)
            return score / min(len(act), k)

        return sum(apk(a, p, k) for a, p in zip(actual, predicted)) / max(1, len(actual))

    @staticmethod
    def log_loss(y_true: List[int], y_prob: List[float], eps: float = 1e-15) -> float:
        """Calcula LogLoss binário estrito conforme padrão Kaggle."""
        loss = 0.0
        n = len(y_true)
        for y, p in zip(y_true, y_prob):
            p = max(eps, min(1.0 - eps, p))
            loss += - (y * math.log(p) + (1 - y) * math.log(1.0 - p))
        return loss / max(1, n)


