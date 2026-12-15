# Agentic AI Playground

Fourteen hands-on labs for learning to design AI agents from first principles.
You start with a bare agent loop, rebuild it in LangGraph, then test common agent
patterns against it to see when each one is worth its cost.

Every lab gives you a brief, unfinished code and offline checks. You write the
missing part, then try to break it.

**You should know** Python well enough to read type hints and run tests. You don't
need any experience with agents or LangGraph.

## Setup

You need [uv](https://docs.astral.sh/uv/). For the experiments you also need an
Anthropic API key.

```bash
uv python install 3.13
uv sync
cp .env.example .env    # then add your API key
uv run pytest           # should pass: it checks everything except the labs
```

The lab checks use a scripted model, so building is free and needs no key. The
experiments call the real API. The default model, Claude Haiku 5.5, costs $0.10
per million input tokens and $0.50 per million output tokens for prompts of up
to 100,000 tokens (checked November 2026).

## How a lab works

1. **Predict** what will happen, in the lab's `LOG.md`.
2. **Build** the missing code until the offline checks pass.
3. **Break** it with the listed experiments on a real model.
4. **Explain** what surprised you, and when the pattern is a bad idea.

The lab checks fail until you write the code. That's the starting point, not a bug.

Work in your own fork, and begin with [lab 01](labs/01_raw_loop/README.md). If you
use Claude Code, [CLAUDE.md](CLAUDE.md) tells it to give hints and not solutions.
Two commands help: `/lab-hint 01` when you're stuck, and `/lab-review 01` when you
finish a lab.

## Labs

| # | Lab | Question |
|---|---|---|
| | **No framework** | |
| 01 | [Raw agent loop](labs/01_raw_loop/README.md) | What is an agent, beyond a model call in a loop? |
| 02 | [Tool design and errors](labs/02_tool_design/README.md) | Why do agents misuse tools? |
| 03 | [A small eval set](labs/03_evals/README.md) | How do I know that a change helped? |
| | **LangGraph** | |
| 04 | [Lab 01 as a graph](labs/04_langgraph_loop/README.md) | What did the framework give me, and what did it hide? |
| 05 | [State and reducers](labs/05_state/README.md) | What happens when two nodes write the same state? |
| 06 | [Checkpoints and approval](labs/06_approval/README.md) | How do I pause, resume and recover? |
| | **Patterns** | |
| 07 | [Fixed workflow or agent](labs/07_workflow/README.md) | When is an agent the wrong choice? |
| 08 | [Plan-then-execute](labs/08_plan_execute/README.md) | When does planning beat reacting? |
| 09 | [Reflection](labs/09_reflection/README.md) | Does self-critique help, or only cost more? |
| 10 | [Map-reduce](labs/10_map_reduce/README.md) | What does parallel work gain and lose? |
| 11 | [Sub-agents](labs/11_subagents/README.md) | When is a second agent justified? |
| | **Context and safety** | |
| 12 | [Memory and compaction](labs/12_memory/README.md) | What should an agent forget? |
| 13 | [Prompt injection](labs/13_prompt_injection/README.md) | How do I limit the damage by design? |
| | **Capstone** | |
| 14 | [Redesign a real agent](labs/14_capstone/README.md) | Can I justify each architectural choice? |

The order matters most for labs 01 to 04. After that, each brief says which
earlier labs it needs.

Most labs answer questions about Skerrin, an invented island, from the documents in
[corpus/](corpus/). The model can't know the answers from training, and using one
task makes the patterns comparable. The eval set from lab 03 scores each one on
quality, model calls and tokens. Try not to read the documents before you start,
because some experiments depend on what's in them.

## Layout

| Path | Contents |
|---|---|
| [labs/](labs/) | One folder per lab: brief, code, checks and log |
| [corpus/](corpus/) | The documents the agents search |
| [src/playground/](src/playground/) | Shared plumbing: settings, document search, usage counts, scripted models |
| [tests/](tests/) | Checks on the shared code and the lab material |
| [notes/patterns.md](notes/patterns.md) | Your own pattern catalog, built up lab by lab |
| [notes/scoreboard.md](notes/scoreboard.md) | Your eval scores for each pattern |
| [notes/reading.md](notes/reading.md) | Sources for each lab |
| [notes/coach/](notes/coach/) | Spoilers: what the documents are designed to test |

## Solutions

`main` contains only the exercises. My own worked solutions will follow in a
separate branch as I finish them. I'm learning too, so treat them as one way to do
it. If a brief is unclear or a check is wrong, please open an issue.

## Main sources

- [Agentic Patterns](https://www.agentic-patterns.com/), a catalog of patterns
- *AI Agents: The Definitive Guide* by Nicole Koenigstein (O'Reilly)
- [LangGraph documentation](https://docs.langchain.com/oss/python/langgraph/overview)

## License

[Apache License 2.0](LICENSE)
