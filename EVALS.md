# EVALS.md

## 1. Evaluation Approach

This project contains three workflows:

1. Knowledge Brain: article scraping, retrieval, answers, citations and escalation.
2. Inbox Agent: email drafting, human review, approved examples and autonomy controls.
3. Meeting-to-SOW: requirement extraction, clarification, estimates and scope comparison.

Test status:
- PASS: Executed and passed.
- PENDING: Defined but not yet executed.
- NOT IMPLEMENTED: Capability is not currently supported.

Unexecuted tests are not reported as successful.

---

## 2. Task 1: Knowledge Brain

| ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| KB01 | Extract support sitemap URLs | Article URLs are extracted | PENDING |
| KB02 | Scrape valid article | Title and content are extracted | PENDING |
| KB03 | Scrape invalid URL | Error is handled safely | PENDING |
| KB04 | Process multiple articles | Batch processing completes | PENDING |
| KB05 | Resume interrupted scraping | Processed URLs are skipped | PENDING |
| KB06 | Detect unchanged sitemap | No false changes | PENDING |
| KB07 | Detect new article URL | New URL is identified | PENDING |
| KB08 | Detect removed URL | Removed URL is identified | PENDING |
| KB09 | Import articles | Records are stored in SQLite | PENDING |
| KB10 | Generate text chunks | Overlapping chunks are created | PENDING |
| KB11 | Search mailbox information | Relevant content is retrieved | PENDING |
| KB12 | Search domain configuration | Relevant article is retrieved | PENDING |
| KB13 | Ask unrelated question | System avoids inventing an answer | PENDING |
| KB14 | Ask question with no reliable result | Human escalation is requested | PENDING |
| KB15 | Retrieve source information | Source details are returned | PENDING |
| KB16 | Submit expert feedback | Feedback is saved | PENDING |
| KB17 | Approve expert feedback | Feedback becomes reusable | PENDING |
| KB18 | Ask similar question after approval | Approved correction can be reused | PENDING |
| KB19 | Retrieve pending escalations | Pending records are returned | PENDING |
| KB20 | Resolve escalation | Escalation status is updated | PENDING |

### Implementation observations

- Sitemap extraction, article scraping and checkpoint-based batch processing are implemented.
- SQLite stores articles, chunks, feedback and escalations.
- Retrieval uses Sentence Transformers with all-MiniLM-L6-v2.
- Answer generation currently uses deterministic extraction and approved-feedback reuse.
- It is not a general-purpose Claude-generated RAG system.
- Similarity thresholds are heuristic and have not been formally calibrated.
- A complete scrape of all discovered articles has not been verified.

The 20 test cases above are planned evaluations. Their individual results have not yet been recorded.

---

## 3. Task 2: Inbox Agent

| ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| IA01 | Open API | API responds successfully | PASS |
| IA02 | Submit valid customer email | Draft and review record are created | PASS |
| IA03 | Submit email with relevant knowledge | Draft includes answer and sources | PENDING |
| IA04 | Submit email without reliable answer | Safe fallback requests human review | PENDING |
| IA05 | Submit empty email body | Invalid input is rejected | PENDING |
| IA06 | Submit invalid sender address | Validation rejects request | PENDING |
| IA07 | Retrieve existing review | Review details are returned | PENDING |
| IA08 | Retrieve nonexistent review | Not-found response is returned | PENDING |
| IA09 | Approve unchanged draft | Approval is recorded | PASS |
| IA10 | Edit draft before approval | Edited content is stored | PASS |
| IA11 | Reject draft | Rejection is recorded | PENDING |
| IA12 | Submit review twice | Duplicate review is prevented | PENDING |
| IA13 | Submit empty final draft | Empty content is rejected | PENDING |
| IA14 | Reach 20 unchanged approvals | Auto-send eligibility is enabled | PASS |
| IA15 | Edit draft during approval streak | Approval streak resets | PASS |
| IA16 | Auto-send before eligibility | Automatic sending is blocked | PENDING |
| IA17 | Send rejected email | Sending is blocked | PENDING |
| IA18 | Manually send approved email | Record appears in mock outbox | PENDING |
| IA19 | Send same review twice | Duplicate sending is prevented | PENDING |
| IA20 | Retrieve sent email records | Mock outbox records are returned | PENDING |

### Implementation observations

- Email drafting uses the Task 1 knowledge API.
- Approved human examples can influence greeting and sign-off.
- Human reviews and approval streaks are stored in SQLite.
- Automatic-send eligibility requires 20 consecutive unchanged approvals for a subject-derived category.
- Sending currently records emails in a mock outbox. It does not deliver real emails.
- Draft generation currently uses templates and retrieved knowledge, not Claude-generated replies.

### Verified automated tests

Five existing automated tests passed:

1. Home endpoint.
2. Email processing creates a draft.
3. Human approval updates the review.
4. Twenty unchanged approvals enable eligibility.
5. Edited draft resets the approval streak.

