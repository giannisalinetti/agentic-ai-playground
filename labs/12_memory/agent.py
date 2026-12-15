"""Lab 12: compaction and long-term memory. Read README.md in this folder first."""

from pathlib import Path

from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool

from playground.models import make_model
from playground.tools import DOC_TOOLS

MEMORY_FILE = Path(__file__).with_name("memory.json")

SYSTEM = """You help a resident of the island of Skerrin.
Answer questions from the documents. Use save_memory for lasting facts about the
resident, such as preferences, and forget_memory when one no longer holds.

What you know about the resident:
{memories}"""


def size(messages: list[BaseMessage]) -> int:
    """The length of a history in characters, as a cheap stand-in for tokens."""
    return sum(len(m.text) + len(str(getattr(m, "tool_calls", "") or "")) for m in messages)


def compact(
    messages: list[BaseMessage], model: BaseChatModel, limit: int = 12_000, keep: int = 4
) -> list[BaseMessage]:
    """Shorten a history that is longer than `limit` characters.

    Return a HumanMessage with a summary of the older messages, followed by the
    recent ones unchanged. Keep at least the last `keep` messages. Make one model
    call for the summary, or none if the history is within the limit.
    """
    raise NotImplementedError("Lab 12: write compact")


class Memory:
    """Facts that outlive a conversation, stored by topic in a JSON file."""

    def __init__(self, path: Path) -> None:
        raise NotImplementedError("Lab 12: write Memory")

    def save(self, topic: str, fact: str) -> None:
        """Store a fact. It replaces an earlier fact on the same topic and becomes the newest."""
        raise NotImplementedError("Lab 12: write Memory.save")

    def forget(self, topic: str) -> None:
        """Remove a topic. Do nothing if it isn't there."""
        raise NotImplementedError("Lab 12: write Memory.forget")

    def render(self, limit: int = 1_000) -> str:
        """Return the facts as text for the prompt, newest first.

        Leave out the oldest facts if the text would be longer than `limit`
        characters. Never cut a fact in half.
        """
        raise NotImplementedError("Lab 12: write Memory.render")


def respond(
    history: list[BaseMessage], text: str, model: BaseChatModel, memory: Memory
) -> list[BaseMessage]:
    """Take one turn of the conversation and return the new history. Given."""

    @tool
    def save_memory(topic: str, fact: str) -> str:
        """Remember a lasting fact about the resident. Reuse a topic to replace its fact."""
        memory.save(topic, fact)
        return "Saved."

    @tool
    def forget_memory(topic: str) -> str:
        """Delete what is stored about a topic."""
        memory.forget(topic)
        return "Forgotten."

    agent = create_agent(
        model,
        [*DOC_TOOLS, save_memory, forget_memory],
        system_prompt=SYSTEM.format(memories=memory.render() or "Nothing yet."),
    )
    messages = compact([*history, HumanMessage(text)], model)
    return agent.invoke({"messages": messages})["messages"]


def main() -> None:
    model, memory = make_model(), Memory(MEMORY_FILE)
    history: list[BaseMessage] = []
    print("Chat with the agent. Press Ctrl+D to stop. Memories are kept in memory.json.")
    while True:
        try:
            text = input("\n> ")
        except EOFError:
            break
        if text.strip():
            history = respond(history, text, model, memory)
            print(f"{history[-1].text}\n({len(history)} messages, {size(history)} characters)")


if __name__ == "__main__":
    main()
