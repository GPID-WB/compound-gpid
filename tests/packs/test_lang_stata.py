"""Tests for the lang-stata pack's skeleton: the `version` setting (C60, R42),
the check that reads the Stata log (C16, R14), and the first line of every
do-file the pack or these tests write (C134, R108).

With CG_REQUIRE_STATA=1, a test that needs Stata fails when Stata is not found;
without it, that test is skipped.
"""
import importlib.util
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
