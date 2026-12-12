# DESIGN.md

## 1. Project Overview

This project contains three AI-assisted business workflows:

1. **Knowledge Brain:** Collects support documentation, searches relevant information, and provides answers with source references.
2. **Inbox Agent:** Processes customer emails, prepares reply drafts, and supports human review.
3. **Meeting-to-SOW:** Converts client meeting transcripts into project requirements, estimates, and preliminary proposals.

The applications are developed using Python, FastAPI, SQLite, and modular components.

## 2. High-Level Architecture

```text
              Customer / Employee
                      |
       +--------------+--------------+
       |              |              |
  Knowledge Brain  Inbox Agent  Meeting-to-SOW
       |              |              |
  Web Scraper     Knowledge API  Knowledge API
       |              |              |
  SQLite and      Drafting and    Requirement
  Embeddings      Human Review    Extraction
                      |              |
                 Mock Outbox    Scope and Estimates
                                     |
                               Human Approval
```

The Knowledge Brain acts as a shared information source. The Inbox Agent and Meeting-to-SOW services can query its API to retrieve existing platform information.

## 3. Task 1: Knowledge Brain

### Data Collection

The scraper reads the Brilliant Directories Solution Center sitemap and extracts article URLs. It collects article content using HTTP requests and HTML parsing.

The batch scraper uses checkpoints and configurable delays to support resumable scraping and reduce unnecessary requests.

### Data Storage and Retrieval

Article content is stored in SQLite. The ingestion process divides content into overlapping text chunks and generates embeddings using Sentence Transformers (`all-MiniLM-L6-v2`).

When a user submits a question:

1. The question is converted into an embedding.
2. Stored chunks are compared using cosine similarity.
3. Relevant article sections are selected.
4. The answer module checks whether it can provide a supported response.
5. Unsupported questions are recorded for human escalation.

The current implementation uses deterministic extraction and approved feedback reuse. It is not yet a general-purpose LLM-generated RAG system.

### Feedback and Escalation

Human corrections can be stored and approved. Approved corrections can be reused for similar questions. Escalations can be reviewed and resolved through API endpoints.

## 4. Task 2: Inbox Agent

The Inbox Agent accepts incoming email details through a FastAPI endpoint.

### Workflow

1. Receive the sender, subject, and message body.
2. Query the Knowledge Brain for relevant documentation.
3. Prepare a reply draft using available knowledge and response templates.
4. Store the draft for human review.
5. Save the approved or edited response.
6. Track consecutive unchanged approvals by email category.
7. Allow automatic-send eligibility after 20 consecutive unchanged approvals.

### Human Control

Edited drafts reset the consecutive approval count. Duplicate sends are prevented.

The current sending implementation records messages in a SQLite-backed mock outbox. It does not send real emails. Draft generation currently uses templates and approved examples rather than a connected Claude model.

## 5. Task 3: Meeting-to-SOW

This service converts meeting transcripts into preliminary project scope information.

### Workflow

1. Accept a meeting transcript.
2. Extract project goals, requirements, constraints, and missing information.
3. Generate clarification questions when important details are unavailable.
4. Produce preliminary developer-hour estimates.
5. Compare follow-up requests against the original scope.
6. Flag potential out-of-scope additions.
7. Save the proposal for human approval.

The current extraction and estimation logic uses keyword-based rules. Estimates are preliminary and require project manager review.

The service can query the Knowledge Brain to check existing platform information before considering custom development.

## 6. API Design

### Knowledge Brain

- `GET /health`
- `POST /query`
- `GET /escalations`
- `POST /feedback`

### Inbox Agent

- `POST /process-email`
- `GET /reviews/{review_id}`
- `POST /reviews/{review_id}/submit`
- `GET /autonomy/{subject}`
- `POST /reviews/{review_id}/send`
- `POST /reviews/{review_id}/auto-send`
- `GET /sent-emails`

### Meeting-to-SOW

- `POST /meetings/analyze`
- `GET /projects/{project_id}`
- `POST /projects/{project_id}/follow-up`
- `POST /projects/{project_id}/approve`

Pydantic models are used for request validation.

## 7. Technology Choices

| Component | Technology | Purpose |
|---|---|---|
| Language | Python | Application logic |
| API | FastAPI | API services |
| Validation | Pydantic | Request and response validation |
| HTTP | httpx | Service communication |
| Parsing | BeautifulSoup, lxml | Web content extraction |
| Embeddings | Sentence Transformers | Semantic retrieval |
| Database | SQLite | Persistent application data |
| Testing | pytest | Automated workflow tests |

SQLite keeps local development simple. Separate application modules make each workflow easier to test and maintain.

## 8. Reliability and Human Oversight

- Input validation is handled through Pydantic.
- Unsupported knowledge questions can be escalated.
- Scraping progress is checkpointed.
- Human review is required for email drafts.
- Duplicate email sends are prevented in the mock outbox.
- Meeting proposals remain pending until approved.
- Follow-up scope changes are recorded separately from the original scope.

## 9. Known Limitations and Future Improvements

### Current Limitations

- The knowledge scrape is incomplete and requires a full production run.
- The answer generation layer is rule-based, not Claude-powered.
- Email sending uses a mock outbox rather than a real provider.
- Email autonomy classification uses simple subject categories.
- Meeting requirement extraction and effort estimates use heuristics.
- Model comparison and full-scale evaluation have not been completed.

### Future Improvements

- Integrate Claude for grounded answer and draft generation.
- Complete incremental scraping and change detection.
- Add authentication, logging, and stronger confidence calibration.
- Connect a real email provider with safeguards.
- Improve requirement extraction and estimation using evaluated models.
- Expand automated tests with realistic production data.