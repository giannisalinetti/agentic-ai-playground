import pytest

from playground.testing import RejectedRequest, ScriptedClient, reply, text, tool_use

QUESTION = {"role": "user", "content": "Hello"}


def send(client, *messages):
    return client.messages.create(model="m", max_tokens=10, messages=list(messages))


def test_replies_come_back_in_order():
    client = ScriptedClient(reply(text("one")), reply(text("two")))
    assert [send(client, QUESTION).content[0].text for _ in range(2)] == ["one", "two"]


def test_unanswered_tool_call_is_rejected():
    call = tool_use("search_docs", query="ferry")
    history = [QUESTION, {"role": "assistant", "content": [call]}]
    with pytest.raises(RejectedRequest):
        send(ScriptedClient(reply(text("x"))), *history)
    with pytest.raises(RejectedRequest):
        send(ScriptedClient(reply(text("x"))), *history, QUESTION)


def test_answered_tool_call_is_accepted():
    call = tool_use("search_docs", query="ferry")
    result = {"type": "tool_result", "tool_use_id": call["id"], "content": "found"}
    client = ScriptedClient(reply(text("done")))
    send(
        client,
        QUESTION,
        {"role": "assistant", "content": [call]},
        {"role": "user", "content": [result]},
    )
    assert len(client.requests) == 1
