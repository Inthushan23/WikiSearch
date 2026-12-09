from qdrant_client import models

from tools.wiki_tool.config import (
    COLLECTION_NAME,
    ENCODER_MODEL,
    RAG_THRESHOLD,
    RAG_TOP_K,
    RERANKER_MODEL,
    RRANK_TOP_K,
    BM25_TOP_K,
    DENSE_TOP_K,
)
from tools.wiki_tool.infra.vectorstore.client import qdrant_cli
from tools.wiki_tool.core.domain.ai.build_vectorstore import create_embeddings

# from tools.utils.transform_utils.encoder import Encoder
# from tools.utils.loader_utils.load_model import LoadModel
from tools.wiki_tool.infra.models.model_loader import model_loader
from tools.utils.transform_utils.process_data import normalize


def rag_query(query: str):
    """Retrieve relevant documents from the vector database.

    Args:
        query (str): User query to search for.

    Returns:
        list: Titles of documents matching the similarity threshold.
    """
    if not qdrant_cli.collection_exists(collection_name=COLLECTION_NAME):
        state = create_embeddings()
        if not state:
            return False

    # encod = Encoder(ENCODER_MODEL)
    encod = model_loader.load_model(model_name=ENCODER_MODEL, model_type="encoder")
    reranker = model_loader.load_model(
        model_name=RERANKER_MODEL, model_type="cross-encoder"
    )

    norm_query = normalize(query)
    vec_query = encod.encode(
        inputs=norm_query,
        batch_size=64,
        show_progress_bar=False,
        convert_to_tensor=False,
    )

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
