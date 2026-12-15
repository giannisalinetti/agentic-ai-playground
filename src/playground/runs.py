"""Measure what an agent did while it answered a question.

The model clients and the document reader report to the current run, so labs
get these numbers without adding any code of their own.
"""

import sys
import threading
from collections.abc import Callable
from contextvars import ContextVar
from dataclasses import dataclass, field


@dataclass
class Run:
    answer: str = ""
    docs_read: list[str] = field(default_factory=list)
    model_calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0


_current: ContextVar[Run | None] = ContextVar("current_run", default=None)
_lock = threading.Lock()


def record(answer: Callable[[str], str], question: str) -> Run:
    """Call `answer(question)` and return its answer with the usage it caused."""
    run = Run()
    token = _current.set(run)
    try:
        run.answer = answer(question)
    finally:
        _current.reset(token)
    return run


def note_doc_read(doc_id: str) -> None:
    run = _current.get()
    if run is not None:
        with _lock:
            run.docs_read.append(doc_id)


def note_model_call(input_tokens: int, output_tokens: int) -> None:
    run = _current.get()
    if run is not None:
        with _lock:
            run.model_calls += 1
            run.input_tokens += input_tokens
            run.output_tokens += output_tokens


def run_cli(answer: Callable[[str], str]) -> None:
    """Answer the question on the command line and print the usage."""
    if len(sys.argv) != 2:
        sys.exit(f'Usage: uv run python {sys.argv[0]} "your question"')
    run = record(answer, sys.argv[1])
    print(f"\n{run.answer}\n")
    print(f"Documents read: {', '.join(run.docs_read) or 'none'}")
    print(f"Model calls: {run.model_calls}")
    print(f"Tokens: {run.input_tokens} in, {run.output_tokens} out")
