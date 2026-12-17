# speccite

**Exact electronics-datasheet specs with page-and-row citations, or an honest "not found".**

> **Status: week 0 — building the DatasheetQA benchmark.** No retrieval code yet;
> this repo currently holds hand-labeled questions only.

## Layout

```
datasets/v0_seed.csv   hand-labeled questions (one row per question)
docs/sources.md        datasheet URLs + pinned revisions
validate_csv.py        catches labeling mistakes (stdlib only)
pdfs/                  local datasheet PDFs — gitignored, never committed
```

## Labeling

```
python validate_csv.py datasets/v0_seed.csv
```

- `bound`: `min` / `typ` / `max` / `none`
- `category`: `lookup` / `bound` / `conditional` / `variant_trap` / `multipage_table` / `unanswerable`
- Unanswerable questions use `answer_value = NOT_FOUND` and `bound = none`.

## Results

_Placeholder — to be filled once systems are evaluated._

| system | exact-value acc. | citation acc. (page+row) | not-found precision | not-found recall | n |
|--------|------------------|--------------------------|---------------------|------------------|---|
| _TBD_  | –                | –                        | –                   | –                | – |

## Copyright

Datasheets belong to their vendors. This repo contains only questions, answers,
and references (part, revision, page, table, row) — never PDF content.
