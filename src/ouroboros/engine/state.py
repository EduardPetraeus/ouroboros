"""State: crash recovery via JSON-persisted evolution state."""

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
STATE_PATH = REPO_ROOT / "results" / "evolution-state.json"


@dataclass
class EvolutionState:
    """Persistent state for crash recovery during evolution runs."""

    current_generation: str = "gen-000"
    target: str = "mini"
    generations_completed: int = 0
    generations_total: int = 5
    backend_name: str = "claude-cli"
    model: str | None = None
    max_problems: int | None = None
    history: list[dict] = field(default_factory=list)
    started_at: str = ""
    last_checkpoint: str = ""
    status: str = "running"

    def checkpoint(self) -> None:
        """Save current state to disk."""
        self.last_checkpoint = datetime.now(timezone.utc).isoformat()
        STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
        STATE_PATH.write_text(json.dumps(asdict(self), indent=2, default=str))

    def complete(self) -> None:
        """Mark evolution as complete."""
        self.status = "completed"
        self.checkpoint()

    def fail(self, reason: str) -> None:
        """Mark evolution as failed."""
        self.status = f"failed: {reason}"
        self.checkpoint()

    @classmethod
    def load(cls) -> "EvolutionState | None":
        """Load state from disk, or None if no state file exists."""
        if not STATE_PATH.exists():
            return None

        data = json.loads(STATE_PATH.read_text())
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    @classmethod
    def new(
        cls,
        target: str,
        generations: int,
        start_gen: str = "gen-000",
        backend_name: str = "claude-cli",
        model: str | None = None,
        max_problems: int | None = None,
    ) -> "EvolutionState":
        """Create a new evolution state."""
        state = cls(
            current_generation=start_gen,
            target=target,
            generations_total=generations,
            backend_name=backend_name,
            model=model,
            max_problems=max_problems,
            started_at=datetime.now(timezone.utc).isoformat(),
            status="running",
        )
        state.checkpoint()
        return state
