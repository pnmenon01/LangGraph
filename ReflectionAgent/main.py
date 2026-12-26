from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from pypdf.errors import PyPdfError

from chain import generation_chain, reflection_chain
from documents import read_document

load_dotenv()

GENERATE = "generate"
REFLECT = "reflect"


class MessageGraph(TypedDict):
    # add_messages appends what a node returns instead of replacing the list.
    messages: Annotated[list[BaseMessage], add_messages]


def generation_node(state: MessageGraph):
    return {"messages": [generation_chain.invoke({"messages": state["messages"]})]}


def reflection_node(state: MessageGraph):
    critique = reflection_chain.invoke({"messages": state["messages"]})
    # Sent back as a HumanMessage so the generator treats it as user feedback.
    return {"messages": [HumanMessage(content=critique.content)]}


def should_continue(state: MessageGraph):
    # The JD and resume plus five replies: two rounds of reflection.
    if len(state["messages"]) >= 6:
        return END
    return REFLECT


builder = StateGraph(MessageGraph)
builder.add_node(GENERATE, generation_node)
builder.add_node(REFLECT, reflection_node)
builder.set_entry_point(GENERATE)
builder.add_conditional_edges(
    GENERATE, should_continue, path_map={END: END, REFLECT: REFLECT}
)
builder.add_edge(REFLECT, GENERATE)
graph = builder.compile()


def ask_job_description() -> str:
    """Read pasted text, which can have many lines, until a line that says END."""
    while True:
        print("Paste the job description, then type END on a new line:")
        lines = []
        while (line := input()).strip().upper() != "END":
            lines.append(line)
        text = "\n".join(lines).strip()
        if text:
            return text
        print("The job description is empty, please try again.")


def ask_document(prompt: str) -> str:
    """Ask for a file link until the file can be read."""
    while True:
        try:
            return read_document(input(prompt))
        except (OSError, ValueError, PyPdfError) as error:
            print(f"Could not read that file, please try again. ({error})")


def main():
    job_description = ask_job_description()
    resume = ask_document("Resume file link (.pdf or .txt): ")

    print(graph.get_graph().draw_mermaid())
    graph.get_graph().print_ascii()

    request = (
        f"<job_description>\n{job_description}\n</job_description>\n\n"
        f"<resume>\n{resume}\n</resume>"
    )

    result = graph.invoke({"messages": [HumanMessage(content=request)]})
    # Skip the first message, which is only the JD and resume.
    for message in result["messages"][1:]:
        message.pretty_print()


if __name__ == "__main__":
    main()
