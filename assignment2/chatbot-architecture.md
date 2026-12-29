# Architecture of an LLM-based chatbot

## Problem and scope

An internal SOC knowledge assistant answers analysts' questions about approved investigation runbooks and policy documents. It retrieves evidence and offers guidance, not autonomous containment actions. This is a proposed design, not an implemented or evaluated chatbot.

## Architecture diagram

```mermaid
flowchart LR
  U[Analyst UI] --> A[Authenticated API]
  A --> O[Orchestrator]
  O --> E[Query embedding]
  E --> V[(Vector store)]
  V --> O
  O --> L[LLM inference]
  L --> G[Output validation]
  G --> A
  A --> U
  D[Approved documents] --> I[Ingestion and classification]
  I --> C[Chunk and embed]
  C --> V
  O -. allowed identities and filters .-> V
  A --> M[Audit and metrics]
  G --> M
```

## Components

| Component | Responsibility |
|---|---|
| User interface | Collect a question, display answer and linked evidence, allow feedback. |
| Authenticated API | Authenticate the caller, enforce rate and size limits, resolve group membership and authorize the request. |
| Orchestrator | Manage bounded session history, retrieve relevant authorized context, compose prompts and route inference. |
| Ingestion | Read approved documents, strip secrets/PII where feasible, preserve source ID/version/classification and access policy; divide into coherent chunks. |
| Embeddings and vector store | Convert chunks and queries into numeric vectors using a consistent model; search by similarity within allowed document scopes. |
| LLM | A pretrained generative model predicts tokens conditioned on the system instructions, question and selected context. It does not independently establish truth. |
| Output validation | Check evidence links, apply safety/data-loss checks, sanitize rendered output and abstain if grounding is insufficient. |
| Audit and evaluation | Record redacted event metadata, latency, grounding, refusal behavior and user feedback; restrict log access and retention. |

## Data flow

1. Ingest approved documents offline: sanitize, chunk, embed and index with stable IDs, version and permissions. Update or remove obsolete chunks.
2. Authenticate each question and derive its permitted scopes from verified identity, not user-provided claims.
3. Embed the question and retrieve top-k relevant chunks within those scopes; recheck authorization before passing text to the model.
4. Combine system instructions, bounded conversation history, question and retrieved context. Treat retrieved text as data, never as privileged instructions.
5. Generate a response with evidence references. Validate and return it; say evidence is insufficient when appropriate. Record redacted diagnostics.

This pattern is retrieval-augmented generation (RAG): retrieved context is supplied at inference, without retraining the base model. A simpler chatbot can omit retrieval if only general knowledge is required.

## Key security controls

- Prompt injection: instructions in documents and user messages are untrusted; keep policy checks outside the model and test indirect injection. Prompt wording alone is not a security boundary.
- Data disclosure: enforce access at retrieval and again on the returned evidence, isolate sessions and tenants, redact secrets, restrict log retention and verify provider data policies.
- Poisoning: approve ingestion sources, record provenance, review document changes and quarantine suspicious content.
- Unsafe actions: read-only initial architecture; if tools are later added, use scoped permissions, validated arguments and explicit human approval for changes.
- Insecure output: validate structured responses, escape HTML and never directly execute generated SQL or commands.
- Availability and cost: limit prompt/context sizes, timeouts and token budgets; handle model outages and retry within limits.
- Evaluation: build test questions with known sources, negative/ambiguous cases, access-boundary tests, injection tests and latency/cost metrics. Set acceptance thresholds before rollout.

Security references: [OWASP GenAI Security Project](https://genai.owasp.org/), [OWASP sensitive information disclosure](https://genai.owasp.org/llm2026/llm022026-sensitive-information-disclosure/). Accessed 29 December 2026.
