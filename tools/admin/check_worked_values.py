"""Compute the worked values of a pack's examples, and rerun the work reports' `## Worked values` tables (R113).

Usage:
  python tools/admin/check_worked_values.py --compute FILE ANCHOR --measure fgt0|fgt1|fgt2 [--line Z]
         [--unit household|person] [--level person|household] [--size COL] [--weight COL]
  python tools/admin/check_worked_values.py [--project PATH]

--compute reads the example that ANCHOR names (the line that holds it, down to the next heading of the same
or a higher level) and computes the FGT measure of its welfare values. The data are a Stata `input ... end`
block, or vectors such as `welfare = c(...)` or `"welfare": [...]`; the line is --line or the one number the
example assigns to a name that holds `line` or is `z`. The rules:
- a unit exactly at the line is not poor: poor means welfare strictly below the line;
- an example that gives no weights weights each unit equally; the population is every unit it lists;
- these stop with an error: --weight naming no column; with no known weight and no --weight, a column other than
  welfare and size whose name holds wt, wgt, weight, pw, pop, expan or fac, case ignored (any other column, such
  as an identifier or a region, is ignored); vectors of unequal length, a weight, size or line at or below zero;
  no unit left; no row unit, from --unit or the example ("one row per household" or "one row per person"); and,
  on rows of households, no word from the example or --level on whether the measure is person- or household-level;
- a person-level measure on rows of households weights each household by its weight times its size (--size,
  or a column hhsize, hh_size, household_size or size) and stops with an error when there is no size; a measure
  on rows of persons, or a household-level one, uses the weight as it is;
- a missing or NaN welfare, weight or size, or a negative welfare, stops with an error, unless the example states
  its rule: "missing welfare or weight are dropped" drops a unit only when it names each variable missing in it,
  "missing values are dropped", naming none, drops any; "negative welfare is set to zero", "is kept", "is dropped".
With no option, each row of each `## Worked values` table under `.cg-docs/work-reports/` (columns File, Anchor
text, Measure, Value, Record) is rerun: its record must exist, exit 0 and hold this script's --compute on the
row's file and anchor; the rerun must give the row's value at its decimals, and the value must show in the
example. Exit code 1 on any problem or when no work report holds such a table; 2 on a --compute error.
"""
import json
import math
import re
import shlex
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
TYPES = {"byte", "int", "long", "float", "double", "strl"}
COLUMNS = {"welfare": ("welfare", "income", "consumption", "y"), "weight": ("weight", "wgt", "w", "hhweight", "pw"),
           "size": ("hhsize", "hh_size", "household_size", "size")}
OPTIONS = ("line", "unit", "level", "size", "weight")


class WorkedValueError(ValueError):
    pass


def example(path, anchor):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    start = next((n for n, line in enumerate(lines) if anchor in line), None)
    if start is None:
        raise WorkedValueError(f"{path} holds no line with {anchor!r}")
    level = len(re.match(r"#*", lines[start]).group(0)) or 7
    end = next((n for n in range(start + 1, len(lines)) if re.match(r"#{1,%d} " % min(level, 6), lines[n])), len(lines))
    return "\n".join(lines[start:end])


def number(text):
    text = text.strip().strip("'\"")
    if text in (".", "NA", "None", "null", "") or re.fullmatch(r"\.[a-z]", text):
        return None
    return math.nan if text.lower() in ("nan", "nan_real_", "float('nan')", "np.nan") else float(text)


def data(text):
    """Each column of the example's data, by name."""
    columns = {}
    for head, body in re.findall(r"(?m)^\s*input\s+(.+)\n((?:.*\n)*?)\s*end\s*$", text):
        names = [n for n in head.split() if n.lower() not in TYPES and not re.fullmatch(r"str\d+", n)]
        rows = [row.split() for row in body.splitlines() if row.strip()]
        columns.update({name: [number(row[i]) for row in rows] for i, name in enumerate(names)})
    for name, values in re.findall(r"[\"']?(\w+)[\"']?\s*[=:]\s*(?:c\(|\[)([^\])]*)[\])]", text):
        columns.setdefault(name, [number(v) for v in values.split(",")])
    return columns


