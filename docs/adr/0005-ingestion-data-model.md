# ADR-0005: Ingestion data model

- **Status:** Approved
- **Date:** 2026-12-21

## Context

M1 ingests openFDA drug labels into PostgreSQL. The findings in
[data-notes.md](../data-notes.md) shape the model:

- An export holds one version per `set_id`; new versions appear only across exports.
- 68–80 % of labels have no `openfda` block, so they have no structured product type or
  active ingredient.
- Three label formats are mixed. Field names do not identify the format reliably.
- Parent sections contain the full text of their subsections (17 % of section characters
  repeat another field of the same label).
- Repackagers and generics publish the same clinical text under different `set_id`s. Labels
  differ in product data, package labels and `how_supplied`, so whole-label duplicates are rare
  (0.4–26 % depending on the identity definition), while 53 % of section texts repeat.
- `json.load` peaks at about 2.5× the file size (1.5–1.7 GB per partition). That fits the
  current development machine (about 8 GB for WSL2), but memory use would then depend on
  partition size and on the machine the pipeline runs on.

The model must support section-level citations (M3), let M2/M4 compare chunking strategies
without re-ingesting, and make re-runs idempotent and interrupted runs resumable.

## Decision

### Scope of the corpus

- Ingest records whose `openfda.product_type` is `HUMAN PRESCRIPTION DRUG` and whose
  `openfda.substance_name` matches an entry of a versioned ingredient list in the repository.
  Combination products are included.
- Non-harmonized labels are skipped and counted in the run report.

### Entities

| Table | Key | Content |
|---|---|---|
| `labels` | `set_id` | Stable product label; harmonized metadata (brand, generic, manufacturer, substances, application numbers) from the latest version |
| `label_versions` | `id` (SPL id), unique `(set_id, version)` | `version` (int), `effective_time` (date), raw record (`jsonb`), provenance: source file, ingest run, openFDA `last_updated` |
| `section_texts` | `content_hash` | Canonical text of a section, stored once (content-addressed) |
| `label_sections` | `(label_version_id, field, position)` | Raw field name, reference to `section_texts`, `contained_in` (field name of the enclosing section in the same version, if any) |
| `ingest_runs` | id | Start, end, status, counters for the report |
| `ingest_run_files` | `(run_id, file_sha256)` | Source file name, status (pending/done/failed), counters |

### Canonical text and hashing

- Canonical section text: drop list elements that are contained in another element of the
  same field, join the rest, normalize whitespace.
- `content_hash` is SHA-256 over the canonical text, not over the JSON structure.
- Tables (`*_table`) are kept in the raw record only; they are not sections in M1.

### Overlapping sections

All text sections are stored, parents and children alike. Containment is recorded in
`contained_in` at ingestion time. M2 decides which level is chunked and embedded and can
compare variants on the same data.

### Reading and checkpoints

- Partitions are read as a stream (`ijson`) directly from the downloaded zip files.
  Records outside the scope are discarded before validation.
- Checkpoint granularity is the source file: a file is marked done after its records are
  committed. A resumed run skips done files; `INSERT ... ON CONFLICT` makes reprocessing of a
  partially written file harmless.

### Validation

- Pydantic models validate identity, versioning and the `openfda` block explicitly. Section
  fields are captured generically as a mapping from field name to list of strings.
- No section is required.
- `effective_time` is parsed explicitly from `YYYYMMDD`. A date in the future is stored and
  counted as a warning.
- `openfda.product_type` must have exactly one entry; anything else is a validation error.
- Invalid records are counted per error type in the run report; they do not abort the run.

## Rationale

- **Section-level deduplication** removes about half of the section rows and 43 % of the
  characters, and therefore of the embedding cost in M2. Label-level deduplication would
  save at most 26 % and depends on a debatable identity definition.
- **Labels and versions stay separate from text:** every label version keeps its own
  provenance (manufacturer, `set_id`, version), which citations need, even when its text is
  shared.
- **Storing parents and children** keeps M1 simple and free of format-specific rules; the
  chunking decision moves to M2, where it can be measured (Recall@k).
- **Raw record as `jsonb`** allows re-deriving sections or tables without downloading again.
  At about 2,500 labels the storage cost is small.
- **Streaming** keeps memory constant regardless of partition size and machine, and discards
  about 87 % of records before they become Python objects. Loading whole partitions would work
  on the development machine today, but ties the pipeline's memory needs to the size of
  openFDA's partitions, which the project does not control.

## Alternatives rejected

- **Deduplicate whole labels:** saves less, and the result depends on which fields count as
  identity (0.4 % vs. 26 %).
- **Store only leaf sections:** no duplicated text, but loses parent-only text (e.g. Highlights
  statements) and needs a parent/child mapping per label format.
- **Store only parent sections:** no duplicated text, but citations become coarse
  ("section 8" instead of "8.1 Pregnancy").
- **`json.load` per partition:** simpler code and fits into current memory, but peaks at
  1.5–1.7 GB per partition and grows with partition size.
- **Include non-harmonized labels:** more coverage, but active ingredients would have to be
  extracted from free text.

## Consequences

- The corpus covers currently listed prescription products only; this is stated in the README.
- Retrieval in M2 must avoid returning a parent and its child for the same query, or chunk only
  one level.
- Several label versions can point to the same section text, so a citation always references
  the label version, not only the text.
- Validation rules (one product type, date format) are checked on every run and reported
  instead of assumed.

## Revisit when

- Non-harmonized labels are needed for coverage.
- M2 shows that table structure matters for retrieval.
