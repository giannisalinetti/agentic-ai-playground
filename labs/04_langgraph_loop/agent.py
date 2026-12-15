"""Lab 04: the loop from lab 01 as a LangGraph graph. Read README.md in this folder first."""

from dataclasses import dataclass
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langgraph.graph import MessagesState
from langgraph.graph.state import CompiledStateGraph

from playground.models import make_model
from playground.runs import run_cli
from playground.tools import DOC_TOOLS  # noqa: F401  (use it in build_graph)

SYSTEM = """You answer questions about the island of Skerrin.
Base every answer on the documents you can reach with your tools, and name the
documents you used."""


class State(MessagesState):
    """MessagesState has one key, `messages`. Add more keys if you need them."""


@dataclass
class AgentResult:
    answer: str  # the text of the last model reply
    stop_reason: str  # "done" or "max_steps"
    messages: list[BaseMessage]


def build_graph(
    model: BaseChatModel, max_steps: int = 10
) -> CompiledStateGraph[Any, Any, Any, Any]:
    """Build the loop from nodes and edges: one node calls the model, one runs tools.

    Don't use create_agent, ToolNode or tools_condition. You will compare your
    version with them in the experiments.
    """
    raise NotImplementedError("Lab 04: write build_graph")


def run_agent(question: str, model: BaseChatModel, max_steps: int = 10) -> AgentResult:
    """Run the graph. Make at most max_steps model calls and never raise for reaching it."""
    raise NotImplementedError("Lab 04: write run_agent")


def answer(question: str) -> str:
    return run_agent(question, make_model()).answer


if __name__ == "__main__":
    run_cli(answer)
