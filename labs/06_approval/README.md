# Lab 06: Checkpoints and approval

**Question:** how do I pause, resume and recover?

**Needs:** lab 04, for how a tool loop looks as a graph.

## The idea

A checkpointer saves the state after each step. A run can then stop, for a minute
or a week, and continue in another process. `interrupt` uses this to wait for a
person: it stops the run, shows them something, and returns their answer when the
run resumes.

There is a catch. On resume, the interrupted node **starts again from its first
line**. Anything it did before the interrupt happens twice.

## 1. Predict

Answer the prediction questions in [LOG.md](LOG.md) before you write code.

## 2. Build

Implement `build_graph` in [agent.py](agent.py). The agent can read documents
freely, but must get approval for each message it sends. The checks include two
messages in one reply, which is where most first versions go wrong.

```bash
uv run pytest -x labs/06_approval
```

## 3. Break

With an API key in `.env`, run it:

```bash
uv run python labs/06_approval/agent.py demo "Tell the council how long the January outage lasted"
```

`demo` is the name of the thread. Approved messages are appended to
`outbox.txt`, and nothing is really sent.

Try these one at a time and log what happens:

1. **Kill it.** Press Ctrl+C at the approval question, then run the command
   again with only the thread name. What was repeated?
2. **Say no.** Reject a message with a reason, such as "too formal". What does
   the agent do next?
3. **Cause a double send.** Call `send` before `interrupt` and approve the
   message. Check `outbox.txt`, then undo the change.
4. **Crash after sending.** Raise an exception right after `send`, then resume.
   Is your design safe? What would a real mail service need to offer?
5. **Look back.** Print `graph.get_state_history(config)`. Where could you
   restart the run from?

## 4. Explain

Finish [LOG.md](LOG.md), then add the pattern to
[notes/patterns.md](../../notes/patterns.md) in your own words.

## Sources

- [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence):
  threads and checkpoints.
- [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts):
  includes the rules for code before an interrupt.
- [Human-in-the-Loop Approval
  Framework](https://www.agentic-patterns.com/patterns/human-in-loop-approval-framework):
  which actions deserve approval.
- Book: chapter 2, "Architectures and Patterns: Planning, Reactivity, and
  Multi-Agent Systems".
