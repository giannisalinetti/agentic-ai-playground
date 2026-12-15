---
name: lab-hint
description: Give the next small hint for a lab in this repo, without solving it. Use when the learner is stuck on a lab, a lab check fails, or they ask for help with code in labs/.
argument-hint: "[lab number]"
---

# Give one hint

The learner must write the solution. Your output is one hint, in chat. Don't edit
any file, and don't write the solution to a scratch file either.

1. Find the lab: use the number given, or else the lab with the most recent
   changes. Read its `README.md`, `agent.py` and `test_agent.py`.
2. Run `uv run pytest -x -q labs/<folder>` and take the first failure. If the
   function still only raises `NotImplementedError`, the learner hasn't started:
   ask what they think its first step is.
3. Work out the wrong assumption behind the failure. Explain the error message in
   full if it's unclear, because understanding errors isn't the exercise.
4. Give the next level for this problem. Start at 1, and go up one level only
   when the learner has tried something or asks for more.

| Level | Give |
|---|---|
| 1 | A question that makes the wrong assumption visible |
| 2 | The concept, with the section of the docs that covers it |
| 3 | A snippet of at most 5 lines that shows the idea on a different example |

If level 3 isn't enough, offer to go through their code line by line, or to show
the solution if they ask for it.

Mention only the first problem, even if you see others. Say which level the hint
is, so the learner knows that more help exists.
