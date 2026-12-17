"""Validate a speccite dataset CSV. Standard library only.

Usage: python validate_csv.py datasets/v0_seed.csv
Exits 1 if any problem is found.
"""
import csv
import sys

HEADER = [
    "id", "part", "vendor", "question", "answer_value", "unit", "bound",
    "conditions", "page", "table", "row_label", "category", "datasheet_rev", "notes",
]
BOUNDS = {"min", "typ", "max", "none"}
CATEGORIES = {
    "lookup", "bound", "conditional", "variant_trap", "multipage_table", "unanswerable",
}
NOT_FOUND = "NOT_FOUND"


def validate(path):
    errors = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADER:
            return [f"header mismatch:\n  got      {reader.fieldnames}\n  expected {HEADER}"]
        seen_ids = set()
        for lineno, row in enumerate(reader, start=2):
            def err(msg):
                errors.append(f"line {lineno} (id={row.get('id') or '?'}): {msg}")

            if None in row:
                err("too many columns (unquoted comma?)")
            rid = (row["id"] or "").strip()
            if not rid:
                err("empty id")
            elif rid in seen_ids:
                err("duplicate id")
            seen_ids.add(rid)

            if not (row["question"] or "").strip():
                err("empty question")
            answer = (row["answer_value"] or "").strip()
            if not answer:
                err("empty answer_value (use NOT_FOUND for unanswerable)")
            if row["bound"] not in BOUNDS:
                err(f"bad bound {row['bound']!r}, expected one of {sorted(BOUNDS)}")
            if row["category"] not in CATEGORIES:
                err(f"bad category {row['category']!r}, expected one of {sorted(CATEGORIES)}")

            unanswerable = row["category"] == "unanswerable"
            if unanswerable and answer != NOT_FOUND:
                err("unanswerable row must have answer_value NOT_FOUND")
            if answer == NOT_FOUND and not unanswerable:
                err("answer_value NOT_FOUND but category is not unanswerable")
    return errors


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    errors = validate(sys.argv[1])
    for e in errors:
        print(e)
    print(f"{'FAIL' if errors else 'OK'}: {len(errors)} problem(s) in {sys.argv[1]}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
