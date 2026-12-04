"""Find World Bank poverty lines and PPP years written into text and code.

Usage: python tools/check_method_values.py [--allowed FILE] PATH [PATH ...]

A method value is the user's choice, never the plugin's (R50), so packs,
tests and fixtures must hold none. The values looked for are the
international and higher lines of each PPP series and the prosperity
standard, in LINES_CENTS (cents, so that this file holds none of them as
written), and the PPP years, YEARS. A line is found:
- written with two decimals, anywhere, as a whole word;
- as a number whatever its decimals, after a `$`, before "a day" or "per day", or assigned to, compared with or
  passed as an argument whose name holds `line` or `threshold` or is `z`; or compared with a name that holds
  `welfare`, `income`, `consumption` or `poor`. The name may carry a type (`z: float = ...`) or be a quoted
  column (`df["welfare"]`, `col("welfare")`); each number of an assigned vector (`c(...)`, `[...]`) is read.
A year of YEARS is found on any line that holds the three letters p, p, p
in any case. Stata's graph options `xline()` and `yline()` are never read.

The allow-list (default: method_values_allowed.json beside this file) names
places that are not method values: a file (`path`, from the hub's root, or
absolute), a text on its line (`text`) and a `reason`. It skips only a match
with two decimals and no context: a line found by its context or a year is
always reported, so the list cannot hide a real line.

Data files (DATA_SUFFIXES) are never read. Exit code 1 when a value is found,
with each file and line printed; 2 when a path does not exist or the
allow-list is not valid; 0 otherwise.
"""
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
ALLOWED = Path(__file__).resolve().parent / "method_values_allowed.json"
# International and higher lines by round of the International Comparison Program: 1985, 1993, 2005,
# 2011, 2017 and 2021; then the prosperity standard at the last two rounds.
LINES_CENTS = (101, 108, 125, 200, 190, 320, 550, 215, 365, 685, 300, 420, 830, 2500, 2800)
YEARS = range(1985, 2031)
DATA_SUFFIXES = (".csv", ".tsv", ".dta", ".parquet", ".rds", ".rda", ".feather", ".xlsx", ".sav")
SKIP_FOLDERS = {".git", "__pycache__"}

VALUES = {Decimal(c) / 100 for c in LINES_CENTS}
TWO = {f"{value:.2f}" for value in VALUES}
NUM = r"(?<![\w.])(\d+(?:\.\d+)?)(?!\w|\.\d)"
NAME = r"(?<![\w$.])(?:[\w.$]*(?:\[|col\()\s*['\"])?([A-Za-z_][\w.$]*)(?:['\"]\s*[\])])?(?:\[[^\]]*\])?['\"]?"
LIST = r"(?:c\(|[\[(])?\s*((?<![\w.])\d+(?:\.\d+)?(?:\s*,\s*\d+(?:\.\d+)?)*)(?!\w|\.\d)"  # one number or a vector
SET = r"(?:\s*:\s*[\w.\[\]]+(?=\s*=))?\s*(?:<<-|<-|:=|==|!=|~=|<=|>=|=|<|>|:(?=\s))\s*"  # a YAML colon, not file:line
COMPARE = r"\s*(?:==|!=|~=|<=|>=|<|>)\s*"
GRAPH = re.compile(r"\b[xy]line\s*\([^)]*\)?")
TWO_DECIMAL = re.compile(r"(?<![\w.])(\d+\.\d\d)(?!\w|\.\d)")
CONTEXT = [  # (pattern, group of the name or None, kind of name)
    (re.compile(r"\$\s*" + NUM), None, None),
    (re.compile(NUM + r"(?:\s+[^\d\s]\S*)?\s+(?:a|per)\s+day\b", re.I), None, None),
    (re.compile(NAME + SET + LIST), 1, "line"),
    (re.compile(r"\b(?:local|global|loc|gl|scalar|sca)\s+" + NAME + r"\s*=?\s*" + NUM), 1, "line"),
    (re.compile(NAME + r"\(\s*" + NUM), 1, "line"),
    (re.compile(NAME + COMPARE + NUM), 1, "welfare"),
    (re.compile(NUM + COMPARE + NAME), 2, "line"),
    (re.compile(NUM + COMPARE + NAME), 2, "welfare"),
]


def names_a(kind, name):
    low = name.lower()
    if kind == "line":
        return "line" in low or "threshold" in low or name == "z"
    return any(word in low for word in ("welfare", "income", "consumption", "poor"))


def find(line):
    """Each value on one line, as (kind, text): kind is two-decimal, context or ppp-year."""
    line = GRAPH.sub(" ", line)
    found = {("two-decimal", m.group(1)) for m in TWO_DECIMAL.finditer(line) if m.group(1) in TWO}
    for pattern, name_group, kind in CONTEXT:
        for m in pattern.finditer(line):
            for number in re.findall(NUM, m.group(3 - name_group if name_group else 1)):
                if Decimal(number) in VALUES and (not name_group or names_a(kind, m.group(name_group))):
                    found.add(("context", number))
    if "ppp" in line.lower():
        found |= {("ppp-year", y) for y in re.findall(r"(?<!\d)(\d{4})(?!\d)", line) if int(y) in YEARS}
    return sorted(found)


def read_allowed(path):
    """Map each listed file to the texts that mark its places; None when the list is not valid."""
    try:
        entries = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"ERROR the allow-list {path} cannot be read: {error}")
        return None
    places = {}
    for number, entry in enumerate(entries if isinstance(entries, list) else [None], 1):
        if not isinstance(entry, dict) or set(entry) != {"path", "text", "reason"} or \
                not all(isinstance(v, str) and v.strip() for v in entry.values()):
            print(f"ERROR {path} entry {number}: needs path, text and reason, none of them empty")
            return None
        places.setdefault((HUB / entry["path"]).resolve(), []).append(entry["text"])
    return places


def files(path):
    paths = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
    for p in paths:
        if p.suffix.lower() not in DATA_SUFFIXES and not SKIP_FOLDERS & set(p.parts):
            yield p


def scan(path, texts):
    try:
        text = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return []  # not text
    hits = []
    for number, line in enumerate(text.splitlines(), 1):
        if any(kind != "two-decimal" or not any(t in line for t in texts) for kind, _ in find(line)):
            hits.append(f"{path}:{number}: {line.strip()}")
    return hits


def main(argv):
    allowed = ALLOWED
    if "--allowed" in argv:
        at = argv.index("--allowed")
        allowed, argv = Path(argv[at + 1]), argv[:at] + argv[at + 2:]
    places = read_allowed(allowed)
    missing = [a for a in argv if not Path(a).exists()]
    for path in missing:
        print(f"ERROR {path} does not exist")
    if places is None or missing or not argv:
        return 2
    hits = [hit for a in argv for f in files(Path(a)) for hit in scan(f, places.get(f.resolve(), []))]
    for hit in hits:
        print(hit)
    print(f"{len(hits)} lines hold a poverty line or a PPP year")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
