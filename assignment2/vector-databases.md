# Vector databases: designing secure runbook retrieval

## Definition

A vector database stores numerical embeddings of content and retrieves nearby vectors using similarity or distance. For example, a query about investigating repeated authentication failures may retrieve a runbook titled "Account compromise triage" even when the text does not use the same words.

Each record can also carry metadata (document ID, version, team and classification). A nearest-neighbor query ranks candidate vectors using a metric such as cosine similarity. Exact search compares every eligible vector; approximate nearest-neighbor (ANN) indexing trades some recall for faster retrieval. Embeddings are not encryption and similarity is not authorization.

## Hypothetical problem

A SOC team is building a read-only internal RAG assistant for approved runbooks and policies. Assume 50,000 text chunks, 768-dimensional embeddings, 30 analysts, and an existing managed PostgreSQL instance. Documents have team-based access restrictions, versions and deletion requirements. A pilot target is retrieval p95 below 500 ms and recall@5 at least 0.90 against a curated set; cross-team unauthorized retrieval must be zero in the access-control test suite. These are requirements, not measured outcomes.

## Comparison

| Option | Why it fits | Trade-off |
|---|---|---|
| PostgreSQL + pgvector | Vector search alongside existing relational document metadata and access policies. Exact search by default; optional HNSW or IVFFlat indexes. | ANN filtering can reduce returned results; tune indexing and test recall/latency. Vector workload may compete with ordinary queries. |
| Qdrant | Specialized vector service supporting payload conditions and payload indexes, useful for filtered similarity search. | Adds a service and operational/authentication boundary; synchronization with a relational permission store needs deliberate design. |

## Recommendation

Use **pgvector** for this specific pilot. Existing PostgreSQL infrastructure and relational permission/version metadata reduce operational complexity and enable transactional document updates. Begin with exact vector search over the authorized subset and measure; introduce HNSW only if p95 latency misses the target and recall remains acceptable. Qdrant becomes more attractive if vector volume or throughput increases enough to justify a dedicated service.

Implementation concept: keep documents, chunks and grants in relational tables; associate each chunk with a fixed-dimension embedding. Derive authorized teams server-side and filter by the document's access policy and current version before ranking. Use least-privilege DB roles and carefully designed row-level security as defense in depth. Never accept a user-provided tenant ID as proof of access. Delete superseded chunks, re-embed when the model changes and handle indexing/backups with documented privacy controls.

Validation plan: annotate relevant chunks for a fixed evaluation set; measure recall@5, p95 latency under expected concurrency, update/delete behavior and resource growth. Test unauthorized queries and stale authorization. Compare exact search with ANN rather than promising performance without data.

## Primary sources

Accessed 29 December 2026.

1. pgvector, official project documentation: [vector search, indexing and filtering](https://github.com/pgvector/pgvector#filtering).
2. Qdrant, official docs: [Filtering](https://qdrant.tech/documentation/search/filtering/) and [Payload](https://qdrant.tech/documentation/concepts/payload/).
3. PostgreSQL, official docs: [Row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).
