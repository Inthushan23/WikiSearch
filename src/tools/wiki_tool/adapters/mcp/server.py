from mcp.server.fastmcp import FastMCP

from tools.wiki_tool.core import wikipedia_search

mcp = FastMCP("WikiSearch")


@mcp.tool()
def search_wikipedia(query: str) -> dict:
    """Search Wikipedia for relevant information."""
    return wikipedia_search(query)


if __name__ == "__main__":
    mcp.run(transport="stdio")
