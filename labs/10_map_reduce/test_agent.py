"""Offline checks for lab 10. The scripted model reacts to the document it is given."""

import threading

import pytest

from playground.corpus import list_docs, read_doc
from playground.scripted_model import ScriptedModel
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")

QUESTION = "What depends on the harbour battery?"
DOCS = {doc_id: read_doc(doc_id).strip() for doc_id in list_docs()}


def docs_in(request):
    return [doc_id for doc_id, content in DOCS.items() if content in request.text]


def model_with(facts, broken=()):
    """Map calls return the facts listed for their document. Reduce calls return "Combined."."""

    def choose(request):
        if request.schema is None:
            return "Combined."
        (doc_id,) = docs_in(request)
        if doc_id in broken:
            return RuntimeError("overloaded")
        return agent.Extract(facts=facts.get(doc_id, []))

    return ScriptedModel(choose=choose)


def split(model):
    maps = [request for request in model.requests if request.schema]
    return maps, [request for request in model.requests if not request.schema]


def test_one_call_per_document_and_one_to_combine():
    model = model_with({"microgrid-overview": ["The ferry charges from it."]})
    assert agent.run(QUESTION, model) == agent.Result("Combined.", [])
    maps, reduces = split(model)
    assert sorted(docs_in(request)[0] for request in maps) == list_docs()
    assert all(QUESTION in request.text for request in maps)
    assert len(reduces) == 1


def test_combining_sees_facts_with_their_source_and_no_documents():
    model = model_with({"microgrid-overview": ["Fact M."], "outage-report-jan-2025": ["Fact O."]})
    agent.run(QUESTION, model)
    (request,) = split(model)[1]
    for part in (QUESTION, "Fact M.", "microgrid-overview", "Fact O.", "outage-report-jan-2025"):
        assert part in request.text
    assert docs_in(request) == []
    assert "museum-guide" not in request.text, "Documents without facts only add noise."


def test_facts_are_in_a_stable_order():
    facts = {doc_id: [f"Fact from {doc_id}."] for doc_id in list_docs()}
    model = model_with(facts)
    agent.run(QUESTION, model)
    (request,) = split(model)[1]
    positions = [request.text.index(f"Fact from {doc_id}.") for doc_id in list_docs()]
    assert positions == sorted(positions)


def test_one_failure_does_not_lose_the_rest():
    model = model_with({"microgrid-overview": ["Fact M."]}, broken={"museum-guide"})
    assert agent.run(QUESTION, model) == agent.Result("Combined.", ["museum-guide"])


def test_no_facts_means_no_second_call():
    model = model_with({})
    assert agent.run(QUESTION, model).answer == agent.NOT_FOUND
    assert split(model)[1] == []


def test_documents_are_read_in_parallel():
    together = threading.Barrier(2, timeout=5)
    waited = []

    def choose(request):
        return agent.Extract(facts=[]) if request.schema else "Combined."

    class SlowModel(ScriptedModel):
        def _generate(self, *args, **kwargs):
            if len(waited) < 2:
                waited.append(1)
                together.wait()
            return super()._generate(*args, **kwargs)

    try:
        result = agent.run(QUESTION, SlowModel(choose=choose))
    except threading.BrokenBarrierError:
        result = None
    if result is None or result.failed:
        pytest.fail("No two documents were processed at the same time.")
