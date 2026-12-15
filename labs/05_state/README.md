# Lab 05: State and reducers

**Question:** what happens when two nodes write the same state?

**Needs:** nothing. There is no model, so it's free to run.

## The idea

Each key in a LangGraph state has a rule for combining updates, called a reducer.
Without one, a new value replaces the old, which only makes sense if a single
node writes it. When nodes run in parallel, you have to say how their results
combine.

`MessagesState`, which you used in lab 04, has such a rule built in. Here you
write your own.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

In [agent.py](agent.py), write the reducer `merge_findings`, decide which keys of
`State` need a reducer, and build a graph that searches for several keywords in
parallel.

```bash
uv run pytest -x labs/05_state
```

## 3. Break

Run it:

```bash
uv run python labs/05_state/agent.py
```

Try these one at a time and log what happens:

1. **Remove a reducer.** Take the reducer off `findings` and run the graph. Read
   the whole error message.
2. **Wrong reducer.** Use `operator.or_` for `findings`. No error appears. What
   is lost?
3. **Changed input.** Make `merge_findings` update `left` in place. Which checks
   notice, and why is this hard to find in a real agent?
4. **Order.** Add `time.sleep` with a random delay to the search nodes. Is the
   ranking still stable?
5. **Overwriting on purpose.** How would a node clear `findings` now that every
   write is merged? Try it.

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api): the
  sections on state and reducers.
