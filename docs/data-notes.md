# Data notes: openFDA drug labels

Findings from exploring the openFDA drug label bulk export before designing the ingestion
pipeline (M1). The numbers come from `notebooks/01_explore_openfda_labels.ipynb`.

- **Export:** `last_updated` 2026-12-16, 14 partitions (`drug-label-00NN-of-0014.json`).
- **Partitions examined:** 1, 8, 10 and 13. Single-partition numbers refer to partition 10
  unless stated otherwise.
- **How to run:** `uv run --with jupyter --with pandas --with psutil jupyter lab`, with the
  partitions in `data/raw/`.

Terms such as *harmonized*, *SPL*, *PLR* or *OTC* are explained in the [glossary](glossary.md).

These are observations on a sample, not guarantees from openFDA. Where the pipeline relies
on one of them, it validates it and reports violations (see [ADR-0005](adr/0005-ingestion-data-model.md)).

## File format and size

- Each partition is one JSON object: `meta` (incl. `last_updated`) and `results` (20,000 records).
- Unpacked partitions are 590–650 MB; all 14 together are about 8.5 GB.
- Peak RSS of `json.load` is about 2.5× the file size (1.5–1.7 GB per partition, measured with
  `/usr/bin/time -v`). For comparison: the development environment (WSL2 on a 16 GB laptop)
  gives the Linux VM about 8 GB by default, shared with Docker and Postgres.

## Identity and versions

- `set_id` identifies a product label over time, `id` one concrete SPL document (= one version).
- **A partition contains exactly one record per `set_id`** (partition 10: 20,000 records,
  20,000 distinct `set_id`s and `id`s). An export is a snapshot of the current version;
  new versions only become visible across exports.
- `version` and `effective_time` are strings. `version` must be compared numerically
  (`"10" < "4"` as strings). `effective_time` is `YYYYMMDD`, not ISO 8601.
- `effective_time` ranges from 1987 to 2027. One harmonized label (AGGRASTAT, version 4) has
  `20270101`, i.e. it is dated ahead and not yet effective.

## Harmonization (`openfda` block)

- The `openfda` block is added by openFDA when the label matches other FDA datasets
  (mainly the NDC directory). It is present in every record but **empty in 68–80 %**
  (partition 1: 80 %, partition 10: 68 %).
- Harmonized labels are predominantly recent (85–90 % have `effective_time` ≥ 2023).
  Missing harmonization is not explained by age alone: there are many recent labels without it.
- Every harmonized record has **exactly one `product_type`** (partitions 1 and 10).
  Partition 10: 3,755 `HUMAN OTC DRUG`, 2,602 `HUMAN PRESCRIPTION DRUG`, 12 `PLASMA DERIVATIVE`.
- **The harmonized filter also drops prescription labels.** Using a heuristic
  (`contraindications` section or "Rx only" in the text; 98 % recall on harmonized Rx labels),
  about 4,500 of the 13,631 non-harmonized labels in partition 10 look like prescription labels.
  The corpus therefore covers currently listed products, not all prescription labels.

## Label formats and fields

- About 130 distinct top-level fields; all section fields are lists of strings.
- Three formats are mixed, recognizable by their section names:
  - OTC "Drug Facts" (`purpose`, `keep_out_of_reach_of_children`, `stop_use`, `ask_doctor`, ...)
  - Prescription, PLR format (`warnings_and_cautions`, `dosage_forms_and_strengths`,
    `use_in_specific_populations`, `boxed_warning`, ...)
  - Prescription, old format (`warnings`, `precautions`, `general_precautions`,
    `nursing_mothers`, `labor_and_delivery`, ...)
- Field names do not reliably identify the format: 22 of 2,602 prescription labels contain
  OTC-style sections, and `nursing_mothers` holds "8.2 Lactation" in PLR labels.
  `openfda.product_type` is the reliable criterion.
- The export also contains veterinary and device labels (`veterinary_indications`,
  `intended_use_of_the_device`, `alarms`, ...). They are excluded by the product type filter.
- No section is present in every prescription label: about 120 of 2,602 have no
  `indications_and_usage`.

## Text content

- **Sections overlap within a label.** Parent sections contain the full text of their
  subsections in 88–99 % of cases (prescription labels, partition 10), for example
  `use_in_specific_populations` ⊃ `pregnancy`, `pediatric_use`, `geriatric_use`;
  `clinical_pharmacology` ⊃ `pharmacokinetics`, `mechanism_of_action`, `pharmacodynamics`;
  `nonclinical_toxicology` ⊃ `carcinogenesis_and_mutagenesis_and_impairment_of_fertility`;
  in the old format `precautions` ⊃ `pregnancy`, `pediatric_use`, `drug_interactions`, ...
  17 % of all section characters repeat another field of the same label (subset, see below).
