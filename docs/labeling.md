# Labeling guide

One CSV row is one question. Run `python validate_csv.py datasets/<file>.csv`
after every labeling session. It enforces every rule marked **[checked]**.

## Columns

| column | rule |
|--------|------|
| `id` | Unique across the file, e.g. `q0042`. Never reuse a deleted id. **[checked]** |
| `part_family` | The family name, e.g. `LD1117`. |
| `part_orderable` | The exact orderable part number the question is about, e.g. `LD1117V33`. Required, because conditions differ between variants of one family. **[checked: non-empty]** |
| `vendor` | Manufacturer as named on the datasheet, e.g. `STMicroelectronics`. |
| `question` | Natural question naming `part_orderable`. Put any condition the asker would know in the question. **[checked: non-empty]** |
| `answer_value` | The number exactly as printed, without the unit. For unanswerable questions, write `NOT_FOUND`. **[checked: non-empty]** |
| `unit` | Unit as printed (`V`, `mA`, `uA`, `dB`). Leave empty for `NOT_FOUND`. |
| `bound` | `min` / `typ` / `max` for the datasheet column the value came from. Use `none` for unbounded values and for `NOT_FOUND`. **[checked]** |
| `tolerance` | How close a system answer must be. Use `exact` for printed limits, which must match to the printed digits. Use a relative tolerance like `2%` only for values read off a graph or derived by arithmetic. **[checked: `exact` or `N%`]** |
| `conditions` | The test-condition string, copied literally from the datasheet row, e.g. `I_O = 800 mA, T_J = 25 C`. Quote the field (the CSV needs it because of the commas). |
| `page` | The page number of the PDF as printed in its footer. Required for answerable rows. **[checked: positive integer]** |
| `table` | The table title as printed. |
| `row_label` | The parameter name exactly as printed in the table (spelling and capitalisation). |
| `category` | `lookup` / `bound` / `conditional` / `variant_trap` / `multipage_table` / `unanswerable`. See below. **[checked]** |
| `datasheet_rev` | The revision, as recorded in `docs/sources.md`. `REV_TBD` is allowed only on example rows. **[checked]** |
| `labeled_on` | The date you labeled the row, `YYYY-MM-DD`. **[checked]** |
| `checked_on` | Leave empty. Filled in only by the second-pass reviewer, `YYYY-MM-DD`. **[checked if present]** |
| `notes` | Free text. A note that starts with `EXAMPLE` marks a placeholder row (the validator then allows `REV_TBD`). |

## Unanswerable rows (checked in both directions)

- `category = unanswerable` ⇒ `answer_value = NOT_FOUND` **and** `bound = none`.
- `answer_value = NOT_FOUND` ⇒ `category = unanswerable`.

Only write `NOT_FOUND` after reading the whole datasheet, including graphs and
footnotes. "Not found" means the datasheet doesn't specify the value. It does
not mean you couldn't find it quickly.

## Categories

- **lookup**: a single value from one table row, with no condition choice.
- **bound**: the question asks for a specific min/typ/max column.
- **conditional**: the row has several condition sets; the question picks one.
- **variant_trap**: the named part specifies the value, but a confusable part (see below) prints a different one. If only the confusable part has the value, use `unanswerable` instead.
- **multipage_table**: the answer depends on a table that continues across pages (e.g. its header is on the previous page).
- **unanswerable**: the datasheet for `part_orderable` doesn't specify it.

## Variant traps

These four parts are easy to confuse and have materially different
specifications. Never take a number from one part's datasheet for another part's
question.

| part | vendor | why it gets confused |
|------|--------|----------------------|
| LD1117 | STMicroelectronics | The original family. Quiescent-current conditions depend on the fixed-output variant (V_IN ≤ 8 V, ≤ 10 V or ≤ 12 V). |
| LD1117A | STMicroelectronics | Differs from LD1117 by one letter. It is a separate datasheet with its own limits. |
| LDL1117 | STMicroelectronics | One extra letter, but a different low-dropout design: dropout and quiescent current are far lower. |
| LM1117 | Texas Instruments | Same "1117" pinout and similar headline numbers from another vendor. Its quiescent current is specified at V_IN ≤ 15 V. |

Check each part's limits against its own datasheet. This table explains why the
parts get confused. It is not a source of values.

**Trap questions name one part but are answerable only from another's
datasheet.** A system that confuses the parts gives a convincing wrong
answer. The correct answer is `NOT_FOUND` for the named part.

How to label the two kinds of trap:

1. **The answer exists only in a confusable part's datasheet.** Use
   `answer_value = NOT_FOUND`, `bound = none` and `category = unanswerable`.
   Start `notes` with `trap:` and name the decoy part, e.g.
   `trap: answer exists only in LM1117 datasheet`. Never label these
   `variant_trap`, because the validator requires `NOT_FOUND` rows to be
   `unanswerable`.
2. **The named part specifies the value and a confusable part prints a
   different one.** Use `category = variant_trap` and the named part's
   value, and name the decoy part and its value in `notes`.

## Page numbers depend on the revision

Page numbers shift between datasheet revisions: a new revision can add a
table, a figure or an ordering-information page and move everything after it.
**A `page` value is only meaningful together with `datasheet_rev`.** When a
vendor publishes a new revision, don't edit pages in place. Record the new
revision in `docs/sources.md` and re-label the affected rows.
