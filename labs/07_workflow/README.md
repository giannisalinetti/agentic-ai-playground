# Lab 07: Fixed workflow or agent

**Question:** when is an agent the wrong choice?

**Needs:** your lab 03, to score it.

## The idea

In an agent, the model decides what happens next. In a workflow, your code does,
and the model only fills in certain steps. A workflow is cheaper, faster and
easier to test, but it can't do anything you didn't plan for.

This lab answers the same questions with a fixed path: classify the question,
fetch documents, respond. It uses at most two model calls.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement `run` in [agent.py](agent.py) as a LangGraph graph with two conditional
edges. The model returns a `Route` object instead of text, through `structured`
in [models.py](../../src/playground/models.py).

```bash
uv run pytest -x labs/07_workflow
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/07_workflow/agent.py "When does the museum open?"
```

Score it with your eval set:

```bash
uv run python labs/03_evals/agent.py 07
```

Try these one at a time and log what happens:

1. **Score it.** Add it to the scoreboard next to lab 04. Compare quality and
   cost for each question, not only the totals.
2. **Find the limit.** Pick a question the workflow fails. Could a better prompt
   fix it, or does it need a step you can't plan?
3. **More documents.** Raise `MAX_DOCS` to 10. Quality and cost both change.
   Which would you choose?
4. **Wrong turn.** Ask something that is about Skerrin but doesn't sound like
   it, such as "When is the last boat?". Who notices a routing mistake?
5. **Combine them.** Send only the questions the workflow can't answer to the
   lab 04 agent. How would your code know?

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Building effective
  agents](https://www.anthropic.com/research/building-effective-agents): read
  the part on workflows again, now with numbers of your own.
- Book: chapter 2, "Architectures and Patterns: Planning, Reactivity, and
  Multi-Agent Systems".
