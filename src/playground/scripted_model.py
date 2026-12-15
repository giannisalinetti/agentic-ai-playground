"""A scripted stand-in for a LangChain chat model, so checks from lab 04 on run offline.

Give it a list of replies, or a function that picks a reply for each request. A
reply is text, a Pydantic object (for structured output), the result of
`calls(...)`, or an exception to raise.
"""

import threading
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from itertools import count
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, SystemMessage, ToolCall, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.runnables import Runnable, RunnableLambda
from langchain_core.utils.function_calling import convert_to_openai_tool
from pydantic import BaseModel

from playground.testing import RejectedRequest

_ids = count(1)

Reply = str | BaseModel | AIMessage | Exception


@dataclass
class ModelRequest:
    messages: list[BaseMessage]
    tools: list[str]
    schema: str | None  # name of the requested structured output, if any

    @property
    def text(self) -> str:
        """Everything the model can read in this request."""
        return "\n".join(message.text for message in self.messages)


@dataclass
class _Script:
    replies: list[Reply]
    choose: Callable[[ModelRequest], Reply] | None
    requests: list[ModelRequest] = field(default_factory=list)
    lock: Any = field(default_factory=threading.Lock)


def call(name: str, **arguments: Any) -> ToolCall:
    return ToolCall(name=name, args=arguments, id=f"call_{next(_ids)}", type="tool_call")


def calls(*tool_calls: ToolCall, text: str = "") -> AIMessage:
    """A reply that asks for tools."""
    return AIMessage(content=text, tool_calls=list(tool_calls))


class ScriptedModel(BaseChatModel):
    script: Any
    tool_names: tuple[str, ...] = ()
    schema_name: str | None = None

    def __init__(
        self, *replies: Reply, choose: Callable[[ModelRequest], Reply] | None = None, **fields: Any
    ) -> None:
        fields.setdefault("script", _Script(list(replies), choose))
        super().__init__(**fields)

    @property
    def requests(self) -> list[ModelRequest]:
        return self.script.requests

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> "ScriptedModel":
        names = tuple(convert_to_openai_tool(tool)["function"]["name"] for tool in tools)
        return self.model_copy(update={"tool_names": names})

    def with_structured_output(self, schema: type[BaseModel], **kwargs: Any) -> Runnable:
        model = self.model_copy(update={"schema_name": schema.__name__})
        return model | RunnableLambda(lambda reply: schema.model_validate_json(reply.text))

    def _generate(
        self, messages: list[BaseMessage], stop: Any = None, run_manager: Any = None, **kwargs: Any
    ) -> ChatResult:
        _check_history(messages)
        request = ModelRequest(list(messages), list(self.tool_names), self.schema_name)
        with self.script.lock:
            self.script.requests.append(request)
            if self.script.choose:
                reply = self.script.choose(request)
            elif self.script.replies:
                reply = self.script.replies.pop(0)
            else:
                raise AssertionError(
                    f"The agent made model call number {len(self.requests)}, "
                    "but it should have stopped before that."
                )
        return ChatResult(generations=[ChatGeneration(message=_to_message(reply))])


def _to_message(reply: Reply) -> AIMessage:
    if isinstance(reply, Exception):
        raise reply
    if isinstance(reply, BaseModel) and not isinstance(reply, BaseMessage):
        reply = reply.model_dump_json()
    message = AIMessage(content=reply) if isinstance(reply, str) else reply.model_copy()
    message.usage_metadata = {"input_tokens": 10, "output_tokens": 10, "total_tokens": 20}
    return message


def _check_history(messages: list[BaseMessage]) -> None:
    """Reject histories that the Anthropic API or its LangChain client would reject."""
    rest = list(messages)
    while rest and isinstance(rest[0], SystemMessage):
        rest.pop(0)
    if not rest:
        raise RejectedRequest("The request needs at least one message besides the system prompt.")
    if any(isinstance(message, SystemMessage) for message in rest):
        raise RejectedRequest("System messages must come before all other messages.")
    waiting: set[str] = set()
    for message in rest:
        if isinstance(message, ToolMessage):
            if message.tool_call_id not in waiting:
                raise RejectedRequest("A tool result has no matching tool call just before it.")
            waiting.remove(message.tool_call_id)
            continue
        if waiting:
            raise RejectedRequest("A tool call has no tool result right after it.")
        if isinstance(message, AIMessage):
            waiting = {tool_call["id"] for tool_call in message.tool_calls}
    if waiting:
        raise RejectedRequest("A tool call has no tool result right after it.")
    if isinstance(rest[-1], AIMessage):
        raise RejectedRequest("The last message must not be from the assistant.")
