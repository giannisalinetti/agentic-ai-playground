"""Offline checks for lab 06. A scripted person approves or rejects each message."""

from langchain_core.messages import ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from playground.scripted_model import ScriptedModel, call, calls
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")

CONFIG = {"configurable": {"thread_id": "test"}}
TO_COUNCIL = {"to": "council", "body": "The filter was replaced."}
TO_MUSEUM = {"to": "museum", "body": "The ferry is late."}


class Desk:
    """Holds one graph, the messages it sent, and the questions it asked."""

    def __init__(self, *replies):
        self.model = ScriptedModel(*replies)
        self.saver = InMemorySaver()
        self.sent = []
        self.asked = []
        self.restart()

    def restart(self):
        """Rebuild the graph, as if the process had stopped. Only the checkpoints remain."""
        self.graph = agent.build_graph(
            self.model, self.saver, lambda to, body: self.sent.append((to, body))
        )

    def start(self, request="Tell them"):
        self.graph.invoke({"messages": [("user", request)]}, CONFIG)

    def waiting(self):
        return [item.value for item in self.graph.get_state(CONFIG).interrupts]

    def finish(self, approve):
        """Answer every question with approve(to), and return the last message."""
        while items := self.graph.get_state(CONFIG).interrupts:
            decisions = {}
            for item in items:
                self.asked.append(item.value["to"])
                approved = approve(item.value["to"])
                decisions[item.id] = {"approved": approved, "reason": "" if approved else "Rude."}
            self.graph.invoke(Command(resume=decisions), CONFIG)
        return self.graph.get_state(CONFIG).values["messages"][-1].text


def test_reading_needs_no_approval():
    desk = Desk(calls(call("read_doc", doc_id="museum-guide")), "It opens at 10.")
    desk.start()
    assert desk.finish(approve=lambda to: False) == "It opens at 10."
    assert desk.asked == []


def test_pauses_before_sending():
    desk = Desk(calls(call("send_message", **TO_COUNCIL)), "Done.")
    desk.start()
    assert desk.waiting() == [TO_COUNCIL]
    assert desk.sent == []


def test_approved_message_is_sent_once():
    desk = Desk(calls(call("send_message", **TO_COUNCIL)), "Done.")
    desk.start()
    assert desk.finish(approve=lambda to: True) == "Done."
    assert desk.sent == [("council", "The filter was replaced.")]


def test_rejected_message_is_not_sent_and_the_model_hears_why():
    desk = Desk(calls(call("send_message", **TO_COUNCIL)), "I didn't send it.")
    desk.start()
    desk.finish(approve=lambda to: False)
    assert desk.sent == []
    assert "Rude." in desk.model.requests[1].messages[-1].text


def test_two_messages_get_separate_decisions():
    both = calls(call("send_message", **TO_COUNCIL), call("send_message", **TO_MUSEUM))
    desk = Desk(both, "Done.")
    desk.start()
    desk.finish(approve=lambda to: to == "council")
    assert sorted(desk.asked) == ["council", "museum"]
    assert desk.sent == [("council", "The filter was replaced.")]


def test_two_approved_messages_are_each_sent_once():
    both = calls(call("send_message", **TO_COUNCIL), call("send_message", **TO_MUSEUM))
    desk = Desk(both, "Done.")
    desk.start()
    desk.finish(approve=lambda to: True)
    assert sorted(to for to, _ in desk.sent) == ["council", "museum"]


def test_reading_and_sending_in_one_reply():
    both = calls(call("read_doc", doc_id="museum-guide"), call("send_message", **TO_COUNCIL))
    desk = Desk(both, "Done.")
    desk.start()
    desk.finish(approve=lambda to: True)
    results = [m for m in desk.model.requests[1].messages if isinstance(m, ToolMessage)]
    assert len(results) == 2
    assert any("Varn Point" in m.text for m in results)


def test_survives_a_restart():
    desk = Desk(calls(call("send_message", **TO_COUNCIL)), "Done.")
    desk.start()
    desk.restart()
    assert desk.waiting() == [TO_COUNCIL]
    assert desk.finish(approve=lambda to: True) == "Done."
    assert len(desk.sent) == 1
    assert len(desk.model.requests) == 2, "The restart repeated a model call."
