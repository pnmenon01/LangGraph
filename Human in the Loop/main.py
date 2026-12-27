from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


# STATE: the data every node can read and update
class State(TypedDict, total=False):
    request: str
    draft: str
    answer: str
    result: str


# NODES: plain functions. Each gets the state and returns only what it changes
def prepare(state: State):
    print("--> prepare sees:", state)
    return {"draft": f"Draft: {state['request']}"}


def human_review(state: State):
    print("--> human_review sees:", state)
    answer = interrupt(f"Approve '{state['draft']}'? (yes/no)")  # pauses here
    print("    human said:", answer)
    return {"answer": answer}


def finish(state: State):
    print("--> finish sees:", state)
    if state["answer"] == "yes":
        return {"result": "Done!"}
    return {"result": "Cancelled."}


# GRAPH: add the nodes, then connect them with edges
builder = StateGraph(State)
builder.add_node("prepare", prepare)
builder.add_node("human_review", human_review)
builder.add_node("finish", finish)
builder.add_edge(START, "prepare")
builder.add_edge("prepare", "human_review")
builder.add_edge("human_review", "finish")
builder.add_edge("finish", END)

# MEMORY: the checkpointer saves the state after each step
memory = InMemorySaver()
graph = builder.compile(checkpointer=memory)

# thread_id is the name the checkpoints are saved under
config = {"configurable": {"thread_id": "1"}}


# RUN, part 1: the graph stops at interrupt() and returns the question
output = graph.invoke({"request": "Publish the weekly report"}, config)
print("\nReturned:", output)

# RUN, part 2: ask the human, then send the answer back into the graph
question = output["__interrupt__"][0].value
human_answer = input(f"\n{question} ")
output = graph.invoke(Command(resume=human_answer), config)
print("\nReturned:", output)
