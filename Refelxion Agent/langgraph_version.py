"""LangGraph: you describe the steps, and the GRAPH runs the flow."""

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph

from shared import QUESTION, llm_with_tools, tools_by_name


# (A) Ask the LLM
def llm_node(state: MessagesState):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}  # the graph appends this for you


# (B) Run the requested tools
def tool_node(state: MessagesState):
    last_message = state["messages"][-1]
    assert isinstance(last_message, AIMessage)

    results = []
    for tool_call in last_message.tool_calls:
        selected_tool = tools_by_name[tool_call["name"]]
        results.append(selected_tool.invoke(tool_call))
    return {"messages": results}


# (C) Keep going? This replaces the "while" line
def should_continue(state: MessagesState):
    last_message = state["messages"][-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return END


# Draw the flow: START -> llm -> (tools -> llm, as needed) -> END
builder = StateGraph(MessagesState)
builder.add_node("llm", llm_node)
builder.add_node("tools", tool_node)
builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", should_continue, ["tools", END])
builder.add_edge("tools", "llm")
graph = builder.compile()


def main():
    result = graph.invoke({"messages": [HumanMessage(QUESTION)]})

    for message in result["messages"]:
        message.pretty_print()


if __name__ == "__main__":
    main()
