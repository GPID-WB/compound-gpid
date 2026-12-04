"""Shared helpers of the pack tests (S13, and S14, S19 after it): the scan of a pack's code blocks against what the
core's `repro` scan and `guard` name (C130, C143, C149), the checker of R50's blanks and made-up lines (C68, C69,
C145), and the record of a copy commit (C153, C154).

The tests take them through the `pack_text` fixture. Every pattern of the core is read from `cg.py` itself, and
every worked value is computed by `tools/admin/check_worked_values.py`, so that one piece of code reads an example.
"""
import functools
import importlib.util
import json
import re
import subprocess
from decimal import Decimal, InvalidOperation
from pathlib import Path
from types import SimpleNamespace

import pytest

HUB = Path(__file__).resolve().parents[2]
HTML = {"a", "b", "br", "code", "details", "div", "em", "hr", "i", "img", "kbd", "li", "ol", "p", "pre", "span", "strong",
        "sub", "summary", "sup", "table", "td", "th", "tr", "ul"}
BLANK = re.compile(r"<([a-z][a-z0-9_]*)>")
TIME_UNIT = re.compile(r"\b(per day|a day|per month|per year)\b", re.I)
WHOM_UNIT = re.compile(r"\bper (person|adult equivalent|household)\b", re.I)
WRONG = re.compile(r"\b(wrong|bad|incorrect|avoid|don't|do not)\b|❌", re.I)
WELFARE = r"\w*(?:welfare|income|consumption)\w*"
INDICATOR = re.compile(rf"\b(\w+)\s*(?:=|<-)\s*\(?\s*{WELFARE}\s*<=?\s*(<\w+>|\d+(?:\.\d+)?)")
MADE_UP = re.compile(rf"\b{WELFARE}\s*<=?\s*(\d+(?:\.\d+)?)\b|\b(?:local\s+|global\s+)?(?:\w*line\w*|threshold|z)\b"
                     r"\s*(?:=|<-)?\s*(\d+(?:\.\d+)?)\s*$|\bline\((\d+(?:\.\d+)?)\)", re.I)
VALUE_COLUMN = re.compile(r"\b\w*(?:poor|pov|line|fgt|hc|head|gap)\w*?_(\d{3,4})\b", re.I)
PRINTED = re.compile(r"^\s*(?:(?:qui\w*|noi\w*|cap\w*)\s+)*(?:by\w*\s[^:]*:\s*)?(?:list|browse|br|edit)\b|"
                     r"\bputdocx\s+table\s+\w+\s*=\s*data\(", re.M)
CREDENTIAL = (r"(?i)\b(?:password|passwd|api_?key|apikey|secret)[\"']?\s*[(=:]\s*[\"']?[A-Za-z0-9_]|"
              r"\bkey[\"']?\s*[(:]\s*[\"'][^\"']+[\"']")
DO_FILE = re.compile(r"^\s*(?:clear all|log using)\b", re.M)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@functools.lru_cache(maxsize=None)
def tool(name):
    paths = {"cg": "packs/core/cg/scripts/cg.py", "values": "tools/check_method_values.py",
             "worked": "tools/admin/check_worked_values.py"}
    return load(f"pack_text_{name}", HUB / paths[name])


def code_blocks(text):
    """Each fenced block: its language, the number of its first code line, its lines, and the 3 lines above it."""
    blocks, lines, at = [], text.splitlines(), None
    for number, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            if at is None:
                at = (line.strip().strip("`").strip().lower(), number)
            else:
                lang, start = at
                before = "\n".join(lines[max(0, start - 4):start - 1])
                blocks.append(SimpleNamespace(lang=lang, start=start + 1, lines=lines[start:number - 1], before=before,
                                              text="\n".join(lines[start:number - 1])))
                at = None
    return blocks


def blanks(text):
    return [name for name in BLANK.findall(text) if name not in HTML]


def found_by_script(line):
    return tool("values").find(line)


def blank_problems(text):
    """What breaks R50 in one file's text: each problem as a short sentence with its line number."""
    problems, lines = [], text.splitlines()
    for number, line in enumerate(lines, 1):
        near = (lines[number - 2] if number > 1 else "") + "\n" + line
        for name in {n for n in blanks(line) if "line" in n and "ppp" not in n}:
            if not any("ppp" in b for b in blanks(near)) or not TIME_UNIT.search(near) or not WHOM_UNIT.search(near):
                problems.append(f"line {number}: <{name}> has no vintage blank, no unit of time or no unit of whom "
                                f"(per person, per adult equivalent or per household) on its line or the line above")
    for block in code_blocks(text):
        where, wrong = f"block at line {block.start}", bool(WRONG.search(block.before + "\n" + block.text))
        vintages = [b for b in blanks(block.text) if "ppp" in b]
        if len(set(vintages)) > 1 and not wrong:
            problems.append(f"{where}: two different vintage blanks outside the wrong half of a contrast")
        if wrong and len(set(vintages)) == 1 and len(vintages) > 1:
            problems.append(f"{where}: one vintage blank where the wrong half of a contrast needs two")
        targets = {}
        for target, token in INDICATOR.findall(block.text):
            targets.setdefault(token, set()).add(target)
        problems += [f"{where}: {token} stands for several lines ({', '.join(sorted(t))})"
                     for token, t in targets.items() if len(t) > 1]
        for m in VALUE_COLUMN.finditer(block.text):
            if Decimal(m.group(1)) / 100 in tool("values").VALUES:
                problems.append(f"{where}: the column {m.group(0)} is named after a line's value")
        problems += made_up_problems(block, where)
    return problems


