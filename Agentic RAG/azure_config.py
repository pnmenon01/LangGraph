"""Azure OpenAI connections shared by every chain and by the vector store."""

import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv()


def _setting(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is empty. Fill it in the .env file.")
    return value


base_url = _setting("AZURE_OPENAI_ENDPOINT").rstrip("/") + "/openai/v1/"
api_key = _setting("AZURE_OPENAI_API_KEY")

# Chat model: answers, routing and grading
llm = ChatOpenAI(
    base_url=base_url,
    api_key=api_key,
    model=_setting("AZURE_OPENAI_DEPLOYMENT"),
)

# Embedding model: turns text into numbers for the vector store
embeddings = OpenAIEmbeddings(
    base_url=base_url,
    api_key=api_key,
    model=_setting("AZURE_OPENAI_EMBEDDING_DEPLOYMENT"),
)
