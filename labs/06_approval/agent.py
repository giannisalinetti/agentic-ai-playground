"""Lab 06: pause for approval and survive a restart. Read README.md in this folder first."""

import argparse
from collections.abc import Callable
from pathlib import Path
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.tools import tool
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command

from playground.models import make_model
from playground.tools import DOC_TOOLS

HERE = Path(__file__).parent

SYSTEM = """You help the staff of the island of Skerrin.
Use the documents to find facts. Use send_message when you are asked to tell
someone something. Every message needs approval from a person."""


@tool
def send_message(to: str, body: str) -> str:
    """Send a message to a person or office on the island."""
    raise RuntimeError("This only describes the tool to the model. Send through the graph.")


TOOLS = [*DOC_TOOLS, send_message]


def build_graph(
    model: BaseChatModel, checkpointer: BaseCheckpointSaver, send: Callable[[str, str], None]
) -> CompiledStateGraph[Any, Any, Any, Any]:
    """Build a tool-using agent that asks a person before it sends anything.

    For each send_message call, pause with interrupt({"to": ..., "body": ...}).
    The run is resumed with {"approved": bool, "reason": str}. Call send(to, body)
    once if it was approved. If not, tell the model the reason.
    """
    raise NotImplementedError("Lab 06: write build_graph")


def append_to_outbox(to: str, body: str) -> None:
    with (HERE / "outbox.txt").open("a", encoding="utf-8") as outbox:
        outbox.write(f"To: {to}\n{body}\n\n")


def ask_person(message: dict[str, str]) -> dict[str, Any]:
    print(f"\nThe agent wants to send this to {message['to']}:\n{message['body']}\n")
    if input("Send it? [y/N] ").strip().lower() == "y":
        return {"approved": True, "reason": ""}
    return {"approved": False, "reason": input("Why not? ")}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the agent, or resume a paused thread.")
    parser.add_argument("thread", help="any name; use the same name to resume")
    parser.add_argument("request", nargs="?", help="leave out to resume a paused run")
    options = parser.parse_args()
    config: Any = {"configurable": {"thread_id": options.thread}}

    with SqliteSaver.from_conn_string(str(HERE / "checkpoints.sqlite")) as checkpointer:
        graph = build_graph(make_model(), checkpointer, append_to_outbox)
        if options.request:
            graph.invoke({"messages": [("user", options.request)]}, config)
        while waiting := graph.get_state(config).interrupts:
            decisions = {item.id: ask_person(item.value) for item in waiting}
            graph.invoke(Command(resume=decisions), config)
        messages = graph.get_state(config).values.get("messages")
        print(messages[-1].text if messages else "There is no thread with that name.")


if __name__ == "__main__":
    main()
