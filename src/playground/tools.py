"""The two document tools as LangChain tools, for labs from 04 on.

They are plain on purpose, so every pattern is compared with the same tools.
Swapping in your own from lab 02 is a good extra experiment.
"""

from langchain_core.tools import ToolException, tool

from playground import corpus


@tool
def search_docs(query: str) -> str:
    """Search the island documents by keyword. Returns matching document ids."""
    hits = corpus.search_docs(query)
    return "\n".join(f"{h.doc_id}: {h.title}. {h.snippet}" for h in hits) or "No matches."


@tool
def read_doc(doc_id: str) -> str:
    """Read one document in full. Get the id from search_docs."""
    try:
        return corpus.read_doc(doc_id)
    except corpus.DocumentNotFound as error:
        raise ToolException(str(error)) from error


# A failed read becomes a ToolMessage with status "error" instead of an exception.
read_doc.handle_tool_error = True

DOC_TOOLS = [search_docs, read_doc]
