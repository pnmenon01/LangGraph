"""LangChain only: YOU write the flow with normal Python."""

from langchain_core.messages import BaseMessage, HumanMessage

from shared import QUESTION, llm_with_tools, tools_by_name


def main():
    messages: list[BaseMessage] = [HumanMessage(QUESTION)]

    # (A) Ask the LLM
    response = llm_with_tools.invoke(messages)
    messages.append(response)

    # (C) Keep going while the LLM asks for tools
    while response.tool_calls:
        # (B) Run the requested tools
        for tool_call in response.tool_calls:
            selected_tool = tools_by_name[tool_call["name"]]
            messages.append(selected_tool.invoke(tool_call))

        # (A) Ask the LLM again
        response = llm_with_tools.invoke(messages)
        messages.append(response)

    for message in messages:
        message.pretty_print()


if __name__ == "__main__":
    main()
