# Lab 04: Lab 01 as a graph

**Question:** what did the framework give me, and what did it hide?

**Needs:** nothing. Having done lab 01 makes the comparison meaningful.

## The idea

LangGraph describes an agent as a graph. Nodes are functions that read a shared
state and return changes to it. Edges decide which node runs next. A loop is an
edge that points backwards.

The behaviour is the same as in lab 01. What changes is that the steps are now
visible to the framework, so it can save, stream, pause and draw them. Labs 05
and 06 use that.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement `build_graph` and `run_agent` in [agent.py](agent.py) using only
`StateGraph`, nodes and edges. The checks repeat those of lab 01.

`max_steps` counts model calls. LangGraph's own `recursion_limit` counts something
else, and one check fails if you confuse them.

```bash
uv run pytest -x labs/04_langgraph_loop
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/04_langgraph_loop/agent.py "How long is the ferry crossing?"
```

Try these one at a time and log what happens:

1. **Draw it.** Print `build_graph(make_model()).get_graph().draw_mermaid()` and
   paste it into a Markdown file. Does it match the picture in your head?
2. **Watch it.** Replace `invoke` with `stream(..., stream_mode="updates")`.
   What does each update contain?
3. **Use the shortcut.** Build the same agent with `create_agent` from
   `langchain.agents`. List what it does that your version doesn't, and the
   reverse.
4. **Score it.** Add this lab to the scoreboard. It should match lab 01. If it
   doesn't, find out why.
5. **Another provider.** Run `uv add langchain-ollama` or another integration,
   then set `PLAYGROUND_PROVIDER` and `PLAYGROUND_MODEL` in `.env`. Which
   questions break first?

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [LangGraph
  overview](https://docs.langchain.com/oss/python/langgraph/overview): start
  here.
- [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api): nodes,
  edges and recursion limits.
- Book: chapter 1, "From LLMs to Agents: The Foundational Blueprint".
