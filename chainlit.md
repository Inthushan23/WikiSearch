# Welcome to WikiSearch

Ask a question to a local assistant that uses Wikipedia as a factual
research source.

## How it works

1. Your question is sent to the FastAPI API.
2. LangGraph analyzes the question and decides whether to use the Wikipedia tool.
3. The MCP tool searches for relevant passages in Qdrant.
4. The search combines dense and BM25 results.
5. A reranker selects the most relevant passages.
6. Ollama generates a response from the retrieved context.

## Available models

You can choose from:

- `qwen3.5:4b`
- `llama3.2:3b`
- `lfm3:1.7b`

The selected model must be installed locally in Ollama.

## Required services

Before using the chat, verify that these services are running:

- Ollama at `http://localhost:11434`
- Qdrant at `http://localhost:6333`
- The Wikipedia MCP server at `http://127.0.0.1:8002/mcp`
- The FastAPI API at `http://localhost:8000`

## Usage tips

- Ask factual questions or request information about subjects available in
  the Wikipedia index.
- Use a clear sentence to improve search quality.
- Keep the same chat open to benefit from conversation memory.
- Verify important information before using it in critical contexts.

## Limitations

Responses depend on the quality of the Qdrant index, the available Wikipedia
articles, and the selected Ollama model. A response may contain errors or
incomplete information.
