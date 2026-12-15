"""Lab 07: a fixed workflow instead of an agent. Read README.md in this folder first."""

from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel, Field

from playground import corpus  # noqa: F401  (use it in run)
from playground.models import make_model, structured  # noqa: F401  (use structured in run)
from playground.runs import run_cli

OUT_OF_SCOPE = "I can only answer questions about the island of Skerrin."
NOT_FOUND = "The documents don't cover that."
MAX_DOCS = 3


class Route(BaseModel):
    """The only decision the model makes about what happens next."""

    in_scope: bool = Field(description="Whether the question is about the island of Skerrin")
    keywords: list[str] = Field(description="Words to search the island documents for")


def run(question: str, model: BaseChatModel) -> str:
    """Answer with a fixed graph: classify, retrieve, respond.

    - classify: one structured model call that returns a Route.
    - retrieve: plain code. Search, then read at most MAX_DOCS documents.
    - respond: one model call that gets the documents and no tools.

    Return OUT_OF_SCOPE or NOT_FOUND without calling the model again.
    """
    raise NotImplementedError("Lab 07: write run")


def answer(question: str) -> str:
    return run(question, make_model())


if __name__ == "__main__":
    run_cli(answer)
