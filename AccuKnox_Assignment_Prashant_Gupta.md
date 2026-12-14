# AccuKnox — AI Security Engineer Trainee Assignment

Prashant Gupta
prashantgupta20august@gmail.com · linkedin.com/in/prashantgupta2385 · github.com/prashantgupta2385

---

## Assignment 1 — Scripting & Data Handling

Scripts are in `assignment/scripts/` of the linked repo, each runnable standalone. No exact API/file was specified, so I picked real public ones (noted in each docstring) instead of mocking data.

**1. Books → SQLite** (`books_api_to_sqlite.py`) — uses the [Open Library Search API](https://openlibrary.org/developers/api) (`openlibrary.org/search.json`, free, no key). Pulls `title` / `author_name` / `first_publish_year`, stores in SQLite, prints back. Sample output:
```
Core Python Programming | R. Nageswara Rao | 2016
Black Hat Python | Justin Seitz, Tim Arnold | 2014
Learning Python | Mark Lutz, David Ascher | 1999
```

**2. Scores → chart** (`scores_chart.py`) — no scores API was given, so I used `jsonplaceholder.typicode.com/users` and derived a deterministic score per user id (real HTTP call, reproducible numbers). Average: 75.00.

![scores chart](data/scores_chart.png)

**3. CSV → SQLite** (`csv_to_sqlite.py`) — reads `name,email`, inserts with `INSERT OR IGNORE` against a `UNIQUE` email constraint so re-runs don't duplicate rows. Generates a sample CSV if none exists.

**Most complex Python code:** ingestion + retrieval in the RAG app linked below — [`ingestion.py`](https://github.com/prashantgupta2385/rag_application/blob/main/app/services/ingestion.py), [`retrieval.py`](https://github.com/prashantgupta2385/rag_application/blob/main/app/services/retrieval.py). PDF extraction → chunking → embeddings → pgvector cosine search. Any single step done wrong gives a silently wrong answer, not an error.

**Most complex database code:** Stripe webhook + reconciliation logic from EZ Works (idempotent webhook handling, DB reconciliation, mismatch alerts) — internal/proprietary, can't link, happy to walk through it live. Closest public equivalent: [`document_chunks`](https://github.com/prashantgupta2385/rag_application/blob/main/app/db/models.py) — a pgvector column next to a cascading relational foreign key.

---

## Assignment 2 — Conceptual

**Self-rating**

| Area | Rating | Why |
|---|---|---|
| LLM | A | Shipped LLM extraction in production, built a LangGraph agent app independently, built the RAG pipeline below end to end. |
| AI / agents | B | Can design and build agentic systems; still sharpening judgment on failure modes and safety boundaries — the gap this role would close. |
| Deep Learning | C | No model training/fine-tuning experience — my work is at the API/application layer. |
| ML (classical) | C | Backend/systems is where my hands-on time has gone, not modeling. |

**LLM chatbot architecture** — a real chatbot is a few layers, each a different failure surface:

1. **Interface** — chat UI/API, auth, rate limiting
2. **Input guardrails** — catch prompt injection, flag PII, before anything touches the model
3. **Orchestration** — route to plain LLM call, tool call, or retrieval; hold session state
4. **Retrieval / tools** — embed query → vector search, or pick + call a tool
5. **Generation** — the model call itself: system prompt + assembled context + message
6. **Output guardrails** — is the answer actually grounded in context, or hallucinated?
7. **Memory / logging** — conversation history, telemetry for debugging bad answers

Steps 2 and 6 are the ones skipped first when people just want a demo working — and exactly where real damage shows up later. In the RAG app linked below, steps 4–5 were solid; I went back and added basic versions of 2 and 6 too ([`guardrails.py`](https://github.com/prashantgupta2385/rag_application/blob/main/app/services/guardrails.py)): ingested text gets scanned for injection-style phrasing and flagged chunks are excluded from generation, and answers get a lexical groundedness check before returning. It's a first pass — a reworded injection could slip past a regex scan — but it's the right shape of defense.

**Vector databases** — store embeddings (numeric vectors capturing meaning) and answer "which stored vectors are closest to this query vector" via cosine/dot-product/Euclidean distance, instead of exact-match lookup.

Hypothetical: an internal docs Q&A assistant, a few hundred thousand chunks, company already runs Postgres, and document permissions must stay in sync with retrieval. I'd pick **pgvector** over a dedicated vector DB (Pinecone/Weaviate/Qdrant):

- Permissions and embeddings in one database — a retrieval query can join against an ACL table directly. A separate vector DB means syncing permission state into a second system, which is where stale-permission bugs come from.
- One system to operate, patch, monitor instead of two.
- At that scale, pgvector's HNSW index isn't the bottleneck. I'd switch to a dedicated engine only past tens of millions of vectors or very high-QPS low-latency needs.

This is also the real choice in [`models.py`](https://github.com/prashantgupta2385/rag_application/blob/main/app/db/models.py) below — a `pgvector` column next to the normal relational tables, same reasoning.

---

## Assignment 3 — Project

**Link:** https://github.com/prashantgupta2385/rag_application

A Retrieval-Augmented Generation app: PDF → text extraction (PyMuPDF) → chunking → embeddings → pgvector similarity search → LLM answer grounded in the retrieved chunks, behind FastAPI.

**Why it's hard:**
1. It fails silently — a bad chunk size or wrong distance metric doesn't error, it just returns a confident wrong answer. "Does it work" is a judgment call on quality, not pass/fail.
2. The failure modes are what this role exists to catch — a PDF can hide an instruction in its text, and retrieval will feed it straight to the model unless something's watching. I added a basic guard for this (scan + flag + exclude, plus a groundedness check) — real, but a heuristic, not a solved problem.
3. Every stage has to agree with the next — embedding model at ingest must match at query time, chunk boundaries have to make semantic sense — nothing enforces that but actually understanding the pipeline end to end.
