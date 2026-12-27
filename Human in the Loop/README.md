# Human in the Loop, step by step

No AI and no API key. We grow one file, [main.py](main.py), a stage at a time.

```powershell
cd "Human in the Loop"
uv sync --native-tls
uv run python main.py
```

To debug in VS Code, set a breakpoint in [main.py](main.py), pick
**Debug Human in the Loop** in the Run and Debug view, and press F5.

## Roadmap

| Stage | We add | You learn |
| --- | --- | --- |
| 1 | Nodes and edges | How state flows through a graph |
| 2 | `interrupt()` | How a graph pauses for a human |
| 3 | `Command(resume=...)` | How an answer is sent back, and why that fails without memory |
| **4 (current)** | `InMemorySaver` and `thread_id` | How resuming works |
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

## Stage 3: Command

The program now asks you the question with `input()` and sends your answer back
with `Command(resume=human_answer)`. That value is what `interrupt()` should
return inside `human_review`.

**Try it:** run the program and type `yes`. It fails on purpose:

```text
RuntimeError: Cannot use Command(resume=...) without checkpointer
```

The graph did not save its state or the step where it paused, so there is
nothing to resume. A **checkpointer** does that saving. We add one in stage 4.

## Stage 4: in-memory checkpointer

- `InMemorySaver` keeps checkpoints in the program's memory.
- `thread_id` in `config` says which saved run to use. Both `invoke()` calls
  pass the same `config`.

**Try it:** run the program and type `yes`. The stage 3 error is gone.

- `prepare` runs once: its work was saved.
- `human_review` runs twice. On resume it starts again from its first line, and
  this time `interrupt()` returns your answer.

The checkpoints disappear when the program ends. Stage 5 fixes that.
