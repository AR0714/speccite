"""Validate a speccite dataset CSV. Standard library only.

Usage: python validate_csv.py datasets/v0_seed.csv
Prints one line per problem as "row <id>: <what's wrong>" and exits 1 if any.
Rules are documented in docs/labeling.md.
"""
import csv
import re
import sys
import unicodedata
from datetime import date

HEADER = [
    "id", "part_family", "part_orderable", "vendor", "question", "answer_value",
    "unit", "bound", "tolerance", "conditions", "page", "table", "row_label",
    "category", "trap_of", "datasheet_rev", "labeled_on", "checked_on", "notes",
]
TRAP_CATEGORIES = {"unanswerable", "variant_trap"}
BOUNDS = {"min", "typ", "max", "none"}
CATEGORIES = {
    "lookup", "bound", "conditional", "variant_trap", "multipage_table", "unanswerable",
}
NOT_FOUND = "NOT_FOUND"
REV_PLACEHOLDER = "REV_TBD"
TOLERANCE_PCT = re.compile(r"^\d+(\.\d+)?%$")  # e.g. 2%  0.5%
# Bare decimal: optional minus, digits, optional "." + digits. No unit, no
# thousands separator, no exponent.
DECIMAL = re.compile(r"^-?\d+(\.\d+)?$")

# Controlled vocabulary for the unit column. Case-sensitive, ASCII only:
# micro is "u", ohm is spelled out.
UNITS = {
    "V", "mV", "uV", "A", "mA", "uA", "ohm", "mohm", "kohm", "W", "mW", "dB",
    "Hz", "kHz", "MHz", "C", "pF", "nF", "uF", "%", "s", "ms", "us", "ns",
    "V/ms", "mA/V", "C/W", "ppm/C",
}
UNIT_NONE = "NONE"  # dimensionless answers and NOT_FOUND
NON_ASCII_HINTS = {
    "\u00b5": "write micro as ASCII 'u'",  # micro sign
    "\u03bc": "write micro as ASCII 'u'",  # Greek small letter mu
    "\u03a9": "spell it 'ohm'",            # Greek capital omega
    "\u2126": "spell it 'ohm'",            # ohm sign
    "\u00b0": "write degrees Celsius as 'C'",
}

# Family names that are too vague for trap_of: the look-alike's grades and
# voltage variants have separate specification tables.
TRAP_OF_FAMILY_NAMES = {"LM1117", "LD1117"}

# Allowed vendor spellings, shared by the vendor column and the vendor prefix of
# trap_of. Same spelling as docs/sources.md. Add a vendor here before using it.
VENDORS = {"Texas Instruments", "STMicroelectronics", "onsemi", "Microchip"}
TRAP_OF_EXAMPLE = "Texas Instruments:LM1117I-3.3"


def trap_of_problems(trap_of, row):
    """Yield problems with a non-empty trap_of written as vendor:part."""
    vendor, sep, part = trap_of.partition(":")
    vendor, part = vendor.strip(), part.strip()
    if row.get("category") not in TRAP_CATEGORIES:
        yield (f"trap_of is set but category is {row.get('category')!r}, "
               f"expected one of {sorted(TRAP_CATEGORIES)}")
    if not sep or not vendor or not part:
        yield f"trap_of {trap_of!r} must be written as vendor:part, e.g. {TRAP_OF_EXAMPLE}"
        return
    if vendor not in VENDORS:
        yield (f"trap_of vendor {vendor!r} must be spelled as in the vendor column: "
               f"one of {sorted(VENDORS)}")
    if (vendor, part) == (row.get("vendor"), row.get("part_orderable")):
        yield f"trap_of {trap_of!r} names this row's own part; it must name the look-alike"
    if part.upper() in TRAP_OF_FAMILY_NAMES:
        yield (f"trap_of part {part!r} is a family name; name the grade or "
               f"voltage variant instead, e.g. {TRAP_OF_EXAMPLE}")
    elif not any(ch.isdigit() for ch in part):
        yield (f"trap_of part {part!r} contains no digit; name an orderable "
               f"part number, e.g. {TRAP_OF_EXAMPLE}")


def is_iso_date(s):
    try:
        date.fromisoformat(s)
        return len(s) == 10  # YYYY-MM-DD only
    except ValueError:
        return False


