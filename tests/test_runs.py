from langchain.agents import create_agent

from playground import corpus
from playground.models import _Meter
from playground.runs import record
from playground.scripted_model import ScriptedModel, call, calls
from playground.tools import DOC_TOOLS


def test_run_counts_calls_tokens_and_documents():
    model = ScriptedModel(
        calls(call("read_doc", doc_id="museum-guide"), call("read_doc", doc_id="nope")),
        "Done.",
        callbacks=[_Meter()],
    )

    def answer(question):
        graph = create_agent(model, DOC_TOOLS)
        return graph.invoke({"messages": [("user", question)]})["messages"][-1].text

    run = record(answer, "Hello")
    assert (run.answer, run.docs_read) == ("Done.", ["museum-guide"])
    assert (run.model_calls, run.input_tokens, run.output_tokens) == (2, 20, 20)


def test_searching_does_not_count_as_reading():
    run = record(lambda question: str(corpus.search_docs(question)), "ferry")
    assert run.docs_read == []
