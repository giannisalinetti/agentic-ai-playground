"""Offline checks for lab 11. One scripted model plays the supervisor and the researchers."""

from langchain_core.messages import ToolMessage

from playground.scripted_model import ScriptedModel, call, calls
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")

QUESTION = "Can I catch the last ferry after the museum closes?"
MUSEUM = "Find the museum's closing time"
FERRY = "Find the last ferry on a Saturday"


def is_supervisor(request):
    return "research" in request.tools


def team(supervisor, researcher):
    """Both roles are functions from a request to a reply."""
    return ScriptedModel(choose=lambda r: supervisor(r) if is_supervisor(r) else researcher(r))


def split(model):
    supervisor = [request for request in model.requests if is_supervisor(request)]
    return supervisor, [request for request in model.requests if not is_supervisor(request)]


def tool_results(request):
    return [message.text for message in request.messages if isinstance(message, ToolMessage)]


def delegate_once(*tasks):
    def supervisor(request):
        if tool_results(request):
            return "Final answer."
        return calls(*[call("research", task=task) for task in tasks])

    return supervisor


def read_then_report(request):
    if tool_results(request):
        return "It closes at 17:00."
    return calls(call("read_doc", doc_id="museum-guide"))


def test_supervisor_gets_the_report_and_not_the_document():
    model = team(delegate_once(MUSEUM), read_then_report)
    assert agent.run(QUESTION, model) == "Final answer."
    supervisor, _ = split(model)
    assert supervisor[0].tools == ["research"]
    assert "It closes at 17:00." in tool_results(supervisor[1])[0]
    assert "lamp-room" not in supervisor[1].text, "The whole document reached the supervisor."


def test_researcher_knows_only_its_task():
    model = team(delegate_once(MUSEUM, FERRY), lambda request: "Report.")
    agent.run(QUESTION, model)
    _, researchers = split(model)
    assert len(researchers) == 2
    for request in researchers:
        assert (MUSEUM in request.text) != (FERRY in request.text)
        assert QUESTION not in request.text


def test_researchers_cannot_delegate():
    model = team(delegate_once(MUSEUM), read_then_report)
    agent.run(QUESTION, model)
    for request in split(model)[1]:
        assert set(request.tools) == {"search_docs", "read_doc"}


def test_failed_research_is_reported_to_the_supervisor():
    def researcher(request):
        return RuntimeError("overloaded") if FERRY in request.text else "Report."

    model = team(delegate_once(MUSEUM, FERRY), researcher)
    assert agent.run(QUESTION, model) == "Final answer."
    results = tool_results(split(model)[0][1])
    assert len(results) == 2
    assert any("Report." in text for text in results)


def test_delegations_are_limited():
    def supervisor(request):
        if len(tool_results(request)) >= 5:
            return "Final answer."
        return calls(call("research", task=MUSEUM))

    model = team(supervisor, lambda request: "Report.")
    assert agent.run(QUESTION, model, max_delegations=2) == "Final answer."
    supervisor_requests, researchers = split(model)
    assert len(researchers) == 2
    assert tool_results(supervisor_requests[-1])[-1] not in ("", "Report.")


def test_each_run_has_its_own_limit():
    for _ in range(2):
        model = team(delegate_once(MUSEUM), lambda request: "Report.")
        agent.run(QUESTION, model, max_delegations=1)
        assert len(split(model)[1]) == 1
