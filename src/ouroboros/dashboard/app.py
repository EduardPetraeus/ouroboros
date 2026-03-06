"""Streamlit dashboard for Ouroboros evolution visualization."""

try:
    import streamlit as st
except ImportError:
    raise SystemExit("Streamlit required. Install: pip install ouroboros-agent[dashboard]")

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
GENERATIONS_DIR = REPO_ROOT / "generations"


def load_generation_data() -> list[dict]:
    """Load all generation results sorted by name."""
    results = []
    if not GENERATIONS_DIR.exists():
        return results

    for json_file in sorted(GENERATIONS_DIR.glob("gen-*.json")):
        if "-mutations" in json_file.name:
            continue
        data = json.loads(json_file.read_text())
        results.append(data)
    return results


def load_mutation_data() -> list[dict]:
    """Load all mutation logs."""
    mutations = []
    if not GENERATIONS_DIR.exists():
        return mutations

    for mut_file in sorted(GENERATIONS_DIR.glob("*-mutations.json")):
        data = json.loads(mut_file.read_text())
        mutations.append(data)
    return mutations


def main():
    st.set_page_config(page_title="Ouroboros Evolution", layout="wide")
    st.title("Ouroboros Evolution Dashboard")

    generations = load_generation_data()
    mutations = load_mutation_data()

    if not generations:
        st.warning("No generation data found. Run an evolution cycle first.")
        return

    # Timeline: resolve rate over generations
    st.header("Resolve Rate Over Time")
    gen_names = [g["generation"] for g in generations]
    rates = [g["summary"]["resolve_rate"] * 100 for g in generations]

    chart_data = {"Generation": gen_names, "Resolve Rate (%)": rates}
    st.line_chart(chart_data, x="Generation", y="Resolve Rate (%)")

    # Summary metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Generations", len(generations))
    with col2:
        latest = generations[-1]
        st.metric("Latest Rate", f"{latest['summary']['resolve_rate'] * 100:.0f}%")
    with col3:
        if len(generations) >= 2:
            first_rate = generations[0]["summary"]["resolve_rate"] * 100
            last_rate = generations[-1]["summary"]["resolve_rate"] * 100
            st.metric("Total Improvement", f"{last_rate - first_rate:+.1f}%")

    # Problem heatmap
    st.header("Problem Results Heatmap")
    if generations:
        all_problems = set()
        for g in generations:
            for r in g.get("results", []):
                all_problems.add(r["problem_id"])

        heatmap_data = []
        for g in generations:
            row = {"Generation": g["generation"]}
            result_map = {r["problem_id"]: r["resolved"] for r in g.get("results", [])}
            for pid in sorted(all_problems):
                row[pid] = 1 if result_map.get(pid, False) else 0
            heatmap_data.append(row)

        st.dataframe(heatmap_data, use_container_width=True)

    # Mutation log
    st.header("Mutation History")
    for mut in mutations:
        gen = mut.get("generation", "unknown")
        delta = mut.get("delta", 0) * 100
        files = list(mut.get("mutations", {}).keys())
        with st.expander(f"{gen} (delta: {delta:+.1f}%)"):
            st.write(f"Parent: {mut.get('parent', 'unknown')}")
            st.write(
                f"Rate: {mut.get('resolve_rate_before', 0) * 100:.0f}% → "
                f"{mut.get('resolve_rate_after', 0) * 100:.0f}%"
            )
            st.write("Files modified:")
            for f in files:
                st.code(f)

    # Diff viewer
    st.header("Generation Details")
    selected = st.selectbox("Select generation", gen_names)
    if selected:
        gen_data = next((g for g in generations if g["generation"] == selected), None)
        if gen_data:
            st.json(gen_data)


if __name__ == "__main__":
    main()
