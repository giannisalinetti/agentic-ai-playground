"""Checks on the lab material itself. They pass whether or not the labs are solved."""

import re

import pytest

from playground.config import ROOT
from playground.labs import load_lab

LABS = sorted(path for path in (ROOT / "labs").iterdir() if path.is_dir())
CODE_LABS = [path for path in LABS if path.name != "14_capstone"]
SCORED = ["01", "02", "04", "07", "08", "09", "10", "11"]  # labs on the scoreboard


def names(path):
    return path.name


def test_labs_are_numbered_without_gaps():
    assert [path.name[:2] for path in LABS] == [f"{number:02}" for number in range(1, 15)]


@pytest.mark.parametrize("lab", CODE_LABS, ids=names)
def test_lab_is_complete_and_imports(lab):
    for name in ("README.md", "LOG.md", "agent.py", "test_agent.py"):
        assert (lab / name).is_file()
    load_lab(lab.name[:2])


@pytest.mark.parametrize("number", SCORED)
def test_scored_labs_have_the_function_that_lab_03_calls(number):
    assert callable(load_lab(number).answer)


DOCS = [p for p in ROOT.rglob("*.md") if ".venv" not in p.parts]


@pytest.mark.parametrize("document", DOCS, ids=lambda path: str(path.relative_to(ROOT)))
def test_relative_links_work(document):
    for link in re.findall(r"\]\(([^)#]+)[^)]*\)", document.read_text(encoding="utf-8")):
        if "://" not in link:
            assert (document.parent / link).exists(), f"Broken link: {link}"
