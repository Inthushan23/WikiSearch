from mcp.server.fastmcp import FastMCP

from tools.wiki_tool.core import wikipedia_search
import traceback

mcp = FastMCP("WikiSearch", host="127.0.0.1", port=8002)


@mcp.tool()
def search_wikipedia(query: str) -> str:
    """Search Wikipedia for relevant information."""
    try:
        result = wikipedia_search(query)
    except Exception:
        traceback.print_exc()
        raise
    return result


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
