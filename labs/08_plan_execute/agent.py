"""Lab 08: plan, execute, replan. Read README.md in this folder first."""

from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel, Field

from playground.models import make_model, structured  # noqa: F401  (use structured in run)
from playground.runs import run_cli
from playground.tools import DOC_TOOLS

UNFINISHED = "I couldn't finish within the step limit."


class Plan(BaseModel):
    steps: list[str] = Field(description="Small research tasks, in order, one fact each")


class Decision(BaseModel):
    """What to do after a step."""

    answer: str = Field(default="", description="The final answer, or empty to keep working")
    steps: list[str] = Field(default=[], description="All steps that remain, if not finished")


def execute(step: str, findings: list[str], model: BaseChatModel) -> str:
    """Carry out one step with a small tool-using agent. Given, so you can focus on planning."""
    agent = create_agent(
        model, DOC_TOOLS, system_prompt="Do only the task you are given. Report the facts briefly."
    )
    known = "\n".join(findings) or "Nothing yet."
    request = f"Known so far:\n{known}\n\nTask: {step}"
    return agent.invoke({"messages": [("user", request)]})["messages"][-1].text


def run(question: str, model: BaseChatModel, max_steps: int = 6) -> str:
    """Answer a question by planning first.

    1. Ask the model for a Plan.
    2. Execute the first remaining step, and keep its result as a finding.
    3. Ask the model for a Decision, showing it the question, the findings and
       the steps that remain. An answer ends the run. Otherwise its steps replace
       the remaining ones, and you go back to 2.

    Execute at most max_steps steps. If the run ends without an answer, return a
    text that starts with UNFINISHED and includes the findings.
    """
    raise NotImplementedError("Lab 08: write run")


def answer(question: str) -> str:
    return run(question, make_model())


if __name__ == "__main__":
    run_cli(answer)