def check_row(row):
    """Yield one message per problem in this row."""
    v = {k: (row.get(k) or "").strip() for k in HEADER}
    answer, category, bound = v["answer_value"], v["category"], v["bound"]
    unanswerable = category == "unanswerable"
    is_example = v["notes"].upper().startswith("EXAMPLE")

    if None in row:
        yield "too many columns (unquoted comma?)"
    if not v["question"]:
        yield "empty question"
    if not answer:
        yield "empty answer_value (use NOT_FOUND for unanswerable)"
    if not v["part_orderable"]:
        yield "empty part_orderable"
    if bound not in BOUNDS:
        yield f"bad bound {bound!r}, expected one of {sorted(BOUNDS)}"
    if category not in CATEGORIES:
        yield f"bad category {category!r}, expected one of {sorted(CATEGORIES)}"

    # Both directions of the unanswerable rule.
    if unanswerable and answer != NOT_FOUND:
        yield f"category unanswerable but answer_value is {answer!r}, expected NOT_FOUND"
    if unanswerable and bound != "none":
        yield f"category unanswerable but bound is {bound!r}, expected none"
    if answer == NOT_FOUND and not unanswerable:
        yield f"answer_value NOT_FOUND but category is {category!r}, expected unanswerable"

    # answer_value format: NOT_FOUND or a bare decimal number.
    if answer and answer != NOT_FOUND and not DECIMAL.match(answer):
        yield (f"answer_value {answer!r} is not a bare decimal number "
               "(no unit, no thousands separator, '.' as decimal point)")

    # unit: controlled vocabulary, checked on the raw cell (no stripping).
    unit = row.get("unit") or ""
    bad_chars = [ch for ch in unit if ord(ch) > 127]
    for ch in dict.fromkeys(bad_chars):
        hint = NON_ASCII_HINTS.get(ch, "units must be plain ASCII")
        name = unicodedata.name(ch, "unnamed character")
        yield (f"unit {unit!a} contains non-ASCII character {name} "
               f"(U+{ord(ch):04X}); {hint}")
    if not bad_chars and unit != UNIT_NONE and unit not in UNITS:
        yield (f"unit {unit!r} is not in the allowed set (case-sensitive); "
               f"use one of {sorted(UNITS)} or {UNIT_NONE}")
    if unanswerable and unit != UNIT_NONE:
        yield f"category unanswerable but unit is {unit!r}, expected {UNIT_NONE}"

    # Trap rules (see "Variant traps" in docs/labeling.md).
    trap_of = v["trap_of"]
    if category == "variant_trap" and not trap_of:
        yield "category variant_trap but trap_of is empty"
    if trap_of:
        yield from trap_of_problems(trap_of, v)

    if v["vendor"] not in VENDORS:
        yield f"vendor {v['vendor']!r} is not one of {sorted(VENDORS)}"

    tol = v["tolerance"]
    if tol != "exact" and not TOLERANCE_PCT.match(tol):
        yield f"bad tolerance {tol!r}, expected 'exact' or a percentage like '2%'"

    if not unanswerable and not (v["page"].isdigit() and int(v["page"]) > 0):
        yield f"page {v['page']!r} is not a positive integer"

    if v["datasheet_rev"] in ("", REV_PLACEHOLDER) and not is_example:
        yield f"datasheet_rev is {v['datasheet_rev'] or 'empty'!r} on a non-example row"

    if not is_iso_date(v["labeled_on"]):
        yield f"labeled_on {v['labeled_on']!r} is not an ISO date (YYYY-MM-DD)"
    if v["checked_on"] and not is_iso_date(v["checked_on"]):
        yield f"checked_on {v['checked_on']!r} is not an ISO date (YYYY-MM-DD)"


def validate(path):
    problems = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADER:
            return [
                f"row header: header mismatch\n  got      {reader.fieldnames}\n"
                f"  expected {HEADER}"
            ]
        seen = set()
        for lineno, row in enumerate(reader, start=2):
            rid = (row.get("id") or "").strip()
            label = rid or f"<no id, line {lineno}>"
            if not rid:
                problems.append(f"row {label}: empty id")
            elif rid in seen:
                problems.append(f"row {label}: duplicate id (line {lineno})")
            seen.add(rid)
            problems.extend(f"row {label}: {msg}" for msg in check_row(row))
    return problems


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    # Messages may quote non-ASCII characters; never crash on a legacy console.
    sys.stdout.reconfigure(errors="backslashreplace")
    problems = validate(sys.argv[1])
    for p in problems:
        print(p)
    print(f"{'FAIL' if problems else 'OK'}: {len(problems)} problem(s) in {sys.argv[1]}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