def compute(path, anchor, measure, **options):
    text = example(path, anchor)
    alpha = {"fgt0": 0, "fgt1": 1, "fgt2": 2}.get(measure)
    columns = data(text)
    pick = {k: options.get(k) or next((c for c in names if c in columns), None) for k, names in COLUMNS.items()}
    if alpha is None or pick["welfare"] not in columns:
        raise WorkedValueError(f"no {measure!r} or no welfare column in the example at {anchor!r}")
    if pick["weight"] not in columns and (options.get("weight") or any(re.search(
            "(?i)wt|wgt|weight|pw|pop|expan|fac", c) for c in set(columns) - {pick["welfare"], pick["size"]})):
        raise WorkedValueError(f"no known weight among {sorted(columns)} at {anchor!r}; name it with --weight")
    lines = {float(v) for v in re.findall(r"(?mi)\b(?:local|global|scalar)?\s*\w*(?:line\w*|\bz)\s*(?:<-|=)?\s+"
                                         r"(\d+(?:\.\d+)?)\s*$", text)}
    if options.get("line") is None and len(lines) != 1:
        raise WorkedValueError(f"the example at {anchor!r} gives {len(lines)} lines; give one with --line")
    line = float(options.get("line") or lines.pop())
    unit = options.get("unit") or next((u for u in ("household", "person") if f"one row per {u}" in text.lower()), None)
    level = options.get("level") or next((v for v in ("person", "household") if f"{v}-level" in text.lower()), None)
    if unit is None or (unit == "household" and level is None):
        raise WorkedValueError("state the row unit (one row per household or per person) and, on rows of "
                               "households, whether the measure is person-level or household-level")
    if unit == "household" and level == "person" and pick["size"] not in columns:
        raise WorkedValueError("a person-level measure on rows of households needs the household size (--size)")
    welfare = columns[pick["welfare"]]
    weight = columns[pick["weight"]] if pick["weight"] in columns else [1.0] * len(welfare)
    size = columns[pick["size"]] if unit == "household" and level == "person" else [1.0] * len(welfare)
    if len({*map(len, (welfare, weight, size))}) > 1 or min([line] + [v for v in weight + size if v is not None]) <= 0:
        raise WorkedValueError("welfare, weight and size of unequal lengths, or a weight, size or line <= 0")
    said, units = re.findall(r"(?i)missing ([^.\n]*)\b(?:is|are) dropped", text), []  # each rule: what it names, or all
    named = {k for s in said for k in [c for c, n in COLUMNS.items() if re.search(
        r"(?i)\b(?:%s)s?\b" % "|".join(map(re.escape, {c, pick[c] or c, *n})), s)] or COLUMNS}
    for y, w, n in zip(welfare, weight, size):
        gone = {k for k, v in zip(COLUMNS, (y, w, n)) if v is None or math.isnan(v)}
        if not gone <= named:
            raise WorkedValueError("a missing or NaN welfare, weight or size, and no rule of the example names it")
        if not gone and y < 0:
            rule = re.search(r"negative welfare (?:is|are) (set to zero|kept|dropped)", text, re.I)
            if not rule:
                raise WorkedValueError("a negative welfare, and the example states no rule for it")
            y = 0.0 if rule.group(1).lower() == "set to zero" else None if rule.group(1).lower() == "dropped" else y
        if not gone and y is not None:
            units.append((y, w * n))
    if not units:
        raise WorkedValueError(f"no unit is left in the example at {anchor!r}")
    return sum(w * ((line - y) / line) ** alpha for y, w in units if y < line) / sum(w for _, w in units)


def command_options(command):
    words = shlex.split(command)
    at = next(n for n, w in enumerate(words) if w.endswith("check_worked_values.py"))
    path, anchor, words = words[at + 2], words[at + 3], words[at + 4:]
    given = dict(zip(words[::2], words[1::2]))
    return path, anchor, given.get("--measure"), {k: given.get(f"--{k}") for k in OPTIONS if f"--{k}" in given}


def rerun(project, files=None):
    """Each problem of each row of the `## Worked values` tables of the work reports; files from `files` or project."""
    project, problems, rows, files = Path(project), [], [], Path(files or project)
    for report in sorted((project / ".cg-docs" / "work-reports").glob("*.md")):
        part = re.split(r"(?m)^## Worked values\s*$", report.read_text(encoding="utf-8"), maxsplit=1)[1:]
        for line in part[0].split("\n## ", 1)[0].splitlines() if part else []:
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            if len(cells) == 5 and cells[0] != "File" and not set(cells[0]) <= set("-: "):
                rows.append((report.name, *cells))
    for name, file, anchor, measure, value, record in rows:
        where = f"{name}: {file} at {anchor!r}"
        try:
            ran = json.loads((project / record).read_text(encoding="utf-8"))
            path, said, measured, options = command_options(ran.get("command", ""))
            if ran.get("exit") != 0 or (path, said, measured) != (file, anchor, measure):
                problems.append(f"{where}: its record did not exit 0 or is not --compute on this file and anchor")
                continue
            got, places = compute(files / file, anchor, measure, **options), len(value.split(".")[-1])
            if abs(got - float(value)) > 0.5 * 10 ** -places or value not in example(files / file, anchor):
                problems.append(f"{where}: the rerun gives {got:.{places}f}, or {value} is not in the example")
        except (OSError, ValueError, StopIteration, IndexError) as error:
            problems.append(f"{where}: {error}")
    return problems if rows else ["no work report under .cg-docs/work-reports holds a ## Worked values table"]


def main(argv):
    if argv[:1] == ["--compute"]:
        path, anchor, measure, options = command_options(shlex.join(["check_worked_values.py", *argv]))
        try:
            print(compute(path, anchor, measure, **options))
        except (OSError, WorkedValueError) as error:
            print(f"ERROR {error}")
            return 2
        return 0
    problems = rerun(Path(argv[argv.index("--project") + 1]) if "--project" in argv else HUB)
    for problem in problems:
        print(f"ERROR {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
