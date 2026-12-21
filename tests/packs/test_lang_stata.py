"""Tests for the lang-stata pack's skeleton: the `version` setting (C60, R42),
the check that reads the Stata log (C16, R14), and the first line of every
do-file the pack or these tests write (C134, R108).

With CG_REQUIRE_STATA=1, a test that needs Stata fails when Stata is not found;
without it, that test is skipped.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[2]
PACK = HUB / "packs" / "lang-stata"

# Every do-file these tests write. Each starts with `version 19` (R108) and
# builds its data with `_n` only, so none draws at random.
DO_FILES = {
    "clean": "version 19\nclear\nset obs 5\ngenerate x = _n\nsummarize x\n",
    "planted_error": 'version 19\nclear\nset obs 5\ngenerate x = _n\nthis_is_not_a_command\ndisplay "not reached"\n',
    "handled_error": 'version 19\nclear\nset obs 5\ncapture confirm variable nothere\nif _rc display "handled"\n',
}
RANDOM = re.compile(r"\br(uniform|normal|binomial|poisson|beta|gamma|chi2|t|exponential|logistic|hypergeometric|"
                    r"nbinomial|igaussian|weibull|discrete)\w*\(|\b(sample|bsample|bootstrap|simulate|permute|"
                    r"splitsample|drawnorm)\b")


def lead():
    manifests = list(PACK.glob("*/pack.json"))
    assert len(manifests) == 1, f"{PACK} has {len(manifests)} lead skills"
    return manifests[0].parent


def settings():
    """The lead skill's table under `## Settings`: setting name -> default."""
    text = (lead() / "SKILL.md").read_text(encoding="utf-8")
    part = text.split("\n## Settings", 1)[1].split("\n## ", 1)[0]
    rows = (line.strip("|").split("|") for line in part.splitlines() if line.startswith("| `"))
    return {cells[0].strip(" `"): cells[1].strip(" `") for cells in rows}


