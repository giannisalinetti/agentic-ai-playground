"""Print a message history so you can see what the agent did."""

from typing import Any


def print_trace(messages: list[dict[str, Any]], width: int = 300) -> None:
    for message in messages:
        content = message["content"]
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
        for block in blocks:
            data = block if isinstance(block, dict) else block.model_dump()
            text = f"[{message['role']}] {_describe(data)}"
            print(text if len(text) <= width else text[:width] + " ...")


def _describe(block: dict[str, Any]) -> str:
    match block["type"]:
        case "text":
            return block["text"]
        case "tool_use":
            return f"calls {block['name']}({block['input']})"
        case "tool_result":
            label = "tool error" if block.get("is_error") else "tool result"
            return f"{label}: {block.get('content')}"
        case other:
            return f"({other} block)"
