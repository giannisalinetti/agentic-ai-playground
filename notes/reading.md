# Reading list

Free sources for each lab. Each lab's brief says what to read first.

| Lab | Sources |
|---|---|
| 01 Raw loop | [Building effective agents](https://www.anthropic.com/research/building-effective-agents), [Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls), [ReAct](https://arxiv.org/abs/2210.03629) |
| 02 Tool design | [Writing effective tools for agents](https://www.anthropic.com/research/writing-tools-for-agents), [LLM-Friendly API Design](https://www.agentic-patterns.com/patterns/llm-friendly-api-design) |
| 03 Evals | [Debiased LLM-as-a-Judge](https://www.agentic-patterns.com/patterns/debiased-llm-as-a-judge-evaluation), [Trajectory & State-Invariant Evaluation](https://www.agentic-patterns.com/patterns/trajectory-and-state-invariant-evaluation) |
| 04 LangGraph | [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview) |
| 05 State | [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) |
| 06 Checkpoints | [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), [Human-in-the-Loop Approval Framework](https://www.agentic-patterns.com/patterns/human-in-loop-approval-framework) |
| 07 Workflow or agent | [Building effective agents](https://www.anthropic.com/research/building-effective-agents) |
| 08 Plan-then-execute | [Plan-Then-Execute](https://www.agentic-patterns.com/patterns/plan-then-execute-pattern), [Plan-and-Solve Prompting](https://arxiv.org/abs/2305.04091) |
| 09 Reflection | [Reflection Loop](https://www.agentic-patterns.com/patterns/reflection), [Reflexion](https://arxiv.org/abs/2303.11366), and the counterargument: [LLMs Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798) |
| 10 Map-reduce | [LLM Map-Reduce](https://www.agentic-patterns.com/patterns/llm-map-reduce-pattern) |
| 11 Sub-agents | [Sub-Agent Spawning](https://www.agentic-patterns.com/patterns/sub-agent-spawning), [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system) |
| 12 Memory | [Context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), [Context Window Auto-Compaction](https://www.agentic-patterns.com/patterns/context-window-auto-compaction) |
| 13 Prompt injection | [The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/), [The Dual LLM pattern](https://simonwillison.net/2023/Apr/25/dual-llm-pattern/), [Design Patterns for Securing LLM Agents](https://arxiv.org/abs/2506.08837) |

## The book

*AI Agents: The Definitive Guide*, Nicole Koenigstein, O'Reilly.

This list comes from web search results, because the publisher's pages couldn't
be opened. Check it against the table of contents before relying on it.

| Chapter | Title | Labs |
|---|---|---|
| 1 | From LLMs to Agents: The Foundational Blueprint | 01, 04 |
| 2 | Architectures and Patterns: Planning, Reactivity, and Multi-Agent Systems | 06 to 11 |
| 3 | Advanced planning and reasoning (title from an early release) | 08, 09 |
| 4 | Models Behind the Agents: Capabilities and Optimization | Any |
| To confirm | Tools, evaluation, memory, security | 02, 03, 12, 13 |

## The pattern catalog

[agentic-patterns.com](https://www.agentic-patterns.com/) lists 199 patterns and
labels each one foundational, production, emerging or proposed. Start with
foundational and production. Many of the others have had little real use.
