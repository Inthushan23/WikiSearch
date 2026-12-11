# WikiSearch

WikiSearch is a local question-answering assistant grounded in Wikipedia.
It combines Ollama, LangGraph, Qdrant, and an MCP server to retrieve
fact-based context before generating a response.

## Features

- LangGraph agent with tool calling
- Wikipedia search exposed through MCP
- Hybrid dense and BM25 retrieval in Qdrant
- Reranking with `BAAI/bge-reranker-v2-m3`
- Embeddings with `BAAI/bge-m3`
- French Wikipedia content
- Conversation memory through `thread_id`
- Chainlit web interface
- FastAPI endpoints with streamed responses
- Local caching for Wikipedia contexts

## Architecture

```text
Browser
   |
   v
Chainlit :8001
   |
   v
FastAPI :8000
   |
   v
LangGraph
   |
   +--> Ollama :11434
   |
   +--> Wikipedia MCP server :8002
              |
              +--> Qdrant :6333
              |
              +--> Wikipedia API
```

The MCP server exposes `search_wikipedia`. LangGraph loads the available MCP
tools when it builds a graph, then calls Wikipedia when a factual lookup is
needed.

## Requirements

- Python 3.12
- Ollama
- Qdrant
- `uv` recommended

The Chainlit interface offers these models:

- `qwen3.5:4b`
- `llama3.2:3b`
- `lfm3:1.7b`

The API loads `qwen3.5:4b` by default, so this model must be available in
Ollama.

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

Configuration values can be overridden with environment variables.

### Application

Defined in `src/config.py`:

| Variable             | Default                     | Description                                    |
| -------------------- | --------------------------- | ---------------------------------------------- |
| `URL_OLLAMA`       | `http://localhost:11434`  | Ollama server                                  |
| `URL_API`          | `http://localhost:8000`   | API used by Chainlit                           |
| `URL_MCP_SERV`     | `http://0.0.0.0:8002/mcp` | MCP service URL configured by the application  |
| `RESPONSE_LATENCY` | `0.075`                   | Response display delay for the terminal client |

The LangGraph MCP client currently connects to
`http://127.0.0.1:8002/mcp`. The MCP server listens on
`127.0.0.1:8002`.

### Wikipedia tool

Defined in `src/tools/wiki_tool/config.py`:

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

The Wikipedia context cache is stored at
`src/tools/wiki_tool/data/wiki_context_cache.json`.

## Build the Qdrant index

Run the vector-store builder from the project root:

```powershell
python -m src.tools.wiki_tool.core.domain.ai.build_vectorstore
```

The process:

1. reads configured article titles;
2. retrieves Wikipedia contexts;
3. uses cached contexts when available;
4. normalizes the text;
5. creates dense and BM25 vectors;
6. uploads the points to Qdrant.

The collection uses a dense `COSINE` vector and a sparse BM25 vector.

Additional scripts:

| Script                                         | Purpose                                   |
| ---------------------------------------------- | ----------------------------------------- |
| `core/scripts/wikipedia_category_crawler.py` | Collects titles from a Wikipedia category |
| `core/scripts/process_csv.py`                | Converts a title CSV into a text file     |
| `core/scripts/update_vectorstore.py`         | Placeholder for incremental updates       |

## Run the application

Start these processes in separate terminals.

### 1. Start Qdrant

```powershell
docker run --name qdrant -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

### 2. Start the Wikipedia MCP server

```powershell
python -m src.tools.wiki_tool.adapters.mcp.server
```

The server listens at `http://127.0.0.1:8002/mcp`.

### 3. Start the FastAPI application

```powershell
uv run uvicorn src.api.endpoints:agent_app --host 127.0.0.1 --port 8000
```

The API loads the graph for `qwen3.5:4b` during application startup.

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

With Ollama, Qdrant, the MCP server, and the API running:

```powershell
uv run chainlit run src/ui/app.py --host 127.0.0.1 --port 8001 -w
```

Open `http://127.0.0.1:8001`.

Selecting a model calls `/config-graph`. Each message is sent to `/ask` with
the Chainlit session ID as `thread_id`.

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
