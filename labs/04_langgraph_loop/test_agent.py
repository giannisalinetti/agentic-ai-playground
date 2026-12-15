"""Offline checks for lab 04. They repeat the lab 01 checks on the graph version."""

import pytest
from langchain_core.messages import ToolMessage

from playground.scripted_model import ScriptedModel, call, calls
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")


def test_answers_without_tools():
    model = ScriptedModel("Hello!")
    result = agent.run_agent("Say hello", model)
    assert (result.answer, result.stop_reason) == ("Hello!", "done")
    assert set(model.requests[0].tools) == {"search_docs", "read_doc"}
    assert agent.SYSTEM in model.requests[0].text


def test_several_tool_calls_in_one_reply():
    first = call("read_doc", doc_id="museum-guide")
    second = call("read_doc", doc_id="walking-guide")
    model = ScriptedModel(calls(first, second), "Done.")
    assert agent.run_agent("Plan a visit", model).answer == "Done."
    results = [m for m in model.requests[1].messages if isinstance(m, ToolMessage)]
    contents = {m.tool_call_id: m.text for m in results}
    assert "lamp-room" in contents[first["id"]]
    assert "Tarrow Hill" in contents[second["id"]]


@pytest.mark.parametrize(
    "bad_call",
    [
        call("read_doc", doc_id="no-such-document"),
        call("read_doc"),
        call("no_such_tool", query="ferry"),
    ],
    ids=["unknown document", "missing argument", "unknown tool"],
)
def test_tool_errors_go_back_to_the_model(bad_call):
    model = ScriptedModel(calls(bad_call), "Sorry.")
    assert agent.run_agent("Read something", model).answer == "Sorry."
    tool_message = model.requests[1].messages[-1]
    assert tool_message.status == "error"
    assert tool_message.text


def test_long_runs_within_the_limit_finish():
    replies = [calls(call("search_docs", query="ferry")) for _ in range(19)]
    result = agent.run_agent("Dig deep", ScriptedModel(*replies, "Done."), max_steps=20)
    assert (result.answer, result.stop_reason) == ("Done.", "done")


def test_stops_at_max_steps():
    model = ScriptedModel(*[calls(call("search_docs", query="ferry")) for _ in range(5)])
    result = agent.run_agent("Never finish", model, max_steps=3)
    assert len(model.requests) == 3
    assert result.stop_reason == "max_steps"
    assert result.messages, "The history is lost, so nobody can see what went wrong."


def test_the_graph_has_a_loop():
    edges = {(e.source, e.target) for e in agent.build_graph(ScriptedModel()).get_graph().edges}
    assert any((target, source) in edges for source, target in edges)
