# Lab 10: Map-reduce

**Question:** what does parallel work gain and lose?

**Needs:** lab 05, because the parallel results meet in a reducer.

## The idea

Instead of searching for the right documents, read all of them at once: one model
call per document takes out the useful facts, and a last call combines them. No
search can miss a document, and no call has to read much.

The price is a call per document for every question. Also, no single call sees two
documents side by side until the last one, which sees only the facts that were
kept.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement `run` in [agent.py](agent.py). LangGraph's `Send` starts a node once per
document. Handle a failed document without losing the others.

```bash
uv run pytest -x labs/10_map_reduce
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/10_map_reduce/agent.py "What on the island depends on the harbour battery?"
```

Score it with your eval set:

```bash
uv run python labs/03_evals/agent.py 10
```

Try these one at a time and log what happens:

1. **Score it.** Compare quality and tokens with labs 04 and 07. All documents
   count as read here, so what does `must_read` still tell you?
2. **Time it.** Limit the graph with `{"max_concurrency": 1}` in its config and
   compare the time. Do the tokens change?
3. **Lost context.** Ask "Which documents disagree with each other?". Look at
   the extracted facts and find where the answer gets lost.
4. **Scale.** Estimate the cost of one question over 10,000 documents. Where
   would you put a search step?
5. **Rate limits.** What will your code do when the provider rejects calls
   because there are too many at once?

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [LLM
  Map-Reduce](https://www.agentic-patterns.com/patterns/llm-map-reduce-pattern):
  the catalog entry.
- [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api): the
  section on Send.
- Book: chapter 2, "Architectures and Patterns: Planning, Reactivity, and
  Multi-Agent Systems".
