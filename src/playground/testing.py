"""A scripted stand-in for the Anthropic client, so lab checks run offline.

It returns the replies you give it, in order, and records each request. It also
rejects message histories that the real API would reject.
"""

from dataclasses import dataclass
from itertools import count
from pathlib import Path
from types import ModuleType
from typing import Any

from anthropic.types import Message

from playground.labs import load_file

_ids = count(1)


class RejectedRequest(Exception):
    """The real API would answer this request with a 400 error."""


def text(value: str) -> dict[str, Any]:
    return {"type": "text", "text": value}


def thinking(signature: str = "signed") -> dict[str, Any]:
    return {"type": "thinking", "thinking": "", "signature": signature}


def tool_use(name: str, **arguments: Any) -> dict[str, Any]:
    return {"type": "tool_use", "id": f"toolu_{next(_ids)}", "name": name, "input": arguments}


def reply(*blocks: dict[str, Any], stop_reason: str | None = None) -> Message:
    """Build a model reply. The stop reason is worked out unless you pass one."""
    if stop_reason is None:
        calls_tool = any(block["type"] == "tool_use" for block in blocks)
        stop_reason = "tool_use" if calls_tool else "end_turn"
    return Message.model_validate(
        {
            "id": f"msg_{next(_ids)}",
            "type": "message",
            "role": "assistant",
            "model": "scripted",
            "content": list(blocks),
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 10, "output_tokens": 10},
        }
    )


@dataclass
class Request:
    model: str
    messages: list[dict[str, Any]]
    options: dict[str, Any]


class ScriptedClient:
    """Use like the real client: `client.messages.create(...)`."""

    def __init__(self, *replies: Message) -> None:
        self._replies = list(replies)
        self.requests: list[Request] = []
        self.messages = self

    def create(
        self, *, model: str, max_tokens: int, messages: list[dict[str, Any]], **options: Any
    ) -> Message:
        history = [_plain(message) for message in messages]
        _check_history(history)
        options["max_tokens"] = max_tokens
        self.requests.append(Request(model, history, options))
        if not self._replies:
            raise AssertionError(
                f"The agent made model call number {len(self.requests)}, "
                "but it should have stopped before that."
            )
        return self._replies.pop(0)


def load_sibling(test_file: str, name: str) -> ModuleType:
    """Import `<name>.py` from the same folder as the test file."""
    return load_file(Path(test_file).with_name(f"{name}.py"))


def _plain(message: dict[str, Any]) -> dict[str, Any]:
    """Copy a message into plain dicts, so later changes don't alter the record."""
    content = message["content"]
    if isinstance(content, str):
        blocks = [text(content)]
    else:
        blocks = [dict(b) if isinstance(b, dict) else b.model_dump() for b in content]
    return {"role": message["role"], "content": blocks}


def _check_history(messages: list[dict[str, Any]]) -> None:
    if not messages or messages[0]["role"] != "user":
        raise RejectedRequest("The first message must have the role 'user'.")
    for index, message in enumerate(messages):
        if not message["content"]:
            raise RejectedRequest(f"messages[{index}] has empty content.")
        called = _ids_of(messages[index - 1], "tool_use", "id") if index else []
        answered = _ids_of(message, "tool_result", "tool_use_id")
        if sorted(called) != sorted(answered):
            raise RejectedRequest(
                f"messages[{index}] must contain one tool_result for each tool call in the "
                f"message before it. Called: {called}. Answered: {answered}."
            )
        if answered and message["role"] != "user":
            raise RejectedRequest(
                f"messages[{index}] has tool results, so its role must be 'user'."
            )
    if _ids_of(messages[-1], "tool_use", "id"):
        raise RejectedRequest("The last message has tool calls without results.")


def _ids_of(message: dict[str, Any], block_type: str, key: str) -> list[str]:
    return [block[key] for block in message["content"] if block["type"] == block_type]
