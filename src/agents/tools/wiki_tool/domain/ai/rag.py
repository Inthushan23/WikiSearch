from qdrant_client import models

from agents.tools.wiki_tool.config import (
    COLLECTION_NAME,
    ENCODER_MODEL,
    RAG_THRESHOLD,
    RAG_TOP_K,
    RERANKER_MODEL,
    RRANK_TOP_K,
    BM25_TOP_K,
    DENSE_TOP_K,
)
from agents.tools.wiki_tool.client import qdrant_cli
from .build_vectorstore import create_update_embeddings
from agents.utils.transform_utils.encoder import Encoder
from agents.utils.loader_utils.load_model import LoadModel
from agents.utils.transform_utils.process_data import normalize


encod = Encoder(ENCODER_MODEL)
reranker = LoadModel().load_model(model_name=RERANKER_MODEL, model_type="cross-encoder")


def rag_query(query: str):
    """Retrieve relevant documents from the vector database.

    Args:
        query (str): User query to search for.

    Returns:
        list: Titles of documents matching the similarity threshold.
    """
    if not qdrant_cli.collection_exists(collection_name=COLLECTION_NAME):
        state = create_update_embeddings()
        if not state:
            return False
    norm_query = normalize(query)
    vec_query = encod.encode(norm_query)

    documents = qdrant_cli.query_points(
        collection_name=COLLECTION_NAME,
        prefetch=[
            models.Prefetch(query=vec_query, using="dense", limit=DENSE_TOP_K),
            models.Prefetch(
                query=models.Document(text=query, model="Qdrant/bm25"),
                using="bm25",
                limit=BM25_TOP_K,
            ),
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=RAG_TOP_K,
    )

    rerank_scores = reranker.rank(
        query,
        [doc.payload["context"] for doc in documents.points],
        return_documents=True,
        top_k=RRANK_TOP_K,
    )

    matches = [
        hit["text"].split("\t")[0]
        for hit in rerank_scores
        if hit["score"] > RAG_THRESHOLD
    ]
    return matches
