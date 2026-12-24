"""Tests for the lang-python pack (S19): the port of version 1's Python skill (R48, R49, R50, R52, R58, R59, R113,
R115, R121, R123).

C83 builds its cases at run time from the review, with tools/admin/review_items.py, as the Stata tests do; the anchors
below are each wrong claim's own words, keyed by the review's ID, and a test holds that each anchor finds its claim in
the version 1 text. No list of items is kept here: an item the parser reads with no anchor fails its case.

What the tests read in the shared skill (the skill folder that holds `pack.json`):
- `## Settings`: a table `| Setting | Default | What it does |`; one setting has the default `polars`, and its row
  names `pandas`.
- Routing: a bullet line names, in backticks, the skills or files to read, each as a skill name or as a path from
  the pack's folder. The line for a kind of work holds its word ("analysis", "test" or "tests", "API"); the line for
  a value of the setting starts with a backticked text that holds the value (`polars` or `pandas`).
- The verification profile: a line with "Checks" holds `uv run pytest`, and neither `--exit-zero` nor `-O`.
"""
import hashlib
import json
import re
import subprocess
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[2]
PACK = HUB / "packs" / "lang-python"
REVIEW = HUB / "docs" / "v2" / "reviews" / "python-review.md"
REVIEW_SHA256 = "b9e0a300ff91190688a293f6ecac96796f879e4a355dff49e0ff76aa6021a831"
NAMED = {"C7", "C11", "C12", "C15"}  # the inferred items R58 names
PORTED = [".agents/skills/cg-skill-python-best-practices", ".agents/instructions/python.instructions.md"]
LAYOUT = {PORTED[0]: "python-best-practices", PORTED[1]: "python-shared/references/python.instructions.md"}
V1_LINES_READ = 594  # E2 of the review: what version 1 had an agent read for analysis work (R59)
# A clearing word counts only in code: `[^\n#]*` stops at a `#`, so a comment line or a trailing comment clears nothing.
BLOCK = r"```python\n(?:(?![^\n]*```)(?![^\n#]*(?:{clear}))[^\n]*\n)*?(?![^\n#]*(?:{clear}))[^\n]*(?:{found})"
NO_NAN_TO_END = r"[^\n]*\n(?:(?![^\n]*```)(?![^\n#]*(?:is_nan|fill_nan|isna|isnan))[^\n]*\n)*[^\n]*```"
ANCHORS = {
    "R2": [r"streaming=True"],
    "R3": [r"(?:read|scan)_parquet\([^)\n]*schema_overrides"],
    "R4": [r"[Nn]ever (?:use )?`?pandas`? for new code", r"\| `pandas` for new code \|"],
    "R8": [r"HTTP_422_UNPROCESSABLE_ENTITY", r"asyncio\.get_event_loop\(\)", r"\bOptional\["],
    "C1": [r"pl\.col\(\"is_poor\"\)\.mean\(\)", r"pl\.col\(\"welfare\"\)\.mean\(\)\.alias\(\"mean_welfare\"\)"],
    "C2": [BLOCK.format(clear=r"```|raise|is_not_null|is_null|null_count|is_nan|isna",
                        found=r"\* pl\.col\(\"\w*weight\w*\"\)\)\.sum\(\) / pl\.col\(\"\w*weight\w*\"\)\.sum\(\)")],
    "C3": [r"pl\.when\(pl\.col\(\"(?:income|welfare)\w*\"\) <[^\n]*\n(?:(?![^\n#]*is_null)[^\n]*\n){0,8}?[^\n]*\.otherwise\("],
    "C4": [BLOCK.format(clear=r"is_nan|fill_nan|isna|isnan", found=r"\.null_count\(\)|\.drop_nulls\(") + NO_NAN_TO_END],
    "C5": [r"\.(?:shift|pct_change|cum_sum|diff)\([^)]*\)\.over\((?![^)]*order_by)[^)]*\)"],
    "C6": [r"\.group_by\((?![^)\n]*maintain_order)[^)\n]*\)\s*\.agg\((?:[^()]|\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))*\)"
           r"(?!\s*\.sort\()"],
    "C7": [r"\.unique\((?![^)\n]*maintain_order=True)[^)\n]*subset[^)\n]*\)"],
    "C8": [r"\.sample\((?![^)\n]*(?:seed|random_state)=)[^)\n]*\)", r"np\.random\.seed\("],
    "C9": [r"diagonal_relaxed"],
    "C10": [r"(?<!sorted\()\bglob\.glob\("],
    "C11": [r"one row per individual/household"],
    "C12": [r"\.join\((?![^\n#]*coalesce=True)[^\n]*how=\"full\"",
            r"\.join\((?![^\n#]*validate)[^\n]*how=\"(?:left|inner)\"[^\n]*\n(?:(?![^\n#]*(?:anti|unmatched|raise))[^\n]*\n){2}"],
    "C13": [r"pivot\([^)\n]*aggregate_function="],
    "C14": [r"SCHEMA\w*: dict\[str, pl\.DataType\] = \{\n(?:(?![^\n]*\"\w*(?:id|code)\")[^\n]*\n)*?\}"],
    "C15": [r"assert result\[\"value\"\]\.null_count\(\) == 0", r"#\s*deduplicated"],
    "C17": [r"logger\.(?:debug|info|warning|error|exception|critical)\(\s*\"[^\"]*\",\s*"
            r"(?!extra=|exc_info=|stack_info=|stacklevel=)\w+=", r"logger\.info\(\"msg\", key=val\)"],
    "C18": [r"intercepts it automatically"],
    "C19": [r"identical API to `requests`",
            r"client\.get\((?!\s*f?\"/)[^\n]*\n(?:(?![^\n#]*raise_for_status)[^\n]*\n){0,8}?[^\n]*\b\w*resp\w*\.json\(\)"],
}
SHARED_WORDS = ["household size", "one row per household", "missing", "raise", "share of the weight"]  # R58, Q24
V1_NAMES = ["cg-code-quality", "cg-performance", "cg-architecture", "Copilot", "compound-gpid.local.md", "Pester",
            "scripts/tests/", "secure_fs", ".cg-docs/solutions"]  # R121: F2 and F4
