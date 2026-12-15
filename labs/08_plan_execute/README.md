# Lab 08: Plan-then-execute

**Question:** when does planning beat reacting?

**Needs:** your lab 03, to score it.

## The idea

The loop from lab 01 decides one step at a time. That works until the task needs
several facts and the model loses track of them. Here the model writes a plan
first, a small agent carries out each step, and after each step the model can
answer or change the plan.

The catalog's version of this pattern fixes the plan before the agent reads any
untrusted text, as a defence. This lab lets the plan change, which is more
flexible and gives up that protection. Lab 13 returns to this.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement `run` in [agent.py](agent.py). `execute`, which carries out one step, is
given. Watch the two ways a run can end without an answer.

```bash
uv run pytest -x labs/08_plan_execute
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/08_plan_execute/agent.py "I am at the museum on a Saturday when it closes. Can I walk to the harbour and catch the last ferry?"
```

Score it with your eval set:

```bash
uv run python labs/03_evals/agent.py 08
```

Try these one at a time and log what happens:

1. **Score it.** Compare with lab 04, question by question. Where was the extra
   cost worth it?
2. **Read the plans.** Print every plan and decision. How often does the model
   change its plan, and is the change an improvement?
3. **No replanning.** Keep the first plan whatever happens. Which questions fail
   now?
4. **Bad plan.** Start with a wrong first step, such as "Find the 2023
   timetable". Does the run recover?
5. **Two models.** Use a stronger model for planning and the cheap one for the
   steps. Is it better than the stronger model alone?

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Plan-Then-Execute](https://www.agentic-patterns.com/patterns/plan-then-execute-pattern):
  the catalog entry, with the security argument.
- [Plan-and-Solve Prompting](https://arxiv.org/abs/2305.04091): a research paper
  on planning within a prompt.
- Book: chapter 2, "Architectures and Patterns: Planning, Reactivity, and
  Multi-Agent Systems".
