# Document Evidence Assistant

A local document retrieval and evidence-based extractive question-answering API; no external AI service required.

## Features
- Text ingestion and overlapping sentence chunks
- TF-IDF weighted cosine ranking
- Source citations and ranked evidence
- Document listing and deletion

## Version 2 features

SQLite document storage (EVIDENCE_DB), labels, catalog search and pagination, document-scoped retrieval, chunk exports with SHA-256 identifiers, index statistics. Answers remain extractive, not generative.

## Architecture

- `app.py`: HTTP routing, input models, application lifecycle.
- `repository.py`: domain logic and extended features.
- `test_app.py` and `test_extended.py`: regression and feature integration tests.
- `Dockerfile`: reproducible container setup.

## Version 3 features

Unicode tokenization, BM25 ranking, phrase-constrained retrieval, keyword extraction and related-document discovery. No generated LLM response.

New modules: `ranking.py`, `research.py`. See [architecture and API workflow](ARCHITECTURE.md). Run `python example_client.py` against a running local application.

## Run locally

Requires Python 3.11+.

```bash
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for the API reference. Answers are extractive evidence, not generated LLM responses; the indexed documents persist in SQLite.

## Tests

```bash
python -m unittest discover -v
```

## Scope

This application is intended for local development and demonstration. It is not production-ready. Dependencies have their own licenses.
