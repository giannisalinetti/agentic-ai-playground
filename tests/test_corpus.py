import pytest

from playground.corpus import DocumentNotFound, list_docs, read_doc, search_docs


def test_every_document_has_a_title_and_date():
    assert len(list_docs()) == 10
    for doc_id in list_docs():
        content = read_doc(doc_id)
        assert content.startswith("# ")
        assert "\nDate: " in content


def test_search_puts_the_best_match_first():
    assert search_docs("lighthouse museum opening")[0].doc_id == "museum-guide"


def test_search_without_matches_is_empty():
    assert search_docs("xylophone") == []


@pytest.mark.parametrize("doc_id", ["missing", "../README"])
def test_unknown_ids_are_rejected(doc_id):
    with pytest.raises(DocumentNotFound):
        read_doc(doc_id)
