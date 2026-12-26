# Reflexion Agent

Built step by step.

## Run

```powershell
uv sync --native-tls
uv run python main.py
```

To call the LLM, fill in the `.env` file (ignored by Git) with your Azure OpenAI
details:

```text
AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE-NAME.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT=your-deployment-name
```

## Compare LangChain and LangGraph

Both files do the same job with the tool and LLM from `shared.py`:

```powershell
uv run python langchain_version.py   # you write the loop
uv run python langgraph_version.py   # a graph runs the loop
```

