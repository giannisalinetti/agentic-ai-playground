"""Lab 09: draft, critique, revise. Read README.md in this folder first."""

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import ToolMessage
from pydantic import BaseModel, Field

from playground.models import make_model, structured  # noqa: F401  (use structured in critique)
from playground.runs import run_cli
from playground.tools import DOC_TOOLS

SYSTEM = """You answer questions about the island of Skerrin.
Base every answer on the documents you can reach with your tools."""


@dataclass
class Draft:
    answer: str
    evidence: str  # everything the tools returned while the draft was written


class Critique(BaseModel):
    problems: list[str] = Field(description="Specific errors to fix, or empty if there are none")


def draft(question: str, model: BaseChatModel) -> Draft:
    """Answer the question with a tool-using agent. Given."""
    agent = create_agent(model, DOC_TOOLS, system_prompt=SYSTEM)
    messages = agent.invoke({"messages": [("user", question)]})["messages"]
    evidence = "\n\n".join(m.text for m in messages if isinstance(m, ToolMessage))
    return Draft(messages[-1].text, evidence)


def critique(question: str, answer: str, evidence: str, model: BaseChatModel) -> Critique:
    """Check the answer against the evidence. One structured model call."""
    raise NotImplementedError("Lab 09: write critique")


def revise(
    question: str, answer: str, evidence: str, problems: list[str], model: BaseChatModel
) -> str:
    """Rewrite the answer to fix the problems. One model call, without tools."""
    raise NotImplementedError("Lab 09: write revise")


def run(question: str, model: BaseChatModel, max_rounds: int = 2) -> str:
    """Draft once, then critique and revise.

    Stop when a critique finds no problems, or after max_rounds revisions. The
    last revision is returned without another critique. With max_rounds=0 the
    draft is returned as it is.
    """
    raise NotImplementedError("Lab 09: write run")


def answer(question: str) -> str:
    return run(question, make_model())


if __name__ == "__main__":
    run_cli(answer)
