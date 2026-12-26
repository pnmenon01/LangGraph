"""Used by BOTH versions: the tool, the Azure LLM and the question."""

import os

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

load_dotenv()


@tool
def search(query: str) -> str:
    """Search for information about a topic."""
    print("\n>>> search() is running with:", query)
    return f"Pretend search result for: {query}"


tools = [search]
tools_by_name = {t.name: t for t in tools}

llm = ChatOpenAI(
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/") + "/openai/v1/",
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
)
llm_with_tools = llm.bind_tools(tools)

QUESTION = "Search for autonomous SOC startups"
