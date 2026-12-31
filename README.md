# Customer Support Ticket Classifier

An LLM application that classifies a support ticket, sets its priority, routes it to a team and drafts a reply.

## Problem statement
Support systems receive many tickets about billing, technical problems and general queries. Manual classification causes delays and inconsistent replies.

## Objectives
- Classify the ticket and assign a priority
- Choose the routing queue and draft a reply
- Use only the text of the ticket

## Workflow
```mermaid
flowchart LR
    A[Ticket] --> B[Input guardrail and data masking] --> C{Redis cache}
    C -->|hit| H[Result]
    C -->|miss| D[Parallel: category, priority, scope]
    D --> E[Reply routing] --> F[Output guardrail] --> H
```

## Technologies
Python, LangChain (RunnableParallel, RunnableBranch), Gemini, Gradio, Langfuse, Redis.

## Output
`category`, `priority`, `routing_queue`, `response_draft`

## Run
```bash
pip install -r requirements.txt
cp .env.example .env     # add your keys
python app.py            # opens the Gradio app and prints a share link
python evaluate.py       # runs the evaluation
```
Only `GEMINI_API_KEY` is required. Without the Langfuse keys tracing is off, and without `REDIS_URL` caching is off.

## Features
- Input guardrail: empty, very long and prompt injection inputs are rejected
- Email, phone and card numbers are masked before the model, cache and traces see them
- LLM scope check rejects out of scope requests
- Output guardrail replaces replies that contain promises or placeholders
- Redis cache (24 hours) for repeated tickets
- Langfuse traces showing latency and token usage
- Evaluation of accuracy, consistency and reply relevance on synthetic test cases

## Evaluation results
18 synthetic (artificially generated) test tickets, run on 30 December 2026 with `python evaluate.py`. There were no errors.

| Metric | Result | Cases |
|---|---|---|
| Category accuracy | 94% | 18 |
| Priority accuracy | 100% | 14 (cases with one accepted answer) |
| Consistency (same ticket run twice) | 100% | 5 |
| Reply relevance, scored by the LLM | 4.7 / 5 | 14 |

**Area for improvement:** "Dark mode text is a little hard to read" was classified as General instead of Technical. The Technical definition in the prompt could also cover display and readability problems.

The test set is small and the reply relevance score comes from a Gemini model judging Gemini replies, so treat these numbers as an indication.

## Limitations
The guardrails use simple rules plus one LLM check and will not catch every case.

## Demo
Live app: https://customer-support-ticket-classifier-ns5v.onrender.com (first load can take about a minute). Video link: to be added.

## Screenshots
![Redis cache hit](screenshots/cache.png)
![App](screenshots/app.png)
![Langfuse trace](screenshots/langfuse.png)
