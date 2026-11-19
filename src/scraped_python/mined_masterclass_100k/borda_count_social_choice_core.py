"""Social Choice Borda Count aggregator with weighted agent tiers."""
from typing import List, Dict, Tuple, Any

class WeightedBordaAggregator:
    def __init__(self) -> None:
        self.tallies: Dict[str, float] = {}

    def cast_preference_ballot(self, ranking: List[str], weight: float = 1.0) -> None:
        num_candidates = len(ranking)
        for rank_idx, candidate in enumerate(ranking):
            points = (num_candidates - 1 - rank_idx) * weight
            self.tallies[candidate] = self.tallies.get(candidate, 0.0) + points

    def elect_sovereign_solution(self) -> Tuple[str, float]:
        if not self.tallies:
            raise ValueError("No preferences submitted")
        elected = max(self.tallies.items(), key=lambda kv: kv[1])
        return elected[0], round(elected[1], 2)

def deliberate_swarm_proposals(agent_votes: Dict[str, List[str]]) -> Dict[str, Any]:
    aggregator = WeightedBordaAggregator()
    for agent_id, ranking in agent_votes.items():
        w = 1.6 if "l9_director" in agent_id else 1.0
        aggregator.cast_preference_ballot(ranking, weight=w)
    winner, score = aggregator.elect_sovereign_solution()
    return {"consensus_winner": winner, "score": score, "all_tallies": aggregator.tallies}
