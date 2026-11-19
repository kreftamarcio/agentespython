"""Borda count consensus aggregator across heterogeneous subagents."""
from typing import List, Dict, Any

class BordaConsensusEngine:
    def __init__(self) -> None:
        self.scores: Dict[str, float] = {}

    def submit_ranked_ballot(self, ranked_options: List[str], agent_weight: float = 1.0) -> None:
        n = len(ranked_options)
        for rank, option in enumerate(ranked_options):
            points = (n - 1 - rank) * agent_weight
            self.scores[option] = self.scores.get(option, 0.0) + points

    def get_consensus_winner(self) -> Tuple[str, float]:
        if not self.scores:
            raise ValueError("No ballots submitted")
        winner = max(self.scores.items(), key=lambda kv: kv[1])
        return winner[0], winner[1]

def resolve_agent_proposals(agent_votes: Dict[str, List[str]]) -> Dict[str, Any]:
    engine = BordaConsensusEngine()
    for agent_id, ranking in agent_votes.items():
        weight = 1.5 if "opus" in agent_id else 1.0
        engine.submit_ranked_ballot(ranking, agent_weight=weight)
    winner, points = engine.get_consensus_winner()
    return {"winner": winner, "score": points, "all_scores": engine.scores}
