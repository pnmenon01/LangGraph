import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

# === Needed only for Stage 2 below: uncomment together with it
# import json
# from langchain_core.utils.function_calling import convert_to_openai_tool

load_dotenv()


@tool
def search(query: str) -> str:
    """Search for information about a topic."""
    print("\n>>> search() is running with:", query)
    return f"Pretend search result for: {query}"


# All the tools the LLM may use. To add a new one, put it in this list.
tools = [search]

# Lookup table: tool name -> tool, e.g. {"search": search}
tools_by_name = {t.name: t for t in tools}


def main():
    # === REVISION: to run an old stage, select its code and press Ctrl+/

    # === Stage 1: what @tool creates, and calling the tool yourself (no LLM)
    # print("Name:", search.name)
    # print("Description:", search.description)
    # print("Arguments:", search.args)
    # print("Result:", search.invoke({"query": "autonomous SOC"}))

    # === Stage 2: see the tool description that the LLM receives
    # print(json.dumps(convert_to_openai_tool(search), indent=2))

    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

    # === Old connection (openai.com, not Azure): for comparison only,
    # === it needs OPENAI_API_KEY in .env
    # llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-6.2-sol"))

    llm = ChatOpenAI(
        base_url=endpoint.rstrip("/") + "/openai/v1/",
        api_key=api_key,
        model=deployment,  # in Azure this is YOUR deployment name
    )

    # === Old: tool list written directly here
    # llm_with_tools = llm.bind_tools([search])

    llm_with_tools = llm.bind_tools(tools)  # stage 2: tell the LLM

    # === Stage 3: one call only. The LLM asks for the tool, nothing runs it
    # response = llm_with_tools.invoke("Search for autonomous SOC startups")
    # print("\nContent:", response.content)
    # print("Tool calls:", response.tool_calls)

    # === Stage 4: the full round trip (this is what runs now)
    question = HumanMessage("Search for autonomous SOC startups")

    # Stage 3: ask the LLM. It replies with a request to use the tool.
    response = llm_with_tools.invoke([question])
    print("\n1. LLM asks for:", response.tool_calls)

    # Stage 4a: WE run the tool, once for each request
    messages = [question, response]
    for tool_call in response.tool_calls:
        # === Old: always runs search, whatever the LLM asked for
        # tool_message = search.invoke(tool_call)

        # Pick the tool by the name the LLM asked for
        selected_tool = tools_by_name[tool_call["name"]]
        tool_message = selected_tool.invoke(tool_call)  # gives back a ToolMessage

        messages.append(tool_message)
        print("\n2. Tool returned:", tool_message.content)

    # Stage 4b: send the whole conversation back to the LLM
    final = llm_with_tools.invoke(messages)
    print("\n3. LLM answer:", final.content)
    print("\n   More tool requests:", final.tool_calls)


if __name__ == "__main__":
    main()
