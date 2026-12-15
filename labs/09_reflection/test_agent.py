"""Offline checks for lab 09."""

from playground.scripted_model import ScriptedModel, call, calls
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")
Critique = agent.Critique

QUESTION = "How many passengers can the ferry carry?"
READ = calls(call("read_doc", doc_id="ferry-safety-audit"))
EVIDENCE = "certified to carry 72 passengers"  # a line from that document


def test_good_draft_is_returned_unchanged():
    model = ScriptedModel(READ, "72 passengers.", Critique(problems=[]))
    assert agent.run(QUESTION, model) == "72 passengers."
    assert [request.schema for request in model.requests] == [None, None, "Critique"]


def test_critic_sees_question_answer_and_evidence():
    model = ScriptedModel(READ, "84 passengers.", Critique(problems=[]))
    agent.run(QUESTION, model)
    critic = model.requests[2]
    assert QUESTION in critic.text
    assert "84 passengers." in critic.text
    assert EVIDENCE in critic.text, "Without the evidence the critic can only judge the style."


def test_revision_sees_the_problems():
    model = ScriptedModel(
        READ,
        "84 passengers.",
        Critique(problems=["The audit says 72."]),
        "72 passengers.",
        Critique(problems=[]),
    )
    assert agent.run(QUESTION, model) == "72 passengers."
    revision = model.requests[3]
    assert revision.tools == []
    for part in (QUESTION, "84 passengers.", "The audit says 72.", EVIDENCE):
        assert part in revision.text


def test_second_critique_judges_the_revision():
    model = ScriptedModel(
        READ, "Draft one.", Critique(problems=["Vague."]), "Draft two.", Critique(problems=[])
    )
    agent.run(QUESTION, model)
    assert "Draft two." in model.requests[4].text
    assert "Draft one." not in model.requests[4].text


def test_stops_after_max_rounds():
    critic = Critique(problems=["Still wrong."])
    model = ScriptedModel("Draft.", critic, "Second.", critic, "Third.")
    assert agent.run(QUESTION, model, max_rounds=2) == "Third."


def test_zero_rounds_is_only_the_draft():
    assert agent.run(QUESTION, ScriptedModel("Draft."), max_rounds=0) == "Draft."
