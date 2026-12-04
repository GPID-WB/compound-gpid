"""Tests for #267, work and review without stops (the 2.0 release plan, S28 to S36).

`cg.py check-push` (R107, C133): made-up git repositories, each with a branch `base` that stands for the remote
branch and one made-up commit on top. The planted address and token are built from parts, so this file holds
neither, and the output must never hold them.
"""
import json

import pytest

from test_artifacts import PLAN, PLAN_BODY, env, front  # noqa: F401  (env is a fixture)
from test_work import git

SUFFIXES = [".csv", ".tsv", ".dta", ".parquet", ".rds", ".rda", ".feather", ".xlsx", ".sav"]
EMAIL, TOKEN = "planted.person" + "@example.org", "ghp_" + "A1b2C3d4e5" * 4
RULED = "survey/households.txt"


def pushed(env, name, text):
    """A repository whose branch base holds one file, and one commit that adds name to it."""
    project = env["project"]
    env["config"](data={RULED: "Confidential", "inst/extdata/survey.csv": "Public"})  # the second for the plan
    (project / "README.md").write_text("start\n")
    git(project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "base")
    git(project, "branch", "base")
    if name:
        (project / name).parent.mkdir(parents=True, exist_ok=True)
        (project / name).write_text(text)
        git(project, "add", "-A")
        git(project, "commit", "-q", "-m", "one more")
    return env["cg"]("check-push", "--against", "base")


@pytest.mark.parametrize("suffix", SUFFIXES)
def test_check_push_finds_each_data_suffix(env, suffix):
    code, out = pushed(env, f"out/table{suffix.upper() if suffix == '.dta' else suffix}", "1,2\n")
    assert code == 1 and "out/table" in out and "data suffix" in out, out


def test_check_push_finds_a_file_the_data_rules_name(env):
    code, out = pushed(env, RULED, "no suffix\n")
    assert code == 1 and f"{RULED}: data rule" in out, out


@pytest.mark.parametrize("kind, line", [("email address", f"Write to {EMAIL} first."), ("token", f"key = {TOKEN}")])
def test_check_push_finds_an_address_or_a_token_and_never_prints_it(env, kind, line):
    code, out = pushed(env, "notes/readme.md", f"one\n{line}\n")
    assert code == 1 and f"notes/readme.md:2: {kind}" in out, out
    assert EMAIL not in out and TOKEN not in out and "ghp_" not in out


def test_check_push_finds_nothing_in_a_clean_commit_or_an_approval_record(env):
    code, out = pushed(env, "src/a.py", "@functools.cache\ndef f():\n    return 1\n")  # a decorator is no address
    assert code == 0, out
    env["put"]("plan", front("plan", "draft") + PLAN_BODY)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    record = next((env["project"] / ".cg-docs" / "approvals").glob("*.json"))
    assert "@" in json.loads(record.read_text(encoding="utf-8"))["email"]  # the record holds an address by design
    git(env["project"], "add", "-A")
    git(env["project"], "commit", "-q", "-m", "the approval")
    code, out = env["cg"]("check-push", "--against", "base")
    assert code == 0, out


def test_check_push_finds_no_branch_to_compare_with(env):
    project = env["project"]
    git(project, "init", "-q")
    code, out = env["cg"]("check-push")
    assert code == 2 and "--against" in out, out