def made_up_problems(block, where):
    problems, welfare = [], []
    try:
        columns = tool("worked").data(block.text)
        welfare = [v for name in tool("worked").COLUMNS["welfare"] for v in columns.get(name, []) if v is not None]
    except (ValueError, InvalidOperation):
        pass
    every = re.search(r"\b(every|no|none of the)\s+(unit|household|person|people)s?\b[^.\n]*\bpoor", block.before
                      + "\n" + block.text, re.I)
    for line in block.lines:
        for m in MADE_UP.finditer(re.sub(r"\s+(//|#).*$", "", line)):
            value = float(next(g for g in m.groups() if g))
            if value == 0:
                continue  # a sign check, such as welfare < 0, holds no line
            if found_by_script(line) or value < 10:
                problems.append(f"{where}: the made-up line {value:g} is below 10 or is found by the method-value search")
            elif welfare and not every and not min(welfare) < value < max(welfare):
                problems.append(f"{where}: the made-up line {value:g} is not strictly inside the example's welfare values")
    return problems


def repro_problems(block):
    """What the core's `repro` scan and `guard` name in one code block, by rule."""
    cg, stata = tool("cg"), block.lang in ("stata", "")
    run = [re.sub(cg.COMMENT, "", line) for line in block.lines]
    found, kind = [], {"r": cg.R_CODE, "python": cg.PY_CODE, "py": cg.PY_CODE}.get(block.lang, cg.STATA * stata)
    for rule, kinds, part, pattern, clears, _ in cg.DETERMINISM:
        if part != "code" or (rule == "unseeded" and kinds != kind) or (rule == "unsorted" and kind != cg.PY_CODE):
            continue
        cleared = False
        for line in run:
            cleared = cleared or bool(clears and re.search(clears, line))
            if not cleared and re.search(pattern, line):
                found.append(rule)
                break
    silenced = next(pattern for _, pattern, *_ in cg.GUARD
                    if re.search(pattern, "capture assert x > 0") and not re.search(pattern, "assert x > 0"))
    for n, line in enumerate(run):
        if stata and re.search(silenced, line) and "_rc" not in " ".join(run[n + 1:n + 4]):
            found.append("capture with no _rc")
    text = "\n".join(run)
    if stata and DO_FILE.search(text) and not re.search(r"^\s*version\s+\d", text, re.M):
        found.append("a do-file with no version")
    if stata and PRINTED.search(text):
        found.append("a printed data row")
    if re.search(CREDENTIAL, text) or re.search(cg.PUSHED_LINES["token"], text):
        found.append("a credential")
    return sorted(set(found))


def main_checkout():
    common = subprocess.run(["git", "-C", str(HUB), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            capture_output=True, text=True).stdout.strip()
    return Path(common).parent if common else HUB


def evidence_records(report="2026-12-01-release-compound-gpid-2-0"):
    """The records of a work report, in the main checkout and in this one, by their time."""
    seen = {}
    for root in {main_checkout(), HUB}:
        for path in sorted((root / ".cg-docs" / "evidence" / report).glob("*.json")):
            seen.setdefault(path.name, json.loads(path.read_text(encoding="utf-8")))
    return sorted(seen.values(), key=lambda r: r.get("time", ""))


def copy_record(slice_id):
    """The first record, after the slice's first `tier` record, whose command runs `git archive`; with the version 1
    commit and the paths that command names. None when there is none."""
    records = evidence_records()
    tier = next((r for r in records if r.get("kind") == "tier" and r.get("slice") == slice_id), None)
    for record in records if tier else []:
        m = re.search(r"\bgit (?:-C \S+ )?archive (\w{7,40}) ([^|]+)\|", record.get("command", ""))
        if record.get("time", "") >= tier["time"] and m:
            return SimpleNamespace(record=record, commit=m.group(1), paths=m.group(2).split())
    return None


@pytest.fixture
def pack_text():
    return SimpleNamespace(code_blocks=code_blocks, blanks=blanks, blank_problems=blank_problems,
                           repro_problems=repro_problems, copy_record=copy_record, main_checkout=main_checkout,
                           found_by_script=found_by_script, tool=tool)
