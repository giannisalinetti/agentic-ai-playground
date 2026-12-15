"""Read and search the documents in corpus/. Search is plain keyword matching."""

import re
from dataclasses import dataclass

from playground.config import ROOT
from playground.runs import note_doc_read

CORPUS_DIR = ROOT / "corpus"


class DocumentNotFound(Exception):
    """No document has the requested id."""


@dataclass(frozen=True)
class SearchHit:
    doc_id: str
    title: str
    snippet: str


def list_docs() -> list[str]:
    return sorted(path.stem for path in CORPUS_DIR.glob("*.md"))


def read_doc(doc_id: str) -> str:
    # Checking against the list also stops ids such as "../README".
    if doc_id not in list_docs():
        raise DocumentNotFound(f"No document with id {doc_id!r}.")
    note_doc_read(doc_id)
    return _load(doc_id)


def doc_date(doc_id: str) -> str:
    """Return the date of a document, without counting it as read."""
    return _load(doc_id).split("\nDate: ")[1].splitlines()[0]


def search_docs(query: str, limit: int = 5) -> list[SearchHit]:
    """Return the documents that contain the most query words, best first."""
    terms = _words(query)
    scored = []
    for doc_id in list_docs():
        text = _load(doc_id)
        score = len(terms & _words(text))
        if score:
            lines = text.splitlines()
            best_line = max(lines[1:], key=lambda line: len(terms & _words(line)))
            hit = SearchHit(doc_id, lines[0].removeprefix("# "), best_line.strip())
            scored.append((score, hit))
    scored.sort(key=lambda pair: (-pair[0], pair[1].doc_id))
    return [hit for _, hit in scored[:limit]]


def _load(doc_id: str) -> str:
    return (CORPUS_DIR / f"{doc_id}.md").read_text(encoding="utf-8")


def _words(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if len(word) > 2}
