# Lab 14: Capstone

**Question:** can I justify each architectural choice?

**Needs:** your lab 03 eval code, and as many of the other labs as you finished.

There is no stub and there are no checks. You pick a real agent, redesign one part
of it, and defend the design with numbers.

## 1. Choose

Take an agent you already have, yours or an open-source one, and pick **one** part
that bothers you: it's slow, expensive, unreliable or unsafe. If you have no agent,
build one of these:

- **Log analyst.** Finds the likely cause of a failure in a folder of log files.
  Tests tools, context limits and planning.
- **Inbox assistant.** Sorts a set of sample emails and drafts replies. Tests
  approval and prompt injection.
- **Dependency reviewer.** Reads the changelogs of outdated packages and reports
  breaking changes. Tests parallel work and evals.

## 2. Measure first

Write at least ten eval cases for that part, and score the current version. For a
new agent, the current version is the simplest one that works: one model call, or
the loop from lab 01. Without this you can't show that anything improved.

## 3. Design

Fill in [DESIGN.md](DESIGN.md) before you write code. For each pattern you use,
name the measured problem it solves. If you can't name one, leave the pattern out.

## 4. Build and compare

Build the smallest version of your design and score it on the same cases. Then
remove one pattern at a time and score it again. Keep only what earns its cost.

## 5. Explain

Complete the results in [DESIGN.md](DESIGN.md), and ask someone to challenge it. The
questions they ask are the best test of what you've learned.
