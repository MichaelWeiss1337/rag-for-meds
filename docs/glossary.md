# Glossary

Terms used in the data notes, ADRs and code. Field names from openFDA are written in `code`.

## Regulatory and product terms

**Active ingredient / substance**
: The pharmacologically active component of a drug product. openFDA lists it per product in
  `openfda.substance_name` (e.g. `METFORMIN HYDROCHLORIDE`), including the salt form.

**Application number**
: The FDA approval under which a product is marketed, in `openfda.application_number`.
  Prefixes: `NDA` (new drug application, usually the originator), `ANDA` (abbreviated NDA, generic),
  `BLA` (biologics license application).

**Boxed warning**
: The most serious warning in a prescription label, printed inside a black box
  (`boxed_warning`). Often called "black box warning".

**Combination product**
: A product with more than one active ingredient (e.g. amoxicillin/clavulanate).
  `substance_name` then has several entries.

**Generic drug**
: A drug approved as equivalent to an originator product, usually under an ANDA. Its label text
  largely follows the originator's label.

**Kit**
: A product that bundles several drug products in one package. Its label can contain separate
  sections for each component.

**NDC (National Drug Code)**
: The US identifier for a drug product (`product_ndc`, e.g. `25208-901`) and its packages
  (`package_ndc`, e.g. `25208-901-04`). The NDC Directory lists all currently marketed products.

**OTC (over the counter)**
: Drugs sold without prescription. Their labels use the "Drug Facts" format.
  `product_type`: `HUMAN OTC DRUG`.

**Repackager**
: A company that buys a drug from a manufacturer, repackages it (e.g. into smaller units for
  pharmacies or hospitals) and publishes its own label under its own `set_id`. The clinical text
  is usually identical to the source label.

**Rx (prescription drug)**
: Drugs that require a prescription. Labels state "Rx only".
  `product_type`: `HUMAN PRESCRIPTION DRUG`.

**UNII (Unique Ingredient Identifier)**
: FDA's identifier for a substance (`openfda.unii`), independent of name and spelling.

## Label formats

**Drug Facts**
: The standardized format of OTC labels, with sections such as `purpose`, `stop_use`,
  `ask_doctor`, `keep_out_of_reach_of_children`.

**Highlights of Prescribing Information**
: The half-page summary at the start of a PLR label. openFDA includes some of its statements
  at the start of parent sections, e.g. "Lactation: Breastfeeding is not recommended. ( 8.2 )".

**Old format (non-PLR)**
: The prescription label format before PLR, with sections such as `warnings`, `precautions`,
  `nursing_mothers`. Subsections are often collected under `precautions`.

**PLR format (Physician Labeling Rule)**
: The prescription label format introduced by the FDA in 2006 and required for newer drugs;
  older labels may still use the old format. Numbered
  sections (1 Indications and Usage … 17 Patient Counseling Information) with subsections
  such as "8.1 Pregnancy".

## openFDA and SPL

**Bulk download / export / partition**
: openFDA publishes the full drug label dataset as a set of zipped JSON files (partitions).
  Each partition holds up to 20,000 records. An export is the set of all partitions with the
  same `meta.last_updated`.

**`effective_time`**
: The date from which a label version applies, as `YYYYMMDD`.

**Harmonization / harmonized label**
: openFDA matches each label against other FDA datasets (mainly the NDC Directory) and adds
  the results as the `openfda` block (brand and generic name, manufacturer, substances,
  product type, NDCs, …). A label is *harmonized* if this block is not empty. Labels without a
  match keep an empty block.

**openFDA**
: FDA's public API and download service for drug, device and food data. Its content is public
  domain / CC0 unless noted otherwise (see ADR-0001).

**Section / field**
: A top-level field of a label record holding text, e.g. `indications_and_usage`. Each section
  field is a list of strings. Fields ending in `_table` hold the tables of a section as HTML.

**`set_id`**
: Identifies a label over time. All versions of one label share the same `set_id`.

**SPL (Structured Product Labeling)**
: The XML standard in which manufacturers submit labels to the FDA. openFDA converts SPL
  documents into the JSON records of the export.

**SPL id (`id`)**
: Identifies one concrete SPL document, i.e. one version of a label.

**`version`**
: The version number of a label within its `set_id`. Delivered as a string; compare numerically.

## Project terms

**Canonical text**
: The text of a section as used for hashing and length statistics: list elements that are
  contained in another element of the same field are dropped, the rest are joined and
  whitespace is normalized.

**Content hash**
: SHA-256 over the canonical text of a section. Identical texts have the same hash.

**Content-addressed storage**
: Storing each distinct text once, keyed by its content hash. Label versions reference the
  text instead of holding a copy.

**Corpus subset**
: The labels ingested by this project: harmonized prescription labels whose substances match
  the ingredient list in the repository.

**Parent / child section**
: A parent section contains the full text of its subsections, e.g. `use_in_specific_populations`
  (8) contains `pregnancy` (8.1). The JSON does not show this; both are top-level fields.
