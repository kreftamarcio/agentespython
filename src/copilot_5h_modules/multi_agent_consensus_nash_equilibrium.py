"""
multi_agent_consensus_nash_equilibrium.py
Votação ponderada de Borda e convergência para Equilíbrio de Nash entre LLMs rivais.
"""
from __future__ import annotations
from typing import Dict, List, Tuple

class BordaNashConsensusEngine:
    __slots__ = ("agent_weights",)
    def __init__(self, agent_weights: dict[str, float]) -> None:
        self.agent_weights = agent_weights

    def compute_winner(self, proposals: list[str], votes: dict[str, list[str]]) -> tuple[str, float]:
        scores: dict[str, float] = {p: 0.0 for p in proposals}
        n_proposals = len(proposals)
        for agent, ranking in votes.items():
            weight = self.agent_weights.get(agent, 1.0)
            for idx, prop in enumerate(ranking):
                points = (n_proposals - idx) * weight
                scores[prop] = scores.get(prop, 0.0) + points
        winner = max(scores.items(), key=lambda kv: kv[1])[0]
        return winner, round(scores[winner], 2)
