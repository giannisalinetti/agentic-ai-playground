"""Lab 11: a supervisor that delegates research. Read README.md in this folder first."""

from langchain.agents import create_agent  # noqa: F401  (use it in both functions)
from langchain_core.language_models import BaseChatModel

from playground.models import make_model
from playground.runs import run_cli
from playground.tools import DOC_TOOLS  # noqa: F401  (use it in research)


def research(task: str, model: BaseChatModel) -> str:
    """Give one task to a new agent that has the document tools. Return its final text.

    The task is all it knows: it doesn't see the user's question or other tasks.
    """
    raise NotImplementedError("Lab 11: write research")


def run(question: str, model: BaseChatModel, max_delegations: int = 4) -> str:
    """Answer with a supervisor whose only tool is `research`, which takes a `task`.

    Start at most max_delegations research agents. After that, and when a
    research agent fails, the tool returns a text that tells the supervisor so.
    """
    raise NotImplementedError("Lab 11: write run")


def answer(question: str) -> str:
    return run(question, make_model())


if __name__ == "__main__":
    run_cli(answer)
