import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from qdrant_client import models

from agents.utils.transform_utils.process_data import normalize
from agents.utils.transform_utils.encoder import Encoder
from agents.utils.loader_utils.load_data import load_filtered_text_data
from ..wiki_utils import add_context

from ..config import (
    WIKI_FILE_PATH,
    CACHE_PATH,
    VEC_SIZE,
    ENCODER_MODEL,
    COLLECTION_NAME,
    MAX_WORKERS,
)
from ..client import qdrant_cli


def _init_vecstore():
    """Initialize the Qdrant collection if the client is available.

    Returns:
        bool: True if the collection is ready, False otherwise.
    """
    if not qdrant_cli:
        return False

    if not qdrant_cli.collection_exists(collection_name=COLLECTION_NAME):
        qdrant_cli.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config={
                "dense": models.VectorParams(
                    size=VEC_SIZE, distance=models.Distance.COSINE
                )
            },
            sparse_vectors_config={
                "bm25": models.SparseVectorParams(modifier=models.Modifier.IDF)
            },
        )

    return True


def save_cache(data):
    tmp_path = CACHE_PATH.with_suffix(".tmp")
    tmp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    tmp_path.replace(CACHE_PATH)


def load_cache():
    if CACHE_PATH.exists():
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    return {}


def create_embeddings(use_cache: bool = False):
    """Generate embeddings from Wikipedia articles and store them in Qdrant."""
    points = []
    vec_init_state = _init_vecstore()

    if not vec_init_state:
        print("There is an issue with Qdrant...exit.")
        return

    ecd = Encoder(ENCODER_MODEL)

    titles_lst = load_filtered_text_data(WIKI_FILE_PATH)
    if not titles_lst:
        print("Error when filtering text data")
        return

    cache = load_cache() if use_cache else {}

    data_ctx_titles = [
        ((idx, title), cache[title]["context"])
        for idx, title in enumerate(titles_lst)
        if title in cache
    ]

    missing_titles = [
        (idx, title) for idx, title in enumerate(titles_lst) if title not in cache
    ]

    print(f"Cache : {len(data_ctx_titles)} articles")
    print(f"Missing Articles: {len(missing_titles)} articles")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(add_context, title, 0.75, 400): (idx, title)
            for idx, title in missing_titles
        }

        for future in as_completed(futures):
            idx, title = futures[future]

            try:
                res = future.result()

                data_ctx_titles.append(((idx, title), res))

                cache[title] = {"id": idx, "context": res}
                save_cache(cache)

                print(f"[OK] {title}", flush=True)

            except Exception as e:
                print(f"[ERROR] {title}: {e}", flush=True)

    data_ctx_titles.sort(key=lambda item: item[0][0])

    id_title_data, ctx_titles = zip(*data_ctx_titles)

    norm_ctx_title = list(map(normalize, ctx_titles))
    embeddings = ecd.encode(norm_ctx_title, show_progress_bar=True)

    for elt, vec, ctx in zip(id_title_data, embeddings, ctx_titles):
        id, title = elt
        print(id)
        point = models.PointStruct(
            id=id,
            vector={
                "dense": vec,
                "bm25": models.Document(text=ctx, model="qdrant/bm25"),
            },
            payload={"title": title, "context": ctx},
        )

        points.append(point)
        if len(points) >= 1000:
            qdrant_cli.upload_points(
                collection_name=COLLECTION_NAME, points=points, batch_size=64
            )
            points = []

    qdrant_cli.upload_points(
        collection_name=COLLECTION_NAME, points=points, batch_size=64
    )


if __name__ == "__main__":
    create_embeddings()
