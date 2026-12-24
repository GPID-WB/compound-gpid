"""Which edits belong to the work (#272)."""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest
from test_adversary_and_simplicity import run_planted
from test_artifacts import CG, HUB
from test_work import ALL_NO, BODY, CODE, PLAN, QUICK, REPORT, SLICE, TEST, env, front, git, load_cg, start


def test_the_first_tier_separates_earlier_work(env):
    project, cg = start(env, plan=False), load_cg()
    (project / "old.py").write_text("import random\nrandom.random()\n")
    (project / CODE).write_text("old")
    report = cg.report_at(project, REPORT)
    assert "old.py" in cg.work_files(project, report)
    assert env["cg"]("tier", *ALL_NO, *QUICK)[0] == 0
    (project / CODE).write_text("new")
    (project / "new.py").write_text("new")
    assert env["cg"]("tier", *ALL_NO, *QUICK)[0] == 0
    assert set(cg.work_files(project, report)) == {CODE, "new.py"}
    text = cg.kickoff(project, report, "review", dict(verifier="scope", principle="P6", name="Scope", reads=[]))
    assert "old.py" in text and CODE in text and "first tier" in text


def test_before_the_first_commit_the_first_tier_still_counts(env):
    project, cg = env["project"], load_cg()
    env["config"]()
    git(project, "init", "-q")
    assert env["cg"]("new", "work-report", "Headcount", "--date", "2026-11-26")[0] == 0
    (project / "old.py").write_text("earlier")
    assert env["cg"]("tier", *ALL_NO, *QUICK)[0] == 0
    (project / "new.py").write_text("new")
    report = cg.report_at(project, REPORT)
    assert cg.work_files(project, report) == ["new.py"]
    git(project, "add", "-A")
    git(project, "commit", "-m", "first")
    assert cg.work_files(project, report) == ["new.py"]


def test_kickoff_limits_both_lists(env):
    project, cg = start(env, plan=False), load_cg()
    for i in reversed(range(65)):
        (project / f"old-{i:02}.txt").write_text("old")
    assert env["cg"]("tier", *ALL_NO, *QUICK)[0] == 0
    for i in range(33, 65):
        (project / f"old-{i:02}.txt").write_text("new")
    text = cg.kickoff(project, cg.report_at(project, REPORT), "review",
                      dict(verifier="scope", principle="P6", name="Scope", reads=[]))
    assert "3 more" in text and "2 more" in text and text.count("git status --short") == 3 and "Changed" in text
    assert "Say so in a finding" not in text and "cannot separate" in text
    assert re.findall(r"old-(\d+).txt", text) == [f"{i:02}" for i in range(63) if not 30 <= i < 33]


def test_planted_errors_are_never_set_aside_as_earlier_work(env):
    cg = load_cg()

    def inspect(path):
        cases, project = json.loads(path.read_text(encoding="utf-8")), env["project"] / path.parent.name
        run_planted.build(path.parent, project, [sys.executable, str(CG / "scripts/cg.py")], cases)
        report = cg.report_at(project, run_planted.REPORT)
        text = cg.kickoff(project, report, "review", dict(verifier="scope", principle="P6", name="Scope", reads=[]))
        earlier = cg.changes(project, report, cg.base_of(project, report, True))[1]
        assert set(earlier) <= set(cases.get("data", {})), path
        for case in cases.get("review", []):
            assert json.dumps(case["file"]) not in text.partition("Outside the change")[2], path

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(inspect, sorted((HUB / "evals/planted").glob("*/expected.json"))))


@pytest.mark.parametrize("rule", ["test-removed", "test-deleted"])
def test_guard_checks_earlier_tests_without_counting_them_as_outside(env, rule):
    project = start(env, plan=False)
    if rule == "test-deleted":
        (project / TEST).unlink()
    else:
        (project / TEST).write_text("")
    assert env["cg"]("tier", *ALL_NO, *QUICK)[0] == 0
    out = env["cg"]("guard", "--report", REPORT)[1]
    assert rule in out and "outside:" not in out
    assert rule == "test-deleted" or "assertion-removed" in out


@pytest.mark.parametrize("planned", [True, False])
def test_late_declarations_stay_in_the_review(env, planned):
    project, cg = start(env, plan=planned), load_cg()
    (project / CODE).write_text("new")
    if not planned:
        assert env["cg"]("tier", *ALL_NO, *["other.py" if x == CODE else x for x in QUICK])[0] == 0
    assert env["cg"]("tier", *ALL_NO, *(SLICE if planned else QUICK))[0] == 0
    assert cg.work_files(project, cg.report_at(project, REPORT)) == [CODE]
    assert "change: 1 files" in env["cg"]("scope", "--report", REPORT)[1]


@pytest.mark.parametrize("removed", [True, False])
def test_kickoff_accounts_for_earlier_files_even_if_gone(env, removed):
    project, cg = start(env, plan=False), load_cg()
    (project / "old.py").touch()
    assert env["cg"]("tier", *ALL_NO, *QUICK)[0] == 0
    if removed:
        (project / "old.py").unlink()
    text = cg.kickoff(project, cg.report_at(project, REPORT), "review",
                      dict(verifier="scope", principle="P6", name="Scope", reads=[]))
    if removed:
        assert "cannot find 1" in text
    else:
        assert "except the files named below" in text and '"Changed" table' in text


def test_review_keeps_a_later_slice_before_its_tier(env):
    project, cg = start(env, plan=False, report=False), load_cg()
    row = next(line for line in BODY.splitlines() if line.startswith("| S1"))
    second = row.replace("S1", "S2").replace(CODE, "later.do").replace("C1, C2", "C2")
    env["put"]("plan", front("plan", "draft") + BODY.replace(row, row.replace("C1, C2", "C1") + "\n" + second))
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    assert env["cg"]("new", "work-report", "Headcount", "--date", "2026-11-26", "--plan", PLAN)[0] == 0
    (project / "later.do").write_text("display 1")
    assert env["cg"]("tier", *ALL_NO, *SLICE)[0] == 0
    assert cg.work_files(project, cg.report_at(project, REPORT)) == ["later.do"]
    assert "change: 1 files" in env["cg"]("scope", "--report", REPORT)[1]
