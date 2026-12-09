from tools.wiki_tool.core.domain.search.wiki_search import rag_search


def wikipedia_search(query: str):
    """Search for information on Wikipedia to answer a question."""
    if query:
        contexts = rag_search(query)

        if contexts:
            return "\n\n".join(contexts)
    return "No context could be retrieved"
