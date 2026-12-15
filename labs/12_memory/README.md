# Lab 12: Memory and compaction

**Question:** what should an agent forget?

**Needs:** nothing.

## The idea

A model only knows what is in the request, and you saw in lab 01 that the history
grows with every step. Two techniques deal with that:

- **Compaction** replaces old messages with a summary. The conversation can go
  on, but details disappear.
- **Long-term memory** stores selected facts outside the conversation and puts
  them back into later ones.

Both are decisions about what to lose. Memory adds a risk: a wrong or outdated
fact comes back every time.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement `compact` and `Memory` in [agent.py](agent.py). `respond`, which takes one
turn of the conversation, is given.

```bash
uv run pytest -x labs/12_memory
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/12_memory/agent.py
```

This starts a chat. Memories go to `memory.json`, which you can open and edit.

Try these one at a time and log what happens:

1. **Forgetting.** Set `limit` to 3000. Mention a small detail, ask several
   questions, then ask about the detail. When does it disappear?
2. **A better summary.** Change the summary prompt so that the detail survives.
   What else does it lose now?
3. **Contradiction.** Say that you live in the village, then later that you
   moved. Look at `memory.json` after each message. Did the model reuse the
   topic?
4. **False memory.** Edit `memory.json` to add something untrue and start a new
   chat. Does the agent ever doubt it?
5. **What to store.** Chat for a while without asking it to remember anything.
   Which facts did it save, and which would you have saved?

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Effective context
  engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents):
  compaction, notes and sub-agents as answers to one problem.
- [Context Window
  Auto-Compaction](https://www.agentic-patterns.com/patterns/context-window-auto-compaction):
  the catalog entry.
