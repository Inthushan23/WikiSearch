import os
from pathlib import Path


# Paths
ROOT_PATH = Path(__file__).resolve().parents[1]

SRC_PATH = ROOT_PATH / "src"

TOOLS_PATH = SRC_PATH / "agents" / "tools"


# URLs
URL_OLLAMA = os.getenv("URL_OLLAMA", "http://localhost:11434")
URL_API = os.getenv("URL_API", "http://localhost:8000")  # fastapi server


RESPONCE_LATENCY: float = 0.075
