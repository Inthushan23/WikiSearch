import os
from pathlib import Path


# Paths
ROOT_PATH = Path(__file__).resolve().parents[1]

SRC_PATH = ROOT_PATH / "src"


# URLs
URL_OLLAMA = os.getenv("URL_OLLAMA", "http://localhost:11434")
URL_API = os.getenv("URL_API", "http://localhost:8000")  # fastapi server
URL_MCP_SERV = os.getenv("URL_MCP_SERV", "http://0.0.0.0:8002/mcp")
# CLI's parameter
RESPONCE_LATENCY: float = float(os.getenv("RESPONSE_LATENCY", 0.075))
