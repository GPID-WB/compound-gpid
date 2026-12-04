"""Read the items of a review of a version 1 skill, so that the pack tests build their cases from it (R17, R58, R117).

Usage: python tools/admin/review_items.py REVIEW.md

Two forms are read. A table whose header row starts `| # | Pri |`, as in the Stata reviews: one item per row,
with the section heading above it, its ID, its priority (the first P0 to P3 of its cell), its Where, its claim
(What is wrong, Finding or Gap), its Fix (or What the pack needs) and its Evidence (the last cell); a `|` inside
backticks stays in its cell. A bold heading `**ID. Pri. Title.**`, as in the Python review: one item per heading,
its text running to the next heading. An item is measured when its evidence starts with "measured", or is "as
stated" and its claim says "measured"; in a heading, when the first italic label is *Measured*.
Prints one line per item: ID, priority, measured or inferred. Exit code 2 when the file holds no item.
"""
import re
import sys
from pathlib import Path

CLAIM, FIX = ("What is wrong", "Finding", "Gap"), ("Fix", "What the pack needs")
HEADING = re.compile(r"^\*\*([A-Z]\d+)\.\s+(?:(P\d)[^.]*\.\s+)?(.*?)\*\*(.*)$")


class ReviewError(ValueError):
    pass


def cells(line):
    kept = re.sub(r"`[^`\n]*`", lambda m: m.group(0).replace("|", "\0"), line.strip().strip("|"))
    return [cell.strip().replace("\0", "|") for cell in kept.split("|")]


def item(section, **fields):
    priority = re.search(r"P\d", fields.get("priority") or "")
    return dict(fields, section=section, priority=priority.group(0) if priority else None)


def items(path):
    found, section, header, last = [], "", None, None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section, header = line, None
        elif line.startswith("| # | Pri |"):
            header = cells(line)
        elif header and re.match(r"\| [A-Z]\d+ \|", line):
            row = dict(zip(header, cells(line)))
            what, evidence = next((row[k] for k in CLAIM if k in row), ""), cells(line)[-1]
            measured = evidence.lower().startswith("measured") or (evidence == "as stated" and "measured" in what)
            found.append(item(section, id=row["#"], priority=row["Pri"], where=row.get("Where", ""), what=what,
                              fix=next((row[k] for k in FIX if k in row), ""), evidence=evidence, measured=measured))
        elif HEADING.match(line):
            m = HEADING.match(line)
            last = item(section, id=m.group(1), priority=m.group(2), where="", what=m.group(3), fix="",
                        evidence=m.group(4).strip())
            found.append(last)
        elif last and not line.startswith("#"):
            last["evidence"] += "\n" + line
        if last and line.startswith("#"):
            last = None
    for one in found:
        if "measured" not in one:
            label = re.search(r"\*(Measured|Inferred|Guess)\b", one["evidence"], re.I)
            one["measured"] = bool(label) and label.group(1).lower() == "measured"
    if not found:
        raise ReviewError(f"{path} holds no review item")
    return found


def main(argv):
    try:
        found = items(argv[0])
    except (IndexError, OSError, ReviewError) as error:
        print(f"ERROR {error}")
        return 2
    for one in found:
        print(one["id"], one["priority"] or "-", "measured" if one["measured"] else "inferred")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
