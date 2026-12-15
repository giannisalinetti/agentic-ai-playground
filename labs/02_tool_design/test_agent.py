"""Offline checks for lab 02. They call your tools directly, without a model."""

import inspect

import pytest

from playground.corpus import list_docs
from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")


def test_definitions_match_the_functions():
    assert {tool["name"] for tool in agent.TOOLS} == {"search_docs", "read_doc"}
    for tool in agent.TOOLS:
        assert tool["description"]
        schema = tool["input_schema"]
        parameters = inspect.signature(getattr(agent, tool["name"])).parameters
        assert set(schema["properties"]) <= set(parameters)
        for name, parameter in parameters.items():
            if parameter.default is inspect.Parameter.empty:
                assert name in schema["required"], f"{tool['name']}: {name} must be required."
        for name, definition in schema["properties"].items():
            assert definition.get("description"), f"{tool['name']}: describe {name}."


def test_search_results_show_the_date():
    results = agent.search_docs("ferry timetable")
    assert "timetable-2023" in results and "2023-04-01" in results
    assert "timetable-2025" in results and "2025-04-01" in results


def test_search_finds_other_word_forms():
    assert "ferry-fleet-spec" in agent.search_docs("ferries")
    assert "generator-maintenance" in agent.search_docs("generators")


def test_search_respects_the_limit():
    results = agent.search_docs("ferry", limit=2)
    assert sum(doc_id in results for doc_id in list_docs()) == 2


def test_empty_search_says_what_to_try_next():
    results = agent.search_docs("xylophone")
    assert any(doc_id in results for doc_id in list_docs())


def test_wrong_id_suggests_the_right_one():
    with pytest.raises(agent.ToolError) as error:
        agent.read_doc("ferry-timetable")
    assert "timetable-2025" in str(error.value)


def test_run_tool_returns_results():
    content, failed = agent.run_tool("read_doc", {"doc_id": "museum-guide"})
    assert "Varn Point" in content
    assert failed is False


@pytest.mark.parametrize(
    ("name", "arguments", "hint"),
    [
        ("read_doc", {"doc_id": "ferry-timetable"}, "timetable-2025"),
        ("read_doc", {}, "doc_id"),
        ("read_doc", {"id": "museum-guide"}, "doc_id"),
        ("search_docs", {"query": "ferry", "limit": "many"}, ""),
        ("open_doc", {"doc_id": "museum-guide"}, "read_doc"),
    ],
    ids=["unknown document", "missing argument", "wrong argument", "wrong type", "unknown tool"],
)
def test_run_tool_explains_failures(name, arguments, hint):
    content, failed = agent.run_tool(name, arguments)
    assert failed is True
    assert content and hint in content
