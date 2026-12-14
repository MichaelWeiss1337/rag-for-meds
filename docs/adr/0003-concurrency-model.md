# ADR-0003: Concurrency model (sync vs. async)

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

FastAPI supports both `def` and `async def` endpoints. Python's async model differs
from languages such as C#: all coroutines share **one event loop in one thread**, similar to JavaScript in Node.js. A blocking call inside
`async def` (synchronous I/O, a sync database driver, CPU-heavy work) stalls every
in-flight request, not just its own. Plain `def` endpoints avoid this by running in a
threadpool (40 threads by default), at the cost of one thread per concurrent request.

The workloads across the roadmap differ:

| Milestone | Workload | Profile |
|-----------|----------|---------|
| M1 Ingestion (CLI) | Download, parse, batch inserts, resumable runs | Sequential batch job |
| M2 `/search` | Database queries | Short I/O (milliseconds) |
| M2 Embeddings | Local model or HTTP call to Ollama | CPU/GPU-bound or I/O |
| M3 `/ask` | LLM calls, possibly streamed | Long I/O (seconds) |

The ingestion pipeline mostly **writes** to the database; the API mostly **reads**.
Little data-access code is shared between the two.

## Decision

- **API: async throughout.** Endpoints are `async def`; database access and LLM calls use
  async clients (database driver chosen in ADR-0004).
- **Ingestion CLI: synchronous.** It runs as a separate process with its own synchronous
  database engine.
- Table definitions and SQL statements are shared; only their execution differs.
- No blocking calls inside `async def`. CPU-bound work (e.g. local embeddings) is offloaded
  with `run_in_threadpool` / `asyncio.to_thread`.

## Rationale

- `/ask` spends seconds waiting on LLM responses and may stream them. This is the case
  async is designed for: many concurrent waits without one thread per request.
- The ingestion job is sequential. Synchronous code is easier to read, debug, interrupt
  and resume from checkpoints; async would add complexity without throughput gain.
- Because the read path (API) and the write path (CLI) barely overlap, maintaining one
  sync and one async execution path costs little.

## Alternatives rejected

- **Fully synchronous:** simplest, but every `/ask` holds a thread for the full duration
  of the LLM call, and streaming responses tie up threads further.
- **Fully asynchronous, including the CLI:** a single code path, but async brings no benefit
  to a sequential batch job and makes the ingestion code harder to follow.

## Consequences

- Two database engines / session factories: async for the API, sync for the CLI.
- Blocking calls in `async def` are a bug class; ruff's `ASYNC` rules catch common cases,
  code review catches the rest.
- CPU-bound work in the API must be offloaded explicitly.
- Database integration tests for the API need async fixtures (anyio pytest plugin);
  `TestClient`-based tests stay unchanged.

## Revisit when

- The CLI and the API start sharing significant data-access code.
- Ingestion becomes I/O-bound enough (e.g. many small downloads) that concurrency would help.
