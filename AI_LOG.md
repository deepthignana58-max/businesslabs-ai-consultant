# AI_LOG.md

## AI-Assisted Development Log

**AI tool used:** ChatGPT  
**Purpose:** Architecture planning, implementation guidance, debugging, and test-case development.

## 1. Useful Prompts

The following prompts summarize the main ways AI assistance was used during development.

1. **Architecture planning:** Help design three modular Python applications using FastAPI, SQLite, and clear separation of responsibilities.

2. **Knowledge retrieval:** Help implement sitemap extraction, resumable article scraping, text chunking, embeddings, and semantic search.

3. **Inbox workflow:** Help build an email-processing workflow that retrieves relevant knowledge, creates drafts, supports human edits, and tracks consecutive unchanged approvals.

4. **Meeting analysis:** Help extract project requirements from meeting transcripts, identify missing information, estimate development effort, and detect scope changes.

5. **Testing and debugging:** Help identify implementation issues, improve API validation, and create pytest cases for approval, persistence, and workflow behavior.

## 2. Example of a Rejected AI Approach

**Suggested approach:** Use a simple similarity score to select the closest knowledge article and always generate an answer from it.

**Why it was rejected:** A high similarity score does not guarantee that the retrieved article contains the answer. This could produce unsupported responses.

**Improvement adopted:** Add a conservative response path. When the system cannot identify a supported answer, it records the question for human escalation instead of presenting an uncertain answer as fact.

## 3. Human Review and Decision-Making

AI-generated suggestions were treated as development assistance, not automatically accepted solutions.

Implementation decisions were checked against the assignment requirements. Particular attention was given to:

- Human approval before email sending.
- Resetting autonomy after an edited draft.
- Preventing duplicate sends.
- Escalating unsupported knowledge questions.
- Requiring approval before finalizing meeting proposals.

## 4. Current Limitations

Claude API integration and model comparison were not completed because API access was unavailable during development. The current prototype uses deterministic logic, templates, and local embedding models in the relevant workflows.

All implementation and evaluation claims should be understood in light of the current prototype and its documented limitations.