# Datasheet sources

Every datasheet referenced in `datasets/*.csv` must be listed here. The PDFs
themselves live in `pdfs/` locally and are **never committed** (they are
copyrighted). Anyone reproducing the benchmark downloads them from the URLs below.

| part | vendor | datasheet URL | revision | date downloaded | pages |
|------|--------|---------------|----------|-----------------|-------|
| LM1117 | Texas Instruments | https://www.ti.com/lit/ds/symlink/lm1117.pdf | SNOS412Q | 2026-12-17 | 47 |
| LM1117-Q1 | Texas Instruments | https://www.ti.com/lit/ds/symlink/lm1117-q1.pdf | SBVS468B | 2026-12-17 | 33 |
| TLV1117 | Texas Instruments | https://www.ti.com/lit/ds/symlink/tlv1117.pdf | SLVS561O | 2026-12-17 | 56 |
| TPS7A02 | Texas Instruments | https://www.ti.com/lit/ds/symlink/tps7a02.pdf | SBVS277C | 2026-12-17 | 48 |
| TPS7A47 | Texas Instruments | https://www.ti.com/lit/ds/symlink/tps7a47.pdf | SBVS204G | 2026-12-17 | 32 |
| NCP1117 | onsemi | https://www.onsemi.com/download/data-sheet/pdf/ncp1117-d.pdf | Rev. 31 | 2026-12-17 | 20 |
| NCV8705 | onsemi | https://www.onsemi.com/download/data-sheet/pdf/ncv8705-d.pdf | Rev. 10 | 2026-12-17 | 24 |
| NCP718 | onsemi | https://www.onsemi.com/download/data-sheet/pdf/ncp718-d.pdf | Rev. 11 | 2026-12-17 | 10 |
| NCP730 | onsemi | https://www.onsemi.com/download/data-sheet/pdf/ncp730-d.pdf | Rev. 7 | 2026-12-17 | 33 |
| NCP177 | onsemi | https://www.onsemi.com/download/data-sheet/pdf/ncp177-d.pdf | Rev. 8 | 2026-12-17 | 12 |

Notes on the table:

- `revision` is quoted verbatim from page 1 of the PDF. TI prints it as the
  literature number with a revision letter (`SNOS412Q`), repeated in every page
  footer. onsemi prints `Rev. N` only in the page-1 footer, next to the
  publication order number `<PART>/D` (e.g. `NCP1117/D`).
- `pages` is the total physical page count of the file. Labeled `page` values
  must fall between 1 and this number (see "Page convention" in
  `docs/labeling.md`).
- TI URLs are TI's canonical `symlink` addresses, which `ti.com/lit/gpn/<PART>`
  redirects to (tracking parameters removed).
- `vendor` must use the `VENDORS` spellings in `validate_csv.py`; a new vendor
  goes in that list first.

## Not yet downloaded

These vendors blocked automated access (connection reset by ST, HTTP 403
"Access Denied" from Microchip), so these datasheets must be downloaded by hand
and added to the table above. The part names are **not yet confirmed** on the
vendor's site.

| part | vendor | where to get it |
|------|--------|-----------------|
| LD1117 | STMicroelectronics | https://www.st.com/en/power-management/ld1117.html |
| LD1117A | STMicroelectronics | https://www.st.com/en/power-management/ld1117a.html |
| LDL1117 | STMicroelectronics | https://www.st.com/en/power-management/ldl1117.html |
| LD1086 | STMicroelectronics | https://www.st.com/en/power-management/ld1086.html |
| LDK220 | STMicroelectronics | https://www.st.com/en/power-management/ldk220.html |
| MCP1700 | Microchip | https://www.microchip.com/en-us/product/MCP1700 |
| MCP1703 | Microchip | https://www.microchip.com/en-us/product/MCP1703 |
| MCP1754 | Microchip | https://www.microchip.com/en-us/product/MCP1754 |
| TC1262 | Microchip | https://www.microchip.com/en-us/product/TC1262 |
| MIC5219 | Microchip | https://www.microchip.com/en-us/product/MIC5219 |

The ST addresses follow ST's usual product-page pattern but could not be
checked; if one 404s, search the part on st.com.

## Why the revision matters

Vendors silently revise datasheets: same part number, same URL, new PDF. A
revision can change a limit (e.g. a max value tightened after characterization),
add or remove a table row, or shift everything by a page. If we don't pin the
revision, a "wrong" answer might actually be right for the current PDF, and our
page/row citations stop being checkable.

Rules:

- Record the revision exactly as printed on the document, without normalising
  it (TI: `SNOS412Q`; onsemi: `Rev. 31`; ST: e.g. `Rev 37` or
  `DocID2572 Rev 37`, whatever the PDF shows). If none is printed, write
  `UNKNOWN`.
- The `datasheet_rev` column in the CSV must match the revision recorded here.
- If a vendor publishes a new revision, add a **new row** — don't overwrite the
  old one — and re-check affected questions.
