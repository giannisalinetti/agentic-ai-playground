"""Lab 05: state and reducers, without a model. Read README.md in this folder first."""

from typing import Any, TypedDict

from langgraph.graph.state import CompiledStateGraph

from playground import corpus  # noqa: F401  (use it in build_graph)

# Maps a document id to the keywords that found it.
Findings = dict[str, set[str]]


def merge_findings(left: Findings, right: Findings) -> Findings:
    """Combine two sets of findings without losing keywords or changing either input."""
    raise NotImplementedError("Lab 05: write merge_findings")


class State(TypedDict, total=False):
    """Every node writes to this. Decide which keys need a reducer, and add it."""

    findings: Findings
    searches: int  # how many search nodes ran
    ranking: list[str]  # document ids, best first


def build_graph(keywords: list[str]) -> CompiledStateGraph[Any, Any, Any, Any]:
    """Build a graph with one search node per keyword, all running in parallel.

    Each search node calls corpus.search_docs for its keyword and writes to
    `findings` and `searches`. Then one node writes `ranking`: documents found by
    more keywords come first, and ties are in alphabetical order.
    """
    raise NotImplementedError("Lab 05: write build_graph")


if __name__ == "__main__":
    final = build_graph(["ferry", "battery", "generator"]).invoke({})
    for doc_id in final["ranking"]:
        print(f"{doc_id}: {', '.join(sorted(final['findings'][doc_id]))}")
