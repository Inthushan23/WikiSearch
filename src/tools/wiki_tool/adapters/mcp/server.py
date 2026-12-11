from starlette.requests import Request
from starlette.responses import JSONResponse
from mcp.server.fastmcp import FastMCP

from tools.wiki_tool.core import wikipedia_search
import traceback

mcp = FastMCP("WikiSearch", host="0.0.0.0", port=8002)


@mcp.tool()
def search_wikipedia(query: str) -> str:
    """Search Wikipedia for relevant information."""
    try:
        result = wikipedia_search(query)
    except Exception:
        traceback.print_exc()
        raise
    return result


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request):
    return JSONResponse({"status": "ok"})


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
