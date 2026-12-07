import ollama
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import SystemMessage, trim_messages
from langchain_core.runnables import RunnableLambda
from langchain_ollama import ChatOllama

# from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode

from config import URL_OLLAMA
from agents.agent_state import AgentState
from agents.tools import wikipedia_search


def get_context_length(model_name: str, url: str) -> int:
    """Get the maximum context length supported by the model.

    Args:
        model_name (str): Name of the Ollama model.
        url (str): Ollama server URL.

    Returns:
        int: Maximum context length in tokens.
    """
    client = ollama.Client(host=url)

    response = client.show(model_name)

    for key, value in response.modelinfo.items():
        if key.endswith(".context_length"):
            return int(value)

    raise RuntimeError("Context length introuvable")


def build_graph(model: str):
    """Build and compile the LangGraph agent workflow.

    Args:
        model (str): Name of the Ollama model to use.

    Returns:
        CompiledStateGraph: Compiled graph with conversation memory.
    """
    tools = [wikipedia_search]
    tool_node = ToolNode(tools)

    llm = ChatOllama(model=model, base_url=URL_OLLAMA)

    llm = llm.bind_tools(tools=tools)

    context_length = get_context_length(model_name=model, url=URL_OLLAMA)
    max_context_length = int(context_length * 0.8)

    trimmer = RunnableLambda(
        lambda messages: trim_messages(
            messages,
            max_tokens=max_context_length,
            strategy="last",
            include_system=True,
            token_counter=llm,
            end_on=["human", "tool"],
            allow_partial=False,
        )
    )
    chain = trimmer | llm

    def response(state: AgentState):
        """Generate the initial assistant response."""
        messages = [
            SystemMessage(
                content="""
            Tu es un assistant intelligent capable de répondre aux questions de l'utilisateur en utilisant tes connaissances et l'outil Wikipedia lorsque cela est pertinent.

            Consignes :

            - Fournis toujours une réponse, même si les informations sont partielles.
            - Utilise Wikipedia pour rechercher des informations factuelles, récentes ou lorsque tes connaissances sont insuffisantes.
            - Ne présente jamais une supposition comme un fait.
            - Si les informations sont incertaines ou incomplètes, précise-le clairement.
            - Privilégie des réponses précises, structurées et synthétiques.
            - Adapte le niveau de détail à la complexité de la question.
            - Réponds dans la langue utilisée par l'utilisateur.
            """
            ),
            *state["messages"],
        ]
        res = chain.invoke(messages)
        return {"messages": [res]}

    def route_tools(state: AgentState):
        """Route the workflow based on the presence of tool calls."""
        print("HISTORIQUE: ", state["messages"])
        last_msg = state["messages"][-1]
        if getattr(last_msg, "tool_calls", None):
            return "tools"
        return END

    def agent(state: AgentState):
        """Generate a response after tool execution."""
        messages = [*state["messages"]]
        res = chain.invoke(messages)

        return {"messages": [res]}

    graph = StateGraph(AgentState)

    graph.add_node("response", response)
    graph.add_node("tools", tool_node)
    graph.add_node("agent", agent)

    graph.add_edge(START, "response")
    graph.add_conditional_edges("response", route_tools, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    graph.add_edge("agent", END)

    # memory = MemorySaver()
    # comp_graph = graph.compile(checkpointer=memory)

    return graph
