# Workflow: Customer Support Ticket Classifier

## 1. Problem understanding
| Question | Answer |
|---|---|
| Problem | Support systems receive many tickets about billing, technical issues and general queries. Manual classification is slow and inconsistent. |
| Who faces it | Customer support teams and the customers waiting for them |
| Solution | An LLM application that classifies each ticket, sets priority, routes it and drafts a reply |
| Role of the LLM | Understand free text, classify it and write the reply |
| Expected output | `category`, `priority`, `routing_queue`, `response_draft` |

## 2. Workflow diagram
```mermaid
flowchart TD
    A["Ticket text"] --> B{"Input guardrail"}
    B -->|"empty, too long or injection"| X["Rejected: manual review"]
    B -->|"valid"| C["Mask email, phone and card numbers"]
    C --> D{"In Redis cache?"}
    D -->|"yes"| R["Return saved result"]
    D -->|"no"| E["RunnableParallel"]
    E --> F["Category chain"]
    E --> G["Priority chain"]
    E --> H["Scope chain"]
    F --> I{"RunnableBranch"}
    G --> I
    H --> I
    I -->|"out of scope or injection"| X
    I -->|"High priority"| J["Urgent reply chain"]
    I -->|"General"| K["Friendly reply chain"]
    I -->|"other"| L["Standard reply chain"]
    J --> M["Output guardrail"]
    K --> M
    L --> M
    M --> N["Routing queue, save to cache, result"]
```

## 3. Components
| Step | Component | File |
|---|---|---|
| Model setup | Gemini with a fallback model and rate limit (`init_chat_model`) | `pipeline.py` |
| Prompts and parsers | `ChatPromptTemplate`, Pydantic structured output, `StrOutputParser` | `pipeline.py` |
| Parallel analysis | `RunnableParallel`, `RunnablePassthrough` | `pipeline.py` |
| Conditional routing | `RunnableBranch` | `pipeline.py` |
| Guardrails | Input rules, data masking, LLM scope check, output check | `guardrails.py`, `pipeline.py` |
| Caching | Redis, results kept for 24 hours | `cache.py` |
| Interface and deployment | Gradio with a share link from Google Colab | `app.py` |
| Observability | Langfuse traces | `pipeline.py` |
| Evaluation | Accuracy, consistency and reply relevance | `evaluate.py` |

## 4. Routing queues
| Category | Queue |
|---|---|
| Billing | Billing Team |
| Technical | Technical Support |
| Account | Account Team |
| General | General Support |

High priority tickets are also marked for human review.

## 5. Testing
18 synthetic tickets in `data/test_cases.jsonl`, run on 30 December 2026.

| Metric | Result |
|---|---|
| Category accuracy | 94% |
| Priority accuracy | 100% (14 cases) |
| Consistency | 100% (5 cases) |
| Reply relevance (LLM judge) | 4.7 / 5 |

**Issue found:** a dark mode readability ticket was classified as General instead of Technical.
