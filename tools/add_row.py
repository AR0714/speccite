"""Append one hand-labeled row to a speccite dataset CSV. Standard library only.

Usage: python tools/add_row.py [datasets/v0_seed.csv]
You type every field. Nothing is suggested, defaulted or completed except id
(next sequential), labeled_on (today) and checked_on (left empty). Empty input
re-prompts; type "-" for a cell that may deliberately be empty. Ctrl+C aborts.
"""
import csv
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import validate_csv as V  # noqa: E402  - same constants and rules as the validator

HINTS = {
    "answer_value": " [bare number or NOT_FOUND]",
    "unit": " [" + " ".join(sorted(V.UNITS)) + " NONE]",
    "bound": " [min typ max none]",
    "tolerance": " [exact or N%]",
    "page": " [physical PDF index]",
    "category": " [" + " ".join(sorted(V.CATEGORIES)) + "]",
}


def check(name, val, row):
    """Return an error for this field, given the fields entered so far."""
    nf, cat = row.get("answer_value") == V.NOT_FOUND, row.get("category")
    if name == "answer_value" and val != V.NOT_FOUND and not V.DECIMAL.match(val):
        return "must be NOT_FOUND or a bare decimal number (no unit, no 1,000, '.' decimal)"
    if name == "unit":
        for ch in (c for c in val if ord(c) > 127):
            return (f"contains {unicodedata.name(ch, '?')} (U+{ord(ch):04X}); "
                    + V.NON_ASCII_HINTS.get(ch, "use plain ASCII"))
        if val != V.UNIT_NONE and val not in V.UNITS:
            return "not an allowed unit (case-sensitive)"
        if nf and val != V.UNIT_NONE:
            return "answer_value is NOT_FOUND, so unit must be NONE"
    if name == "bound" and val not in V.BOUNDS:
        return "must be one of min/typ/max/none"
    if name == "bound" and nf and val != "none":
        return "answer_value is NOT_FOUND, so bound must be none"
    if name == "tolerance" and val != "exact" and not V.TOLERANCE_PCT.match(val):
        return "must be 'exact' or a percentage like 2%"
    if name == "page" and not (val.isdigit() and int(val) > 0):
        return "must be a positive integer (physical PDF page index)"
    if name == "category" and val not in V.CATEGORIES:
        return "not an allowed category"
    if name == "category" and nf != (val == "unanswerable"):
        return "NOT_FOUND <=> unanswerable; if an earlier field is wrong, Ctrl+C and redo"
    if name == "trap_of":
        if val == row["part_orderable"]:
            return "must name the look-alike part, not part_orderable itself"
        if cat not in V.TRAP_CATEGORIES:
            return "only unanswerable or variant_trap rows can have trap_of"
        if val.upper() in V.TRAP_OF_FAMILY_NAMES or not re.search(r"\d", val):
            return "name the grade or voltage variant, e.g. LM1117I-3.3"
    if name == "datasheet_rev" and val == V.REV_PLACEHOLDER:
        return "REV_TBD is only for example rows; use the revision in docs/sources.md"


def may_be_empty(name, row):
    if name in ("conditions", "notes"):
        return True
    if name in ("page", "table", "row_label"):
        return row.get("answer_value") == V.NOT_FOUND
    return name == "trap_of" and row.get("category") != "variant_trap"


def ask(name, row):
    while True:
        hint = HINTS.get(name, "") + (" (- = empty)" if may_be_empty(name, row) else "")
        val = input(f"{name}{hint}: ").strip()
        if not sys.stdin.isatty():
            print(val)  # echo piped input so a transcript reads naturally
        if not val:
            print("  ! required; nothing is filled in for you")
        elif val == "-":
            if may_be_empty(name, row):
                return ""
            print("  ! this field cannot be empty here")
        elif err := check(name, val, row):
            print(f"  ! {err}")
        else:
            return val


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "datasets" / "v0_seed.csv"
    text = path.read_text(encoding="utf-8")
    nums = [int(n) for n in re.findall(r"^q(\d+),", text, re.M)]
    row = {"id": f"q{max(nums, default=0) + 1:04d}"}
    print(f"Adding {row['id']} to {path}  (Ctrl+C aborts; nothing is written)")
    try:
        for name in V.HEADER[1:]:
            auto = {"labeled_on": date.today().isoformat(), "checked_on": ""}
            row[name] = auto[name] if name in auto else ask(name, row)
    except (KeyboardInterrupt, EOFError):
        sys.exit("\naborted; nothing written")
    problems = list(V.check_row(row))
    if problems:  # never append a row the validator would reject
        sys.exit("not written:\n" + "\n".join(f"  row {row['id']}: {p}" for p in problems))
    with open(path, "a", newline="", encoding="utf-8") as f:
        if not text.endswith("\n"):
            f.write("\n")
        csv.writer(f, lineterminator="\n").writerow([row[h] for h in V.HEADER])
    print(f"appended {row['id']}. Full validation:")
    problems = V.validate(str(path))
    for p in problems:
        print(p)
    print(f"{'FAIL' if problems else 'OK'}: {len(problems)} problem(s) in {path}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
