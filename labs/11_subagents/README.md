# Lab 11: Sub-agents

**Question:** when is a second agent justified?

**Needs:** lab 04. This lab uses `create_agent`, which is the loop you wrote there.

## The idea

A supervisor hands tasks to other agents. The main benefit is separate context: a
research agent can read ten pages and return two lines, so the supervisor never
carries the pages.

The main cost is also separate context. The researcher knows only what the task
says. If the supervisor leaves something out, nobody notices. To the supervisor, a
sub-agent is just a tool, so everything from lab 02 applies.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement `research` and `run` in [agent.py](agent.py). Limit how many research
agents can start, because a supervisor that is unsure tends to keep delegating.

```bash
uv run pytest -x labs/11_subagents
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/11_subagents/agent.py "I am at the museum on a Saturday when it closes. Can I walk to the harbour and catch the last ferry?"
```

Score it with your eval set:

```bash
uv run python labs/03_evals/agent.py 11
```

Try these one at a time and log what happens:

1. **Score it.** Compare with labs 04 and 08. Did any question need a second
   agent?
2. **Read the tasks.** Print every task. Could you do it correctly with only
   that text?
3. **Vague tasks.** Remove the advice about writing tasks from the tool
   description. What changes?
4. **Find the benefit.** Compare the largest single request in this lab and in
   lab 04. How big would the documents have to be for sub-agents to pay off?
5. **Wrong report.** Make `research` return a false fact for one task. Does the
   supervisor question it?

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Sub-Agent
  Spawning](https://www.agentic-patterns.com/patterns/sub-agent-spawning): the
  catalog entry.
- [How we built our multi-agent research
  system](https://www.anthropic.com/research/multi-agent-research-system): a
  real system, including its costs.
- Book: chapter 2, "Architectures and Patterns: Planning, Reactivity, and
  Multi-Agent Systems".
