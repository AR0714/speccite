# speccite

**Exact electronics-datasheet specs with page-and-row citations, or an honest "not found".**

> **Status: week 0 — building the DatasheetQA benchmark.** No retrieval code yet;
> this repo currently holds hand-labeled questions only.

## Why this is hard

Getting a number that looks right is easy. Getting the right number for the right
part under the right condition is hard.

Worked example: *"What is the typical quiescent current of the LD1117V33?"*

| | answer | condition | source |
|---|---|---|---|
| ✅ correct | 5 mA typ (10 mA max) | V_IN ≤ 12 V | ST LD1117 datasheet |
| ❌ plausible but wrong | 5 mA typ (10 mA max) | V_IN ≤ 15 V | TI **LM1117** datasheet |

The numbers are identical. Only the condition gives away that the answer came
from a different vendor's part. A scorer that checks only the value would mark
the wrong answer correct. Our own week-0 seed file made exactly this mistake,
and that is why every row records `part_orderable`, `conditions`, `page`,
`row_label` and `datasheet_rev`. See [docs/labeling.md](docs/labeling.md) for
the confusable "1117" parts.

## Layout

```
datasets/v0_seed.csv   hand-labeled questions (one row per question)
docs/labeling.md       labeling rules, variant traps, revision caveats
docs/sources.md        datasheet URLs + pinned revisions
validate_csv.py        catches labeling mistakes (stdlib only)
pdfs/                  local datasheet PDFs — gitignored, never committed
```

## Labeling

```
python validate_csv.py datasets/v0_seed.csv
```

Rules: [docs/labeling.md](docs/labeling.md). Short version: `bound` is
`min`/`typ`/`max`/`none`. Unanswerable rows use `NOT_FOUND` + `bound = none`.
`part_orderable` is required, and `page` only means something together with
`datasheet_rev`.

## Results

_Placeholder — to be filled once systems are evaluated._

| system | exact-value acc. | citation acc. (page+row) | not-found precision | not-found recall | n |
|--------|------------------|--------------------------|---------------------|------------------|---|
| _TBD_  | –                | –                        | –                   | –                | – |

## License

- **Code** (`validate_csv.py` and any future scripts): MIT, see [LICENSE](LICENSE).
- **Benchmark data** (everything under `datasets/`): CC BY 4.0, see [datasets/LICENSE](datasets/LICENSE).

Datasheets belong to their vendors. This repo contains only questions, answers,
and references (part, revision, page, table, row), never PDF content, and
neither license covers the datasheets themselves.
