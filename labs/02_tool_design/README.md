# Lab 02: Tool design and errors

**Question:** why do agents misuse tools?

**Needs:** your lab 01 loop, for the experiments only.

## The idea

To the model, a tool is a name, a description, a schema and whatever text comes
back. It can't read your code. When an agent picks the wrong tool, gives up too
early or repeats a failing call, the cause is often that text.

In lab 01 the tools were given. Now you design them, so that every result, and
above all every failure, tells the model what it can do next.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

In [agent.py](agent.py), write the two definitions in `TOOLS`, the two functions
behind them, and `run_tool`. The checks ask for behaviour, not wording:

- search results show each document's date
- searching "ferries" also finds "ferry"
- an empty search, a wrong id and a wrong argument each say what to try next

```bash
uv run pytest -x labs/02_tool_design
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/02_tool_design/agent.py "How many passengers can the ferry carry?"
```

Try these one at a time and log what happens:

1. **Before and after.** Ask the questions from lab 01's experiments 2 and 4
   with both labs. Compare the answers, model calls and tokens.
2. **Bad names.** Rename the tools to `tool_a` and `tool_b`, and leave the
   descriptions empty. How far does the model get?
3. **Misleading description.** Say that `read_doc` is slow and expensive. Does
   the model read less? Are its answers worse?
4. **Overlapping tools.** Add a third tool, `find_document`, that does almost
   the same as `search_docs`. Which one does the model choose, and is it
   consistent?
5. **Too much output.** Return the full text of every match from `search_docs`.
   Compare the tokens and the answers.

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Writing effective tools for
  agents](https://www.anthropic.com/research/writing-tools-for-agents): the main
  source for this lab.
- [LLM-Friendly API
  Design](https://www.agentic-patterns.com/patterns/llm-friendly-api-design):
  the catalog's version of the pattern.
