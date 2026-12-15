"""Lab 02: tools that help the model recover. Read README.md in this folder first."""

from typing import Any

from playground import corpus  # noqa: F401  (use it in both tools)
from playground.labs import load_lab
from playground.models import make_client
from playground.runs import run_cli


class ToolError(Exception):
    """A failure that the model should read and act on."""


# Write both definitions: name, description and input_schema.
TOOLS: list[dict[str, Any]] = []


def search_docs(query: str, limit: int = 5) -> str:
    """Search the documents and return the matches as text for the model.

    Build on corpus.search_docs, corpus.doc_date and corpus.list_docs.
    """
    raise NotImplementedError("Lab 02: write search_docs")


def read_doc(doc_id: str) -> str:
    """Return one document, or raise ToolError with advice the model can act on."""
    raise NotImplementedError("Lab 02: write read_doc")


def run_tool(name: str, arguments: dict[str, Any]) -> tuple[str, bool]:
    """Run one tool and return (content for the model, whether it failed). Never raises."""
    raise NotImplementedError("Lab 02: write run_tool")


def answer(question: str) -> str:
    """Run your loop from lab 01 with the tools from this lab."""
    loop = load_lab("01")
    return loop.run_agent(question, make_client(), tools=TOOLS, run_tool=run_tool).answer


if __name__ == "__main__":
    run_cli(answer)
