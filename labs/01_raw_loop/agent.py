"""Lab 01: an agent loop without a framework. Read README.md in this folder first."""

import sys
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from playground.config import settings  # noqa: F401  (use it in run_agent)
from playground.models import make_client
from playground.trace import print_trace

SYSTEM = """You answer questions about the island of Skerrin.
Base every answer on the documents you can reach with your tools, and name the
documents you used."""

# The tool definitions are given. Lab 02 is about designing them.
TOOLS: list[dict[str, Any]] = [
    {
        "name": "search_docs",
        "description": "Search the island documents by keyword. Returns matching document ids.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Keywords to look for"}},
            "required": ["query"],
        },
    },
    {
        "name": "read_doc",
        "description": "Read one document in full.",
        "input_schema": {
            "type": "object",
            "properties": {"doc_id": {"type": "string", "description": "Id from search_docs"}},
            "required": ["doc_id"],
        },
    },
]


@dataclass
class AgentResult:
    answer: str  # the text of the last model reply, "" if it had none
    stop_reason: str  # why the run ended: the model's stop reason, or "max_steps"
    steps: int  # how many times the model was called
    messages: list[dict[str, Any]]  # the whole history, including the last reply


def run_tool(name: str, arguments: dict[str, Any]) -> tuple[str, bool]:
    """Run one tool and return (content for the model, whether it failed).

    The functions to call are in playground.corpus. This must never raise: the
    model chooses the name and arguments, and either can be wrong.
    """
    raise NotImplementedError("Lab 01: write run_tool")


def run_agent(
    question: str,
    client: Any,
    max_steps: int = 10,
    tools: list[dict[str, Any]] = TOOLS,
    run_tool: Callable[[str, dict[str, Any]], tuple[str, bool]] = run_tool,
) -> AgentResult:
    """Answer the question, letting the model call tools until it is done.

    Call the model with client.messages.create(...), using settings.playground_model.
    One step is one model call. Never make more than max_steps of them.

    The tools are parameters because the loop doesn't depend on them. Lab 02
    passes in its own.
    """
    raise NotImplementedError("Lab 01: write run_agent")


def answer(question: str) -> str:
    """The entry point that lab 03 uses to score this agent."""
    return run_agent(question, make_client()).answer


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: uv run python labs/01_raw_loop/agent.py "your question"')
    result = run_agent(sys.argv[1], make_client())
    print_trace(result.messages)
    print(f"\n{result.answer}\n\n({result.steps} model calls, ended by {result.stop_reason})")
