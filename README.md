# telegram-rag-supportops-agent

A beginner-friendly FastAPI scaffold for a Telegram support operations agent.

This initial version includes placeholder endpoints and local knowledge-base files. It does not call OpenAI and does not implement ChromaDB yet.

## Project Structure

```text
app/
  main.py
  config.py
  schemas.py
  rag_engine.py
  classifier.py
  report_generator.py
  kb_loader.py
knowledge_base/
tests/
run_ingest.py
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

## Run the API

```bash
uvicorn app.main:app --reload
```

Open:

- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Endpoints

- `GET /health`
- `POST /support/answer`
- `POST /reports/daily`

## Tests

```bash
pytest
```
