"""Tests for the lang-r pack without method numbers (S14): the blanks of R50 that replace each poverty line and PPP
year (C68), the code blocks that the core's `repro` scan and `guard` would name (C149, R119), and the rule of what
the weight of an FGT example counts (C150, R120).

They take the shared helpers of tests/packs/conftest.py through the `pack_text` fixture, as the lang-stata tests do,
so that the same code reads the blanks, the made-up lines and the code blocks of every pack.
"""
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import pytest

HUB = Path(__file__).resolve().parents[2]
PACK = HUB / "packs" / "lang-r"
SLICE = "S14"
REPORT = "2026-12-01-release-compound-gpid-2-0"

# Each worked value that S14 writes or changes in the pack's prose (R113): the file, the anchor text that names
# the example, the measure, the options of `tools/admin/check_worked_values.py --compute`, and the value as the
# example writes it. The test computes each with the script, so that one piece of code reads an example.
WORKED = [
    ("packs/lang-r/r-analytical/workflows/welfare-patterns.md", "FGT denominator covers entire population", "fgt1",
     {"unit": "person"}, "0.3"),
    ("packs/lang-r/r-analytical/workflows/welfare-patterns.md", "FGT handles single observation", "fgt1",
     {"unit": "person"}, "0.25"),
    ("packs/lang-r/r-analytical/workflows/welfare-patterns.md", "FGT is 1 when all are poor", "fgt0",
     {"unit": "person"}, "1.0"),
    ("packs/lang-r/r-analytical/workflows/welfare-patterns.md", "FGT is 0 when none are poor", "fgt0",
     {"unit": "person"}, "0.0"),
    ("packs/lang-r/r-testing/references/test-integrity.md", "**Reference value**", "fgt0",
     {"unit": "person", "line": "20"}, "0.333"),
]
# R120: the files whose FGT examples, headcounts or population total must say what the weight counts, and the
# heading of the part where the rule must stand.
UNIT_RULE = {
    "r-analytical/workflows/welfare-patterns.md": "## FGT Poverty Indices with collapse",
    "r-analytical/workflows/survey-analysis.md": "## Point Estimates with collapse",
    "r-tidyverse/references/tidyverse-reference.md": "## GPID-Specific Patterns in Tidyverse",
}
UNIT_WORDS = ["household size", "one row per household", "one row per person"]


@lru_cache(maxsize=None)
def pack_files():
    return {str(p.relative_to(HUB)): p.read_text(encoding="utf-8") for p in sorted(PACK.rglob("*.md"))}


def git(*args):
    return subprocess.run(["git", *args], cwd=HUB, capture_output=True, text=True, check=True).stdout


