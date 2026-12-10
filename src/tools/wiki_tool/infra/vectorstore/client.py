from qdrant_client import QdrantClient

from ...config import URL_QDRANT

# Client init
qdrant_cli = QdrantClient(url=URL_QDRANT)
