# Lab 03: A small eval set

**Question:** how do I know that a change helped?

**Needs:** your labs 01 and 02, for the experiments only.

## The idea

Models give different answers to the same question, so one good answer proves
little. An eval set is a fixed list of questions with a way to grade the answers.
You run it several times and compare pass rates instead of impressions.

This lab grades three ways. Word matching is cheap and exact. Checking which
documents were read catches answers that are right by luck. A model as judge
handles answers that words can't decide, but it can be wrong too.

From here on, every lab is scored with your eval set, so errors in it spread.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement the functions in [agent.py](agent.py). [cases.json](cases.json) is
given, and it contains spoilers: finish lab 01's experiments before you open it.

`record` in [runs.py](../../src/playground/runs.py) runs an agent and measures
the documents it read, its model calls and its tokens.

```bash
uv run pytest -x labs/03_evals
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/03_evals/agent.py 02 --repeats 3
```

The argument is the lab to score. Each run calls the model many times, so start
with `--repeats 1`.

Try these one at a time and log what happens:

1. **Baseline.** Score labs 01 and 02, then write both in [the
   scoreboard](../../notes/scoreboard.md). Which questions differ?
2. **Noise.** Score lab 02 twice without changing anything. How large must a
   difference be before you believe it?
3. **Check the judge.** Write five answers yourself, some subtly wrong, and pass
   them to `judge`. Where does it disagree with you?
4. **Right for the wrong reason.** Find a run with a correct answer that failed
   on `must_read`. Is the grade fair?
5. **Your own cases.** Add two questions that you expect to fail. A set that
   always passes can't show an improvement.

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Trajectory & State-Invariant
  Evaluation](https://www.agentic-patterns.com/patterns/trajectory-and-state-invariant-evaluation):
  grading what the agent did, and not only its answer.
- [Debiased LLM-as-a-Judge
  Evaluation](https://www.agentic-patterns.com/patterns/debiased-llm-as-a-judge-evaluation):
  known weaknesses of model judges.
