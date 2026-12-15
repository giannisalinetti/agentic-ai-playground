"""Offline checks for lab 01. They use a scripted model, so they need no API key."""

import pytest

from playground.testing import ScriptedClient, load_sibling, reply, text, thinking, tool_use

agent = load_sibling(__file__, "agent")


def results_in(request):
    """The tool results in the last message of a request."""
    return [b for b in request.messages[-1]["content"] if b["type"] == "tool_result"]


def test_answers_without_tools():
    client = ScriptedClient(reply(text("Hello!")))
    result = agent.run_agent("Say hello", client)
    assert (result.answer, result.stop_reason, result.steps) == ("Hello!", "end_turn", 1)
    assert client.requests[0].options.get("tools"), "The model was not told about the tools."


def test_tool_result_goes_back_to_the_model():
    call = tool_use("read_doc", doc_id="museum-guide")
    client = ScriptedClient(reply(text("Let me look."), call), reply(text("It opens at 10.")))
    result = agent.run_agent("When does the museum open?", client)
    assert (result.answer, result.steps) == ("It opens at 10.", 2)
    (tool_result,) = results_in(client.requests[1])
    assert tool_result["tool_use_id"] == call["id"]
    assert "Varn Point" in str(tool_result["content"])


def test_search_returns_ids_the_model_can_read():
    call = tool_use("search_docs", query="lighthouse museum")
    client = ScriptedClient(reply(call), reply(text("Found it.")))
    agent.run_agent("Find the museum guide", client)
    (tool_result,) = results_in(client.requests[1])
    assert "museum-guide" in str(tool_result["content"])


def test_several_tool_calls_in_one_reply():
    calls = [
        tool_use("read_doc", doc_id="museum-guide"),
        tool_use("read_doc", doc_id="walking-guide"),
    ]
    client = ScriptedClient(reply(*calls), reply(text("Done.")))
    assert agent.run_agent("Plan a visit", client).steps == 2
    contents = {r["tool_use_id"]: str(r["content"]) for r in results_in(client.requests[1])}
    assert "lamp-room" in contents[calls[0]["id"]]
    assert "Tarrow Hill" in contents[calls[1]["id"]]


@pytest.mark.parametrize(
    "call",
    [
        tool_use("read_doc", doc_id="no-such-document"),
        tool_use("read_doc"),
        tool_use("no_such_tool", query="ferry"),
    ],
    ids=["unknown document", "missing argument", "unknown tool"],
)
def test_tool_errors_go_back_to_the_model(call):
    client = ScriptedClient(reply(call), reply(text("Sorry.")))
    result = agent.run_agent("Read something", client)
    (tool_result,) = results_in(client.requests[1])
    assert tool_result.get("is_error") is True
    assert tool_result["content"], "The error has no message for the model to act on."
    assert result.answer == "Sorry."


def test_model_replies_are_kept_whole():
    first = reply(thinking("abc"), text("Checking."), tool_use("search_docs", query="ferry"))
    client = ScriptedClient(first, reply(thinking("def"), text("Done.")))
    result = agent.run_agent("Tell me about the ferry", client)
    sent_back = client.requests[1].messages[1]
    assert sent_back["role"] == "assistant"
    assert [b["type"] for b in sent_back["content"]] == ["thinking", "text", "tool_use"]
    assert result.answer == "Done."
    assert [m["role"] for m in result.messages] == ["user", "assistant", "user", "assistant"]


def test_stops_at_max_steps():
    replies = [reply(tool_use("search_docs", query="ferry")) for _ in range(5)]
    client = ScriptedClient(*replies)
    result = agent.run_agent("Never finish", client, max_steps=3)
    assert len(client.requests) == 3
    assert (result.stop_reason, result.steps) == ("max_steps", 3)


def test_cut_off_answer_is_reported():
    client = ScriptedClient(reply(text("The ferry leaves at"), stop_reason="max_tokens"))
    result = agent.run_agent("When does the ferry leave?", client)
    assert (result.stop_reason, result.steps) == ("max_tokens", 1)


def test_tools_can_be_swapped():
    tools = [{"name": "ping", "description": "Ping.", "input_schema": {"type": "object"}}]
    client = ScriptedClient(reply(tool_use("ping")), reply(text("Done.")))
    agent.run_agent("Ping", client, tools=tools, run_tool=lambda name, arguments: ("pong", False))
    assert client.requests[0].options["tools"] == tools
    (tool_result,) = results_in(client.requests[1])
    assert "pong" in str(tool_result["content"])
