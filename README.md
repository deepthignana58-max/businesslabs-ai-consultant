# BusinessLabs AI Consultant

A Python-based project containing three connected workflows for business support automation.

## Features

### 1. Knowledge Brain
- Collects support articles from the Brilliant Directories Solution Center.
- Stores article content and semantic embeddings.
- Retrieves relevant information for user questions.
- Supports feedback and human escalation.

### 2. Inbox Agent
- Accepts incoming customer emails.
- Retrieves relevant knowledge from the Knowledge Brain.
- Generates response drafts.
- Supports human approval and edit tracking.
- Tracks eligibility for automatic sending after 20 unchanged approvals.
- Uses a mock outbox for send records.

### 3. Meeting-to-SOW
- Extracts requirements from meeting transcripts.
- Identifies missing information and clarification questions.
- Generates preliminary effort estimates.
- Detects potential out-of-scope follow-up requests.
- Supports human approval of proposals.

## Technology Stack

Python, FastAPI, SQLite, Pydantic, httpx, Sentence Transformers, BeautifulSoup, lxml, pytest.

## Setup

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd businesslabs-ai-consultant

python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:
```bash
pip install -r requirements.txt
```

## Run the Applications

Open three terminal windows with the virtual environment activated.

**Terminal 1: Knowledge Brain**
```bash
uvicorn task1_knowledge_brain.app.main:app --reload --port 8000
```

**Terminal 2: Inbox Agent**
```bash
uvicorn task2_inbox_agent.app.main:app --reload --port 8001
```

**Terminal 3: Meeting-to-SOW**
```bash
uvicorn task3_meeting_scope.app.main:app --reload --port 8002
```

API documentation is available at `/docs` on each service port.

## Run Tests

```bash
pytest -q
```

## Project Documentation

- `DESIGN.md`: Architecture and design decisions.
- `EVALS.md`: Evaluation cases, test results, and limitations.
- `AI_LOG.md`: AI-assisted development notes.

## Current Implementation Notes

This is a working prototype. Knowledge answers and email drafts currently use deterministic logic and templates rather than Claude-generated responses. Email sending is simulated using a mock outbox. Meeting analysis and effort estimates use heuristic rules. See `DESIGN.md` and `EVALS.md` for details.