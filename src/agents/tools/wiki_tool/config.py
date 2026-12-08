import os
from pathlib import Path

from config import TOOLS_PATH


URL_QDRANT: str = os.getenv("URL_QDRANT", "http://localhost:6333")
# Collection's name in Qdrant
COLLECTION_NAME: str = os.getenv("COLLECTION_NAME", "col_wiki_titles")


# Paths
WIKI_TOOL_DIR: str = TOOLS_PATH / "wiki_tool"

WIKI_DATA_PATH: str = WIKI_TOOL_DIR / "data"

WIKI_FILE_PATH: str = WIKI_TOOL_DIR / WIKI_DATA_PATH / "paris_articles_titles.txt"

CACHE_PATH: str = Path(WIKI_DATA_PATH, "wiki_context_cache.json")

# RAG's parameters
VEC_SIZE: int = int(os.getenv("VEC_SIZE", 1024))
RAG_THRESHOLD: float = float(os.getenv("RAG_THRESHOLD", 0.90))

RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", 20))
BM25_TOP_K: int = int(os.getenv("RAG_TOP_K", 50))
DENSE_TOP_K: int = int(os.getenv("RAG_TOP_K", 50))
RRANK_TOP_K: int = int(os.getenv("RRANK", 10))


# Models from Hugging face
# Encoder
ENCODER_MODEL: str = os.getenv("ENCODER_MODEL", "BAAI/bge-m3")
RERANKER_MODEL: str = os.getenv("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3")

MAX_WORKERS: int = int(os.getenv("MAX_WORKERS", 3))

CONTENT_LENGTH_THRESH: int = int(os.getenv("CONTENT_LENGTH_THRESH", 2000))

# Parameters for loading points into the Qdrant vector database
UPLD_BATCH_SIZE: int = int(os.getenv("UPLD_BATCH_SIZE", 256))
UPLD_WORKERS: int = int(os.getenv("UPLD_WORKERS", 3))
