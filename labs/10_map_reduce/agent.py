"""Lab 10: read every document in parallel, then combine. Read README.md in this folder first."""

from dataclasses import dataclass

from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel, Field

from playground import corpus  # noqa: F401  (use it in run)
from playground.models import make_model, structured  # noqa: F401  (use structured in run)
from playground.runs import run_cli

NOT_FOUND = "The documents don't cover that."


class Extract(BaseModel):
    facts: list[str] = Field(description="Facts that help answer the question, or empty")


@dataclass
class Result:
    answer: str
    failed: list[str]  # documents that could not be processed, in alphabetical order


def run(question: str, model: BaseChatModel) -> Result:
    """Answer from all documents, using langgraph.types.Send for the parallel part.

    - map: for each document, one structured model call that returns an Extract.
      It sees the question and that document only.
    - reduce: one model call that sees the question and the facts, each with the
      id of its document, in alphabetical order of document id.

    Skip the reduce call and return NOT_FOUND if there are no facts. If the model
    fails on one document, carry on and list that document in `failed`.
    """
    raise NotImplementedError("Lab 10: write run")


def answer(question: str) -> str:
    result = run(question, make_model())
    if result.failed:
        return f"{result.answer}\n\n(Not checked: {', '.join(result.failed)})"
    return result.answer


if __name__ == "__main__":
    run_cli(answer)
