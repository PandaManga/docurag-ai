# DocuRAG AI

A RAG-based assistant for querying technical documentation
using natural language.

Currently building the backend and document ingestion pipeline.

## Tech Stack

- Python 3.12
- FastAPI
- Pydantic
- Pytest

Planned: PostgreSQL, pgvector, OpenAI, React and AWS.

## Setup

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r backend/requirements.txt
```

Create the local environment configuration:

```powershell
Copy-Item .env.example .env
```

## Run

```bash
cd backend
python -m uvicorn app.main:app --reload
```

API documentation: http://localhost:8000/docs

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | / | Application info |
| GET | /health | Liveness check |

## Tests

From the backend directory:

```bash
python -m pytest tests/ -v
```

Current test suite: 7 passing tests.

## Document Ingestion

The current knowledge base uses FastAPI 0.168.1 documentation.

From the project root, download the source documentation:

```bash
git clone --depth 1 --branch 0.168.1 --filter=blob:none --sparse https://github.com/fastapi/fastapi.git data/raw/fastapi
git -C data/raw/fastapi sparse-checkout set docs/en/docs docs_src fastapi/openapi
```

Run the ingestion pipeline:

```bash
cd backend
python -m app.ingestion
```

The pipeline resolves external code references, removes terminal formatting and stores the processed documents in JSONL format.

Output: `data/processed/fastapi-0.168.1.jsonl`

Initial ingestion results:

- 159 source documents.
- 158 processed documents.
- 1 test document excluded.
- 0 unresolved references.

## Roadmap

- [x] Backend setup
- [x] Health check
- [x] Initial tests
- [ ] Document ingestion
- [ ] Chunking and embeddings
- [ ] Vector search
- [ ] RAG pipeline
- [ ] Frontend
- [ ] Evaluation and monitoring
- [ ] Deployment and user testing

## License

MIT
