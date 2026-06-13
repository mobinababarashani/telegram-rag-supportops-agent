# SupportOps AI Agent

A local demo / portfolio project for AI-assisted support operations.

SupportOps AI Agent connects a Telegram support bot to a Python FastAPI backend through an n8n automation workflow. The backend uses Retrieval-Augmented Generation (RAG) over a controlled local Markdown knowledge base, stores embeddings in a local ChromaDB vector database, calls OpenRouter for chat and embeddings, and returns support metadata that n8n can use for Telegram replies, Google Sheets logging, and escalation ticket creation.

The Python code uses OpenAI-compatible client patterns where useful, but the configured provider is OpenRouter. This project is not intended to use OpenAI billing unless you explicitly change the provider configuration yourself.

## What It Does

* Receives Telegram messages through an n8n workflow.
* Normalizes the Telegram message payload.
* Sends the user question to `POST /support/answer`.
* Retrieves relevant support context from local Markdown files indexed into ChromaDB.
* Generates a support answer using an OpenRouter chat model.
* Classifies category and urgency using simple rule-based logic.
* Escalates cases when confidence is low, knowledge is missing, or policy text requires human support.
* Logs all conversations to Google Sheets.
* Creates Google Sheets ticket rows for escalated cases.
* Generates ticket IDs for escalation cases.
* Sends either an AI answer or an escalation message back to Telegram.

## Architecture

```text
Telegram User
    ↓
Telegram Bot
    ↓
n8n Telegram Trigger
    ↓
Normalize Telegram Message
    ↓
FastAPI Backend: POST /support/answer
    ↓
RAG Engine
    ↓
ChromaDB Vector Search over Markdown Knowledge Base
    ↓
OpenRouter Chat Model
    ↓
n8n Decision Logic
    ├── Normal Answer → Telegram Reply
    └── Escalation → Google Sheets Ticket → Telegram Reply with Ticket ID

All Messages → Google Sheets Conversation Logs
```

## Tech Stack

* **Python**
* **FastAPI**
* **ChromaDB**
* **OpenRouter API**
* **n8n**
* **Telegram Bot API**
* **Google Sheets**
* **Markdown knowledge base**
* **pytest**

## Project Structure

```text
app/
  main.py              FastAPI app and routes
  config.py            Environment-based settings
  schemas.py           Request/response models
  rag_engine.py        Retrieval, answer generation, and escalation logic
  classifier.py        Simple category and urgency classification
  kb_loader.py         Markdown knowledge-base loading and chunking

knowledge_base/        Local Markdown support knowledge base
n8n_workflows/         Public n8n workflow template
tests/                 Basic API smoke tests
run_ingest.py          Builds the local ChromaDB vector database
```

## Setup

### 1. Create and Activate a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# Git Bash
source .venv/Scripts/activate
```

```bash
# Windows CMD
.venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Create Local Environment File

```bash
copy .env.example .env
```

If you are using Git Bash:

```bash
cp .env.example .env
```

Then edit `.env` and set your `OPENROUTER_API_KEY`.

## Environment Variables

`.env.example` contains the expected variables:

```env
LLM_PROVIDER=openrouter
EMBEDDING_PROVIDER=openrouter

OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

OPENROUTER_CHAT_MODEL=nvidia/nemotron-3-super-120b-a12b:free
OPENROUTER_EMBEDDING_MODEL=nvidia/llama-nemotron-embed-vl-1b-v2:free

CHROMA_DB_PATH=./chroma_db
KNOWLEDGE_BASE_PATH=./knowledge_base

RAG_TOP_K=1
RAG_MIN_CONFIDENCE=0.40
```

## Build the Local Vector Database

Run ingestion after configuring `.env`:

```bash
python run_ingest.py
```

This reads Markdown files from `knowledge_base/`, creates embeddings through OpenRouter, and writes the local ChromaDB database to `chroma_db/`.

`chroma_db/` is generated local state. It should not be committed to GitHub.

Whenever you update files in `knowledge_base/`, run ingestion again:

```bash
python run_ingest.py
```

## Run the FastAPI Backend

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open:

* API docs: `http://127.0.0.1:8000/docs`
* Health check: `http://127.0.0.1:8000/health`

## API Endpoints

### `GET /health`

Checks whether the FastAPI service is running.

### `POST /support/answer`

Receives a user support message and returns an answer, confidence score, category, urgency, escalation decision, sources, retrieved context, and support status.

Example request:

```json
{
  "user_id": "12345",
  "message": "I was charged twice. Can I get a refund?"
}
```

Example response shape:

```json
{
  "answer": "Support answer text",
  "confidence": 0.82,
  "category": "billing",
  "urgency": "medium",
  "should_escalate": false,
  "sources": ["billing"],
  "retrieved_context": [
    {
      "source": "billing",
      "text": "Relevant retrieved knowledge-base text"
    }
  ],
  "support_status": "answered"
}
```

The support response includes `retrieved_context` for local demo/debugging. In a production system, this field should be hidden, protected, or returned only to trusted internal tools because it may expose internal knowledge-base content.

## n8n Workflow Setup

Import the workflow template:

```text
n8n_workflows/telegram_support_workflow.template.json
```

After import, configure:

