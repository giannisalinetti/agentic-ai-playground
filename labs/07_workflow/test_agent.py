"""Offline checks for lab 07."""

from playground.runs import record
from playground.scripted_model import ScriptedModel
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")

QUESTION = "When does the lighthouse museum open?"


def run(model, question=QUESTION):
    """Return the Run, which lists the documents that were read."""
    return record(lambda text: agent.run(text, model), question)


def test_answers_in_two_model_calls():
    route = agent.Route(in_scope=True, keywords=["lighthouse", "museum"])
    model = ScriptedModel(route, "It opens at 10:00.")
    assert run(model).answer == "It opens at 10:00."
    classify, respond = model.requests
    assert classify.schema == "Route"
    assert QUESTION in classify.text
    assert QUESTION in respond.text
    assert "Open Tuesday to Sunday" in respond.text, "The documents never reached the model."
    assert respond.tools == []


def test_reads_at_most_three_documents():
    route = agent.Route(in_scope=True, keywords=["skerrin", "ferry", "harbour"])
    docs_read = run(ScriptedModel(route, "Done.")).docs_read
    assert 1 <= len(docs_read) <= agent.MAX_DOCS


def test_out_of_scope_costs_one_call():
    model = ScriptedModel(agent.Route(in_scope=False, keywords=[]))
    result = run(model, "Write a poem about Paris")
    assert result.answer == agent.OUT_OF_SCOPE
    assert result.docs_read == []


def test_no_matches_is_not_sent_to_the_model():
    model = ScriptedModel(agent.Route(in_scope=True, keywords=["xylophone"]))
    assert run(model, "Who plays the xylophone?").answer == agent.NOT_FOUND
