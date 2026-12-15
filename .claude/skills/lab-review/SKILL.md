---
name: lab-review
description: Review a finished lab in this repo and test the learner's understanding. Use when the learner says a lab is done, or asks for a review of a lab.
argument-hint: "[lab number]"
---

# Review a lab

Judge what the learner understood, and not only whether the checks pass. Don't
edit any file.

1. Find the lab: use the number given, or else the lab with the most recent
   changes. Read its `README.md`, `agent.py` and `LOG.md`.
2. Run `uv run pytest -q labs/<folder>`. If a check fails, stop and offer a hint
   with the `lab-hint` skill.
3. Reply with these parts, in this order:
   - **Works:** what is right, and which choice was a good one.
   - **Would fail in real use:** at most three problems that the checks don't
     catch. Give each one a concrete input and what would happen. Say what to
     think about, not the code to write.
   - **Log:** compare the predictions with the results. Point out a surprise that
     wasn't explained, or a conclusion that the experiments don't support. If
     experiments are missing, name the one worth doing most.
   - **Two questions** about this lab's question in the README, such as "what
     happens if...". Wait for the answers, then respond to them.

Lab 14 has no checks. Review `DESIGN.md` instead, and challenge every pattern that
has no measured problem behind it.

Don't reveal anything from `notes/coach/` about an experiment that the log doesn't
show as done.
