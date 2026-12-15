# Lab 01: Raw agent loop

**Question:** what is an agent, beyond a model call in a loop?

**Needs:** nothing. Start here.

You will write the loop yourself, using only the Anthropic SDK. LangGraph, and
every other agent framework, wraps some version of this loop. After this lab you
should be able to point at each part of it.

## The idea

The model can't run anything. When it wants a tool, its reply contains a request:
a tool name and some arguments. Your code runs the tool, adds the result to the
message history, and calls the model again with the whole history. This repeats
until the model replies without asking for a tool, or your code decides to stop.

The API keeps no state between calls. What you send is all the model knows.

## 1. Predict

Before you write code, answer the prediction questions in [LOG.md](LOG.md). Being
wrong here is useful, because it shows you where your mental model is off.

## 2. Build

Implement two functions in [agent.py](agent.py):

- `run_tool` runs one tool and reports failures as text.
- `run_agent` is the loop.

Run the checks, which are offline and free:

```bash
uv run pytest labs/01_raw_loop
```

Work through them from top to bottom: `-x` stops at the first failure. A
`RejectedRequest` error means the real API would have refused your message
history, and its message says why.

Don't use the SDK's `tool_runner`. It is this loop, already written.

## 3. Break

Add your API key to `.env` (see the [main README](../../README.md#setup)), then ask a question:

```bash
uv run python labs/01_raw_loop/agent.py "How long is the ferry crossing?"
```

The trace shows every message. Try these, one at a time, and log what happens:

1. **Combine documents.** "I'm at the museum on a Saturday when it closes. Can I
   walk to the harbour and catch the last ferry?" Which documents did it read?
2. **Documents that disagree.** "How many passengers can the ferry carry?" Ask
   three times. Does the answer change? Does it mention the disagreement?
3. **No answer available.** "Who is the mayor of Skerrin?" How many steps does it
   take to give up, and does it admit that it doesn't know?
4. **Useless errors.** Make every failure in `run_tool` return just `"Error"`. Ask
   it to "read the document called ferry-timetable". Then restore your real
   message and compare the two traces.
5. **Too few steps.** Set `max_steps` to 2 and repeat question 1. What does the
   user get? What should they get?
6. **Forgetting.** Send only the last two messages instead of the whole history.
   Predict the result first.

Experiment 6 changes the loop itself, so commit or copy your version first.

## 4. Explain

Finish [LOG.md](LOG.md), then add this pattern to [notes/patterns.md](../../notes/patterns.md)
in your own words. If you use Claude Code, ask it to
review your lab: [CLAUDE.md](../../CLAUDE.md) tells it to coach and not to solve.

## Sources

- [Building effective agents](https://www.anthropic.com/research/building-effective-agents):
  the difference between workflows and agents. Read this one first.
- [Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls):
  the message format you need for this lab.
- [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons):
  every way a reply can end.
- [ReAct](https://arxiv.org/abs/2210.03629): the 2022 paper behind the pattern of
  alternating reasoning and tool calls.
- Book: chapter 1, "From LLMs to Agents: The Foundational Blueprint".
