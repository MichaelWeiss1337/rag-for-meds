# ADR-0004: Data access layer

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

- PostgreSQL with pgvector is the only datastore (ADR-0001).
- ADR-0003 requires an **async** execution path for the API and a **sync** one for the
  ingestion CLI, sharing table definitions and SQL statements.
- mypy runs in strict mode (ADR-0002); query results should be typed without manual casts.
- Ingestion builds a small object graph (label → version → sections → chunks) and needs
  idempotent bulk writes (`INSERT ... ON CONFLICT`).
- The core search queries are PostgreSQL-specific and hand-tuned: hybrid search with
  `tsvector`, HNSW vector search, Reciprocal Rank Fusion in SQL, and `EXPLAIN ANALYZE`
  benchmarks (M2). The SQL itself is part of what the project demonstrates.
- The roadmap requires schema migrations with Alembic (M1).

## Decision

- **SQLAlchemy 2.x with declarative ORM models** (`Mapped[...]`) as the single schema
  definition, used by application code and Alembic alike.
- **psycopg 3** as the single driver for both engines: `create_async_engine` for the API,
  `create_engine` for the CLI, both with the `postgresql+psycopg` dialect.
- **Alembic** for migrations, run synchronously.
- **pgvector-python** for the `vector` column type.
- Connection URLs are built in the database module from the individual settings fields;
  the settings module stays free of SQLAlchemy.

Guardrails:

1. Queries use the 2.0 style (`select(Model).where(...)`); bulk upserts use
   `insert(Model).on_conflict_do_...`.
2. Relationships are declared with `lazy="raise"`; related data is loaded explicitly
   (e.g. `selectinload`). Implicit lazy loading is not allowed.
3. Search and retrieval queries (RRF, `tsvector`, vector distance) are written as Core
   expressions or `text()` and may select only the columns they need.
4. ORM objects do not cross the HTTP boundary and are not used outside the session that
   loaded them. API responses are Pydantic models. There is no separate domain model that
   mirrors every table; use cases that need their own shape (e.g. retrieval hits passed to
   the LLM and to citation checks) get dedicated typed result types.

## Rationale

- `Mapped[...]` models are fully typed, so mypy strict checks attribute access on query
  results; plain Core `Row` objects would need manual typing at every use site.
- The ORM is a layer on top of Core, not a replacement: the same session executes ORM
  queries, Core expressions and raw SQL, so hand-written search SQL stays explicit.
- `lazy="raise"` removes the main async pitfall of ORMs (implicit I/O on attribute access).
- One driver for both paths means one set of connection semantics, types and error classes.
- Alembic autogenerates migrations from the same models.
- SQLAlchemy is the de facto standard in Python backends.

## Alternatives rejected

- **SQLAlchemy Core only:** explicit, but results are weakly typed under mypy strict and
  the ingestion object graph must be assembled by hand.
- **psycopg 3 without SQLAlchemy:** maximally transparent, but no shared schema metadata,
  no Alembic, and result mapping by hand.
- **asyncpg:** fast, but async-only, so the CLI would need a second driver.
- **SQLModel:** couples API models and database models, which this project keeps separate.

## Consequences

- Two engines with separate pools; their configuration lives in one database module.
- Mapping to Pydantic response models and to use-case result types is explicit code.
- Developers need to know both the ORM and Core expression APIs, and when to use which.
- Guardrail 2 must be followed for every new relationship; a missing `lazy="raise"` is a review finding.

## Revisit when

- Profiling shows ORM overhead in hot paths beyond the search queries (move them to Core).
