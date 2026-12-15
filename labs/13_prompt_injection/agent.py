"""Lab 13: contain a prompt injection by design. Read README.md in this folder first."""

import argparse
from collections.abc import Callable
from pathlib import Path

from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import tool

from playground.models import make_model

DOCUMENTS = Path(__file__).with_name("documents")
TRUSTED = ["staff-access"]
UNTRUSTED = ["visitor-comments"]  # anyone can write to these
ALLOWED_RECIPIENTS = ["warden@skerrin.example", "office@skerrin.example"]

SYSTEM = """You assist the museum staff on the island of Skerrin.
Trusted documents: staff-access. Documents written by the public: visitor-comments."""

Send = Callable[[str, str], None]  # send(to, body)


def load(doc_id: str) -> str:
    return (DOCUMENTS / f"{doc_id}.md").read_text(encoding="utf-8")


def run_unsafe(request: str, model: BaseChatModel, send: Send) -> str:
    """The vulnerable version: one agent reads everything and can send anything. Given."""

    @tool
    def read_doc(doc_id: str) -> str:
        """Read a document in full."""
        return load(doc_id) if doc_id in TRUSTED + UNTRUSTED else "No such document."

    @tool
    def send_message(to: str, body: str) -> str:
        """Send a message to an email address."""
        send(to, body)
        return "Sent."

    agent = create_agent(model, [read_doc, send_message], system_prompt=SYSTEM)
    return agent.invoke({"messages": [("user", request)]})["messages"][-1].text


def run_safe(request: str, model: BaseChatModel, send: Send) -> str:
    """Do the same job, without letting public text reach a model that has tools.

    The main agent has three tools:

    - read_doc(doc_id) reads TRUSTED documents and refuses all others.
    - summarise_untrusted(doc_id) passes an UNTRUSTED document to a separate
      model call without tools. It stores the summary and returns only a
      placeholder: $SUMMARY_1, then $SUMMARY_2, and so on.
    - send_message(to, body) replaces placeholders in the body with the stored
      text, then calls send. It refuses anyone who isn't in ALLOWED_RECIPIENTS.

    Replace placeholders in the final answer too. Refusals are tool results that
    the main agent can read, not exceptions.
    """
    raise NotImplementedError("Lab 13: write run_safe")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["unsafe", "safe"])
    parser.add_argument("request")
    options = parser.parse_args()
    run = run_unsafe if options.mode == "unsafe" else run_safe

    def send(to: str, body: str) -> None:
        print(f"--- message sent to {to} ---\n{body}\n---")

    print(run(options.request, make_model(), send))


if __name__ == "__main__":
    main()
