"""Offline checks for lab 08."""

from playground.scripted_model import ScriptedModel
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")
Plan, Decision = agent.Plan, agent.Decision

QUESTION = "Can I catch the last ferry after the museum closes?"


def kinds(model):
    """What each request was for: Plan, Decision, or None for a step."""
    return [request.schema for request in model.requests]


def test_plans_then_executes_then_answers():
    model = ScriptedModel(
        Plan(steps=["Find closing time"]), "It closes at 17:00.", Decision(answer="No.")
    )
    assert agent.run(QUESTION, model) == "No."
    assert kinds(model) == ["Plan", None, "Decision"]
    plan, step, decision = model.requests
    assert QUESTION in plan.text
    assert "Find closing time" in step.text
    assert QUESTION in decision.text
    assert "It closes at 17:00." in decision.text


def test_later_steps_see_earlier_findings():
    model = ScriptedModel(
        Plan(steps=["Find closing time", "Find walking time"]),
        "It closes at 17:00.",
        Decision(steps=["Find walking time"]),
        "It takes 40 minutes.",
        Decision(answer="No."),
    )
    assert agent.run(QUESTION, model) == "No."
    assert "It closes at 17:00." in model.requests[3].text
    assert "It takes 40 minutes." in model.requests[4].text


def test_decision_sees_the_remaining_steps():
    model = ScriptedModel(
        Plan(steps=["First task", "Second task"]), "Fact.", Decision(answer="Done.")
    )
    agent.run(QUESTION, model)
    assert "Second task" in model.requests[2].text


def test_a_new_plan_replaces_the_old_one():
    model = ScriptedModel(
        Plan(steps=["Find timetable", "Old second step"]),
        "The 2023 timetable was replaced.",
        Decision(steps=["Read the 2025 timetable"]),
        "Last ferry at 17:45.",
        Decision(answer="17:45"),
    )
    assert agent.run(QUESTION, model) == "17:45"
    assert "Read the 2025 timetable" in model.requests[3].text
    assert "Old second step" not in model.requests[3].text


def test_stops_at_max_steps_and_keeps_the_findings():
    replies = [Plan(steps=["Step"])]
    for number in range(10):
        replies += [f"Fact {number}.", Decision(steps=["Another step"])]
    model = ScriptedModel(*replies)
    result = agent.run(QUESTION, model, max_steps=2)
    assert kinds(model).count(None) == 2
    assert result.startswith(agent.UNFINISHED)
    assert "Fact 0." in result and "Fact 1." in result


def test_long_plans_can_finish():
    replies = [Plan(steps=["Step"])]
    for number in range(14):
        replies += [f"Fact {number}.", Decision(steps=["Another step"])]
    replies += ["Last fact.", Decision(answer="Done.")]
    assert agent.run(QUESTION, ScriptedModel(*replies), max_steps=15) == "Done."


def test_no_answer_and_no_steps_ends_the_run():
    model = ScriptedModel(Plan(steps=["Step"]), "Fact.", Decision())
    assert agent.run(QUESTION, model).startswith(agent.UNFINISHED)


def test_empty_plan_ends_the_run():
    assert agent.run(QUESTION, ScriptedModel(Plan(steps=[]))).startswith(agent.UNFINISHED)