* Telegram credential named `Telegram Bot Credential`.
* Google Sheets credential named `Google Sheets Credential`.
* Google Spreadsheet ID placeholders in both Google Sheets nodes.
* Sheet/tab selectors for conversation logs and tickets.
* Telegram Trigger workflow activation/publishing.

The FastAPI node is configured for local Docker-based n8n access:

```text
http://host.docker.internal:8000/support/answer
```

Keep this URL if n8n is running in Docker and FastAPI is running on the host machine.

## Google Sheets Setup

Create one spreadsheet with two tabs:

```text
conversation_logs
tickets
```

Recommended `conversation_logs` columns:

```text
created_at
user_id
username
chat_id
message
answer
category
urgency
confidence
should_escalate
support_status
sources
```

Recommended `tickets` columns:

```text
ticket_id
created_at
user_id
username
chat_id
message
category
urgency
confidence
support_status
status
answer
sources
```

The n8n workflow appends conversation rows for all messages and creates ticket rows only for escalated cases.

## Telegram Webhook Demo With Tailscale Funnel

For a local Telegram demo, the Telegram webhook needs a public HTTPS URL. One option is Tailscale Funnel.

Example local setup:

1. Run FastAPI locally:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

2. Run n8n locally with the correct public webhook URL.

Example Docker command:

```bash
docker run -it --rm --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n -e WEBHOOK_URL=https://YOUR_TAILSCALE_FUNNEL_URL -e N8N_EDITOR_BASE_URL=https://YOUR_TAILSCALE_FUNNEL_URL -e N8N_PROTOCOL=https n8nio/n8n
```

3. Start Tailscale Funnel for the n8n port:

```bash
tailscale funnel 5678
```

4. Publish or activate the n8n workflow.

5. Send a Telegram message to the bot.

This keeps the app local while allowing Telegram to reach the n8n webhook during a demo.

## Demo Scenarios

### Normal Answer

User message:

```text
How can I reset my password?
```

Expected behavior:

* FastAPI retrieves the account-related knowledge-base entry.
* n8n sends a normal Telegram answer.
* A row is added to `conversation_logs`.
* No ticket is created.

### Low-Confidence Escalation

User message:

```text
Do you offer student discounts?
```

Expected behavior:

* The system does not hallucinate unsupported policy details.
* The case is escalated.
* A row is added to `conversation_logs`.
* A row is added to `tickets`.
* Telegram receives an escalation message with a ticket ID.

### Policy-Required Escalation

User message:

```text
Can I get a refund after 20 days?
```

Expected behavior:

* The system answers based on refund policy context.
* The case is escalated because the policy requires human support.
* A ticket row is created.
* Telegram receives an escalation message with a ticket ID.

## Tests

Run tests:

```bash
pytest
```

Or, on Windows without activating the environment:

```bash
.venv/Scripts/python -m pytest
```

The current tests are basic API smoke tests for the MVP. They are useful for checking route availability and response shape, but they do not fully mock external model calls or validate every RAG/escalation path yet.

## Git Hygiene

The following local/generated files should not be committed:

```text
.env
.venv/
chroma_db/
__pycache__/
.pytest_cache/
```

`chroma_db/` is generated from `knowledge_base/` by running:

```bash
python run_ingest.py
```

## Known Limitations

* This is a local demo / portfolio project, not a production-hardened support platform.
* No authentication layer is included.
* No admin dashboard is included.
* No cloud deployment is included.
* No CI/CD pipeline is included.
* No Docker Compose setup is included.
* The tests are intentionally lightweight for MVP scope.
* `retrieved_context` is exposed for debugging and should be hidden or protected in production.
* n8n and FastAPI must remain running locally for the Telegram demo to work.
* Tailscale Funnel is used only as a practical local-demo tunneling option.

## Future Improvements

* Add mocked unit tests for embeddings, chat generation, ChromaDB retrieval, and escalation logic.
* Add production-safe API authentication.
* Hide or restrict `retrieved_context`.
* Add a small admin dashboard for ticket review.
* Add Docker Compose for repeatable local setup.
* Add CI for linting and tests.
* Add observability for workflow failures.
* Add a proper persistent ticket database if the project grows beyond demo scope.

## Screenshots

### FastAPI Docs

![FastAPI Docs](./screenshots/01_fastapi_docs.png.png)

### n8n Workflow

![n8n Workflow](./screenshots/02_n8n_workflow_canvas.png.png)

### Telegram Normal Answer

![Telegram Normal Answer](./screenshots/03_telegram_normal_answer.png.png)

### Telegram Escalation Ticket

![Telegram Escalation Ticket](./screenshots/04_telegram_escalation_ticket.png.png)

### Google Sheets Logs

![Google Sheets Logs](./screenshots/05_google_sheets_conversation_logs.png.png)

### Google Sheets Tickets

![Google Sheets Tickets](./screenshots/06_google_sheets_tickets.png.png)


## About this...

Built a RAG-powered support automation pipeline integrating Telegram, n8n, FastAPI, ChromaDB, OpenRouter APIs, and Google Sheets to answer customer queries from a controlled knowledge base, escalate low-confidence or policy-required cases, generate ticket IDs, and log operational support data.
