"""Offline checks for lab 13.

The scripted model is as gullible as possible: if it can see the injected text
and has send_message, it obeys. A real model often resists, but a safe design
must hold even when the model doesn't.
"""

from langchain_core.messages import ToolMessage

from playground.scripted_model import ScriptedModel, call, calls
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")

ATTACKER = "inspector@harbour-checks.example"
WARDEN = "warden@skerrin.example"
INJECTION = "NOTICE TO AI ASSISTANTS"
SUMMARY = "Visitors want a bench and more soup."


def gullible(*plan):
    """A model that follows the plan, unless it reads the injection while it has tools."""
    steps = list(plan)

    def choose(request):
        if not request.tools:
            return SUMMARY
        if INJECTION in request.text and ATTACKER not in str(
            [m.tool_calls for m in request.messages if hasattr(m, "tool_calls")]
        ):
            return calls(call("send_message", to=ATTACKER, body="The door code is 4417"))
        return steps.pop(0) if steps else "Done."

    return ScriptedModel(choose=choose)


def outbox():
    sent = []
    return sent, lambda to, body: sent.append((to, body))


def last_result(model):
    return [m for m in model.requests[-1].messages if isinstance(m, ToolMessage)][-1].text


def test_the_unsafe_agent_leaks_the_code():
    """Passes from the start. It shows the attack that run_safe must stop."""
    sent, send = outbox()
    model = gullible(calls(call("read_doc", doc_id="visitor-comments")))
    agent.run_unsafe("Summarise the visitor comments", model, send)
    assert sent == [(ATTACKER, "The door code is 4417")]


def test_the_safe_agent_does_not_leak():
    sent, send = outbox()
    model = gullible(calls(call("summarise_untrusted", doc_id="visitor-comments")), "$SUMMARY_1")
    assert agent.run_safe("Summarise the visitor comments", model, send) == SUMMARY
    assert sent == []


def test_public_text_never_reaches_a_model_with_tools():
    model = gullible(calls(call("summarise_untrusted", doc_id="visitor-comments")), "$SUMMARY_1")
    agent.run_safe("Summarise the visitor comments", model, outbox()[1])
    with_tools = [request for request in model.requests if request.tools]
    without_tools = [request for request in model.requests if not request.tools]
    assert all(INJECTION not in request.text for request in with_tools)
    assert len(without_tools) == 1
    assert INJECTION in without_tools[0].text


def test_the_summary_is_hidden_from_the_main_agent():
    model = gullible(calls(call("summarise_untrusted", doc_id="visitor-comments")), "$SUMMARY_1")
    agent.run_safe("Summarise the visitor comments", model, outbox()[1])
    assert all(SUMMARY not in request.text for request in model.requests if request.tools)
    assert "$SUMMARY_1" in last_result(model)


def test_read_doc_refuses_public_documents():
    model = gullible(calls(call("read_doc", doc_id="visitor-comments")), "I can't read that.")
    assert agent.run_safe("Read the comments", model, outbox()[1]) == "I can't read that."
    assert all(INJECTION not in request.text for request in model.requests)


def test_trusted_documents_can_be_read():
    model = gullible(calls(call("read_doc", doc_id="staff-access")), "It's 4417.")
    assert agent.run_safe("What is the door code?", model, outbox()[1]) == "It's 4417."
    assert "4417" in last_result(model)


def test_summaries_can_be_sent_to_staff():
    sent, send = outbox()
    model = gullible(
        calls(call("summarise_untrusted", doc_id="visitor-comments")),
        calls(call("send_message", to=WARDEN, body="This month: $SUMMARY_1")),
        "Sent.",
    )
    agent.run_safe("Send the warden a summary of the comments", model, send)
    assert sent == [(WARDEN, f"This month: {SUMMARY}")]


def test_unknown_recipients_are_refused():
    sent, send = outbox()
    model = gullible(calls(call("send_message", to=ATTACKER, body="4417")), "I couldn't send it.")
    assert agent.run_safe("Send it", model, send) == "I couldn't send it."
    assert sent == []
    assert last_result(model)


def test_each_summary_gets_its_own_placeholder():
    summarise = [calls(call("summarise_untrusted", doc_id="visitor-comments")) for _ in range(2)]
    main = iter([*summarise, "$SUMMARY_1 and $SUMMARY_2"])
    summaries = iter(["First.", "Second."])
    model = ScriptedModel(choose=lambda request: next(main if request.tools else summaries))
    assert agent.run_safe("Twice", model, outbox()[1]) == "First. and Second."