ESTIMATE = re.compile(r"\.sum\(\)\s*/|np\.average\(|\"(?:is_poor|poor\w*|welfare|income|consumption)\"\)?\]?\.mean\(\)")
STOPS = re.compile(r"\braise\b")
SEES_NAN = re.compile(r"is_nan|fill_nan|isnan|isna|isnull")
SEES_NULL = re.compile(r"is_null|null_count|isna|isnull")
DROPS = re.compile(r"^(?=[^\n]*(?:welfare|weight|income|consumption|drop_nulls\(\)|dropna\(\)))[^\n]*(?:drop_nulls\(|"
                   r"drop_nans\(|dropna\(|is_not_null\(\)|is_not_nan\(\)|fill_null\(|fill_nan\((?!None\))|fillna\()", re.M)
PRINTED = re.compile(r"^\s*print\(\s*(?:df|lf|data|frame|survey)\w*\s*(?:\)|\.(?:head|tail|sample|glimpse)\b)|"
                     r"^\s*\w+\.(?:head|tail|glimpse)\([^)]*\)\s*$", re.M)


def review_items():
    import importlib.util
    spec = importlib.util.spec_from_file_location("review_items", HUB / "tools" / "admin" / "review_items.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def review_cases():
    """Each item of sections 1 and 2 that the review measured or ranks P0, and the inferred items R58 names."""
    found = [i for i in review_items().items(REVIEW) if i["section"].startswith(("## 1.", "## 2.")) and
             (i["measured"] or i["priority"] == "P0" or i["id"] in NAMED)]
    return [pytest.param(i, id=f"python-review-{i['id']}") for i in found]


@lru_cache(maxsize=None)
def pack_files():
    return {str(p.relative_to(HUB)): p.read_text(encoding="utf-8") for p in sorted(PACK.rglob("*.md"))}


def shared():
    manifests = list(PACK.glob("*/pack.json"))
    assert len(manifests) == 1, f"{PACK} has {len(manifests)} lead skills"
    return manifests[0].parent


def shared_text():
    return (shared() / "SKILL.md").read_text(encoding="utf-8")


def skills():
    return sorted(p.parent.name for p in PACK.glob("*/SKILL.md"))


def settings():
    """The shared skill's table under `## Settings`: setting name -> (default, the row's text)."""
    part = shared_text().split("\n## Settings", 1)[1].split("\n## ", 1)[0]
    rows = (line.strip("|").split("|") for line in part.splitlines() if line.startswith("| `"))
    return {cells[0].strip(" `"): (cells[1].strip(" `"), "|".join(cells)) for cells in rows}


def routed(test):
    """The files that the shared skill's bullet lines for which `test(line)` holds tell an agent to read."""
    files = set()
    for line in shared_text().splitlines():
        if not re.match(r"\s*[-*] ", line) or not test(line):
            continue
        for name in re.findall(r"`([^`]+)`", line):
            path = PACK / name / "SKILL.md" if (PACK / name / "SKILL.md").is_file() else PACK / name
            if path.is_file() and path.suffix == ".md":
                files.add(path)
    return files


def for_work(word):
    return routed(lambda line: re.search(rf"\b{word}\b", line, re.I))


def for_value(value):
    return routed(lambda line: (m := re.search(r"`([^`]+)`", line)) and value in m.group(1))


def unquoted(text):
    """The text with the marks of a block quote taken off, so that a code block in a quote is a code block."""
    return re.sub(r"(?m)^>[ \t]?", "", text)


def python_blocks(pack_text, texts=None):
    return [(name, block) for name, text in (texts or pack_files()).items()
            for block in pack_text.code_blocks(unquoted(text)) if block.lang in ("python", "py")]


def git(*args, cwd=HUB):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def first_commit_adding(path):
    added = git("log", "--diff-filter=A", "--format=%H", "--reverse", "--", path).split()
    return added[0] if added else None


def version_1(record, folder):
    """The ported files at the version 1 commit of the copy record, by their path in the pack's layout."""
    archive = subprocess.run(["git", "archive", record.commit, *PORTED], cwd=HUB, capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", str(folder)], input=archive.stdout, check=True)
    files = {}
    for source, target in LAYOUT.items():
        root = folder / source
        for p in sorted(root.rglob("*") if root.is_dir() else [root]):
            if p.is_file():
                rel = p.relative_to(root).as_posix() if root.is_dir() else ""
                files[f"packs/lang-python/{target}" + (f"/{rel}" if rel else "")] = p.read_text(encoding="utf-8")
    return files


def as_columns(text):
    """Python's column forms as bare names, so that the shared helper reads `pl.col("welfare") < 40` as it reads
    `welfare < 40`; each line keeps its place."""
    return re.sub(r"\bpl\.col\(\s*\"(\w+)\"\s*\)|\b\w+\[\"(\w+)\"\]", lambda m: m.group(1) or m.group(2), text)


def code_only(text):
    """Python text with each `#` comment taken off, a whole line or the end of one, outside strings; each line keeps
    its place, so that a comment cannot stand for the code that stops, checks or warns."""
    lines, quote = [], None
    for line in text.split("\n"):
        kept, i = [], 0
        while i < len(line):
            if quote:
                step = len(quote) if line.startswith(quote, i) else 2 if line[i] == "\\" else 1
                quote = None if line.startswith(quote, i) else quote
            elif line[i] == "#":
                break
            else:
                quote = next((q for q in ('"""', "'''", '"', "'") if line.startswith(q, i)), None)
                step = len(quote) if quote else 1
            kept.append(line[i:i + step])
            i += step
        quote = quote if quote in ('"""', "'''") else None  # a one-quote string ends with its line
        lines.append("".join(kept).rstrip())
    return "\n".join(lines)


def estimate_problems(blocks, guards):
    """R58 and Q24 in one file: each block that estimates stops with an error on a missing or NaN welfare or weight,
    itself or through a function of the pack that does; and drops such rows only with a warning of their count and
    their share of the weight. The stop, the checks, the call and the warning count only in code, not in a comment."""
    problems = []
    for block in blocks:
        code = code_only(block.text)
        called = any(re.search(rf"\b{name}\(", code) for name in guards)
        checks = called or (STOPS.search(code) and SEES_NAN.search(code) and SEES_NULL.search(code))
        if ESTIMATE.search(block.text) and not checks:
            problems.append(f"block at line {block.start}: an estimate that does not stop on a missing or NaN value")
        if DROPS.search(block.text) and not (re.search(r"warn", code) and re.search(r"share", code)):
            problems.append(f"block at line {block.start}: rows dropped or filled with no warning of their share")
    return problems


def guard_functions(blocks):
    """The functions the pack defines that stop with an error on a missing or NaN value."""
    names = []
    for block in blocks:
        code = code_only(block.text)
        for m in re.finditer(r"(?m)^def (\w+)\(", code):
            body = re.split(r"(?m)^(?=\S)", code[m.end():].partition("\n")[2], maxsplit=1)[0]
            if STOPS.search(body) and SEES_NAN.search(body) and SEES_NULL.search(body):
                names.append(m.group(1))
    return names


# ---- C83: the review's items (R58) ----

@pytest.mark.parametrize("item", review_cases())
def test_review_item_claim_is_gone_from_the_pack(item):
    patterns = ANCHORS.get(item["id"])
    assert patterns, f"{item['id']} ({item['section']}) has no anchor words"
    hits = [f"{name}:{text.count(chr(10), 0, m.start()) + 1}" for pattern in patterns
            for name, text in pack_files().items() for m in re.finditer(pattern, text, re.M)]
    assert hits == [], f"{item['id']}: {item['what'][:120]}"


def test_review_item_copy_is_the_review_and_the_named_items_have_cases():
    assert hashlib.sha256(REVIEW.read_bytes()).hexdigest() == REVIEW_SHA256
    ids = {p.values[0]["id"] for p in review_cases()}
    assert NAMED <= ids and {"C1", "C2", "C3"} <= ids
    assert not re.search(ANCHORS["C7"][0], 'df.sort("hhid").unique(subset=["hhid"], keep="first", maintain_order=True)')
    assert not re.search(ANCHORS["C5"][0], 'pl.col("x").shift(1).over("id", order_by="year")')
    said = ('```python\nimport polars as pl\n# is_null checked elsewhere\ndf.group_by("region").agg(\n'
            '    (pl.col("welfare") * pl.col("weight")).sum() / pl.col("weight").sum()\n)\n```\n')
    assert re.search(ANCHORS["C2"][0], said), "a comment clears the C2 anchor"


def test_review_item_shared_skill_states_the_unit_and_missing_rules():
    text = shared_text()
    assert [w for w in SHARED_WORDS if w not in text] == []


def test_review_item_estimates_stop_on_a_missing_or_nan_welfare_or_weight(pack_text):
    blocks = python_blocks(pack_text)
    guards = guard_functions(block for _, block in blocks)
    found = [f"{name}: {p}" for name in pack_files() for p in estimate_problems([b for n, b in blocks if n == name], guards)]
    assert found == []


def test_review_item_estimate_rule_finds_each_planted_break(pack_text):
    silent = '```python\nrate = (pl.col("is_poor") * pl.col("weight")).sum() / pl.col("weight").sum()\n```\n'
    nan_kept = ('```python\nif df["welfare"].null_count():\n    raise ValueError("missing welfare")\n'
                'rate = df["welfare"].mean()\n```\n')
    dropped = '```python\ndf = df.drop_nulls("welfare")\n```\n'
    said = ('```python\n# raise if is_null or is_nan\n'
            'rate = (pl.col("is_poor") * pl.col("weight")).sum() / pl.col("weight").sum()\n```\n')
    dropped_said = '```python\ndf = df.drop_nulls("welfare")  # warn of the share\n```\n'
    planted = silent + nan_kept + dropped + said + dropped_said
    assert len(estimate_problems([b for _, b in python_blocks(pack_text, {"x": planted})], [])) == 5
    fine = ('```python\ndef check(df):\n    if df["welfare"].is_null().any() or df["welfare"].is_nan().any():\n'
            '        raise ValueError("missing or NaN welfare")\n```\n\n```python\ncheck(df)\n'
            'rate = (pl.col("is_poor") * pl.col("weight")).sum() / pl.col("weight").sum()\n```\n')
    blocks = [b for _, b in python_blocks(pack_text, {"x": fine})]
    assert guard_functions(blocks) == ["check"] and estimate_problems(blocks, ["check"]) == []


def test_review_item_anchors_find_each_claim_in_version_1(tmp_path, pack_text):
    record = pack_text.copy_record("S19")
    assert record, "no evidence record of S19 holds a git archive command"
    old = version_1(record, tmp_path)
    blind = [p.values[0]["id"] for p in review_cases()
             if not any(re.search(a, t, re.M) for a in ANCHORS.get(p.values[0]["id"], []) for t in old.values())]
    assert blind == [], "these anchors find nothing in the version 1 text, so they cannot catch its claim"
    blocks = [b for _, b in python_blocks(pack_text, old)]
    assert estimate_problems(blocks, guard_functions(blocks))


# ---- C154: the copy commit (R123) ----

def test_copy_commit_unchanged_holds_the_version_1_blobs(pack_text):
    record = pack_text.copy_record("S19")
    assert record, "no evidence record of S19 holds a git archive command"
    assert record.paths == PORTED and record.record.get("exit") == 0
    v1 = sorted(line.split()[2] for line in git("ls-tree", "-r", record.commit, "--", *PORTED).splitlines())
    assert len(v1) == 10  # derived from git above; R123 states it
    copy = first_commit_adding("packs/lang-python")
    assert copy
    status = [line.split("\t") for line in git("diff-tree", "--no-commit-id", "-r", "--no-renames", "--name-status",
                                               copy).splitlines()]
    assert not [path for kind, path in status if kind == "D"]
    blobs = sorted(git("rev-parse", f"{copy}:{path}").strip() for kind, path in status if kind in ("A", "M"))
    assert len(blobs) == len(v1) and blobs == v1
    made = datetime.fromisoformat(git("show", "-s", "--format=%cI", copy).strip())
    assert datetime.fromisoformat(record.record["time"].replace("Z", "+00:00")) <= made


# ---- C66, C67, C71, C84: polars by default, pandas as a setting, split like lang-r, efficiency (R48, R49, R52, R59) ----

def test_polars_default_in_the_setting_and_the_examples(pack_text):
    defaults = [name for name, (default, _) in settings().items() if default == "polars"]
    assert len(defaults) == 1, settings()
    pandas_skills = {p.parent for p in for_value("pandas")}
    pandas_only = [f"{name}:{block.start}" for name, block in python_blocks(pack_text)
                   if re.search(r"^\s*import pandas", block.text, re.M) and "polars" not in block.text
                   and (HUB / name).parent not in pandas_skills and (HUB / name).parents[1] not in pandas_skills]
    assert pandas_only == []
    polars = sum(1 for _, block in python_blocks(pack_text) if re.search(r"\bpl\.|import polars", block.text))
    assert polars > sum(1 for _, block in python_blocks(pack_text) if re.search(r"\bpd\.", block.text))


def test_pandas_setting_switches_the_pack_to_pandas():
    [(name, (default, row))] = [(n, v) for n, v in settings().items() if v[0] == "polars"]
    assert "`pandas`" in row, row
    assert for_value("pandas") - for_value("polars"), "no skill or file is read for the pandas setting alone"


def test_split_like_lang_r_a_shared_skill_and_skills_by_kind_of_work():
    others = [name for name in skills() if name != shared().name]
    assert len(others) >= 2, skills()
    assert [name for name in others if f"`{name}`" not in shared_text()] == []
    assert for_value("polars") and for_value("pandas")


def test_efficiency_the_files_read_for_analysis_and_no_block_repeated():
    read = {shared() / "SKILL.md"} | for_work("analysis") | for_value("polars")
    lines = sum(p.read_text(encoding="utf-8").count("\n") for p in read)
    assert lines < V1_LINES_READ, sorted(str(p.relative_to(PACK)) for p in read)
    seen, repeated = {}, []
    for name, text in pack_files().items():
        kept = [(n, line.strip()) for n, line in enumerate(text.splitlines(), 1) if line.strip()]
        for i in range(len(kept) - 9):
            key, where = "\n".join(line for _, line in kept[i:i + 10]), f"{name}:{kept[i][0]}"
            if key in seen:
                repeated.append(f"{seen[key]} and {where}")
            seen.setdefault(key, where)
    assert repeated == [], "a block of ten or more lines appears twice"


# ---- C143: code blocks (R115) ----

def code_block_problems(pack_text, block):
    """What the core names in one block: repro's rules, a printed data row, and guard's `suppression-added`,
    `test-excluded` and `test-skipped` patterns, read from cg.GUARD and applied as guard applies them: a skip outside
    a comment line, a suppression or an exclusion anywhere, since a suppression is a comment."""
    cg = pack_text.tool("cg")
    rules = {rule: pattern for rule, pattern, *_ in cg.GUARD}
    run = re.sub(cg.COMMENT, "", block.text, flags=re.M)
    guarded = [rule for rule, text in (("suppression-added", block.text), ("test-excluded", block.text),
                                       ("test-skipped", run))
               if re.search(rules[rule], text, re.M)]
    return pack_text.repro_problems(block) + ["a printed data row"] * bool(PRINTED.search(block.text)) + guarded


def test_code_blocks_pass_repro_and_guard(pack_text):
    found = [f"{name}:{block.start}: {rule}" for name, block in python_blocks(pack_text)
             for rule in code_block_problems(pack_text, block)]
    assert found == []


def test_code_blocks_pass_repro_and_guard_finds_each_planted_rule(pack_text):
    planted = ('```python\nx = df.sample(n=5)\nfiles = glob.glob("data/*.csv")\npath = "/Users/someone/survey.csv"\n'
               'stamp = datetime.now()\nurl = "https://example.org/a.zip"\napi_key = "abc123"\nprint(df)\n```\n')
    [block] = pack_text.code_blocks(planted)
    assert pack_text.repro_problems(block) == sorted(["unseeded", "unsorted", "home-path", "clock", "network",
                                                      "a credential"])
    assert PRINTED.search(block.text) and not PRINTED.search("print(df.shape)\n")
    fine = '```python\npl.set_random_seed(20261204)\nx = df.sample(n=5, seed=20261204)\nfiles = sorted(glob.glob("*.csv"))\n```\n'
    assert [pack_text.repro_problems(b) for b in pack_text.code_blocks(fine)] == [[]]
    silenced = ('```python\n@pytest.mark.skip(reason="slow")\ndef test_rate():\n    rate = int(x)  # type: ignore\n'
                'try:\n    rate = int(x)\nexcept ValueError: pass\ncollect_ignore = ["test_slow.py"]\n```\n')
    [block] = pack_text.code_blocks(silenced)
    assert code_block_problems(pack_text, block) == ["suppression-added", "test-excluded", "test-skipped"]
    said = '```python\n# pytest.mark.skip would hide this test; do not\ndef test_rate():\n    assert rate == 1\n```\n'
    assert [code_block_problems(pack_text, b) for b in pack_text.code_blocks(said)] == [[]]


# ---- C151: fit with version 2 (R121) ----

def test_fit_with_v2_names_logging_routing_and_profile():
    text = "\n".join(pack_files().values())
    assert [w for w in V1_NAMES if w in text] == []
    manifest = json.loads((shared() / "pack.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "lang-python" and manifest["lenses"] == []
    lines = shared_text().splitlines()
    assert re.search(r'^description: "Read first for any Python work', shared_text(), re.M)
    assert any("`logging`" in line and "package" in line and "script" in line for line in lines)
    assert any("loguru" in line and "application" in line for line in lines)
    assert for_work("analysis") and for_work("tests?") and for_work("APIs?")
    assert all(words in shared_text() for words in ("uv run python", "uv sync --locked", "uv run pytest"))
    checks = [line for line in lines if "Checks" in line and "uv run pytest" in line]
    assert checks and not [line for line in checks if "--exit-zero" in line or re.search(r"(?<![\w-])-O\b", line)]


# ---- C145: blanks for method values, and worked values (R50, R113) ----

def test_method_blank_each_version_1_value_left_a_blank(tmp_path, pack_text):
    record = pack_text.copy_record("S19")
    assert record, "no evidence record of S19 holds a git archive command"
    allowed = pack_text.tool("values").read_allowed(pack_text.tool("values").ALLOWED)
    owed, problems = 0, []
    for name, text in version_1(record, tmp_path).items():
        places = [line for line in text.splitlines() if pack_text.found_by_script(line)]
        where = name if name in pack_files() else next((n for n in pack_files() if Path(n).name == Path(name).name), None)
        now = pack_files().get(where, "")
        texts = allowed.get((HUB / where).resolve(), []) if where else []
        hits = {hit.split(": ", 1)[1] for hit in pack_text.tool("values").scan(HUB / where, texts)} if where else set()
        left = len(places) - len([line for line in places if line in now.splitlines() and line.strip() not in hits])
        blank_lines = sum(1 for line in now.splitlines() if pack_text.blanks(line))
        if where is not None and blank_lines < left:
            problems.append(f"{where}: {left} places of version 1 hold a value, and {blank_lines} lines hold a blank")
        owed += left
    total = sum(1 for text in pack_files().values() for line in text.splitlines() if pack_text.blanks(line))
    assert problems == [] and total >= owed


def test_method_blank_examples_follow_r50(pack_text):
    assert {name: p for name, text in pack_files().items() if (p := pack_text.blank_problems(as_columns(text)))} == {}


def test_method_blank_reads_python_forms(pack_text):
    bad = '```python\ndf = pl.DataFrame({"welfare": [12.0, 15.0]})\nis_poor = pl.col("welfare") < 40\n```\n'
    assert "strictly inside" in " | ".join(pack_text.blank_problems(as_columns(bad)))


def test_method_blank_worked_values_match_the_script(pack_text):
    cwv = pack_text.tool("worked")
    assert [p for p in cwv.rerun(pack_text.main_checkout(), HUB) if "packs/lang-python" in p] == []


# ---- #270: survey work and the remaining two claims of the Python review ----

ANALYSIS = PACK / "python-analysis"
SURVEY = ANALYSIS / "workflows/survey-estimates.md"
STATA = ANALYSIS / "workflows/stata-files.md"
ECON = ANALYSIS / "workflows/econometrics.md"
API = PACK / "python-technical/workflows/api-patterns.md"
TESTING = PACK / "python-testing/workflows/testing-pytest.md"
PACKAGES = ANALYSIS / "references/package-decisions.md"


def example_code(pack_text, path):
    return "\n".join(code_only(b.text) for b in pack_text.code_blocks(path.read_text(encoding="utf-8"))
                     if b.lang == "python")


@pytest.mark.parametrize("path", [SURVEY, STATA, ECON])
def test_survey_route_only_for_this_kind_of_work(path):
    index = (ANALYSIS / "SKILL.md").read_text(encoding="utf-8")
    assert f"]({path.relative_to(ANALYSIS).as_posix()})" in index
    assert path not in for_work("analysis") | for_value("polars") | for_value("pandas")
    assert 'derived-from: "own work"' in path.read_text(encoding="utf-8").split("\n---\n")[0]


def test_survey_worked_values_from_households(pack_text):
    """Expand the toy households into people. Check Gini by pairwise gaps, independently of the Lorenz curve."""
    import ast
    worked = pack_text.tool("worked")
    anchor = "def test_household_estimates"
    example = worked.example(SURVEY, anchor)
    columns = worked.data(example)
    people = sorted(y for y, w, n in zip(columns["welfare"], columns["weight"], columns["hh_size"])
                    for _ in range(int(w * n)))
    assert len(people) == 6
    expected = ast.literal_eval(re.search(r"expected = (\{.*?\})", example, re.S)[1])
    total = sum(people)
    assert expected == pytest.approx({
        "total": total, "mean": total / len(people), "median": people[2],
        "bottom_third": sum(people[:2]) / total,
        "gini": sum(abs(a - b) for a in people for b in people) / (2 * len(people) * total),
        **{key: worked.compute(SURVEY, anchor, key) for key in ("fgt0", "fgt1", "fgt2")},
    })
    assert "pytest.approx(expected)" in example


def test_survey_weight_and_population_in_code(pack_text):
    code = example_code(pack_text, SURVEY)
    assert 'stop_on_missing(df, ["welfare", "weight", "hh_size"])' in code
    assert 'w = weight * size' in code
    assert "order = np.lexsort((w, y))" in code and "cumulative = np.cumsum(w[order])" in code
    assert 'cutoff = 0.5 * total_weight * (1 - max(1e-12, len(y) * np.finfo(float).eps))' in code
    assert 'y[order[np.searchsorted(cumulative, cutoff, side="left")]]' in code
    assert all(f"np.average({v}, weights=w)" in code for v in ("poor", "gap", "gap**2"))
    assert "np.trapezoid" in code and "np.interp" in code


def test_survey_keeps_full_design_for_subpopulation(pack_text):
    code = example_code(pack_text, SURVEY)
    assert 'svy.Design(stratum="stratum", psu="psu", wgt="weight")' in code
    assert 'where=pl.col("member") == 1' in code and ".filter(" not in code
    assert 'stop_on_missing(persons,' in code
    # The two PSU contrasts per design, checked independently with Stata.
    pairs = re.findall(r"pytest\.approx\(\((\d+), ([0-9.]+)\)\)", code)
    assert [float(v) for pair in pairs for v in pair] == pytest.approx(
        [5, (2**2 + 14**2)**0.5 / 12, 6, (5**2 + 11**2)**0.5 / 6])
    assert "subpop(member)" in SURVEY.read_text(encoding="utf-8")


def test_survey_stata_readers_keep_tags_and_codes(pack_text):
    code = example_code(pack_text, STATA)
    for word in ("convert_categoricals=False", "convert_missing=True", "preserve_dtypes=True",
                 "user_missing=True", "variable_value_labels", "informative_nulls=", "use_value_labels=False"):
        assert word in code
    text = STATA.read_text(encoding="utf-8")
    assert all(word in text for word in (".a", ".z", "float(0.1)", "%td", "%tc", "%tC", "cofC()", "strL"))


def test_survey_weighted_cluster_comparison(pack_text):
    code = example_code(pack_text, ECON)
    assert code.index("pf.feols(") < code.index("sm.WLS(") < code.index("IV2SLS(")
    for word in ('stop_on_missing(', 'weights_type="aweights"', '"CRV1": "psu"', "k_adj=True", "G_adj=True",
                 '"use_correction": True', 'debiased=True', '0.5543196128554'):
        assert word in code


def test_survey_pandas_missing_key_and_merge(pack_text):
    path = ANALYSIS / "references/pandas-reference.md"
    code = example_code(pack_text, path)
    assert "dropna=False" in code and "stop_on_missing(" in code
    assert 'validate="m:1"' in code and 'indicator=True' in code and '"left_only"' in code
    assert ".loc[" in code and "is_string_dtype" in code


@pytest.mark.parametrize("path", [API, TESTING])
def test_survey_mocks_check_a_worked_headcount(pack_text, path):
    code = example_code(pack_text, path)
    assert not re.search(r"assert (?:0 <= .* <= 1|.*headcount.* >= 0)", code)
    assert 'pytest.approx(3 / 5)' in code and '"weight": [1.0, 2.0, 1.0, 1.0]' in code


def test_survey_test_guidance(pack_text):
    code = example_code(pack_text, TESTING)
    assert "rel_tol=" in code and "abs_tol=" in code and "pytest.approx" in code
    assert "caplog.records" in code
    text = TESTING.read_text(encoding="utf-8")
    assert all(word in text for word in ("Before restructuring", "independent", "Stata", "loguru"))


def test_survey_rebuild():
    text = (PACK / "python-technical/workflows/project-setup.md").read_text(encoding="utf-8")
    assert all(word in text for word in (".python-version", "uv sync --locked", "uv run python scripts/run_analysis.py",
                                         "nbconvert --execute", "cg.py repro", "clock", "fixed order"))


def test_survey_read_saved_pip_copy(pack_text):
    code = example_code(pack_text, PACKAGES)
    assert "timeout=" in code
    assert code.index("raise_for_status()") < code.index('open("xb")') < code.index("read_bytes()")
    assert "retrieved.isoformat()" in code


def test_survey_chart_uses_source_and_prepared_series(pack_text):
    code = example_code(pack_text, PACKAGES)
    assert "theme_minimal" not in code
    assert all(word in code for word in ("caption=", "dpi=300", 'lineend="round"', "scale_color_manual"))


def test_survey_privacy_includes_errors_and_test_output():
    assert all(word in shared_text() for word in ("Never print or log data rows", "error messages", "test output"))


def test_survey_blocking_calls_stay_off_the_event_loop(pack_text):
    code = example_code(pack_text, API)
    assert "def get_data_sync" not in code and "time.sleep(" not in code
    assert "async def estimate_poverty" not in code and "def estimate_poverty(" in code
    assert "await client.get(" in code and "await run_in_threadpool(" in code
    text = API.read_text(encoding="utf-8")
    assert "thread pool" in text and "https://fastapi.tiangolo.com/async/" in text


def test_survey_minimum_comes_from_the_plan(pack_text):
    folder = PACK / "python-technical/workflows"
    for name in ("project-setup", "logging-and-errors"):
        code = example_code(pack_text, folder / f"{name}.md")
        assert not re.search(r"df.height < \d+|minimum=\d+|fewer than \d+", code, re.I)
        assert "minimum: int," in code
    assert "if df.height < minimum:" in example_code(pack_text, folder / "logging-and-errors.md")


def test_survey_grouped_example_uses_shared_check(pack_text):
    code = example_code(pack_text, PACKAGES)
    assert 'stop_on_missing(df, ["welfare", "weight"])' in code


def test_survey_stata_month_keeps_its_unit(pack_text):
    code = example_code(pack_text, STATA)
    assert 'meta.original_variable_types["month"] == "%tm"' in code
    assert 'raw["month"][0] == 722' in code and '"2020-03"' in code
    assert '.select("code", "cost", "cost_null", "day", "day_null", "note")' in code
    assert "columns=" not in code.split("prs.read_readstat(", 1)[1].split(".select(", 1)[0]
    text = STATA.read_text(encoding="utf-8")
    assert all(fmt in text for fmt in ("%tm", "%tq", "%tw", "%th", "%ty"))


def test_survey_stata_dates_keep_both_missing_codes(pack_text):
    code = example_code(pack_text, STATA)
    assert "convert_dates=False" in code and "disable_datetime_conversion=True" in code
    assert 'audit["day"].map(str).tolist()[2:] == [".a", "."]' in code
    assert 'raw["day"].to_list()[2:] == ["a", None]' in code
    assert 'data["day_null"].to_list()[2:] == [".a", None]' in code


def test_survey_first_crossing_decimal_weights(pack_text):
    code = example_code(pack_text, SURVEY)
    assert "range(1, 15)" in code and '"weight": [0.1] * 14' in code
    assert '["median"] == pytest.approx(7)' in code
    assert "np.quantile(" not in code


def test_survey_quantile_conventions():
    text = SURVEY.read_text(encoding="utf-8")
    assert all(word in text for word in ("_pctile", "2.5", "first crossing", "interpolation", "boundary"))


def test_survey_household_headcount_under_design(pack_text):
    code = example_code(pack_text, SURVEY)
    assert "stop_on_missing(households," in code
    assert 'person_weight=pl.col("weight") * pl.col("hh_size")' in code
    assert 'poor=(pl.col("welfare") < line).cast(pl.Int8)' in code
    assert 'wgt="person_weight"' in code and 'mean(y="poor")' in code
    # Two represented people below the line in stratum 2, one in stratum 1.
    pair = re.search(r"pytest\.approx\(\((0\.\d+), ([0-9.]+)\)\)", code)
    assert pair and tuple(map(float, pair.groups())) == pytest.approx((3 / 6, 5**0.5 / 6))


def test_survey_fixed_effect_parameter_count():
    text = ECON.read_text(encoding="utf-8")
    assert all(term in text for term in ('k_fixef="nonnested"', 'k_fixef="full"', 'fixef_rm="none"',
                                         "areg", "0.09265", "0.09758"))


def test_survey_api_registers_errors_on_each_app(pack_text):
    code = example_code(pack_text, API)
    factory = code.split("def create_app() -> FastAPI:", 1)[1].split("    return app", 1)[0]
    assert "    register_handlers(app)" in factory
    assert "app = create_app()" in code
    handlers = code.split("def register_handlers(app: FastAPI)", 1)[1]
    for error, status in (("DataNotFoundError", 404), ("DataQualityError", 422), ("InsufficientSampleError", 422)):
        assert re.search(rf"    @app.exception_handler\({error}\)\n    async def .*\n        return JSONResponse\(status_code={status},", handlers)


@pytest.mark.parametrize("path,numeric,infinite", [
    (shared() / "SKILL.md", "col.dtype.is_numeric()", "col.is_infinite().any()"),
    (ANALYSIS / "references/pandas-reference.md", "is_integer_dtype(col.dtype)", "np.isinf(col).any()"),
])
def test_survey_guard_checks_all_float_columns_but_allows_text_ids(pack_text, path, numeric, infinite):
    body = example_code(pack_text, path).split("def stop_on_missing(", 1)[1].split("    if welfare in columns", 1)[0]
    loop = body.split("    for name in columns:", 1)[1]
    assert infinite in loop and numeric in loop
    assert re.search(r"if name in \(welfare, weight\) and not .*:\n +raise ValueError", loop)
    assert "infinite" in loop and "numeric" in loop


def test_survey_guard_examples_include_invalid_inputs_and_valid_psu(pack_text):
    code = example_code(pack_text, TESTING)
    assert '["welfare", "weight", "x"]' in code and 'float("inf")' in code
    assert '["welfare", "weight"]' in code and '["a", "b"]' in code
    assert '"psu": ["A", "B"]' in code
    assert 'stop_on_missing(df, ["welfare", "weight", "x", "psu"])' in code


def test_survey_stata_string_lengths_across_formats(pack_text):
    text = STATA.read_text(encoding="utf-8")
    assert all(word in text for word in ("118", "119", "32,767", "write_dta", "empty strings"))
    assert 'len(data["note"][0]) == len(raw["note"][0]) == 3000' in example_code(pack_text, STATA)


def test_pandas_forms_see_a_nan_that_pyarrow_holds():
    text = (ANALYSIS / "references/pandas-reference.md").read_text(encoding="utf-8")
    assert "(col.isna() | (col != col)).sum()" in text
    assert 'df["welfare"].isna() | (df["welfare"] != df["welfare"])' in text
