# Labeling guide

One CSV row is one question. Run `python validate_csv.py datasets/<file>.csv`
after every labeling session. It enforces every rule marked **[checked]**.

## Columns

| column | rule |
|--------|------|
| `id` | Unique across the file, e.g. `q0042`. Never reuse a deleted id. **[checked]** |
| `part_family` | The family name, e.g. `LD1117`. |
| `part_orderable` | The exact orderable part number the question is about, e.g. `LD1117V33`. Required, because conditions differ between variants of one family. **[checked: non-empty]** |
| `vendor` | Exactly one of `Texas Instruments`, `STMicroelectronics`, `onsemi`, `Microchip` (the spellings in `docs/sources.md`). To add a vendor, extend `VENDORS` in `validate_csv.py` in the same commit. **[checked]** |
| `question` | Natural question naming `part_orderable`. Put any condition the asker would know in the question. **[checked: non-empty]** |
| `answer_value` | A bare decimal number exactly as printed, or `NOT_FOUND`. See "answer_value format". **[checked]** |
| `unit` | One value from the controlled vocabulary, or `NONE`. See "Units". **[checked]** |
| `bound` | `min` / `typ` / `max` for the datasheet column the value came from. Use `none` for unbounded values and for `NOT_FOUND`. **[checked]** |
| `tolerance` | How close a system answer must be. Use `exact` for printed limits, which must match to the printed digits. Use a relative tolerance like `2%` only for values read off a graph or derived by arithmetic. **[checked: `exact` or `N%`]** |
| `conditions` | The test-condition string, copied literally from the datasheet row, e.g. `I_O = 800 mA, T_J = 25 C`. Quote the field (the CSV needs it because of the commas). |
| `page` | The physical page index in the PDF file, 1-based: what the PDF reader's page box shows, **not** the printed footer number. See "Page convention". Required for answerable rows. **[checked: positive integer]** |
| `table` | The table title as printed. |
| `row_label` | The parameter name exactly as printed in the table (spelling and capitalisation). |
| `category` | `lookup` / `bound` / `conditional` / `variant_trap` / `multipage_table` / `unanswerable`. See below. **[checked]** |
| `trap_of` | `vendor:part` for the look-alike part this question is a trap for, e.g. `Texas Instruments:LM1117I-3.3`: an orderable part number (grade or voltage variant), never a bare family name. Leave empty if the row is not a trap. See "Variant traps". **[checked]** |
| `datasheet_rev` | The revision, as recorded in `docs/sources.md`. `REV_TBD` is allowed only on example rows. **[checked]** |
| `labeled_on` | The date you labeled the row, `YYYY-MM-DD`. **[checked]** |
| `checked_on` | Leave empty. Filled in only by the second-pass reviewer, `YYYY-MM-DD`. **[checked if present]** |
| `notes` | Free text, for humans only: no rule may depend on it except the one below. A note that starts with `EXAMPLE` marks a placeholder row (the validator then allows `REV_TBD`). |

## Unanswerable rows (checked in both directions)

- `category = unanswerable` ⇒ `answer_value = NOT_FOUND` **and** `bound = none` **and** `unit = NONE`.
- `answer_value = NOT_FOUND` ⇒ `category = unanswerable`.

Only write `NOT_FOUND` after reading the whole datasheet, including graphs and
footnotes. "Not found" means the datasheet doesn't specify the value. It does
not mean you couldn't find it quickly.

## answer_value format [checked]

The number goes in `answer_value` and the unit goes in `unit`. They are never
combined.

- `answer_value` is either the literal `NOT_FOUND` or a bare decimal number.
- Bare decimal means: digits, optionally a `.` and more digits, optionally a
  leading `-`. Examples: `1.2`, `5`, `-40`, `0.05`.
- Never write a unit (`1.2V`, `5 mA`), a thousands separator (`1,000`, `1 000`),
  a decimal comma (`1,2`), a leading `+`, a bare leading point (`.5`; write
  `0.5`) or scientific notation (`1e-3`). If the datasheet prints `1 kΩ`, write
  `1` with unit `kohm`.

## Units [checked]

`unit` must be exactly one of these strings (case-sensitive):

| quantity | allowed values |
|----------|----------------|
| voltage | `V` `mV` `uV` |
| current | `A` `mA` `uA` |
| resistance | `ohm` `mohm` `kohm` |
| power | `W` `mW` |
| ratio | `dB` `%` `ppm/C` |
| frequency | `Hz` `kHz` `MHz` |
| temperature | `C` |
| capacitance | `pF` `nF` `uF` |
| time | `s` `ms` `us` `ns` |
| rates and coefficients | `V/ms` `mA/V` `C/W` |
| no unit | `NONE`: the answer is dimensionless, or `NOT_FOUND` |

