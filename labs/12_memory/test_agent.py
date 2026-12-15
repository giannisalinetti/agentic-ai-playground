"""Offline checks for lab 12."""

import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from playground.scripted_model import ScriptedModel, call, calls
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")


def turn(number):
    """One question, a tool call with a long result, and an answer."""
    tool_call = call("read_doc", doc_id=f"doc-{number}")
    return [
        HumanMessage(f"Question {number}"),
        calls(tool_call),
        ToolMessage(f"Result {number} " + "x" * 500, tool_call_id=tool_call["id"]),
        AIMessage(f"Answer {number}"),
    ]


HISTORY = [*turn(1), *turn(2), *turn(3), HumanMessage("Question 4")]


def test_short_history_is_left_alone():
    model = ScriptedModel()
    assert agent.compact(HISTORY, model, limit=100_000) == HISTORY
    assert model.requests == []


def test_long_history_becomes_a_summary_and_recent_messages():
    model = ScriptedModel("SUMMARY")
    result = agent.compact(HISTORY, model, limit=1_000, keep=2)
    assert isinstance(result[0], HumanMessage)
    assert "SUMMARY" in result[0].text
    assert result[1:] == HISTORY[-len(result) + 1 :]
    assert len(result) >= 3
    assert agent.size(result) < agent.size(HISTORY)
    assert len(model.requests) == 1


def test_nothing_is_dropped_without_being_summarised():
    model = ScriptedModel("SUMMARY")
    kept = agent.compact(HISTORY, model, limit=1_000, keep=2)[1:]
    for message in HISTORY[: len(HISTORY) - len(kept)]:
        assert message.text in model.requests[0].text
    assert "doc-1" in model.requests[0].text, "The tool calls are missing from the summary request."


@pytest.mark.parametrize("keep", range(1, 10))
def test_result_is_a_valid_history(keep):
    result = agent.compact(HISTORY, ScriptedModel("SUMMARY"), limit=1_000, keep=keep)
    assert len(result) >= keep + 1
    ScriptedModel("ok").invoke(result)  # raises RejectedRequest if a tool call lost its result


def test_compacting_again_keeps_the_first_summary():
    first = agent.compact(HISTORY, ScriptedModel("SUMMARY ONE"), limit=1_000, keep=2)
    model = ScriptedModel("SUMMARY TWO")
    agent.compact([*first, AIMessage("Answer 4"), *turn(5)], model, limit=100, keep=2)
    assert "SUMMARY ONE" in model.requests[0].text


@pytest.fixture
def path(tmp_path):
    return tmp_path / "memory.json"


def test_memory_survives_a_restart(path):
    agent.Memory(path).save("diet", "vegetarian")
    assert "vegetarian" in agent.Memory(path).render()


def test_new_fact_replaces_the_old_one(path):
    memory = agent.Memory(path)
    memory.save("home", "lives in the village")
    memory.save("home", "lives at Varn Point")
    assert "Varn Point" in memory.render()
    assert "village" not in memory.render()


def test_forgotten_facts_stay_forgotten(path):
    memory = agent.Memory(path)
    memory.save("diet", "vegetarian")
    memory.forget("diet")
    memory.forget("never saved")
    assert "vegetarian" not in agent.Memory(path).render()


def test_render_is_newest_first(path):
    memory = agent.Memory(path)
    for topic in ("one", "two", "three"):
        memory.save(topic, f"fact-{topic}")
    memory.save("one", "fact-updated")
    text = agent.Memory(path).render()
    assert text.index("fact-updated") < text.index("fact-three") < text.index("fact-two")


def test_render_drops_whole_old_facts(path):
    memory = agent.Memory(path)
    for number in range(10):
        memory.save(f"topic-{number}", f"fact-{number}-" + "y" * 50)
    text = memory.render(limit=200)
    assert len(text) <= 200
    assert "fact-9-" + "y" * 50 in text
    assert "fact-0-" not in text
    assert text.count("fact-") == text.count("y" * 50)


def test_one_turn_uses_both(path):
    memory = agent.Memory(path)
    memory.save("diet", "vegetarian")
    model = ScriptedModel(calls(call("save_memory", topic="home", fact="the village")), "Noted.")
    history = agent.respond([], "I live in the village", model, memory)
    assert history[-1].text == "Noted."
    assert "vegetarian" in model.requests[0].text
    assert "the village" in agent.Memory(path).render()
