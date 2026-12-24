"""Which edits belong to the work (#272)."""
from test_work import ALL_NO, CODE, QUICK, REPORT, env, git, load_cg, start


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
