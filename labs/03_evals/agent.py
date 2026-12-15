"""Lab 03: a small eval set. Read README.md in this folder first."""

import argparse
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from playground.config import settings  # noqa: F401  (use it in judge)
from playground.labs import load_lab
from playground.models import make_client
from playground.runs import Run, record  # noqa: F401  (use record in evaluate)


@dataclass
class Case:
    id: str
    question: str
    # Every group must appear in the answer. A group lists accepted spellings.
    must_include: list[list[str]] = field(default_factory=list)
    # Documents the agent must have read.
    must_read: list[str] = field(default_factory=list)
    # What a correct answer says, for cases that word matching can't decide.
    rubric: str = ""


@dataclass
class Result:
    case_id: str
    problems: list[str]  # empty means the case passed
    run: Run | None  # None if the agent crashed


@dataclass
class Summary:
    pass_rate: float
    passes_by_case: dict[str, str]  # for example {"crossing-time": "2/3"}
    model_calls: float  # this and the token counts are averages per run
    input_tokens: float
    output_tokens: float


Judge = Callable[[str, str, str], bool]


def load_cases() -> list[Case]:
    path = Path(__file__).with_name("cases.json")
    return [Case(**case) for case in json.loads(path.read_text(encoding="utf-8"))]


def contains(text: str, phrase: str) -> bool:
    """Whether the phrase appears in the text as whole words, ignoring case."""
    raise NotImplementedError("Lab 03: write contains")


def grade(case: Case, run: Run) -> list[str]:
    """Check must_include and must_read. Return one readable problem per failure."""
    raise NotImplementedError("Lab 03: write grade")


def judge(question: str, rubric: str, answer: str, client: Any) -> bool:
    """Ask a model whether the answer satisfies the rubric.

    Raise ValueError if the reply is neither a clear pass nor a clear fail.
    """
    raise NotImplementedError("Lab 03: write judge")


def evaluate(
    cases: list[Case], answer: Callable[[str], str], repeats: int = 3, judge: Judge | None = None
) -> list[Result]:
    """Run every case `repeats` times and grade each run.

    Use record(answer, question) to get a Run. If a case has a rubric and a judge
    is given, call judge(question, rubric, answer). A crash in the agent or the
    judge is a failed result, and must not stop the other cases.
    """
    raise NotImplementedError("Lab 03: write evaluate")


def summarise(results: list[Result]) -> Summary:
    """Summarise the results. Runs that crashed count as failures but not in the averages."""
    raise NotImplementedError("Lab 03: write summarise")


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the agent of one lab.")
    parser.add_argument("lab", help="lab number, such as 01")
    parser.add_argument("--repeats", type=int, default=3)
    options = parser.parse_args()

    client = make_client()
    results = evaluate(
        load_cases(),
        load_lab(options.lab).answer,
        options.repeats,
        judge=lambda question, rubric, answer: judge(question, rubric, answer, client),
    )
    for result in results:
        if result.problems:
            print(f"{result.case_id}: {'; '.join(result.problems)}")
    summary = summarise(results)
    print()
    for case_id, passes in summary.passes_by_case.items():
        print(f"{passes:>5}  {case_id}")
    print(f"\nPass rate: {summary.pass_rate:.0%}")
    print(f"Average model calls: {summary.model_calls:.1f}")
    print(f"Average tokens: {summary.input_tokens:.0f} in, {summary.output_tokens:.0f} out")


if __name__ == "__main__":
    main()
