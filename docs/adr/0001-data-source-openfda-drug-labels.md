# ADR-0001: openFDA Drug Labels as the primary data source

- **Status:** Accepted
- **Date:** 2026-12-10

## Context

The project is a portfolio-grade RAG service on open medical data. The data source must:

1. be truly open and licensed for reuse without access approval or patient data,
2. support citations at document *and* section level,
3. present real data-platform problems (deduplication, versioning, provenance), not artificial ones,
4. justify hybrid retrieval (lexical + vector) on technical grounds,
5. allow a small, credible evaluation set to be built within days, including unanswerable questions.

Candidates considered: openFDA drug labels (SPL), ClinicalTrials.gov (API v2), PMC Open Access subset, MedlinePlus.

## Decision

Use **openFDA drug product labeling** (Structured Product Labeling, Rx and OTC) as the single primary corpus,
ingested from the openFDA bulk download files (not by paging the live API).

Scope for v1: a defined subset of labels (e.g. prescription labels for a fixed list of active ingredients),
large enough to contain realistic duplicates and multiple label versions, small enough to embed on a laptop CPU.

## Rationale

- **License:** openFDA content is public domain / CC0 unless otherwise noted. Device data containing GMDN
  content is excluded because it is licensed separately.
- **Section structure:** labels are already split into sections (indications, contraindications, warnings,
  dosage, interactions, ...), which gives natural citation targets.
- **Real duplication:** identical label text is published by many repackagers and generic manufacturers,
  so content-hash based deduplication is required rather than decorative.
- **Real versioning:** labels carry a `set_id`, a `version` and an `effective_time`, which map directly onto
  provenance and version tracking.
- **Hybrid retrieval is justified:** drug and ingredient names need exact lexical matching; natural-language
  questions need semantic matching.
- **Evaluation:** most questions have an unambiguous gold section; unanswerable questions are easy to construct.

## Alternatives rejected

- **ClinicalTrials.gov:** strong for structured SQL filters, but results are lists rather than answers,
  eligibility matching drifts toward clinical decision support and is hard to evaluate, and the terms require
  attribution and keeping data current. Kept as a candidate for a later agent tool.
- **PMC Open Access:** licenses must be filtered per article (commercial vs. non-commercial), JATS parsing is
  costly, and "PubMed RAG" is a very common portfolio project with low differentiation.
- **MedlinePlus:** parts of the content are copyrighted, and ingesting copyrighted content into health IT
  systems is explicitly disallowed.

## Consequences

- The corpus reflects the **US market**; this is stated in the README. German product information
  (Fachinformationen) is not used because no openly licensed source is known.
- The corpus is English. German questions are supported via the retrieval layer and evaluated as an
  explicit variant (multilingual vs. English-only embedding model), not assumed to work.
- The README must state clearly that the system is a technical demonstrator, **not a medical device**, and must
  not be used for medical decisions. openFDA itself states its data is not validated for clinical use.
- License and terms are re-checked and recorded (URL + date) for every additional source added later.