Additional manual observations:
- Manual sending was recorded in the mock outbox.
- Duplicate sending was rejected.
- Automatic sending before eligibility was rejected.

---

## 4. Task 3: Meeting-to-SOW

| ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| MS01 | Analyze student portal meeting | Requirements are extracted | PASS |
| MS02 | Analyze healthcare meeting | Appointment requirements are extracted | PASS |
| MS03 | Analyze e-commerce meeting | E-commerce requirements are extracted | PENDING |
| MS04 | Submit empty transcript | Request is rejected | PASS |
| MS05 | Transcript without clear goal | Goal clarification is requested | PENDING |
| MS06 | Transcript without requirements | Missing requirements are identified | PENDING |
| MS07 | Transcript without budget | Budget clarification is requested | PENDING |
| MS08 | Transcript without deadline | Timeline clarification is requested | PENDING |
| MS09 | Transcript without platform details | Platform clarification is requested | PENDING |
| MS10 | Analyze multiple requirements | Multiple requirements are extracted | PENDING |
| MS11 | Generate preliminary SOW | Scope and estimates are returned | PENDING |
| MS12 | Estimate login requirement | Backend estimate is assigned | PENDING |
| MS13 | Estimate dashboard requirement | Full-stack estimate is assigned | PENDING |
| MS14 | Estimate integration requirement | Backend estimate is assigned | PENDING |
| MS15 | Check existing platform knowledge | Available knowledge can be included | PENDING |
| MS16 | Add mobile application | Potential scope change is identified | PASS |
| MS17 | Add loyalty points | Potential scope change is identified | PASS |
| MS18 | Add delivery tracking | Potential scope change is identified | PASS |
| MS19 | Add accounting integration | Potential scope change is identified | PASS |
| MS20 | Approve generated SOW | Human approval is recorded | PENDING |

### Implementation observations

- Transcript analysis extracts goals, requirements, constraints and clarification questions using rules and keywords.
- Estimates use fixed hour values and role assignments based on requirement keywords.
- Follow-up comparison recognizes a fixed set of additional features.
- Potential scope changes are flagged for human review.
- Project records and approval state are stored in SQLite.
- The implementation does not yet perform advanced semantic scope reasoning.

### Verified automated tests

Five existing automated tests passed:

1. Student portal requirement extraction.
2. Healthcare requirement extraction.
3. E-commerce follow-up identifies four additional features.
4. Original scope remains unchanged after follow-up.
5. Empty transcript is rejected.

---


### 50-Email Batch Evaluation

A separate batch evaluation was executed using `sample_emails.json` and `evaluate_sample_emails.py`.

| Metric | Observed Result |
|---|---:|
| Customer emails submitted | 50 |
| Successful API responses | 50 |
| Drafts created | 50 |
| API failures | 0 |
| Human review required | Yes |

All 50 scenarios completed successfully at the API level. This verifies request processing and draft creation, not factual answer accuracy or customer-readiness.

Detailed per-email results are stored in `task2_inbox_agent/data/evaluation_results.json`.
## 5. Model Comparison

A formal model comparison has not been completed.

| Model or Approach | Current Usage | Status |
|---|---|---|
| all-MiniLM-L6-v2 | Knowledge retrieval embeddings | Implemented |
| Deterministic rules and templates | Answer generation, email drafting and meeting analysis | Implemented |
| Claude | Intended central reasoning and generation model | Not integrated or evaluated |

The Claude API was not configured. Therefore, no Claude-versus-alternative accuracy, latency or cost figures are claimed.

---

## 6. Quality, Latency and Cost Measurement

A complete benchmark has not yet been conducted.

Metrics planned for evaluation:

- Retrieval quality: Correct knowledge article appears in search results.
- Answer correctness: Response is supported by retrieved evidence.
- Citation quality: Sources support the answer.
- Escalation quality: Uncertain requests are sent for human review.
- Draft quality: Email replies are accurate and relevant.
- Autonomy safety: Automatic sending is blocked until eligibility.
- Extraction quality: Meeting requirements and constraints are captured.
- Scope accuracy: New requirements are identified correctly.
- Latency: Time taken by each workflow.
- Cost: Model and API costs when external model calls are configured.

No numerical accuracy, latency or cost claims are made without measurements.

---

## 7. Known Limitations and Future Improvements

1. Integrate Claude for reasoning and generation workflows.
2. Expand Knowledge Brain beyond fixed extraction patterns.
3. Complete and verify the full article scrape.
4. Improve email categorization.
5. Integrate a real email provider with appropriate safety checks.
6. Implement autonomy quality monitoring and withdrawal rules.
7. Improve meeting transcript extraction and scope comparison.
8. Expand automated and human-reviewed evaluation datasets.
9. Measure accuracy, latency and cost through repeatable experiments.

**Evaluation principle:** Only tests that have actually been executed with recorded outcomes should be reported as completed results.

