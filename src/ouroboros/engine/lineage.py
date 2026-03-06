"""Lineage: tracks mutation history and evolution chains across generations."""

import json
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
GENERATIONS_DIR = REPO_ROOT / "generations"


@dataclass
class MutationNode:
    """A single generation in the evolution lineage."""

    generation: str
    parent: str | None = None
    resolve_rate: float = 0.0
    delta: float = 0.0
    mutations: dict[str, str] = field(default_factory=dict)
    status: str = "unknown"


class LineageGraph:
    """Graph of generation lineage built from generation JSON files."""

    def __init__(self):
        self.nodes: dict[str, MutationNode] = {}
        self._load()

    def _load(self):
        """Load lineage from generation results and mutation logs."""
        if not GENERATIONS_DIR.exists():
            return

        # Load generation results
        for json_file in sorted(GENERATIONS_DIR.glob("gen-*.json")):
            if "-mutations" in json_file.name:
                continue
            gen_name = json_file.stem
            data = json.loads(json_file.read_text())
            rate = data.get("summary", {}).get("resolve_rate", 0.0)

            if gen_name not in self.nodes:
                self.nodes[gen_name] = MutationNode(generation=gen_name, resolve_rate=rate)
            else:
                self.nodes[gen_name].resolve_rate = rate

        # Load mutation logs (parent/child relationships)
        for mut_file in sorted(GENERATIONS_DIR.glob("*-mutations.json")):
            data = json.loads(mut_file.read_text())
            gen_name = data.get("generation", "")
            parent = data.get("parent")
            delta = data.get("delta", 0.0)
            mutations = data.get("mutations", {})

            if gen_name in self.nodes:
                self.nodes[gen_name].parent = parent
                self.nodes[gen_name].delta = delta
                self.nodes[gen_name].mutations = mutations
                self.nodes[gen_name].status = "accepted"
            else:
                self.nodes[gen_name] = MutationNode(
                    generation=gen_name,
                    parent=parent,
                    delta=delta,
                    mutations=mutations,
                    status="accepted",
                )

    def get_chain(self, generation: str | None = None) -> list[MutationNode]:
        """Get the full evolution chain ending at a generation.

        If no generation specified, uses the latest one.
        """
        if not self.nodes:
            return []

        if generation is None:
            generation = max(self.nodes.keys())

        chain = []
        current = generation
        while current and current in self.nodes:
            chain.append(self.nodes[current])
            current = self.nodes[current].parent

        chain.reverse()
        return chain

    def best_mutations(self, top_n: int = 5) -> list[MutationNode]:
        """Get the mutations with the highest positive delta."""
        scored = [n for n in self.nodes.values() if n.delta > 0]
        scored.sort(key=lambda n: n.delta, reverse=True)
        return scored[:top_n]

    def compute_diffs(self) -> list[dict]:
        """Compute per-generation diffs showing what changed."""
        diffs = []
        for node in self.nodes.values():
            if node.parent and node.mutations:
                diffs.append(
                    {
                        "generation": node.generation,
                        "parent": node.parent,
                        "files_changed": list(node.mutations.keys()),
                        "delta": node.delta,
                    }
                )
        return diffs

    def to_dict(self) -> dict:
        """Serialize the lineage graph to a dictionary."""
        return {
            "generations": {
                name: {
                    "parent": node.parent,
                    "resolve_rate": node.resolve_rate,
                    "delta": node.delta,
                    "mutations": node.mutations,
                    "status": node.status,
                }
                for name, node in sorted(self.nodes.items())
            },
            "chain": [n.generation for n in self.get_chain()],
            "best_mutations": [
                {"generation": n.generation, "delta": n.delta} for n in self.best_mutations()
            ],
        }
