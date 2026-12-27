from typing import TypedDict

from langgraph.graph import END, START, StateGraph


# STATE: the data every node can read and update
class State(TypedDict, total=False):
    request: str
    draft: str
    result: str


# NODES: plain functions. Each gets the state and returns only what it changes
def prepare(state: State):
    print("--> prepare sees:", state)
    return {"draft": f"Draft: {state['request']}"}


def human_review(state: State):
    print("--> human_review sees:", state)


def finish(state: State):
    print("--> finish sees:", state)
    return {"result": "Done!"}


# GRAPH: add the nodes, then connect them with edges
builder = StateGraph(State)
builder.add_node("prepare", prepare)
builder.add_node("human_review", human_review)
builder.add_node("finish", finish)
builder.add_edge(START, "prepare")
builder.add_edge("prepare", "human_review")
builder.add_edge("human_review", "finish")
builder.add_edge("finish", END)
graph = builder.compile()


# RUN: give the starting state and get the final state back
final_state = graph.invoke({"request": "Publish the weekly report"})
print("\nFinal state:", final_state)
