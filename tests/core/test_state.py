"""What the work changed, what a run wrote and what was already there (#295, #272)."""
import json
from concurrent.futures import ThreadPoolExecutor
import time

import pytest
from test_work import ALL_NO, BODY, CODE, PLAN, PY, REPORT, SLICE, env, front, held, load_cg, start


def writing(env, name, command, check=None):
    project = start(env, plan=False, report=False)
    env["put"]("plan", front("plan", "draft") + BODY.replace(f"| {CODE} | C1", f"| {CODE}, {name} | C1"))
    run = env["cg"]
    assert run("approve", PLAN, "--reply", "Yes.")[0] == 0
    assert run("new", "work-report", "Headcount", "--date", "2026-11-26", "--plan", PLAN)[0] == 0
    if check:
        (project / "check1.py").write_text(check)
    (project / "check2.py").write_text("from pathlib import Path\nimport time\n" + command)
    (project / ".cg-docs/verification.md").write_text(
        f"---\ntype: x\n---\n## Run\n\n```\n{PY} check2.py\n```\n\n## Outputs map\n\n"
        "| Output | Where | Proof |\n|---|---|---|\n| result | `out.dta` | C1 |\n")
    assert run("tier", *ALL_NO, *SLICE)[0] == 0
    assert name in held(env, "tier")[0]["files"]
    if not check:
        assert run("evidence", "C1", "--report", REPORT)[0] == 0
    return project, lambda *args: run(*args, "--report", REPORT)


@pytest.mark.parametrize("name", ["out.dta", "main.log", "out.smcl", "out.Rout"])
def test_only_the_last_approved_write_counts(env, name):
    project, run = writing(env, name, f"Path('{name}').write_text(str(time.time_ns()))")
    cg = load_cg()
    for _ in range(2):
        assert run("evidence", "C2")[0] == 0
        assert run("guard")[0] == 0
    report = cg.report_at(project, REPORT)
    seen = cg.seen(project, report)
    assert "earlier state" not in run("evidence", "--rerun")[1]
    assert cg.seen(project, report) == seen
    assert run("evidence", "--run", f"{PY} check2.py")[0] == 0
    run("repro")
    assert held(env, "repro")[-1]["exits"] == [0, 0]
    assert run("guard")[0] == 0
    (project / name).write_text("edited")
    assert "no-evidence: check C1" in run("guard")[1]
    assert run("evidence", "C2")[0] == 0
    run("evidence", "--run", f"{PY} check2.py extra")
    assert "no-evidence: check C1" in run("guard")[1]


@pytest.mark.parametrize("name", ["tests/expected.csv", "source.qmd", "source.ipynb"])
def test_a_check_cannot_replace_code_or_expected_values(env, name):
    _, run = writing(env, name, f"Path('{name}').write_text('changed')")
    assert run("evidence", "C2")[0] == 0
    assert load_cg().name_key(name) in held(env, "check")[-1]["writes"]
    assert "no-evidence: check C1" in run("guard")[1]


def test_same_bytes_failure_and_deletion(env):
    project, run = writing(env, "out.dta", """p = Path('out.dta')
if p.exists() and p.read_text() == 'delete':
    p.unlink()
else:
    p.write_text('same')
    raise SystemExit(int(Path('fail').exists()))""")
    out = project / "out.dta"
    out.write_text("same")
    assert run("evidence", "C2")[0] == 0
    assert "no-evidence: check C1" in run("guard")[1]
    assert held(env, "check")[-1]["writes"] == {}
    out.write_text("different")
    (project / "fail").touch()
    assert run("evidence", "C2")[0] == 1
    assert "no-evidence: check C1" in run("guard")[1]
    out.write_text("delete")
    assert run("evidence", "C2")[0] == 0
    assert not out.exists()
    out.write_text("same")
    assert "no-evidence: check C1" in run("guard")[1]


def test_saving_a_hand_edit_does_not_verify_it(env):
    project, run = writing(env, "out.dta", "p = Path('out.dta')\np.write_text(p.read_text() if p.exists() else '5')",
                           "assert open('out.dta').read() == '5'")
    assert run("evidence", "C2")[0] == run("evidence", "C1")[0] == 0
    assert run("guard")[0] == 0
    (project / "out.dta").write_text("999")
    assert run("evidence", "C2")[0] == 0
    assert "no-evidence: check C1" in run("guard")[1]


@pytest.mark.parametrize("source", ["plain", "ad hoc", "overlap"])
def test_identical_bytes_leave_verified_checks_alone(env, source):
    project, run = writing(env, "out.dta", "Path('out.dta').write_text('5')")
    if source == "plain":
        (project / "out.dta").write_text("5")
    else:
        assert run("evidence", "C2")[0] == 0
    assert run("evidence", "C1")[0] == run("evidence", "C2")[0] == 0
    if source == "ad hoc":
        assert run("evidence", "--run", f"{PY} check2.py extra")[0] == 0
    if source == "overlap":
        marker = project / ".cg-docs/waiting"
        (project / ".cg-docs/wait.py").write_text(
            "from pathlib import Path\nimport time\np = Path('.cg-docs/waiting')\np.touch()\n"
            "for _ in range(600):\n    if not p.exists(): break\n    time.sleep(.05)\n")
        with ThreadPoolExecutor(1) as pool:
            sleeper = pool.submit(run, "evidence", "--run", f"{PY} .cg-docs/wait.py")
            for _ in range(600):
                if marker.exists() or sleeper.done():
                    break
                time.sleep(.05)
            assert marker.exists()
            run("evidence", "--rerun")
            marker.unlink()
            assert sleeper.result()[0] == 0
    assert run("guard")[0] == 0


@pytest.mark.parametrize("mode", ["changed", "older record", "repro"])
def test_only_the_original_run_command_counts(env, mode):
    project, run = writing(env, "out.dta", "Path('out.dta').write_text('5')")
    command = f"{PY} check2.py"
    if mode == "older record":
        path = next((project / ".cg-docs/evidence").rglob("*-tier.json"))
        tier = json.loads(path.read_text())
        tier.pop("run-digest", None)
        path.write_text(json.dumps(tier))
    else:
        profile = project / ".cg-docs/verification.md"
        profile.write_text(profile.read_text().replace(command, command + " extra"))
        command += " extra"
        assert env["cg"]("tier", *ALL_NO, *SLICE)[0] == 0
    _, out = run("repro") if mode == "repro" else run("evidence", "--run", command)
    assert out.count("the Run command the work began with") == 1 and "checks again" in out
    assert (project / "out.dta").read_text() == "5"
    assert "no-evidence: check C1" in run("guard")[1]


def test_unlisted_log_stays_visible_to_guard_without_aging_verdicts(env):
    project, run = writing(env, "out.dta", "Path('main.log').write_text(str(time.time_ns()))")
    cg = load_cg()
    report = cg.report_at(project, REPORT)
    assert run("evidence", "C2")[0] == 0
    assert "written: main.log" in run("guard")[1]
    seen = cg.seen(project, report)
    run("evidence", "--rerun")
    assert cg.seen(project, report) == seen
    (project / "main.log").unlink()
    run("evidence", "--rerun")
    assert cg.seen(project, report) == seen


def test_lowering_the_verdict_gives_no_credit_for_writes(env):
    _, run = writing(env, "out.dta", "Path('out.dta').write_text('5')")
    assert run("evidence", "C2", "--verdict", "not-verified")[0] == 1
    assert "no-evidence: check C1" in run("guard")[1]
