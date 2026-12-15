# Lab 09: Reflection

**Question:** does self-critique help, or only cost more?

**Needs:** your lab 03, to score it.

## The idea

Reflection adds a critic: one call writes an answer, another looks for errors, and
a third fixes them. It is easy to build, and it looks convincing.

The evidence is mixed. Critique helps most when the critic knows something the
writer didn't use, such as a test result or a source. A model that only rereads
its own answer may approve mistakes, or "correct" things that were right.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement `critique`, `revise` and `run` in [agent.py](agent.py). A plain loop is
enough, so a graph is optional. `draft` is given, and it also returns the
evidence: everything the tools returned.

```bash
uv run pytest -x labs/09_reflection
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/09_reflection/agent.py "How many passengers can the ferry carry?"
```

Score it with your eval set:

```bash
uv run python labs/03_evals/agent.py 09
```

Try these one at a time and log what happens:

1. **Score it.** Compare with lab 04. Is the difference larger than the noise
   you measured in lab 03?
2. **Count the changes.** Log every draft and final answer. How many were wrong
   then right, and how many right then wrong?
3. **Blind critic.** Remove the evidence from the critic's prompt. What does it
   complain about now?
4. **Harsh critic.** Tell the critic that there is always at least one problem.
   What happens to good drafts?
5. **A critic made of code.** Replace the model with a rule, such as "every time
   mentioned must appear in the evidence". How does it compare?

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Reflection Loop](https://www.agentic-patterns.com/patterns/reflection): the
  catalog entry.
- [Reflexion](https://arxiv.org/abs/2303.11366): an agent that learns from
  feedback on its attempts.
- [Large Language Models Cannot Self-Correct Reasoning
  Yet](https://arxiv.org/abs/2310.01798): the counterargument.
- Book: chapter 2, "Architectures and Patterns: Planning, Reactivity, and
  Multi-Agent Systems".