- Micro is always ASCII `u` (`uA`, `uF`, `us`). Never use the micro sign (µ,
  U+00B5) or the Greek letter mu (μ, U+03BC). The validator rejects any
  non-ASCII character in `unit` and names it with its codepoint.
- Ohm is spelled out (`ohm`, `mohm`, `kohm`). Never use the omega symbol.
- `C` means degrees Celsius. Never write the degree sign.
- Use `NONE`, not an empty cell, when there is no unit.
- Keep the printed number and its printed prefix (`500 mA` stays `500` `mA`;
  don't convert it to `0.5` `A`). If the datasheet prints a unit that isn't
  listed, extend the vocabulary in `validate_csv.py` and this table in the same
  commit instead of converting the value.

Prose elsewhere in the repo may use µ or Ω; only the `unit` column is
constrained.

## Categories

- **lookup**: a single value from one table row, with no condition choice.
- **bound**: the question asks for a specific min/typ/max column.
- **conditional**: the row has several condition sets; the question picks one.
- **variant_trap**: the named part specifies the value, but a look-alike part prints a different one. If only the look-alike part has the value, use `unanswerable` with `trap_of` instead.
- **multipage_table**: the answer depends on a table that continues across pages (e.g. its header is on the previous page).
- **unanswerable**: the datasheet for `part_orderable` doesn't specify it.

## Variant traps

Trap questions name one part, and a system that confuses it with a look-alike
part gives a convincing wrong answer. Record the look-alike in `trap_of`.

| trap kind | `category` | `answer_value` | `bound` | `trap_of` |
|-----------|------------|----------------|---------|-----------|
| The answer exists only in the look-alike part's datasheet | `unanswerable` | `NOT_FOUND` | `none` | the look-alike part |
| The named part has the value, but the look-alike prints a different one | `variant_trap` | the named part's value | the named part's column | the look-alike part |

Rules **[checked]**:

- `trap_of` is written as `vendor:part`, e.g.
  `Texas Instruments:LM1117I-3.3` or `STMicroelectronics:LD1117V33`. Part names
  are not unique across manufacturers — onsemi also sells parts named LM1117
  and LM1117I, and Unisonic Technologies sells a part named LD1117 — so the
  vendor prefix is required. Use the same vendor spelling as the `vendor`
  column: the prefix must be one of the allowed `vendor` values.
- `trap_of` must not name this row's own part (same vendor **and** same
  `part_orderable`). The same part name from a different vendor is allowed,
  because that is exactly the cross-vendor trap.
- `category = variant_trap` ⇒ `trap_of` is filled in.
- `trap_of` filled in ⇒ `category` is `unanswerable` or `variant_trap`.
- The part after the colon must be an orderable part number: it must contain
  at least one digit and must not be a bare family name. The validator rejects
  the family names `LM1117` and `LD1117` there, because their grades and
  voltage variants have separate specification tables.

### Confusable parts: leads to verify, not facts

> ⚠️ **Every figure in this table must be confirmed against the actual PDF before
> it is used in a labeled row.** These are leads for writing trap questions.
> They were not checked against any datasheet.

| part | vendor | lead to verify |
|------|--------|----------------|
| LD1117 | STMicroelectronics | 800 mA class. Quiescent-current input-voltage condition differs between fixed-output variants (V_IN ≤ 8 V, ≤ 10 V or ≤ 12 V). |
| LD1117A | STMicroelectronics | 1 A class, with different dropout and input-voltage limits from the LD1117. |
| LDL1117 | STMicroelectronics | 1.2 A class. Dropout and quiescent current differ by orders of magnitude from the LD1117. |
| LM1117 | Texas Instruments | Different vendor, near-identical name. LM1117 and LM1117I are separate temperature grades with separate specification tables. |
| LM1117-Q1 | Texas Instruments | Automotive part, with microamp-class quiescent current. |

### Never label from distributor pages

Distributor listings flatten these parts into one generic "1117 regulator"
entry and drop the test conditions. **A distributor page is never an
acceptable source for a labeled row.** Use only the vendor's datasheet PDF,
recorded with its revision in `docs/sources.md`.

## Page convention

`page` is the physical page index in the PDF file, 1-based from the first page
of the file: what the PDF reader's page box shows. It is **not** the printed
footer number. ST datasheets print footers like "6/28" that do not match the
file index because of cover and front matter. Parsers report the physical
index, so labels must use it too.

## Page numbers depend on the revision

Page numbers shift between datasheet revisions: a new revision can add a
table, a figure or an ordering-information page and move everything after it.
**A `page` value is only meaningful together with `datasheet_rev`.** When a
vendor publishes a new revision, don't edit pages in place. Record the new
revision in `docs/sources.md` and re-label the affected rows.
