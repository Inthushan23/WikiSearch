# WikiSearch

**A local question-answering assistant grounded in Wikipedia.**

WikiSearch uses Ollama, LangGraph, Qdrant, and the `BAAI/bge-m3` embedding model to retrieve relevant Wikipedia articles before generating an answer. Three interfaces are available: Chainlit, FastAPI, and a terminal client.

## Features

- **Local execution**: Ollama models and Qdrant vector storage.
- **Tool calling**: LangGraph determines when to search Wikipedia.
- **Semantic search**: retrieves article titles using embeddings, followed by similarity threshold filtering.
- **French Wikipedia content**: selected pages are added as context for answer generation.
- **Conversation memory**: conversation history is maintained using `thread_id`.
- **Multiple interfaces**: web chat, REST API, and terminal client.
- **Data utilities**: vector index creation and updates, CSV processing, and Wikipedia category exploration.

## Architecture

```text
Chainlit / API / CLI
          │
          ▼
      FastAPI
          │
          ▼
      LangGraph
          │
          ├── Direct response ──► Ollama
          │
          └── wikipedia_search call
                         │
                         ├── Qdrant: title retrieval
                         └── Wikipedia: content retrieval
                                     │
                                     └── Context ──► Ollama
```

The main components are:

| Component                                                   | Role                                     |
| ----------------------------------------------------------- | ---------------------------------------- |
| `src/api/endpoints.py`                                    | FastAPI endpoints and response streaming |
| `src/agents/graph_agent.py`                               | LangGraph workflow with Wikipedia tool   |
| `src/agents/graphs_manager.py`                            | Model-specific graph management          |
| `src/agents/tools/wiki_tool/main.py`                      | Definition of `wikipedia_search`       |
| `src/agents/tools/wiki_tool/domain/ai/rag.py`             | Semantic search in Qdrant                |
| `src/agents/tools/wiki_tool/domain/search/wiki_search.py` | Wikipedia content retrieval              |
| `src/ui/app.py`                                           | Chainlit user interface                  |
| `src/cli/cli.py`                                          | Terminal client entry point              |

## Requirements

- Python 3.12
- Ollama with the models used in the interface available locally
- Qdrant accessible locally
- `uv` (recommended)

Models available in the Chainlit interface:

- `qwen3.5:4b`
- `llama3.2:3b`
- `lfm3:1.7b`

## Installation

### Using uv

```powershell
uv sync
```

### Using pip

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

Download the NLTK stop words used for text normalization:

```powershell
python -c "import nltk; nltk.download('stopwords')"
```

## Configuration

All settings can be customized through environment variables.

### Ollama and API

Defined in `src/config.py`.

| Variable             | Default                    | Description                                           |
| -------------------- | -------------------------- | ----------------------------------------------------- |
| `URL_OLLAMA`       | `http://localhost:11434` | Ollama server address                                 |
| `URL_API`          | `http://localhost:8000`  | API address used by Chainlit and the CLI              |
| `RESPONSE_LATENCY` | `0.075`                  | Delay between streamed fragments displayed by the CLI |

### Wikipedia Search

Defined in `src/agents/tools/wiki_tool/config.py`.

| Variable                  | Default                                | Description                             |
| ------------------------- | -------------------------------------- | --------------------------------------- |
| `URL_QDRANT`            | `http://localhost:6333`              | Qdrant server address                   |
| `COLLECTION_NAME`       | `col_wiki_titles`                    | Vector collection name                  |
| `WIKI_FILE_PATH`        | `.../data/paris_articles_titles.txt` | File containing the titles to index     |
| `ENCODER_MODEL`         | `BAAI/bge-m3`                        | Embedding model                         |
| `VEC_SIZE`              | `1024`                               | Vector dimension                        |
| `RAG_THRESHOLD`         | `0.6`                                | Minimum similarity score                |
| `RAG_RETRIEVE_LIMIT`    | `10`                                 | Maximum number of titles to retrieve    |
| `MAX_WORKERS`           | `3`                                  | Number of parallel Wikipedia requests   |
| `CONTENT_LENGTH_THRESH` | `2000`                               | Content length threshold for truncation |

## Building the Qdrant Index

From the project root directory:

```powershell
python src/agents/tools/wiki_tool/scripts/build_vectorstore.py
```

The script:

1. Reads article titles from `WIKI_FILE_PATH`.
2. Retrieves Wikipedia summaries.
3. Normalizes the text.
4. Generates embeddings using `BAAI/bge-m3`.
5. Creates or populates the `col_wiki_titles` collection.

Related utilities:

| Script                                    | Purpose                                           |
| ----------------------------------------- | ------------------------------------------------- |
| `scripts/wikipedia_category_crawler.py` | Collects article titles from Wikipedia categories |

## Running the Application

### FastAPI

Start the API:

```powershell
uv run uvicorn src.api.endpoints:agent_app --host 127.0.0.1 --port 8000
```

Available endpoints:

| Method   | Route             | Request body or parameters                                          |
| -------- | ----------------- | ------------------------------------------------------------------- |
| `GET`  | `/health`       | None                                                                |
| `POST` | `/config-graph` | `{"model_name":"qwen3.5:4b"}`                                     |
| `POST` | `/ask`          | `{"user_req":"...","model_name":"qwen3.5:4b","thread_id":"demo"}` |

Health check:

```powershell
curl http://127.0.0.1:8000/health
```

### Chainlit Interface

Start the API in one terminal, then launch Chainlit in another:

```powershell
uv run chainlit run src/ui/app.py --host 127.0.0.1 --port 8001 -w
```

Then open `http://127.0.0.1:8001`.

Chainlit allows users to select from the models defined in `src/ui/config_ui.py`. Model selection triggers a call to `/config-graph`, while each user message is sent to `/ask` with the session ID used as `thread_id`.

### Terminal Client

With the API running:

```powershell
python -m src.cli.cli
```

Available commands:

| Command   | Action           |
| --------- | ---------------- |
| `/help` | Displays help    |
| `/bye`  | Exits the client |

## Project Structure

```text
wikipedia-agent/
├── src/
│   ├── api/
│   ├── agents/
│   │   ├── graph_agent.py
│   │   ├── graphs_manager.py
│   │   └── tools/wiki_tool/
│   ├── cli/
│   ├── ui/
│   └── config.py
├── models/
├── qdrant_storage/
├── chainlit.md
├── pyproject.toml
├── requirements.txt
├── uv.lock
└── README.md
```

## Tech Stack

Python · LangGraph · LangChain · Ollama · Qdrant · sentence-transformers · Wikipedia-API · FastAPI · Chainlit · uv

## License

No license has currently been specified in the repository.
