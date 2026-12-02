import os

from config import TOOLS_PATH


URL_QDRANT: str = os.getenv("URL_QDRANT", "http://localhost:6333")
COLLECTION_NAME: str = os.getenv(
    "COLLECTION_NAME", "col_wiki_titles"
)  # Collection's name in Qdrant

# Paths
WIKI_TOOL_DIR: str = TOOLS_PATH / "wiki_tool"

WIKI_FILE_PATH: str = WIKI_TOOL_DIR / "data" / "wiki_sample"

WIKI_TOOL_DIR: str = TOOLS_PATH / "wiki_tool"

WIKI_FILE_PATH: str = WIKI_TOOL_DIR / "data" / "paris_articles_titles.txt"

# RAG's parameters
VEC_SIZE: int = int(os.getenv("VEC_SIZE", 1024))
RAG_THRESHOLD: float = float(os.getenv("RAG_THRESHOLD", 0.6))
RAG_RETRIEVE_LIMIT: int = int(os.getenv("RAG_RETRIEVE_LIMIT", 10))

# Encoder
ENCODER_MODEL: str = os.getenv(
    "ENCODER_MODEL", "BAAI/bge-m3"
)  # Model from Hugging face

MAX_WORKERS: int = os.getenv("MAX_WORKERS", 3)

CONTENT_LENGTH_THRESH: int = int(os.getenv("CONTENT_LENGTH_THRESH", 2000))
