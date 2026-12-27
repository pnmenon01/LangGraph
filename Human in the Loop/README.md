# Human in the Loop, step by step

No AI and no API key. We grow one file, [main.py](main.py), a stage at a time.

```powershell
cd "Human in the Loop"
uv sync --native-tls
uv run python main.py
```

## Roadmap

| Stage | We add | You learn |
| --- | --- | --- |
| 1 | Nodes and edges | How state flows through a graph |
| **2 (current)** | `interrupt()` | How a graph pauses for a human |
| 3 | `Command(resume=...)` | How an answer is sent back, and why that fails without memory |
| 4 | `InMemorySaver` and `thread_id` | How resuming works |
| 5 | `SqliteSaver` | How a pause survives a program restart |
| 6 | State history | What is inside a checkpoint |

## Stage 1: nodes and edges

- **State** is a shared dictionary.
- A **node** is a function. It reads the state and returns only the keys it
  wants to change.
- An **edge** says which node runs next.

```text
START -> prepare -> human_review -> finish -> END
```

**Try it:** run the program and watch the state grow from node to node.
`human_review` returns nothing, yet `finish` still sees `draft`: the state is
kept between nodes, and a node changes only the keys it returns.

## Stage 2: interrupt

`human_review` now calls `interrupt(question)`, which stops the graph inside
that node.

**Try it:** run the program and check three things:

- `human said:` is never printed.
- `finish` never runs, so there is no `result`.
- The returned value has an `__interrupt__` entry holding your question.

`invoke()` returned and the program ended. Nothing is waiting, and nothing was
saved, so this paused run cannot be continued yet.
