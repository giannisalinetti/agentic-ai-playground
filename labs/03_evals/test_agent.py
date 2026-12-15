"""Offline checks for lab 03. They grade invented runs, so they need no API key."""

import pytest

from playground.corpus import list_docs
from playground.runs import Run
from playground.testing import ScriptedClient, load_sibling, reply, text, thinking

evals = load_sibling(__file__, "agent")
Case = evals.Case


def test_cases_refer_to_real_documents():
    for case in evals.load_cases():
        assert set(case.must_read) <= set(list_docs())


@pytest.mark.parametrize(
    ("answer", "phrase", "expected"),
    [
        ("It carries 72 passengers.", "72", True),
        ("It carries 720 passengers.", "72", False),
        ("It leaves at 5:45 pm.", "5:45", True),
        ("It leaves at 15:45.", "5:45", False),
        ("Every THREE MONTHS", "three months", True),
        ("**72**", "72", True),
        ("2+2", "2.2", False),
    ],
)
def test_contains(answer, phrase, expected):
    assert evals.contains(answer, phrase) is expected


def test_grade_accepts_any_spelling_in_a_group():
    case = Case("c", "q", must_include=[["17:45", "5:45"], ["Saturday"]], must_read=["a"])
    assert evals.grade(case, Run("On Saturday at 5:45 pm", docs_read=["a", "b"])) == []


def test_grade_names_each_problem():
    case = Case("c", "q", must_include=[["17:45"]], must_read=["timetable-2025"])
    problems = evals.grade(case, Run("At 19:15", docs_read=["timetable-2023"]))
    assert len(problems) == 2
    assert any("17:45" in problem for problem in problems)
    assert any("timetable-2025" in problem for problem in problems)


@pytest.mark.parametrize(("verdict", "expected"), [("PASS", True), ("FAIL", False)])
def test_judge_reads_the_verdict(verdict, expected):
    client = ScriptedClient(reply(thinking(), text(verdict)))
    assert evals.judge("the question", "the rubric", "the answer", client) is expected
    sent = str(client.requests[0])
    assert all(part in sent for part in ("the question", "the rubric", "the answer"))


def test_judge_does_not_guess():
    with pytest.raises(ValueError):
        evals.judge("q", "r", "a", ScriptedClient(reply(text("I can't decide."))))


def test_evaluate_repeats_every_case():
    cases = [Case("one", "1", must_include=[["yes"]]), Case("two", "2", must_include=[["no"]])]
    results = evals.evaluate(cases, lambda question: "yes", repeats=2)
    assert [result.case_id for result in results] == ["one", "one", "two", "two"]
    assert [not result.problems for result in results] == [True, True, False, False]
    assert results[0].run.answer == "yes"


def test_evaluate_uses_the_judge_only_for_rubrics():
    asked = []

    def judge(question, rubric, answer):
        asked.append((question, rubric, answer))
        return False

    cases = [Case("plain", "1"), Case("judged", "2", rubric="Says no")]
    plain, judged = evals.evaluate(cases, lambda question: "yes", repeats=1, judge=judge)
    assert asked == [("2", "Says no", "yes")]
    assert not plain.problems
    assert judged.problems


def test_one_crash_does_not_stop_the_rest():
    def answer(question):
        if question == "bad":
            raise RuntimeError("boom")
        return "fine"

    crashed, fine = evals.evaluate([Case("a", "bad"), Case("b", "good")], answer, repeats=1)
    assert crashed.run is None
    assert "boom" in crashed.problems[0]
    assert not fine.problems


def test_summarise():
    results = [
        evals.Result("a", [], Run(model_calls=2, input_tokens=100, output_tokens=10)),
        evals.Result("a", ["wrong"], Run(model_calls=4, input_tokens=300, output_tokens=30)),
        evals.Result("b", ["crashed"], None),
        evals.Result("b", [], Run(model_calls=3, input_tokens=200, output_tokens=20)),
    ]
    summary = evals.summarise(results)
    assert summary.pass_rate == 0.5
    assert summary.passes_by_case == {"a": "1/2", "b": "1/2"}
    assert (summary.model_calls, summary.input_tokens, summary.output_tokens) == (3, 200, 20)
