"""Cost tracker: monitors token usage and enforces cost ceilings."""

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
COST_LOG_PATH = REPO_ROOT / "results" / "cost-log.json"

# Approximate costs per 1M tokens (USD)
_MODEL_COSTS = {
    "haiku": {"input": 0.25, "output": 1.25},
    "sonnet": {"input": 3.0, "output": 15.0},
    "opus": {"input": 15.0, "output": 75.0},
    "gpt-4o": {"input": 2.5, "output": 10.0},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
}


@dataclass
class CostTracker:
    """Track token costs across an evolution run."""

    ceiling_usd: float = 10.0
    model: str = "haiku"
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    entries: list[dict] = field(default_factory=list)

    @property
    def total_cost_usd(self) -> float:
        costs = _MODEL_COSTS.get(self.model, _MODEL_COSTS["haiku"])
        input_cost = (self.total_input_tokens / 1_000_000) * costs["input"]
        output_cost = (self.total_output_tokens / 1_000_000) * costs["output"]
        return round(input_cost + output_cost, 4)

    @property
    def budget_remaining_usd(self) -> float:
        return max(0.0, self.ceiling_usd - self.total_cost_usd)

    @property
    def over_budget(self) -> bool:
        return self.total_cost_usd >= self.ceiling_usd

    def record(self, generation: str, input_tokens: int, output_tokens: int) -> None:
        """Record token usage for a generation."""
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens

        self.entries.append(
            {
                "generation": generation,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "cumulative_cost_usd": self.total_cost_usd,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )

    def save(self) -> None:
        """Save cost log to disk."""
        COST_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "model": self.model,
            "ceiling_usd": self.ceiling_usd,
            "total_cost_usd": self.total_cost_usd,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "entries": self.entries,
        }
        COST_LOG_PATH.write_text(json.dumps(data, indent=2))

    def summary(self) -> str:
        """Return a human-readable cost summary."""
        return (
            f"Cost: ${self.total_cost_usd:.4f} / ${self.ceiling_usd:.2f} "
            f"({self.total_input_tokens:,} in, {self.total_output_tokens:,} out)"
        )
