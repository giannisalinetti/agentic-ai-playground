"""Offline checks for lab 05. There is no model in this lab."""

from copy import deepcopy

from playground.testing import load_sibling

agent = load_sibling(__file__, "agent")

A = {"spec": {"ferry"}, "audit": {"ferry"}}
B = {"spec": {"battery"}, "report": {"battery"}}
C = {"report": {"generator"}}


def test_merge_keeps_every_keyword():
    merged = agent.merge_findings(A, B)
    assert merged == {"spec": {"ferry", "battery"}, "audit": {"ferry"}, "report": {"battery"}}


def test_merge_does_not_depend_on_order():
    merge = agent.merge_findings
    assert merge(A, B) == merge(B, A)
    assert merge(merge(A, B), C) == merge(A, merge(B, C))


def test_merging_twice_changes_nothing():
    merged = agent.merge_findings(A, B)
    assert agent.merge_findings(merged, B) == merged


def test_merge_leaves_its_inputs_alone():
    left, right = deepcopy(A), deepcopy(B)
    merged = agent.merge_findings(left, right)
    merged["audit"].add("changed")
    assert (left, right) == (A, B)


def test_parallel_searches_are_all_kept():
    final = agent.build_graph(["ferry", "battery", "generator"]).invoke({})
    assert final["searches"] == 3
    assert final["findings"]["outage-report-jan-2025"] == {"battery", "generator"}


def test_ranking_puts_documents_with_more_keywords_first():
    final = agent.build_graph(["ferry", "battery", "generator"]).invoke({})
    ranking, findings = final["ranking"], final["findings"]
    assert findings["microgrid-overview"] == {"ferry", "battery", "generator"}
    assert ranking[0] == "microgrid-overview"
    assert ranking == sorted(findings, key=lambda doc_id: (-len(findings[doc_id]), doc_id))


def test_works_with_one_keyword_or_no_matches():
    assert agent.build_graph(["museum"]).invoke({})["searches"] == 1
    assert agent.build_graph(["xylophone"]).invoke({})["ranking"] == []


def test_runs_do_not_share_state():
    graph = agent.build_graph(["ferry", "battery"])
    assert graph.invoke({}) == graph.invoke({})
