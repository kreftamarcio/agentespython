"""KTO loss calculator applying Kahneman-Tversky value functions."""
import math
from typing import Dict, Any

class KTOValueFunction:
    def __init__(self, lambda_loss_aversion: float = 1.33) -> None:
        self.lam = lambda_loss_aversion

    def value_score(self, utility_delta: float) -> float:
        if utility_delta >= 0:
            return round(math.log(1.0 + utility_delta), 4)
        return round(-self.lam * math.log(1.0 - utility_delta), 4)

def test_kto_dynamics() -> Dict[str, Any]:
    kto = KTOValueFunction()
    gain = kto.value_score(0.5)
    loss = kto.value_score(-0.5)
    return {"gain_value": gain, "loss_value": loss, "asymmetry_ratio": abs(loss) / gain}
