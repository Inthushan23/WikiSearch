# WikiSearch

WikiSearch is a local question-answering assistant grounded in Wikipedia.
It uses Ollama, LangGraph, Qdrant, and an MCP server to find relevant
information before generating a response.

## Features

- LangGraph agent with tool calling
- Wikipedia search exposed through MCP
- Hybrid dense and BM25 search in Qdrant
- Reranking with `BAAI/bge-reranker-v2-m3`
- Embeddings with `BAAI/bge-m3`
- French Wikipedia content
- Conversation memory through `thread_id`
- Chainlit interface and FastAPI API
- Local cache for Wikipedia contexts

## Architecture

```text
Chainlit / API
      |
      v
FastAPI ----------------------> LangGraph
                                  |
                                  v
                           Wikipedia MCP
                           127.0.0.1:8002
                                  |
                                  v
                         Qdrant + Wikipedia
                                  |
                                  v
                                Ollama
```

The MCP server provides the `search_wikipedia` tool. LangGraph retrieves
this tool when the graph starts and uses it when a factual lookup is
needed.

## Requirements

- Python 3.12
- Ollama
- Qdrant
- `uv` recommended

Models offered in the Chainlit interface:

- `qwen3.5:4b`
- `llama3.2:3b`
- `lfm3:1.7b`

The default model loaded when the API starts is `qwen3.5:4b`. It must be
available in Ollama.

## Installation

With `uv`:

```powershell
uv sync
```

With `pip`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

## Configuration

Values can be changed with environment variables.

### Application

File: `src/config.py`

| Variable       | Default                    | Description          |
| -------------- | -------------------------- | -------------------- |
| `URL_OLLAMA` | `http://localhost:11434` | Ollama server        |
| `URL_API`    | `http://localhost:8000`  | API used by Chainlit |

### Wikipedia tool

File: `src/tools/wiki_tool/config.py`

| Variable                  | Default                                | Description                      |
| ------------------------- | -------------------------------------- | -------------------------------- |
| `URL_QDRANT`            | `http://localhost:6333`              | Qdrant server                    |
| `COLLECTION_NAME`       | `col_wiki_titles`                    | Vector collection                |
| `WIKI_FILE_PATH`        | `.../data/paris_articles_titles.txt` | Titles to index                  |
| `ENCODER_MODEL`         | `BAAI/bge-m3`                        | Embedding model                  |
| `RERANKER_MODEL`        | `BAAI/bge-reranker-v2-m3`            | Reranking model                  |
| `VEC_SIZE`              | `1024`                               | Dense vector dimension           |
| `RAG_THRESHOLD`         | `0.90`                               | Minimum score after reranking    |
| `RAG_TOP_K`             | `20`                                 | Documents retained after fusion  |
| `DENSE_TOP_K`           | `50`                                 | Dense search results             |
| `BM25_TOP_K`            | `50`                                 | BM25 search results              |
| `RRANK_TOP_K`           | `10`                                 | Results retained after reranking |
| `MAX_WORKERS`           | `3`                                  | Parallel Wikipedia requests      |
| `CONTENT_LENGTH_THRESH` | `2000`                               | Content truncation threshold     |
| `UPLD_BATCH_SIZE`       | `64`                                 | Batch size sent to Qdrant        |

The Wikipedia cache is stored in
`src/tools/wiki_tool/data/wiki_context_cache.json`.

## Building the Qdrant index

The creation module is located at
`src/tools/wiki_tool/core/domain/ai/build_vectorstore.py`.

Run it from the project root:

```powershell
python -m src.tools.wiki_tool.core.domain.ai.build_vectorstore
```

The process:

1. reads the configured titles;
2. retrieves Wikipedia contexts;
3. uses the cache when enabled;
4. normalizes the text;
5. creates dense and BM25 vectors;
6. adds the points to Qdrant.

The collection is created with a dense `COSINE` representation and a sparse
BM25 representation.

Additional scripts:

| Script                                         | Purpose                                   |
| ---------------------------------------------- | ----------------------------------------- |
| `core/scripts/wikipedia_category_crawler.py` | Collects titles from a Wikipedia category |
| `core/scripts/process_csv.py`                | Converts a title CSV into a text file     |
| `core/scripts/update_vectorstore.py`         | Placeholder for incremental updates       |

## Running the application

Three processes must be started.

### 1. Qdrant

```powershell
docker run --name qdrant -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

### 2. Wikipedia MCP server

```powershell
python -m src.tools.wiki_tool.adapters.mcp.server
```

The server listens at `http://127.0.0.1:8002/mcp`.

### 3. FastAPI API

```powershell
uv run uvicorn src.api.endpoints:agent_app --host 127.0.0.1 --port 8000
```

When it starts, the API automatically loads the graph associated with
`qwen3.5:4b`.

## API

| Method   | Route             | Body                                                                |
| -------- | ----------------- | ------------------------------------------------------------------- |
| `GET`  | `/health`       | None                                                                |
| `POST` | `/config-graph` | `{"model_name":"qwen3.5:4b"}`                                     |
| `POST` | `/ask`          | `{"user_req":"...","model_name":"qwen3.5:4b","thread_id":"demo"}` |

Health check:

```powershell
curl http://127.0.0.1:8000/health
```

Load a model:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/config-graph" `
  -H "Content-Type: application/json" `
  -d '{\"model_name\":\"qwen3.5:4b\"}'
```

Ask a question with a streaming response:

```powershell
curl.exe -N -X POST "http://127.0.0.1:8000/ask" `
  -H "Content-Type: application/json" `
  -d '{\"user_req\":\"Who was Jean Moulin?\",\"model_name\":\"qwen3.5:4b\",\"thread_id\":\"demo\"}'
```

## Chainlit interface

With the three services running:

```powershell
uv run chainlit run src/ui/app.py --host 127.0.0.1 --port 8001 -w
```

Then open `http://127.0.0.1:8001`.

Selecting a model calls `/config-graph`. Each message is sent to `/ask` with
the Chainlit session identifier as `thread_id`.

## Project structure

```text
wikipedia-agent/
├── src/
│   ├── api/
│   ├── agents/
│   │   ├── graph_agent.py
│   │   └── graphs_manager.py
│   ├── tools/
│   │   └── wiki_tool/
│   │       ├── adapters/mcp/
│   │       ├── core/
│   │       ├── infra/
│   │       └── data/
│   ├── ui/
│   └── config.py
├── chainlit.md
├── pyproject.toml
├── requirements.txt
├── uv.lock
└── README.md
```

## Technology stack

Python · LangGraph · LangChain MCP Adapters · Ollama · Qdrant ·
sentence-transformers · Wikipedia-API · FastAPI · Chainlit · uv