- Parent sections can contain text that is in no child, e.g. the short "Highlights" statements
  ("Lactation: Breastfeeding is not recommended. ( 8.2 )").
- Section numbers are part of the text ("8 USE IN SPECIFIC POPULATIONS", "8.1 Pregnancy").
- **Multiple list elements in one field** are rare (up to 6 % per section, except
  `spl_unclassified_section` with 19 %). Mostly element 1 is the
  whole section and the following elements are its subsections ("nested"); a naive join then
  duplicates text. Some fields have independent elements (e.g. kits, `spl_unclassified_section`).
- Whitespace normalization changes almost nothing (1 of 6,133 `indications_and_usage` texts).
- `*_table` fields contain HTML tables. Their content also appears, without structure, in the
  plain text of the section.
- Images, figures and equations are missing; the text contains placeholders
  (`equation-1`, `figure1`, `structure`). Content that only exists in an equation (e.g. dose
  calculations) cannot be answered from the corpus.

## Section lengths

Characters per section after removing nested duplicates, harmonized prescription labels
of the ingredient subset (4 partitions, 725 labels):

| Section | n | Median | P95 | Max |
|---|---:|---:|---:|---:|
| indications_and_usage | 724 | 1,573 | 3,677 | 10,459 |
| dosage_and_administration | 723 | 4,593 | 10,692 | 11,624 |
| warnings_and_cautions | 531 | 7,617 | 13,969 | 28,918 |
| warnings | 194 | 5,487 | 11,689 | 11,962 |
| boxed_warning | 341 | 838 | 2,740 | 10,404 |
| adverse_reactions | 719 | 4,814 | 10,252 | 22,866 |
| contraindications | 719 | 508 | 1,009 | 2,592 |
| drug_interactions | 657 | 3,760 | 9,114 | 23,937 |
| clinical_pharmacology | 698 | 7,488 | 14,430 | 25,808 |
| clinical_studies | 466 | 7,984 | 21,191 | 34,131 |
| description | 719 | 1,205 | 2,208 | 3,936 |
| overdosage | 655 | 796 | 2,043 | 3,174 |
| pediatric_use | 580 | 897 | 3,537 | 5,440 |
| pregnancy | 574 | 2,593 | 7,637 | 9,836 |

At about 4 characters per token, many sections exceed a 512-token embedding window
(about 2,000 characters). Chunking (M2) needs a level below the section.

## Duplicates

Subset: harmonized prescription labels with one of 12 active ingredients, partitions 1, 8, 10
and 13 (725 labels).

**Label level.** Whether two labels count as identical depends on which fields form their
identity:

| Identity | Redundant labels |
|---|---:|
| All fields (JSON) | 0 % |
| Text sections only | 0.4 % |
| Without packaging and manufacturer sections | 22.5 % |
| Additionally without `description` | 25.6 % |

Product data, package labels and `how_supplied` (NDC numbers, pack sizes) differ for every
repackager. The largest group is 17 levothyroxine labels from five repackagers.

**Section level.** Storing each distinct section text once saves **53 % of section rows and
43 % of characters**. Savings are highest for standard sections
(`mechanism_of_action` 80 %, `nursing_mothers` 78 %, `nonclinical_toxicology` 75 %)
and close to zero for `how_supplied` (1.5 %).

## Subset

Ingredient matching uses `openfda.substance_name`, which lists every active substance of a
product. Combination products are therefore included (e.g. amoxicillin/clavulanate: 44 labels,
lisinopril/hydrochlorothiazide: 16).

| Ingredient | Labels (4 of 14 partitions) |
|---|---:|
| amoxicillin | 102 |
| gabapentin | 101 |
| metformin | 89 |
| levothyroxine | 77 |
| ibuprofen | 69 |
| prednisone | 67 |
| atorvastatin | 66 |
| lisinopril | 59 |
| sertraline | 49 |
| albuterol | 26 |
| warfarin | 18 |
| apixaban | 2 |

Extrapolated to all 14 partitions: about 2,500 labels.

## Open questions

- Is a label with a future `effective_time` the current version? (Stored with a warning for now.)
- Do `*_table` fields need structure-aware chunking, or is the plain text sufficient? (M2)
- Can the same `set_id` appear in two different partitions of one export? (Checked during the
  first full run.)