def runner():
    path = lead() / "scripts" / "run_do.py"
    spec = importlib.util.spec_from_file_location("run_do", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return path, module


def run_do(tmp_path, name, *args):
    do = tmp_path / f"{name}.do"
    do.write_text(DO_FILES[name])
    done = subprocess.run([sys.executable, str(runner()[0]), str(do), *args],
                          capture_output=True, text=True, cwd=tmp_path)
    return done.returncode, done.stdout + done.stderr


@pytest.fixture
def stata():
    found = runner()[1].find_stata()
    if not found:
        if os.environ.get("CG_REQUIRE_STATA") == "1":
            pytest.fail("Stata was not found, and CG_REQUIRE_STATA=1 requires it")
        pytest.skip("Stata was not found; set CG_REQUIRE_STATA=1 to fail instead")
    return found


def test_version_default_19():
    assert settings().get("version") == "19"


def test_stata_log_check_fails_on_a_planted_error(tmp_path, stata):
    code, out = run_do(tmp_path, "planted_error")
    assert code == 1 and "r(199);" in out and "this_is_not_a_command" in out, out


def test_stata_log_check_passes_a_clean_do_file_and_a_handled_error(tmp_path, stata):
    for name in ("clean", "handled_error"):
        code, out = run_do(tmp_path, name)
        assert code == 0, out


def test_stata_log_reader_finds_each_error_line_with_or_without_timing():
    log = "\n. generate x = _n\nr; t=0.00 8:47:27\n\n. bad\ncommand bad is unrecognized\nr(199); t=0.00 8:47:27\n"
    assert [code for code, _ in runner()[1].errors(log)] == ["199"]
    assert [code for code, _ in runner()[1].errors(log.replace(" t=0.00 8:47:27", ""))] == ["199"]
    assert runner()[1].errors(". display 1\n1\n") == []


def test_stata_log_check_stops_when_stata_is_not_where_it_is_given(tmp_path):
    code, out = run_do(tmp_path, "clean", "--stata", tmp_path / "no-stata")
    assert code == 2 and "Stata" in out, out


def first_line_problems(text):
    """What breaks R108 in one do-file: `version 19` first, then any seed above the first draw."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines or lines[0] != "version 19":
        return ["does not start with `version 19`"]
    seed = next((n for n, line in enumerate(lines) if line.startswith("set seed")), None)
    draw = next((n for n, line in enumerate(lines) if RANDOM.search(line)), None)
    if seed is not None and not re.fullmatch(r"set seed \d+", lines[seed]):
        return ["sets a seed that is not a fixed number"]
    if draw is not None and (seed is None or seed > draw):
        return ["draws at random with no `set seed` above its first draw"]
    return []


def test_do_files_start_with_version_19(tmp_path):
    texts = {f"tests:{name}": text for name, text in DO_FILES.items()}
    texts.update({str(p.relative_to(HUB)): p.read_text(encoding="utf-8") for p in PACK.rglob("*.do")})
    assert {name: first_line_problems(text) for name, text in texts.items() if first_line_problems(text)} == {}
    seeded = "version 19\nset obs 5\nset seed 20261204\ngenerate u = runiform()\n"
    assert first_line_problems(seeded) == []
    for bad in ("clear\nversion 19\n", "set seed 1\nversion 19\n", seeded.replace("set seed 20261204\n", ""),
                "version 19\ngenerate u = runiform()\nset seed 1\n", "version 19\nset seed `s'\nsample 10\n"):
        assert first_line_problems(bad), bad


# ---- S13: the port of version 1's Stata skills (R17, R43, R50, R105, R117, R123) ----
# C19 builds its cases at run time from the reviews, with tools/admin/review_items.py; the anchors below are each
# wrong claim's own words, keyed by the review's ID, so that a correct text (such as "does not propagate missing")
# does not match. No list of items is kept here: an item the parser reads with no anchor fails its case.
import hashlib
from datetime import datetime
from functools import lru_cache

REVIEW = HUB / "docs" / "v2" / "reviews" / "stata-review.md"
TESTING_REVIEW = HUB / "docs" / "v2" / "reviews" / "stata-testing-review.md"
REVIEW_SHA256 = "f974f82f8fe42c08ad401475bbec3d9a856ecdab94b051608cabbdb6e4b271ee"
NAMED = {"C9", "C11", "C34", "E3", "G8"}  # inferred items R17 names, and E3 and G8, which R105 names
PORTED = [".agents/skills/cg-skill-stata-best-practices", ".agents/skills/cg-skill-stata-testing",
          ".agents/instructions/stata.instructions.md"]
LAYOUT = {PORTED[0]: "stata-best-practices", PORTED[1]: "stata-testing",
          PORTED[2]: "stata-shared/references/stata.instructions.md"}
SEED_FREE = r"(?:(?![^\n]*(?:```|set seed|seed\())[^\n]*\n)*?(?![^\n]*seed\()[^\n]*"
def method_value_patterns(values):
    lines = "|".join(re.escape(f"{cents / 100:.2f}") for cents in values.LINES_CENTS)
    years = "|".join(map(str, values.YEARS))
    return [rf"line\((?:{lines})\)", rf"foreach z in (?:{lines})(?![\d.])",
            rf"\bppp_(?:{years})\b", rf"local poverty_line = (?:{lines})(?![\d.])"]


ANCHORS = {
    "R1": [r"`?long2`?:? (?:Use only )?never-treated", r"Use never-treated as control instead of not-yet-treated",
           r"Never-treated \(time-invariant control\)\n[^\n]*\blong2\b"],
    "R2": [r"(?:0 or missing|0 or \.|missing) for never-treated"],
    "R3": [r"\brobust_dynamic\b"],
    "R4": [r"\bdidregress[^\n]*(?:\baipw\b|Stata 18)"],
    "R5": [r"\btable\b[^\n]*contents\("],
    "R6": [r"^\s*version 17\b"],
    "R7": [r"ssc install (?:usespss|import_sas|use13)\b"],
    "R9": [r"didq[^\n]*quantile\(", r"ols_spatial_HAC", r"ssc install tree\b"],
    "R10": [r"did_imputation[^\n]*\bagg\(", r"\[agg\(simple"],
    "R11": [r"reghdfe[^\n]*vce\((?:bootstrap|jackknife)", r"predict \w+, xbd\b"],
    "R12": [r"rdrobust[^\n]*\bcluster\(", r"`cluster\(varname\)` \|", r"`cluster\(\)`: Cluster"],
    "R13": [r"set more off`?\*?\*?\W+[^\n]*(?:prevents|fatal in batch)"],
    "R14": [r"s2color[^\n]*\b[Dd]efault"],
    "C1": [r"[Ee]xit code is 0 on success, non-zero on error", r"-b do [^\n]*&& echo \"SUCCESS\""],
    "C2": [r"rowtotal\([^)]*\), missing\s+//\s*Propagate missing"],
    "C3": [r"\b(?:generate|gen) (?!double|long)\w+ = unit_id \* 10000", r"\b(?:generate|gen) (?!double)\w+ = clock\("],
    "C4": [r"high_income = \(income > 50000\)\s*$", r"high_price = 1 if price > 10000\s*$",
           r"luxury = 1 if price > 15000 & foreign == 1\s*$", r"category = \"high\" if price > 15000\s*$"],
    "C5": [r"drop if abs\(`var' - r\(mean\)\) > `outliers'"],
    "C6": [r"e\(tau_cl\)[^\n]*[Bb]ias-corrected", r"SE of bias-corrected", r"normal\(-abs\(e\(tau_cl\)/e\(se_tau_cl\)\)\)"],
    "C7": [r"silently producing all-missing results", r"does not error when you compare a string variable to a number"],
    "C8": [r"syntax varname \[if\] \[in\], Percentile\(real 5\)", r"r\(p`p_low'\)"],
    "C9": [r"inlist\(`var', -99, -98, -97, 999\)"],
    "C10": [r"append using \w+, force"],
    "C11": [r"merge [^\n]*\n(?:(?![^\n]*(?:assert|count))[^\n]*\n){0,2}\s*(?:drop if _merge != 3|keep if _merge == 3)",
            r"merge [^\n]*keep\(3\)(?![^\n]*assert)"],
    "C12": [r"duplicates drop \w+ \w+, force", r"bysort id year: keep if _n == 1"],
    "C14": [r"centered \(default\)", r"Singleton PSU \| `svyset \.\.\., singleunit\(certainty\)`"],
    "C15": [r"strata\(stratum\) \|\| ssu", r"svyset region \[pweight = hhwgt\] \|\| household"],
    "C16": [r"aweight[^\n]*survey data"],
    "C17": [r"others treat them as zeros"],
    "C18": [r"teffects psmatch[^\n]*generate\(ps\)", r"`generate\(newvar\)` \| Save propensity scores"],
    "C19": [r"margins[^\n]*// Works after post", r"mi estimate, post:[^\n]*\n\s*margins"],
    "C20": [r"winsor [^\n]*\bl\(0", r"l\(#\)\s*- Low-tail fraction"],
    "C21": [r"ib\(-1\)\.rel_time", r"perfectly collinear with year FEs", r"\*\*collinear with year fixed effects\*\*"],
    "C22": [r"```stata\n" + SEED_FREE + r"\b(?:bootstrap\b[^\n]*:|simulate\b|boottest\b|r?uniform\(|lasso (?:linear|logit"
            r"|probit|poisson)\b)"],
    "C23": [r"\bbsn\(\d+\)"],
    "C25": [r"xtreg [^\n]*, fd\b", r"`xtreg y x, fd`"],
    "C26": [r"Survey weights \| Manual \| Built-in", r"teffects psmatch[^\n]*(?:///\s*\n[^\n]*)?\[pweight="],
    "C27": [r"order-dependent; set seed for reproducibility", r"Bootstrap is recommended",
            r"psmatch2 [^\n]*\n\s*estimates store"],
    "C28": [r"counit\(3\)[^\n]*Exclude", r"e\(V_weights\)"],
    "C29": [r"(?m)^(?![ \t]*\*)[^\n`|]*[\w)][ \t]{2,}\* \w", r"`small` correction brings them",
            r"Windmeijer-corrected \| `robust twostep small`"],
    "C30": [r"lasso linear price foreign \("],
    "C31": [r"spmatrix create[^\n]*\bknn\(", r"estat moran \w+[^\n]*, weight\(", r"estat geary", r"estat lmsar", r"\blisa\(",
            r"texas_counties"],
    "C32": [r"propagate missing values silently", r"symeigenvalues\([^\n]*// Ascending"],
    "C33": [r"round-to-even", r"x - y\*trunc\(x/y\)", r"2\. Negation: `-`"],
    "C34": [r"_cons / sqrt\(1 \+ \[athrho\]_cons\^2\)"],
    "C35": [r"matrix se = sqrt\(se\)", r"abs\(b \./se\)", r"putexcel A1 = [^\n]*, sheet\("],
    "C38": [r"`hh` / `HH` \| 24-hour / 12-hour", r"strlen\(\"cafe\\u0301\"\)\s+// 5", r"`title\(\)` is NOT a valid option",
            r"\| 7 \| Type mismatch", r"\*\*eventdd\*\* \| Borusyak", r"StataCopilot"],
    "E3": [r"capture which `pkg'\s*\n\s*if _rc (?:\{\s*\n\s*)?ssc install", r"adoupdate, update"],
    "G8": [r"git add \"`using'\"", r"! git add \.", r"putdocx table \w+ = data\(", r"password\(password\)",
           r"(?i)your_api_key", r"^\s*(?:list|browse)\b"],
    "T1": [r"r\((?:head_count|poverty_gap|poverty_severity)\)"],
    "T2": [r"(?:if _rc|else)\s*\{ local \+\+"],
    "T3": [r"c_local `tf_var' = ``tf_var'' \+ 1"],
    "T4": [r"r\(T_min\)"],
    "T5": [r"e\(deff\)\[1,1\]"],
    "T6": [r"bysort strata: assert _N >= 2"],
    "T7": [r"capture confirm byte variable"],
    "T8": [r"[Nn]esting `?preserve`?/`?restore`? is allowed", r"more than 2 levels of nested"],
    "T9": [r"`capture noisily assert \.\.\.` [^\n]*continues", r"\| `capture noisily assert \.\.\.` \| Displayed \| Yes"],
    "T11": [r"459 = \"variable has missing values\""],
    "T12": [r"Sort order not restored"],
    "T13": [r"assert, capture, exit codes\)", r"Use `exit` or `error` to halt with a meaningful code"],
    "T14": [r"- `sort` without unique key\n- `bysort` without a secondary sort variable"],
    "T16": method_value_patterns,
    "T17": [r"silently wrong, not an error", r"silently produces no matches"],
    "T18": [r"starts with `version 17`"],
}
ADDITIONS = {  # the words each fix that adds a rule must add (R105, C135), from the item's fix cell
    "C3": ["generate double", "set type double", "isid"], "G5": ["set sortseed", "sort, stable", "set type double"],
    "G6": ["datasignature", "reprun"], "G7": ["repado", "repadolog"], "G9": ["sae"]}
G1_RULE = ["svy", "subpop(", "household weight", "household size"]  # from the review's list of the lead skill
G1_R105 = ["one row per household", "one row per person"]  # R105's own words for G1's rule
NICHE = ["spatial-analysis", "sem-factor-analysis", "survival-analysis", "machine-learning", "maximum-likelihood",
         "mata-programming", "advanced-programming", "asdoc", "tabout", "outreg2", "graph-schemes",
         "nonparametric-methods", "nprobust", "missing-data-handling", "bootstrap-simulation", "gmm-estimation",
         "time-series", "difference-in-differences", "regression-discontinuity", "synth"]


def review_items():
    spec = importlib.util.spec_from_file_location("review_items", HUB / "tools" / "admin" / "review_items.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def review_cases():
    """(review, item) for each item the reviews measured or rank P0 in the Stata review's sections 1 and 2, the
    items R17 and R105 name, and each item the testing review measured or ranks P0."""
    ri = review_items()
    stata = [i for i in ri.items(REVIEW) if i["id"] in NAMED or
             (i["section"].startswith(("## 1.", "## 2.")) and (i["measured"] or i["priority"] == "P0"))]
    testing = [i for i in ri.items(TESTING_REVIEW) if i["measured"] or i["priority"] == "P0"]
    return [pytest.param(i, id=f"stata-review-{i['id']}") for i in stata] + \
        [pytest.param(i, id=f"stata-testing-review-{i['id']}") for i in testing]


@lru_cache(maxsize=None)
def pack_files():
    return {str(p.relative_to(HUB)): p.read_text(encoding="utf-8") for p in sorted(PACK.rglob("*.md"))}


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
                files[f"packs/lang-stata/{target}" + (f"/{rel}" if rel else "")] = p.read_text(encoding="utf-8")
    return files


def claim_patterns(item, pack_text):
    patterns = ANCHORS.get(item["id"])
    return patterns(pack_text.tool("values")) if callable(patterns) else patterns


@pytest.mark.parametrize("item", review_cases())
def test_review_item_claim_is_gone_from_the_pack(item, pack_text):
    patterns = claim_patterns(item, pack_text)
    assert patterns, f"{item['id']} ({item['section']}) has no anchor words"
    hits = [f"{name}:{text.count(chr(10), 0, m.start()) + 1}" for pattern in patterns
            for name, text in pack_files().items() for m in re.finditer(pattern, text, re.M)]
    assert hits == [], f"{item['id']}: {item['what'][:120]}"


def test_review_item_copy_is_the_review_and_the_named_items_have_cases():
    assert hashlib.sha256(REVIEW.read_bytes()).hexdigest() == REVIEW_SHA256
    ids = {p.values[0]["id"] for p in review_cases()}
    assert NAMED <= ids and {"T1", "T2", "T16", "T17"} <= ids
    assert not re.search(ANCHORS["C2"][0], "egen t = rowtotal(a b), missing  // does not propagate missing")


def test_review_item_anchors_find_each_claim_in_version_1(tmp_path, pack_text):
    record = pack_text.copy_record("S13")
    assert record, "no evidence record of S13 holds a git archive command"
    old = version_1(record, tmp_path)
    blind = [p.values[0]["id"] for p in review_cases()
             if not any(re.search(a, t, re.M) for a in claim_patterns(p.values[0], pack_text) or [] for t in old.values())]
    assert blind == [], "these anchors find nothing in the version 1 text, so they cannot catch its claim"


def test_review_addition_words_come_from_the_review_and_show_in_the_pack():
    items = {i["id"]: i for i in review_items().items(REVIEW)}
    lead_list = next(line for line in REVIEW.read_text(encoding="utf-8").splitlines() if line.startswith("1. Write the lead"))
    assert set(ADDITIONS) | {"G1"} == {"C3", "G1", "G5", "G6", "G7", "G9"}
    for item_id, words in ADDITIONS.items():
        assert words and all(w in items[item_id]["fix"] for w in words), item_id
    assert all(w in lead_list for w in G1_RULE)
    text = "\n".join(pack_files().values())
    missing = [w for words in ADDITIONS.values() for w in words if not re.search(rf"(?<![\w-]){re.escape(w)}", text)]
    lead_text = (lead() / "SKILL.md").read_text(encoding="utf-8")
    missing += [f"lead skill: {w}" for w in G1_RULE + G1_R105 if w not in lead_text]
    assert missing == []


def test_testing_review_first_is_read_and_comes_before_the_port():
    assert review_items().items(TESTING_REVIEW)
    review, port = first_commit_adding("docs/v2/reviews/stata-testing-review.md"), first_commit_adding(
        "packs/lang-stata/stata-testing")
    assert review and port and review != port
    assert subprocess.run(["git", "merge-base", "--is-ancestor", review, port], cwd=HUB).returncode == 0


def test_copy_commit_unchanged_holds_the_version_1_blobs(pack_text):
    record = pack_text.copy_record("S13")
    assert record, "no evidence record of S13 holds a git archive command"
    assert record.paths == PORTED and record.record.get("exit") == 0
    v1 = sorted(line.split()[2] for line in git("ls-tree", "-r", record.commit, "--", *PORTED).splitlines())
    assert len(v1) == 69  # derived from git above; R123 states it
    copy = first_commit_adding("packs/lang-stata/stata-testing")
    assert copy
    status = [line.split("\t") for line in git("diff-tree", "--no-commit-id", "-r", "--no-renames", "--name-status",
                                               copy).splitlines()]
    assert not [path for kind, path in status if kind == "D"]
    blobs = sorted(git("rev-parse", f"{copy}:{path}").strip() for kind, path in status if kind in ("A", "M"))
    assert len(blobs) == len(v1) and blobs == v1
    made = datetime.fromisoformat(git("show", "-s", "--format=%cI", copy).strip())
    assert datetime.fromisoformat(record.record["time"].replace("Z", "+00:00")) <= made


def test_stata_testing_skill_is_in_the_pack():
    skill = PACK / "stata-testing" / "SKILL.md"
    assert skill.is_file() and re.search(r"^name: stata-testing$", skill.read_text(encoding="utf-8"), re.M)
    assert "stata-testing" in json.loads((lead() / "pack.json").read_text(encoding="utf-8"))["skills"]


def test_niche_files_kept_each_has_a_counterpart():
    stems = {Path(name).stem for name in pack_files()}
    assert [name for name in NICHE if name not in stems] == []


def test_code_blocks_pass_repro_and_guard(pack_text):
    found = [f"{name}:{block.start}: {rule}" for name, text in pack_files().items()
             for block in pack_text.code_blocks(text) for rule in pack_text.repro_problems(block)]
    assert found == []


def test_code_blocks_pass_repro_and_guard_finds_each_planted_rule(pack_text):
    planted = ('```stata\nclear all\ncapture assert x > 0\nlist in 1/5\ngenerate u = runiform()\n'
               'use "/Users/someone/survey.dta"\nlocal today = c(current_date)\ncopy "https://example.org/a.zip" a.zip\n'
               'jdbc connect x, user(u) password(secret1)\n```\n')
    [block] = pack_text.code_blocks(planted)
    assert pack_text.repro_problems(block) == sorted(["a do-file with no version", "capture with no _rc",
                                                      "a printed data row", "unseeded", "home-path", "clock",
                                                      "network", "a credential"])
    fine = "```stata\nversion 19\nclear all\nset seed 20261204\ngenerate u = runiform()\ncapture confirm variable u\n" \
           "if _rc exit 111\n```\n"
    assert [pack_text.repro_problems(b) for b in pack_text.code_blocks(fine)] == [[]]


def test_method_blank_each_version_1_value_left_a_blank(tmp_path, pack_text):
    record = pack_text.copy_record("S13")
    assert record, "no evidence record of S13 holds a git archive command"
    allowed = pack_text.tool("values").read_allowed(pack_text.tool("values").ALLOWED)
    owed, unplaced, problems = 0, 0, []
    for name, text in version_1(record, tmp_path).items():
        places = [line for line in text.splitlines() if pack_text.found_by_script(line)]
        where = name if name in pack_files() else next((n for n in pack_files() if Path(n).name == Path(name).name), None)
        now = pack_files().get(where, "")
        texts = allowed.get((HUB / where).resolve(), []) if where else []
        hits = {hit.split(": ", 1)[1] for hit in pack_text.tool("values").scan(HUB / where, texts)} if where else set()
        kept = [line for line in places if line in now.splitlines() and line.strip() not in hits]
        left = len(places) - len(kept)
        blank_lines = sum(1 for line in now.splitlines() if pack_text.blanks(line))
        if where is None:
            unplaced += left
        elif blank_lines < left:
            problems.append(f"{where}: {left} places of version 1 hold a value, and {blank_lines} lines hold a blank")
        owed += left
    total = sum(1 for text in pack_files().values() for line in text.splitlines() if pack_text.blanks(line))
    assert problems == [] and total >= owed


def test_method_blank_examples_follow_r50(pack_text):
    assert {name: pack_text.blank_problems(text) for name, text in pack_files().items()
            if pack_text.blank_problems(text)} == {}


def test_method_blank_checker_finds_each_planted_break(pack_text):
    bad = ("The line is <poverty_line>.\n\n```stata\n* Wrong: two vintages\ngen x = welfare * <ppp_year>\n"
           "gen y = welfare * <ppp_year>\n```\n\n```stata\ngen poor_a = welfare < <poverty_line>\n"
           "gen poor_b = welfare < <poverty_line>\ngen poor_215 = welfare < `line'\nlocal line 3\n"
           "gen r = welfare * <ppp_year_of_line> / <ppp_year_of_welfare>\n```\n\n```stata\ninput double welfare\n12\n15\nend\n"
           "local line 40\n```\n")
    found = " | ".join(pack_text.blank_problems(bad))
    for words in ("no vintage blank", "needs two", "several lines", "named after a line's value", "below 10",
                  "two different vintage blanks outside", "strictly inside"):
        assert words in found, words
    good = ("```stata\n// <lower_line> below <upper_line>, both in <ppp_year> PPP dollars per person per day\n"
            "gen poor_lower = welfare < <lower_line>\n// <upper_line>: <ppp_year> PPP dollars per person per day\n"
            "gen poor_upper = welfare < <upper_line>\n```\n\n"
            "```stata\ninput double welfare\n12\n35\nend\nlocal line 20\n```\n")
    assert pack_text.blank_problems(good) == []


def test_method_blank_worked_values_match_the_script(pack_text):
    cwv = pack_text.tool("worked")
    assert [p for p in cwv.rerun(pack_text.main_checkout(), HUB) if "packs/lang-stata" in p] == []
