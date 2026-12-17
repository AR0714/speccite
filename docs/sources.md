# Datasheet sources

Every datasheet referenced in `datasets/*.csv` must be listed here. The PDFs
themselves live in `pdfs/` locally and are **never committed** (they are
copyrighted). Anyone reproducing the benchmark downloads them from the URLs below.

| part number | vendor | datasheet URL | revision letter | date downloaded |
|-------------|--------|---------------|-----------------|-----------------|
| LD1117 | STMicroelectronics | _TODO_ | _TODO_ | YYYY-MM-DD |
| TLV1117 | Texas Instruments | _TODO_ | _TODO_ | YYYY-MM-DD |

## Why the revision letter matters

Vendors silently revise datasheets: same part number, same URL, new PDF. A
revision can change a limit (e.g. a max value tightened after characterization),
add or remove a table row, or shift everything by a page. If we don't pin the
revision, a "wrong" answer might actually be right for the current PDF, and our
page/row citations stop being checkable.

Rules:

- Record the revision exactly as printed (TI: letter suffix on the literature
  number, e.g. `SLVS561x` → `x`; ST: `Rev N` in the footer/revision history).
- The `datasheet_rev` column in the CSV must match the revision recorded here.
- If a vendor publishes a new revision, add a **new row** — don't overwrite the
  old one — and re-check affected questions.
