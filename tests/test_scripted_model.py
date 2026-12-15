import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from pydantic import BaseModel

from playground.models import structured
from playground.scripted_model import ScriptedModel, call, calls
from playground.testing import RejectedRequest

HELLO = HumanMessage("Hello")


class Colour(BaseModel):
    name: str


def test_structured_reply_is_parsed():
    model = ScriptedModel(Colour(name="red"))
    assert structured(model, Colour).invoke([HELLO]) == Colour(name="red")
    assert model.requests[0].schema == "Colour"


def test_choose_sees_the_request():
    model = ScriptedModel(choose=lambda request: request.text.upper())
    assert model.invoke([HELLO]).text == "HELLO"


@pytest.mark.parametrize(
    "history",
    [
        [HELLO, calls(call("x"))],
        [HELLO, calls(call("x")), HELLO],
        [HELLO, ToolMessage("x", tool_call_id="1")],
        [HELLO, SystemMessage("Late")],
        [HELLO, AIMessage("Hi")],
        [SystemMessage("Alone")],
    ],
)
def test_invalid_histories_are_rejected(history):
    with pytest.raises(RejectedRequest):
        ScriptedModel("x").invoke(history)