def first_tier_commit(pack_text):
    """The commit of S14's first `tier` record, the earliest by its time, in the main checkout or this one."""
    tiers = []
    for root in {pack_text.main_checkout(), HUB}:
        for path in sorted((root / ".cg-docs" / "evidence" / REPORT).glob("*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            if record.get("kind") == "tier" and record.get("slice") == SLICE:
                tiers.append(record)
    return min(tiers, key=lambda r: r.get("time", "")).get("commit") if tiers else None


def files_at(commit, folder):
    """The pack's text files at `commit`, each read with `git show` into `folder`, by its path from the hub."""
    files = {}
    for name in git("ls-tree", "-r", "--name-only", commit, "--", "packs/lang-r").split():
        target = folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(subprocess.run(["git", "show", f"{commit}:{name}"], cwd=HUB, capture_output=True,
                                          check=True).stdout)
        files[name] = target
    return files


def made_up_lines(pack_text, text):
    """The lines of test code (a block with `test_that(` or `expect_`) that hold a made-up line R50 allows: a whole
    number of 10 or more that the method-value search does not find and that the R50 checker accepts."""
    count = 0
    for block in pack_text.code_blocks(text):
        if not re.search(r"\btest_that\(|\bexpect_\w+\(", block.text) or pack_text.blank_problems(
                f"```{block.lang}\n{block.text}\n```\n"):
            continue
        count += sum(1 for line in block.lines if not pack_text.found_by_script(line) and
                     re.search(r"\b\w*line\w*\s*(?:<-|=)\s*[1-9]\d+\s*$", re.sub(r"\s+#.*$", "", line)))
    return count


def roxygen_as_code(block):
    """The block with the `#'` of roxygen lines taken off, so that an `@examples` draw is read as code (R119)."""
    lines = [re.sub(r"^(\s*)#'\s?", r"\1", line) for line in block.lines]
    return SimpleNamespace(lang=block.lang, start=block.start, lines=lines, before=block.before, text="\n".join(lines))


# ---- C68 (R18, R50, R113): each method value is a blank, and each example follows R50 ----

def test_method_blank_each_place_at_the_tier_commit_holds_a_blank(tmp_path, pack_text):
    commit = first_tier_commit(pack_text)
    assert commit, f"no `tier` record of {SLICE} in the evidence of the work report"
    values = pack_text.tool("values")
    allowed = values.read_allowed(values.ALLOWED)
    places, problems = 0, []
    for name, path in files_at(commit, tmp_path).items():
        found = values.scan(path, allowed.get((HUB / name).resolve(), []))
        if not found:
            continue
        places += len(found)
        now = (HUB / name).read_text(encoding="utf-8") if (HUB / name).is_file() else None
        if now is None:
            problems.append(f"{name}: held {len(found)} places at {commit[:8]} and is gone now")
            continue
        kept = [hit.split(": ", 1)[1] for hit in found
                if any(line.strip() == hit.split(": ", 1)[1] and values.find(line) for line in now.splitlines())]
        served = sum(1 for line in now.splitlines() if pack_text.blanks(line)) + made_up_lines(pack_text, now)
        if kept:
            problems.append(f"{name}: still holds {kept}")
        if served < len(found):
            problems.append(f"{name}: {len(found)} places held a value at {commit[:8]}, and {served} lines hold a "
                            f"blank, or a made-up line in a test, now")
    assert places, f"check_method_values.py finds no place in packs/lang-r at {commit[:8]}"
    assert problems == []


def test_method_blank_script_finds_no_value_in_the_pack():
    done = subprocess.run(["python3", str(HUB / "tools" / "check_method_values.py"), str(PACK)], cwd=HUB,
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stdout


def test_method_blank_examples_follow_r50(pack_text):
    assert {name: pack_text.blank_problems(text) for name, text in pack_files().items()
            if pack_text.blank_problems(text)} == {}


def test_method_blank_vintage_contrasts_keep_two_blanks_in_their_wrong_half(pack_text):
    """Each block that contrasts two PPP vintages (a wrong half and a right half) names two vintage blanks."""
    contrasts = [(name, block.start) for name, text in pack_files().items() for block in pack_text.code_blocks(text)
                 if re.search(r"(?i)vintage", block.before + block.text) and re.search(r"(?i)\bwrong\b", block.before + block.text)]
    assert len(contrasts) >= 2, f"the pack's two contrasts of PPP vintages are not both found: {contrasts}"
    for name, start in contrasts:
        block = next(b for b in pack_text.code_blocks(pack_files()[name]) if b.start == start)
        vintages = {b for b in pack_text.blanks(block.text) if "ppp" in b}
        assert len(vintages) == 2, f"{name}:{start} names {sorted(vintages)}"


@pytest.mark.parametrize("file, anchor, measure, options, value", WORKED, ids=[f"{w[1][:30]}" for w in WORKED])
def test_method_blank_worked_value_is_the_script_computation(file, anchor, measure, options, value, pack_text):
    cwv = pack_text.tool("worked")
    got = cwv.compute(HUB / file, anchor, measure, **options)
    places = len(value.split(".")[-1])
    assert abs(got - float(value)) <= 0.5 * 10 ** -places, f"{anchor}: the script gives {got}"
    assert value in cwv.example(HUB / file, anchor)


def test_method_blank_worked_values_match_the_script(pack_text):
    cwv = pack_text.tool("worked")
    assert [p for p in cwv.rerun(pack_text.main_checkout(), HUB) if "packs/lang-r" in p] == []


# ---- C149 (R119): no code block holds what `repro` or `guard` names ----

def test_code_blocks_pass_repro_and_guard(pack_text):
    found = [f"{name}:{block.start}: {rule}" for name, text in pack_files().items()
             for block in pack_text.code_blocks(text)
             for rule in sorted(set(pack_text.repro_problems(block)) | set(pack_text.repro_problems(roxygen_as_code(block))))]
    assert found == []


def test_code_blocks_pass_repro_and_guard_finds_each_planted_rule(pack_text):
    planted = ('```r\nx <- rnorm(5)\nstamp <- Sys.time()\ndt <- readRDS("/Users/someone/survey.rds")\n'
               'resp <- httr2::request("https://example.org/a")\nq <- list(api_key = "abc123")\n```\n')
    [block] = pack_text.code_blocks(planted)
    assert pack_text.repro_problems(block) == sorted(["unseeded", "clock", "home-path", "network", "a credential"])
    [roxygen] = pack_text.code_blocks("```r\n#' @examples\n#' x <- runif(3)\nf <- function(x) x\n```\n")
    assert pack_text.repro_problems(roxygen_as_code(roxygen)) == ["unseeded"]
    fine = "```r\nset.seed(20261204)\nx <- rnorm(5)\ns <- sample(x)\n```\n"
    assert [pack_text.repro_problems(b) for b in pack_text.code_blocks(fine)] == [[]]


# ---- C150 (R120): what the weight of the FGT examples counts ----

def test_unit_rule_stands_beside_the_fgt_examples_and_the_headcounts():
    missing = []
    for name, heading in UNIT_RULE.items():
        text = (PACK / name).read_text(encoding="utf-8")
        assert heading in text, f"{name} has no {heading!r}"
        part = text.split(heading, 1)[1].split("\n## ", 1)[0]
        missing += [f"{name} under {heading!r}: {w!r}" for w in UNIT_WORDS if w not in part]
    assert missing == []


def test_unit_rule_says_the_weight_times_the_household_size():
    for name in UNIT_RULE:
        text = " ".join((PACK / name).read_text(encoding="utf-8").split())
        assert re.search(r"weight times (?:its|the) (?:household )?size", text), name
