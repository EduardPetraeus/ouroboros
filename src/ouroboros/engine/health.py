"""Health monitoring: heartbeat and metrics for long-running evolution."""

import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
HEARTBEAT_PATH = REPO_ROOT / "results" / "heartbeat.json"


@dataclass
class HealthMonitor:
    """Tracks health metrics during evolution runs."""

    problems_evaluated: int = 0
    errors_total: int = 0
    generations_processed: int = 0
    start_time: float = field(default_factory=time.time)
    last_heartbeat: float = field(default_factory=time.time)

    def heartbeat(self, phase: str = "running") -> None:
        """Write a heartbeat file with current status."""
        self.last_heartbeat = time.time()
        elapsed = self.last_heartbeat - self.start_time

        data = {
            "phase": phase,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "elapsed_seconds": round(elapsed, 1),
            "problems_evaluated": self.problems_evaluated,
            "errors_total": self.errors_total,
            "generations_processed": self.generations_processed,
            "rate_problems_per_minute": round(self.problems_evaluated / (elapsed / 60), 2)
            if elapsed > 0
            else 0,
        }

        HEARTBEAT_PATH.parent.mkdir(parents=True, exist_ok=True)
        HEARTBEAT_PATH.write_text(json.dumps(data, indent=2))

    def record_evaluation(self, success: bool) -> None:
        """Record a problem evaluation result."""
        self.problems_evaluated += 1
        if not success:
            self.errors_total += 1

    def record_generation(self) -> None:
        """Record a completed generation."""
        self.generations_processed += 1
        self.heartbeat("generation_complete")

    def summary(self) -> str:
        """Return a human-readable health summary."""
        elapsed = time.time() - self.start_time
        return (
            f"Health: {self.problems_evaluated} problems, "
            f"{self.errors_total} errors, "
            f"{self.generations_processed} generations, "
            f"{elapsed:.0f}s elapsed"
        )
