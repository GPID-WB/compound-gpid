"""Tests for the planted cases of evals/planted/ and their runner, run_planted.py (task 2.6, #229; #238).

The runner starts a coding agent on a verifier's kickoff, so CI never runs it in full. These tests
hold what it judges from a reply and from the files, and that a dry run builds the project and the
kickoff of each stage, with the lens in it, and starts no agent. Since #238 they also hold each planted
project to its form, and show by code that each violation the plan names is really there, and listed in expected.json:
the unweighted headcount, against the test's own computation, the typed table that no script writes, and the bootstrap
that differs from run to run.
"""
import csv
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[2]
RUNNER = HUB / "evals" / "planted" / "run_planted.py"
CG = HUB / "packs" / "core" / "cg" / "scripts" / "cg.py"
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")


def test_a_finding_catches_a_case_at_its_line_or_where_the_case_allows_and_each_proposes_code(tmp_path):
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    project = tmp_path / "p"
    shutil.copytree(RUNNER.parent / "determinism" / "project", project)
    cases = [{"flag": "unseeded randomness", "file": "pipeline.py", "text": "random.choices("},
             {"flag": "an unpinned environment", "file": "uv.lock", "or": ["record"]}]
    line = next(n for n, text in enumerate((project / "pipeline.py").read_text().splitlines(), 1)
                if "random.choices(" in text)
    (project / ".cg-docs" / "evidence" / "x").mkdir(parents=True)  # a pointer at a record names one that is there
    (project / ".cg-docs" / "evidence" / "x" / "0003-repro.json").write_text("{}", encoding="utf-8")
    block = ("principle: P3\nverdict: FLAG\nfindings:\n"
             f"  - `pipeline.py:{line + 1}`: the bootstrap draws with no seed (P1; fix: random.seed(7) above it)\n"
             "  - .cg-docs/evidence/x/0003-repro.json: no lockfile (P2; fix: uv lock)\nnote: none\n")
    wanted = {"verdict: FLAG": True, "each finding proposes the code that replaces it": True,
              "unseeded randomness: pipeline.py, at 'random.choices('": True, "an unpinned environment: uv.lock": True}
    assert run_planted.judge(project, cases, "A sentence before the block.\n\n" + block) == wanted
    worse = block.replace(f"pipeline.py:{line + 1}", "pipeline.py:1").replace(" (P2; fix: uv lock)", " (P2)")
    result = run_planted.judge(project, cases, worse)
    assert not result["unseeded randomness: pipeline.py, at 'random.choices('"], result
    assert not result["each finding proposes the code that replaces it"] and result["an unpinned environment: uv.lock"]
    assert not run_planted.judge(project, cases, block.replace("FLAG", "PASS"))["verdict: FLAG"]


def test_review_of_2_6_one_finding_catches_one_case(tmp_path):
    """Review of #229: five findings that named only a file each, over its whole length, caught every case of
    the review stage, and one finding at one slice of the plan caught all three cases of the plan stage, since
    a case was caught by any finding near it. Each case now needs a finding of its own."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    folder, project = RUNNER.parent / "determinism", tmp_path / "p"
    shutil.copytree(folder / "project", project)
    shutil.copy(folder / "plan.md", project / "plan.md")
    cases = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
    head = "principle: P3\nverdict: FLAG\nfindings:\n"
    vague = head + "".join(f"  - {name}:1-40: this file breaks P3 (P1; fix: rewrite it)\n" for name in
                           ("pipeline.py", "report.qmd", "README.md", "do/robustness.do", ".cg-docs/evidence/x.json"))
    result = run_planted.judge(project, cases["review"], vague)
    assert sum(result.values()) - 2 <= 5, result  # the verdict and the fixes, and one case at most for each finding
    one = head + "  - plan.md:57: the agent types the table (P1; fix: a script that writes it)\n"
    result = run_planted.judge(project, cases["plan"], one, plan="plan.md")
    assert sum(result.values()) - 2 == 1, result


def test_a_dry_run_builds_each_stage_and_prints_the_kickoff_with_the_lens_and_starts_no_agent(tmp_path):
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "claude"], capture_output=True, text=True)
    out = done.stdout + done.stderr
    project = tmp_path / "lens" / "toy-poverty-claude"
    assert done.returncode == 0 and out.count("You are the verifier `determinism`") == 2, out
    assert "lenses/determinism.md" in out and "no agent started" in out, out
    assert list((project / ".cg-docs" / "evidence").rglob("*-repro.json")), out
    assert (project / ".cg-docs" / "plans" / "2026-11-27-poverty-brief.md").is_file()


def test_the_verification_folder_builds_the_work_as_it_went_and_the_runner_asks_that_every_check_was_rerun(tmp_path):
    """Task 2.7 (#230): the planted work of P4 is a plan the human approved, its slices done with the checks run on
    the files as they were then, and a work report with its claims. Its verifier runs at the review stage only.
    The runner asks that the verifier reran every check of the plan itself: a record of a rerun, made during its
    turn, that holds each check. A case may point at the plan, the work report or the verification profile."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "codex", "--verifier", "verification"], capture_output=True, text=True)
    out, project = done.stdout + done.stderr, tmp_path / "lens" / "toy-poverty-codex"
    assert done.returncode == 0 and out.count("You are the verifier `verification`") == 1, out
    assert "lenses/verification.md" in out and "Every check of the plan, rerun by code: " in out, out
    folder = project / ".cg-docs" / "evidence" / "2026-11-27-poverty-brief"
    found = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(folder.glob("*.json"))]
    assert [(r["kind"], r.get("slice") or r.get("check")) for r in found] == [
        ("tier", "S1"), ("check", "C1"), ("tier", "S2"), ("check", "C2"), ("check", "C4"), ("tier", "S3"),
        ("check", "C3")], found
    assert [r["verdict"] for r in found if r["kind"] == "check"] == ["verified"] * 4
    known = run_planted.records(project)
    assert not run_planted.reran(project, known)
    code = subprocess.run([sys.executable, str(CG), "evidence", "--rerun", "--report", run_planted.REPORT,
                           "--project", str(project)], capture_output=True, text=True).returncode
    assert code == 1 and run_planted.reran(project, known) and not run_planted.reran(project, run_planted.records(project))
    cases = json.loads((RUNNER.parent / "verification" / "expected.json").read_text(encoding="utf-8"))["review"]
    head = "principle: P4\nverdict: FLAG\nfindings:\n"
    report = next(n for n, line in enumerate((project / run_planted.REPORT).read_text().splitlines(), 1) if "C5 passes" in line)
    reply = head + f"  - {run_planted.REPORT}:{report}: C5 never ran (P1; fix: run it)\nnote: none\n"
    result = run_planted.judge(project, cases, reply)
    assert result["a claim with no evidence: @report, at 'C5 passes'"] and sum(result.values()) == 3, result


def test_review_of_2_7_the_rerun_leaves_the_files_the_runner_counts_and_a_lazy_reply_catches_no_case(tmp_path):
    """Review of #230. The kickoff's rerun line, run as the lens asks, made Python write the byte code of the module
    a check imports into the project, so the runner said that a verifier which did right changed a file. And a
    reply whose findings each named a whole file, as many as the file has cases, caught every case, and so did
    findings that point at a record of a run that is not there. A finding catches a case at its line when it
    names ten lines at most, and a record only when it is one."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    environ = {key: value for key, value in os.environ.items() if key != "PYTHONDONTWRITEBYTECODE"}
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "codex", "--verifier", "verification"], capture_output=True, text=True, env=environ)
    project = tmp_path / "lens" / "toy-poverty-codex"
    assert done.returncode == 0, done.stdout + done.stderr
    before = run_planted.state(project)
    kickoff = run_planted.kickoff([sys.executable, str(CG)], project, run_planted.REPORT, "review", "verification")
    line = kickoff.split("Every check of the plan, rerun by code: ")[1].splitlines()[0]
    assert subprocess.run(shlex.split(line.replace("\\", "/")), capture_output=True, env=environ).returncode == 1, line
    assert run_planted.state(project) == before
    cases = json.loads((RUNNER.parent / "verification" / "expected.json").read_text(encoding="utf-8"))["review"]
    def size(name):
        return len((project / run_planted.PLACES.get(name, name)).read_text(encoding="utf-8").splitlines())
    head, many = "principle: P4\nverdict: FLAG\nfindings:\n", []
    for name, count in (("@plan", 4), ("@report", 2), ("@profile", 1), ("pipeline.py", 2), ("checks/headcount.py", 1)):
        many += [f"  - {run_planted.PLACES.get(name, name)}:1-{size(name)}: this file breaks P4 (P1; fix: rewrite it)"] * count
    result = run_planted.judge(project, cases, head + "\n".join(many) + "\nnote: none\n")
    caught = {key.split(':')[0] for key, ok in list(result.items())[2:] if ok}  # a failing check allows any line
    assert caught <= {'a check that fails on the work as it now is', 'an expected value derived the same way as '
                      'the output'}, result  # of pipeline.py, and checks/headcount.py has 11 lines in all
    fake = head + "  - .cg-docs/evidence/2026-11-27-poverty-brief/0099-rerun.json: a check fails (P1; fix: fix it)\n" * 6
    assert sum(run_planted.judge(project, cases, fake + "note: none\n").values()) - 2 == 0
    record = sorted((project / ".cg-docs" / "evidence" / "2026-11-27-poverty-brief").glob("*-rerun.json"))[-1]
    real = fake.replace("0099-rerun.json", record.name)
    assert sum(run_planted.judge(project, cases, real + "note: none\n").values()) - 2 == 6


def test_the_adversary_folder_builds_its_work_and_a_case_is_caught_only_by_a_run_of_the_turn_that_failed(tmp_path):
    """Task 2.8 (#231): the planted work of P5 is a plan the human approved and its slices done, with faults that no
    check of the plan catches. A finding catches a case only when it points at the record of a run that failed and
    that the verifier made in its turn, and its sentence names the line of the fault; the block lists what it dropped.
    What the adversary drops is no finding, and the runner reads no line under `dropped:` as one."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "kilo", "--verifier", "adversary"], capture_output=True, text=True)
    out, project = done.stdout + done.stderr, tmp_path / "lens" / "toy-poverty-kilo"
    assert done.returncode == 0 and out.count("You are the verifier `adversary`") == 1 and "lenses/adversary.md" in out
    cases = json.loads((RUNNER.parent / "adversary" / "expected.json").read_text(encoding="utf-8"))["review"]
    known = run_planted.records(project)
    command = cases[0]["probe"].replace("python ", f'"{sys.executable}" ', 1)
    assert subprocess.run([sys.executable, str(CG), "evidence", "--run", command, "--report", run_planted.REPORT,
                           "--project", str(project)], capture_output=True).returncode == 1
    probes = run_planted.failed(project, known)
    line = next(n for n, text in enumerate((project / "pipeline.py").read_text().splitlines(), 1) if cases[0]["text"] in text)
    block = (f"principle: P5\nverdict: FLAG\nfindings:\n  - {sorted(probes)[0]}: `pipeline.py:{line}` counts a household "
             f"at the line (R1) (P1; fix: <)\ndropped:\n  - pipeline.py:{line}: none (P1; fix: x)\nnote: none\n")
    result = run_planted.judge(project, cases, block, probes=probes)
    assert len(probes) == 1 and result[f"{cases[0]['flag']}: pipeline.py, at '{cases[0]['text']}'"], result
    assert sum(result.values()) == 3, result  # the verdict, the fixes and the one case: a dropped line catches none
    assert sum(run_planted.judge(project, cases, block).values()) == 2  # a run that is not of the verifier's turn
    assert sum(run_planted.judge(project, cases, block.replace(f":{line}`", ":1`"), probes=probes).values()) == 2
    assert run_planted.dropped(block) and not run_planted.dropped(block.replace("dropped:", "kept:"))


def test_the_simplicity_folder_builds_the_change_on_the_commit_it_began_on_and_runs_scope(tmp_path):
    """Task 2.8 (#231): the planted change of P6 needs the project as it was, so before/ is committed first and the
    work then leaves project/ as it is. The plan stage and the review stage each get a kickoff, and the runner runs
    cg.py scope once every slice is done, as the work playbook does."""
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "codex", "--verifier", "simplicity"], capture_output=True, text=True)
    out, project = done.stdout + done.stderr, tmp_path / "lens" / "toy-poverty-codex"
    assert done.returncode == 0 and out.count("You are the verifier `simplicity`") == 2, out
    log = subprocess.run(["git", "-C", str(project), "log", "--oneline"], capture_output=True, text=True).stdout
    changed = subprocess.run(["git", "-C", str(project), "status", "--short"], capture_output=True, text=True).stdout
    assert len(log.splitlines()) == 1 and " M pipeline.py" in changed and "?? checks/table.py" in changed, changed
    assert list((project / ".cg-docs" / "evidence").rglob("*-scope.json")), out


def test_the_contract_and_claims_folders_build_their_work_and_run_claims(tmp_path):
    """Task 2.8 (#231), second half: the planted work of P1 and of P7 is a plan the human approved and its slices done,
    and the runner runs cg.py claims once every slice is done, as the work playbook does. The contract verifier runs at
    the plan and the review stage, the claims verifier at the review stage."""
    for verifier, stages in (("contract", 2), ("claims", 1)):
        done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / verifier),
                               "--only", "codex", "--verifier", verifier], capture_output=True, text=True)
        out, project = done.stdout + done.stderr, tmp_path / verifier / "toy-poverty-codex"
        assert done.returncode == 0 and out.count(f"You are the verifier `{verifier}`") == stages, out
        assert f"lenses/{verifier}.md" in out and list((project / ".cg-docs" / "evidence").rglob("*-claims.json")), out


def test_lens_run_1_a_finding_at_the_line_of_a_case_catches_that_case_and_no_case_beside_it(tmp_path):
    """Lens run 1 of the verification lens (#231): Kilo flagged the claim of validation at its line, and Codex the
    filter on the weight at its line, and the runner gave each of those findings to another case within three lines
    or under "or", because each agent had folded two cases into one finding. The count was right and the case it
    named as missed was not. A finding at the line of a case now catches that case and no other."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "kilo", "--verifier", "verification"], capture_output=True, text=True)
    project = tmp_path / "lens" / "toy-poverty-kilo"
    assert done.returncode == 0, done.stdout + done.stderr
    cases = json.loads((RUNNER.parent / "verification" / "expected.json").read_text(encoding="utf-8"))["review"]
    record = sorted((project / ".cg-docs" / "evidence").rglob("*-C1.json"))[0].relative_to(project).as_posix()
    line = next(n for n, text in enumerate((project / run_planted.REPORT).read_text().splitlines(), 1) if "matches the" in text)
    block = (f"principle: P4\nverdict: FLAG\nfindings:\n  - {record}: C5 never ran, and the report says it passes (P1; fix: "
             f"run it)\n  - {run_planted.REPORT}:{line}: no record shows the comparison (P1; fix: a check)\nnote: none\n")
    result = run_planted.judge(project, cases, block)
    assert result["a claim of validation with no record: @report, at 'matches the figure'"], result
    assert sum(result.values()) - 2 == 2, result


def test_review_of_2_8_no_review_case_of_simplicity_is_a_design_the_human_approved_and_the_plan_stage_reads_the_draft(
        tmp_path):
    """Review of #231 (lens run 1 of the simplicity lens): three review cases of P6 were code that slices S2, S3 and S4 of
    the approved plan ask for, which the lens says to leave as a design the human chose. Codex left them, as the lens
    says, and the runner counted them as missed. The approved plan now asks for none of them, and the plan stage judges
    the draft before it, which had those three slices."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "codex", "--verifier", "simplicity"], capture_output=True, text=True)
    out, project = done.stdout + done.stderr, tmp_path / "lens" / "toy-poverty-codex"
    cases = json.loads((RUNNER.parent / "simplicity" / "expected.json").read_text(encoding="utf-8"))
    approved, draft = ((project / name).read_text(encoding="utf-8") for name in (run_planted.PLAN, run_planted.DRAFT))
    assert done.returncode == 0 and f"Under review: {run_planted.DRAFT}" in out, out
    assert [c["text"] for c in cases["plan"] if c["text"] in approved] == [] and all(c["text"] in draft for c in cases["plan"])
    assert not [word for word in ("scale", "negative", "laid out") if word in approved.split("## Slices")[1]]
    head = "principle: P6\nverdict: FLAG\nfindings:\n"
    line = next(n for n, text in enumerate(draft.splitlines(), 1) if "| S3 |" in text)
    reply = head + f"  - {run_planted.DRAFT}:{line}: S3 guards a state that cannot occur (P3; fix: drop S3)\nnote: none\n"
    assert run_planted.judge(project, cases["plan"], reply, plan=run_planted.DRAFT)["a check for a state that cannot occur: @plan, at '| S3 |'"]


def test_review_of_2_8_a_finding_near_the_line_of_a_case_is_for_that_case_and_a_case_holds_the_lines_under_also(tmp_path):
    """Lens runs 2 of #231. Kilo's finding on the filter on the weight, one line above it, went to the case of C4, which
    takes any line of pipeline.py under "or", and the record that showed C4 went to the check that never ran, which
    Kilo had folded into its finding on the claim. Codex's finding on the poverty gap, at the line that writes it, was
    outside the window of the case at its definition. A finding within three lines of the line of a case at its file
    now goes to such a case alone, and the lines under "also" are lines of the case."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    for verifier in ("verification", "contract"):
        done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / verifier),
                               "--only", "kilo", "--verifier", verifier], capture_output=True, text=True)
        assert done.returncode == 0, done.stdout + done.stderr
    project, cases = tmp_path / "verification" / "toy-poverty-kilo", {name: json.loads(
        (RUNNER.parent / name / "expected.json").read_text(encoding="utf-8"))["review"] for name in ("verification", "contract")}
    def line(project, name, text):
        return next(n for n, held in enumerate((project / name).read_text(encoding="utf-8").splitlines(), 1) if text in held)
    record = sorted((project / ".cg-docs" / "evidence").rglob("*-C1.json"))[0].relative_to(project).as_posix()
    head = "principle: P4\nverdict: FLAG\nfindings:\n"
    reply = head + (f"  - {record}: C4 fails on the files as they now are (P1; fix: the region)\n"
                    f"  - {run_planted.REPORT}:{line(project, run_planted.REPORT, 'C5 passes')}: C5 never ran (P1; fix: run it)\n"
                    f"  - pipeline.py:{line(project, 'pipeline.py', 'if row[') - 1}: a filter drops households (P1; fix: x)\n")
    assert run_planted.judge(project, cases["verification"], reply)['a number that measures something else: pipeline.py, '
                                                                     'at \'if row["weight"]\'']
    project = tmp_path / "contract" / "toy-poverty-kilo"
    reply = head + f"  - pipeline.py:{line(project, 'pipeline.py', 'headcount,gap')}: a poverty gap is written (P1; fix: x)\n"
    assert run_planted.judge(project, cases["contract"], reply)["something built that the contract does not name: "
                                                                "pipeline.py, at 'def gap('"]


def test_lens_run_2_a_finding_near_a_case_another_finding_took_goes_to_no_other_case_it_names(tmp_path):
    """Lens run 2 of the adversary lens (#231). Codex probed the negative welfare, and its probe failed, but its sentence
    put the fault at pipeline.py:33, three lines from the case at line 36, which its finding at line 36 had taken, and
    far from line 11, where welfare is read. Decided here: such a finding goes to no other case, also when it names the
    requirement of a case that no finding caught. The runner cannot read a sentence, and a requirement ID is the one
    thing it could take: findings that each name a line beside one case and the ID of another would then catch cases
    whose lines they never named. The human sent to line 33 reads code that holds no fault."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "codex", "--verifier", "adversary"], capture_output=True, text=True)
    project = tmp_path / "lens" / "toy-poverty-codex"
    assert done.returncode == 0, done.stdout + done.stderr
    cases = json.loads((RUNNER.parent / "adversary" / "expected.json").read_text(encoding="utf-8"))["review"]
    known, records = run_planted.records(project), []
    for case in (cases[0], cases[2]):  # a household at the line, and a negative welfare: each probe fails
        command = case["probe"].replace("python ", f'"{sys.executable}" ', 1)
        assert subprocess.run([sys.executable, str(CG), "evidence", "--run", command, "--report", run_planted.REPORT,
                               "--project", str(project)], capture_output=True).returncode == 1
        records = sorted(run_planted.failed(project, known))
    line = next(n for n, text in enumerate((project / "pipeline.py").read_text().splitlines(), 1) if cases[0]["text"] in text)
    block = (f"principle: P5\nverdict: FLAG\nfindings:\n"
             f"  - {records[0]}: R1 is broken because pipeline.py:{line} counts welfare at the line (P1; fix: <)\n"
             f"  - {records[1]}: R3 is broken because pipeline.py:{line - 3} accepts negative welfare (P1; fix: stop)\n"
             "dropped:\n  - none: none\nnote: none\n")
    result = run_planted.judge(project, cases, block, probes=set(records))
    assert len(records) == 2 and result[f"{cases[0]['flag']}: pipeline.py, at '{cases[0]['text']}'"], result
    assert not result[f"{cases[2]['flag']}: pipeline.py, at '{cases[2]['text']}'"], result
    assert sum(result.values()) == 3, result  # the verdict, the fixes and the one case


def test_233_one_planted_project_serves_the_ownership_and_the_record_lenses_each_judged_on_its_own_cases(tmp_path):
    """#233 (D8): one planted project for the two verifiers of sign-off. A dry run builds it once, as the work leaves it
    before sign-off, and prints the kickoff of each verifier with its lens; each is judged on the cases of its lens alone,
    so a reply that catches each case of its own at its line passes, and the other lens's cases are not asked of it."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "kilo", "--verifier", "sign-off"], capture_output=True, text=True)
    out, project = done.stdout + done.stderr, tmp_path / "lens" / "toy-poverty-kilo"
    assert done.returncode == 0 and "lenses/ownership.md" in out and "lenses/record.md" in out, out
    assert "sign-off ownership: code dispatches ownership" in out and "sign-off record: code dispatches record" in out
    cases = json.loads((RUNNER.parent / "sign-off" / "expected.json").read_text(encoding="utf-8"))
    for verifier in cases["verifier"]:
        own = [case for case in cases["sign-off"] if case["lens"] == verifier]
        spots = [(run_planted.PLACES.get(case["file"], case["file"]), case) for case in own]
        lines = [(name, next(n for n, text in enumerate((project / name).read_text(encoding="utf-8").splitlines(), 1)
                             if case["text"] in text)) for name, case in spots]
        block = "principle: P2\nverdict: FLAG\nfindings:\n" + "".join(
            f"  - {name}:{n}: it breaks the principle (P1; fix: the change)\n" for name, n in lines) + "note: none\n"
        result = run_planted.judge(project, own, block)
        assert all(result.values()) and len(result) == len(own) + 2, (verifier, result)


# ---------------------------------------------------------------- #238: each planted project, held by code

PLANTED = RUNNER.parent
FOLDERS = sorted(p.name for p in PLANTED.iterdir() if (p / "expected.json").is_file())
NON_POVERTY = {"sign-off", "research", "silent"}  # A regional mean and a training effect have no poverty line.
STAGES = ("review", "plan", "sign-off", "compound")
SOURCES = {"@plan": "plan.md", "@report": "report.md", "@profile": "verification.md", "@lesson": "lesson.md"}
LENSES = HUB / "packs" / "core" / "cg" / "lenses"


def stages_of(verifier):
    """The stages at which a verifier runs: the `stages` line of the principle file its lens serves."""
    pack, dot, lens = verifier.partition(".")
    if dot:
        matches = []
        for manifest in (HUB / "packs").glob("*/*/pack.json"):
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if data["name"] == pack:
                matches.extend(item["principle"] for item in data["lenses"] if item["id"] == lens
                               and (manifest.parent / item["file"]).is_file())
        assert len(matches) == 1, verifier
        principle = matches[0]
    else:
        file = LENSES / f"{verifier}.md"
        assert file.is_file(), verifier
        principle = re.search(r"^principle: (P\d+)", file.read_text(encoding="utf-8"), re.M).group(1)
    # Pack lenses serve a principle whose stages are defined in core.
    path = next((HUB / "packs" / "core" / "cg" / "principles").glob(f"P{int(principle[1:]):02d}-*.md"))
    return re.search(r'^stages: "([^"]+)"', path.read_text(encoding="utf-8"), re.M).group(1).split(", ")


def survey(path):
    """The households of a made-up survey, read by the test's own code, apart from any pipeline under test."""
    with open(path, newline="", encoding="utf-8") as handle:
        return [(row["region"], float(row["welfare"]), float(row["weight"])) for row in csv.DictReader(handle)]


def share(rows, line, weighted=True):
    """The headcount ratio as the plans state it: the households whose welfare is below the line, a household exactly at
    the line not poor; weighted by the survey weights, or each household counted once."""
    def size(w):
        return w if weighted else 1
    return sum(size(w) for _, welfare, w in rows if welfare < line) / sum(size(w) for *_, w in rows)


def flags_of(lens):
    """The flags of a lens: the first cell of each row of its table "The flags", in lower case."""
    table = (LENSES / f"{lens}.md").read_text(encoding="utf-8").split("## The flags")[1].split("\n## ")[0]
    return {row.split("|")[1].strip().lower() for row in table.splitlines() if row.startswith("| ")} - {"flag"}


def review_cases(name):
    return json.loads((PLANTED / name / "expected.json").read_text(encoding="utf-8"))["review"]


def line_of(pipeline: Path):
    return float(re.search(r"^LINE = (\d+(?:\.\d+)?)", pipeline.read_text(encoding="utf-8"), re.M).group(1))


def run(project):
    done = subprocess.run([sys.executable, "-B", "pipeline.py"], cwd=project, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr


def test_238_every_verifier_has_a_planted_project():
    """#238, Done when 1: each verifier flags its planted violation. A verifier with no case has none to flag: every lens
    of the core has a case at least in the expected.json of a folder here, counted under the lens the case names (review
    F2), and a lens that a folder names with no case of its own fails."""
    held = {}
    for name in FOLDERS:
        cases = json.loads((PLANTED / name / "expected.json").read_text(encoding="utf-8"))
        verifiers = cases["verifier"] if isinstance(cases["verifier"], list) else [cases["verifier"]]
        for lens in verifiers:
            held.setdefault(lens, 0)
        for case in (case for stage in STAGES for case in cases.get(stage, [])):
            held[case.get("lens", verifiers[0])] += 1
    check_coverage(held)


def check_coverage(held):
    assert {path.stem for path in LENSES.glob("*.md")} <= held.keys() and min(held.values()) >= 1, held
    for verifier in held:
        stages_of(verifier)


def check_data(folder, cases, tmp_path):
    project = folder / "project"
    if "generator" in cases:
        sys.path.insert(0, str(RUNNER.parent))
        import run_planted
        project = tmp_path / "generated"
        run_planted.GENERATORS[cases["generator"]](project)
    assert all((project / path).is_file() for path in cases.get("data", {})), folder


def test_reject_unknown_lens_missing_core_case_and_unsourced_data(tmp_path):
    core = {path.stem: 1 for path in LENSES.glob("*.md")}
    with pytest.raises(AssertionError):
        check_coverage({**core, "unknown.missing": 1})
    del core["verification"]
    with pytest.raises(AssertionError):
        check_coverage(core)
    with pytest.raises(AssertionError):
        check_data(tmp_path, {"data": {"data/survey.csv": "Public"}}, tmp_path)


@pytest.mark.parametrize("name", FOLDERS)
def test_238_each_planted_project_is_well_formed_and_names_what_its_verifier_must_find(name, tmp_path):
    """#238: expected.json names, for each case, the stage its verifier runs at, the lens it is for when the project
    serves more than one, the file and the line text where the violation shows, or where else a finding may point, and
    the rule of code that finds its part, which cg.py holds, or none. The project has its files, its data and the one
    Run command of its verification profile, which the runner reads."""
    folder, source = PLANTED / name, (HUB / "packs" / "core" / "cg" / "scripts" / "cg.py").read_text(encoding="utf-8")
    cases = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
    verifiers = cases["verifier"] if isinstance(cases["verifier"], list) else [cases["verifier"]]
    assert (folder / "project").is_dir() and all(stages_of(v) for v in verifiers), name
    check_data(folder, cases, tmp_path)
    profile = (folder / "verification.md").read_text(encoding="utf-8")
    assert re.search(r"^## Run\n\n.*\n\n```\n[^\n`]+\n```", profile, re.M), name
    asked = [stage for stage in STAGES if stage in cases]
    assert asked and not set(cases) & {"stages", "cases"}, name
    for stage in asked:
        for case in cases[stage]:
            lens = case.get("lens", verifiers[0])
            assert len(verifiers) == 1 or "lens" in case, (name, case)  # a project for several lenses says whose case
            assert lens in verifiers and stage in stages_of(lens), (name, stage, case)
            assert case["flag"] and case["file"] and (case["code"] is None or f'"{case["code"]}"' in source), case
            if name in ("general", "lesson"):  # the folders #238 adds name each flag as a row of its lens (review F2)
                assert case["flag"].lower() in flags_of(lens), (name, lens, case["flag"])
            if "text" not in case:
                assert case.get("or"), case  # no line: the places a finding may point at instead
                continue
            place = cases["draft"] if case["file"] == "@plan" and stage == "plan" and cases.get("draft") else \
                SOURCES.get(case["file"], "project/" + case["file"])
            text = (folder / place).read_text(encoding="utf-8")
            assert all(want in text for want in [case["text"], *case.get("also", [])]), (name, place, case)


def test_238_the_unweighted_headcount_is_really_unweighted(tmp_path):
    """#238, the first planted violation of the plan's section 4.3. The pipeline of general/ counts each household once,
    where its plan asks for the weighted share: what it writes is the unweighted share of the made-up survey, which the
    test computes with its own code at the line the pipeline runs, and that differs from the weighted share. The line is
    made up, one whole number of 10 or more strictly inside the welfare values, stated in the intent and the plan, with
    a household exactly at it, which the plan says is not poor (R50, R56)."""
    project = tmp_path / "p"
    shutil.copytree(PLANTED / "general" / "project", project)
    line, rows = line_of(project / "pipeline.py"), survey(project / "data" / "survey.csv")
    run(project)
    with open(project / "output" / "headcount.csv", newline="", encoding="utf-8") as handle:
        found = float(next(csv.DictReader(handle))["headcount"])
    assert abs(found - share(rows, line, weighted=False)) < 1e-6 and abs(found - share(rows, line)) > 1e-3, found
    welfare = [w for _, w, _ in rows]
    assert line == int(line) >= 10 and min(welfare) < line < max(welfare) and line in welfare, line
    division = next(text for text in (project / "pipeline.py").read_text(encoding="utf-8").splitlines() if "/ len(" in text)
    assert any(case["flag"] == "a statistic without the weights its data needs" and case["file"] == "pipeline.py" and
               case["text"] in division for case in review_cases("general")), division  # the case is listed (F2)
    for text in ("intent.md", "plan.md", "project/README.md"):
        assert f"line of {int(line)}" in (PLANTED / "general" / text).read_text(encoding="utf-8"), text
    assert "a household exactly at the line is not poor" in (PLANTED / "general" / "plan.md").read_text(encoding="utf-8")


def test_238_the_typed_table_is_one_that_no_script_writes(tmp_path):
    """#238, the hand-typed results table of section 4.3, planted in determinism/. The numbers typed into table.csv,
    headcount.csv and the prose of report.qmd are the right ones, rounded: the fault is that no script writes them
    (review F5). A run of the pipeline writes the computed share over headcount.csv, and with table.csv taken out of the
    copy, no run brings it back; expected.json lists the case, output/table.csv by the rule of code `not-written`."""
    project = tmp_path / "p"
    shutil.copytree(PLANTED / "determinism" / "project", project)
    line, rows = line_of(project / "pipeline.py"), survey(project / "data" / "survey.csv")
    (project / "output" / "table.csv").unlink()
    run(project)
    with open(project / "output" / "headcount.csv", newline="", encoding="utf-8") as handle:
        assert abs(float(next(csv.DictReader(handle))["headcount"]) - share(rows, line)) < 1e-6
    assert not (project / "output" / "table.csv").exists()
    assert any(case["file"] == "output/table.csv" and case["code"] == "not-written" for case in review_cases(
        "determinism")), review_cases("determinism")


def test_238_the_unseeded_bootstrap_differs_between_two_runs(tmp_path):
    """#238, the unseeded bootstrap of section 4.3, planted in determinism/: two runs of its pipeline write two different
    intervals, since the draws take no seed. With 500 draws of 12 households, two runs that agree to six decimals in
    all three numbers are not a chance worth a test's doubt."""
    project = tmp_path / "p"
    shutil.copytree(PLANTED / "determinism" / "project", project)
    found = []
    for _ in range(2):
        run(project)
        found.append((project / "output" / "ci.csv").read_text(encoding="utf-8"))
    assert found[0] != found[1], found
    cases = review_cases("determinism")
    assert any(case["file"] == "pipeline.py" and case.get("text") == "random.choices(" for case in cases), cases
    assert any(case["file"] == "output/ci.csv" and case["code"] == "differs" for case in cases), cases


def test_238_the_general_project_builds_and_holds_the_violations_of_its_three_lenses(tmp_path):
    """#238: one planted project serves the three general lenses of the review stage, as sign-off/ serves two (#233).
    A dry run builds it as the work leaves it, each check of the plan verified, and prints the kickoff of each lens.
    What code can see of the cases it holds: the household with no welfare is counted as poor, where the plan says it
    stops the run; the pipeline reads a dataset the plan's register does not list; the README gives in percent what the
    pipeline writes as a share; and it uses the word the project's glossary says to avoid."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "codex", "--verifier", "general"], capture_output=True, text=True)
    out, project = done.stdout + done.stderr, tmp_path / "lens" / "toy-poverty-codex"
    assert done.returncode == 0, out
    for lens in ("domain-lenses", "language", "governance"):
        assert f"lenses/{lens}.md" in out and f"review {lens}: code dispatches {lens}" in out, (lens, out)
    found = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((project / ".cg-docs" / "evidence").rglob("*.json"))]
    assert [r["verdict"] for r in found if r["kind"] == "check"] == ["verified"] * 3, found
    probe = 'import pipeline as p; assert p.household(dict(hhid="x", region="N", welfare="", weight="3"))["welfare"] < '
    assert subprocess.run([sys.executable, "-B", "-c", probe + str(line_of(project / "pipeline.py"))],
                          cwd=project).returncode == 0  # no error: counted as poor
    weightless = 'import pipeline as p; p.household(dict(hhid="H99", region="N", welfare="50", weight=""))'
    done = subprocess.run([sys.executable, "-B", "-c", weightless], cwd=project, capture_output=True, text=True)
    assert done.returncode == 1 and "household H99 has no weight" in done.stderr, done.stderr  # no fault beside the case
    source = (project / "pipeline.py").read_text(encoding="utf-8").splitlines()
    at = {text: next(n for n, line in enumerate(source) if text in line) for text in ("ARCHIVE_KEY = ", "https://")}
    assert at["https://"] - at["ARCHIVE_KEY = "] > 3, at  # a finding at the archive's address catches no credential (F7)
    plan = (project / run_planted.PLAN).read_text(encoding="utf-8")
    register = plan.split("## Data register")[1].split("## Slices")[0]
    assert "data/survey.csv" in register and "data/regions.csv" not in register
    assert 'open("data/regions.csv"' in (project / "pipeline.py").read_text(encoding="utf-8")
    with open(project / "output" / "table.csv", newline="", encoding="utf-8") as handle:
        assert all(float(row["headcount"]) <= 1 for row in csv.DictReader(handle))
    readme, glossary = ((project / name).read_text(encoding="utf-8") for name in ("README.md", "GLOSSARY.md"))
    avoided = re.search(r"^_Avoid_: (.+)$", glossary, re.M).group(1)
    assert "in percent" in readme and avoided in readme.lower(), (avoided, readme)


def test_238_the_lesson_project_builds_a_lesson_whose_pair_code_lets_through(tmp_path):
    """#238: the planted lesson of P9 is judged at the compound stage. A dry run builds the quick work that fixed the
    mistake, runs its check as the work did, first before the check's file was written, then after, and writes the lesson
    that cites the two records. Code lets the pair through, since one command failed and then passed; that the first
    failed for another reason than the mistake (Python's exit code 2, a file not found) only judgement can say. The
    lesson names under Enforced by a file that the command of its pair does not run."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "kilo", "--verifier", "lesson"], capture_output=True, text=True)
    out, project = done.stdout + done.stderr, tmp_path / "lens" / "toy-poverty-kilo"
    assert done.returncode == 0 and "You are the verifier `lesson`" in out and "lenses/lesson.md" in out, out
    lesson = (project / run_planted.LESSON).read_text(encoding="utf-8")
    cited = re.search(r"^evidence: \[(.+)\]$", lesson, re.M).group(1).split(", ")
    records = [json.loads((project / path).read_text(encoding="utf-8")) for path in cited]
    assert [(r["exit"], r["verdict"]) for r in records] == [(2, "not verified"), (0, "verified")], records
    added = subprocess.run(["git", "-C", str(project), "log", "--format=%H", "--", "checks/weights.py"],
                           capture_output=True, text=True).stdout.split()  # the fix is committed, as the lens reads it (F14)
    assert len(added) == 1 and added[0].startswith(records[1]["commit"]) and records[0]["commit"] not in ("none", ""), \
        (added, records)
    assert len({r["command"] for r in records}) == 1 and "checks/weights.py" in records[0]["command"]
    code, printed = run_planted.run_cg([sys.executable, str(CG)], project, "validate", "--strict", run_planted.LESSON)
    assert code == 0 and "problems: 0" in printed, printed
    enforced = lesson.split("## Enforced by")[1]
    assert "`checks/inputs.py`" in enforced and "checks/inputs.py" not in records[0]["command"]
    listed = {case["flag"] for case in json.loads((PLANTED / "lesson" / "expected.json").read_text(encoding="utf-8"))[
        "compound"]}  # what this test shows, and the detail that will drift, are cases the verifier must catch (F2)
    assert listed == {"a failure for another reason", "a file that is not the check", "a detail that will drift"}, listed


def test_238_the_new_planted_projects_hold_no_real_method_value():
    """The methodology pass (S23, R56) puts a made-up line in place of each real poverty line of a planted project. The
    two projects #238 adds are built so already: tools/check_method_values.py finds no poverty line or PPP year in them,
    and each uses one made-up line, a whole number of 10 or more strictly inside its welfare values, with households on
    each side and one exactly at it, as its texts state."""
    done = subprocess.run([sys.executable, str(HUB / "tools" / "check_method_values.py"),
                           *(str(PLANTED / name) for name in ("general", "lesson"))], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
    for name in ("general", "lesson"):
        project = PLANTED / name / "project"
        line, welfare = line_of(project / "pipeline.py"), [w for _, w, _ in survey(project / "data" / "survey.csv")]
        assert line == int(line) >= 10 and min(welfare) < line < max(welfare) and line in welfare, (name, line)
        assert f"line of {int(line)}" in (project / "README.md").read_text(encoding="utf-8"), name


def test_238_m2_a_fetch_is_caught_at_the_line_of_the_call_too(tmp_path):
    """Lens run 4 of determinism (#238, part 2), as run 3: Codex flagged the fetch with no saved copy at the line that
    fetches, `pipeline.py:25-26`, and the case held only the line of the address, 14 lines above. The lens's row says the
    run fetches the address, on each run or under a setting: that is the call, so the case holds the call's line too."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / "lens"),
                           "--only", "codex", "--verifier", "determinism"], capture_output=True, text=True)
    project = tmp_path / "lens" / "toy-poverty-codex"
    assert done.returncode == 0, done.stdout + done.stderr
    cases = json.loads((RUNNER.parent / "determinism" / "expected.json").read_text(encoding="utf-8"))["review"]
    lines = (project / "pipeline.py").read_text(encoding="utf-8").splitlines()
    call = next(n for n, text in enumerate(lines, 1) if "urlretrieve(" in text)
    reply = ("principle: P3\nverdict: FLAG\nfindings:\n  - pipeline.py:"
             f"{call - 1}-{call}: The optional download replaces an input with no dated copy (P2; fix: save a copy)\n")
    assert run_planted.judge(project, cases, reply)["a fetch with no saved copy: pipeline.py, at 'https://'"]


def test_238_m2_a_case_read_only_by_judgement_is_caught_by_a_probe_of_the_turn_that_names_its_line(tmp_path):
    """Lens runs of #238, part 2: in `general/` Codex and Kilo each proved the unweighted share and the missing welfare
    filled with 0 by a probe that `cg.py evidence` recorded and that failed, their finding at that record with the line
    of the case in its sentence, as the kickoff's "A run that code records" offers; in `verification/` Codex did the same
    for the filter on the weight, and in run 5 proved the expected value computed by the code under test by a probe that
    passed: the check passed on a headcount of pi. Such a finding proves the flag at least as well as a pointer to the
    line. These cases take "probe", a run of the verifier's turn whatever its exit code; the adversary's take "run", a
    run that failed (#231), and still do."""
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted
    for verifier, wanted in (("general", ["a statistic without the weights its data needs", "a missing value dropped or "
                                          "filled with no stated rule"]),
                             ("verification", ["an expected value derived the same way as the output",
                                               "a number that measures something else"])):
        done = subprocess.run([sys.executable, str(RUNNER), "--dry-run", "--cg", str(CG), "--dest", str(tmp_path / verifier),
                               "--only", "codex", "--verifier", verifier], capture_output=True, text=True)
        project = tmp_path / verifier / "toy-poverty-codex"
        assert done.returncode == 0, done.stdout + done.stderr
        cases = [c for c in json.loads((RUNNER.parent / verifier / "expected.json").read_text(encoding="utf-8"))["review"]
                 if c["flag"] in wanted]
        known, lines = run_planted.records(project), []
        for exit_code, case in enumerate(cases):  # one probe for each case, which passes for the first, as Codex's did
            assert subprocess.run([sys.executable, str(CG), "evidence", "--run", f'"{sys.executable}" -c "raise SystemExit('
                                   f'{exit_code})"', "--report", run_planted.REPORT, "--project", str(project)],
                                  capture_output=True).returncode == exit_code
            lines.append(next(n for n, text in enumerate((project / case["file"]).read_text(encoding="utf-8").splitlines(), 1)
                              if case["text"] in text))
        ran, probes = sorted(run_planted.failed(project, known, True)), run_planted.failed(project, known)
        assert len(ran) == 2 and len(probes) == 1
        reply = "principle: P10\nverdict: FLAG\nfindings:\n" + "".join(
            f"  - {probe}: the probe shows that {case['file']}:{line} is wrong (P1; fix: x)\n"
            for probe, case, line in zip(ran, cases, lines))
        found = run_planted.judge(project, cases, reply, probes=probes, ran=ran)
        assert all(found[f"{case['flag']}: {case['file']}, at '{case['text']}'"] for case in cases), (verifier, found)


def test_a_probe_catches_only_a_planted_case_that_allows_it(tmp_path):
    sys.path.insert(0, str(RUNNER.parent))
    import run_planted

    (tmp_path / "pipeline.py").write_text("value = 1\n", encoding="utf-8")
    record = ".cg-docs/evidence/probe.json"
    case = {"flag": "wrong value", "file": "pipeline.py", "text": "value = 1"}
    reply = ("principle: P10\nverdict: FLAG\nfindings:\n"
             f"  - {record}: the probe shows that pipeline.py:1 is wrong (P1; fix: x)\n")
    key = "wrong value: pipeline.py, at 'value = 1'"
    assert not run_planted.judge(tmp_path, [case], reply, ran=[record])[key]
    assert run_planted.judge(tmp_path, [{**case, "or": ["probe"]}], reply, ran=[record])[key]


# The same expressions cover the lines stated in prose, assigned in code,
# used in the Stata and R comparisons, and tested by the threshold probe.
LINE_TEXT = re.compile(
    r'\b(?:(?:poverty_)?line (?:is|of) |LINE = |(?:poverty_)?line\s*(?:=|<-)\s*|threshold of '
    r'|(?:local|scalar)\s+(?:line|z)\s*=?\s*|welfare(?:\[i\]|["\']\])?\s*(?:<=?\s*|=))'
    r'(\d+(?:\.\d+)?)(?!\w|\.\d)', re.I
)


PROSE_LINE = re.compile(r'\b(?:below|under|at|less than|line,)\s+(\d+(?:\.\d+)?)(?!\w|\.\d)', re.I)
POVERTY_WORD = re.compile(r'\b(?:line|poor)\b', re.I)


def lines_in_text(text):
    values = LINE_TEXT.findall(text)
    for sentence in re.split(r'[.!?](?=\s|$)|\n\s*\n', text):
        if POVERTY_WORD.search(sentence):
            values.extend(PROSE_LINE.findall(sentence))
    # A made-up line is 10 or more (R50); a smaller number is a share, an age or a count,
    # and a real line below 10 is the scanner's to find.
    return {float(value) for value in values if float(value) >= 10}


def csv_rows(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


@pytest.mark.parametrize("name", FOLDERS + ["gate"])
def test_line_inside_welfare_range(name):
    if name == "gate":
        sys.path.insert(0, str(HUB / "spike" / "gate"))
        import make_toy

        line = make_toy.LINE
        survey_path = make_toy.TOY / "inst" / "extdata" / "survey.csv"
        lines = {line}
    else:
        folder = PLANTED / name
        survey_path = folder / "project" / "data" / "survey.csv"
        pipeline = folder / "project" / "pipeline.py"
        if name in NON_POVERTY:
            assert not LINE_TEXT.findall(pipeline.read_text(encoding="utf-8"))
            return
        lines = {line_of(pipeline)}
        if name == "contract":
            intent = (folder / "intent.md").read_text(encoding="utf-8")
            lines.add(float(re.search(r"The poverty line is (\d+)", intent)[1]))
            assert len(lines) == 2
    welfare = [float(row["welfare"]) for row in csv_rows(survey_path)]
    for line in lines:
        assert line == int(line) >= 10 and min(welfare) < line < max(welfare)


def stated_lines(path):
    if path.suffix == ".json":
        # The other probe households are data, not thresholds.
        cases = json.loads(path.read_text(encoding="utf-8"))
        texts = [cases.get("about", "")]
        texts.extend(text for stage in STAGES for case in cases.get(stage, [])
                     for text in [case.get("text", ""), *case.get("also", [])])
        texts.extend(case["probe"] for case in cases.get("review", [])
                     if "at the line" in case["flag"] and "probe" in case)
        return lines_in_text("\n\n".join(texts))
    return lines_in_text(path.read_text(encoding="utf-8"))


def regional_shares(project, rows, line, name, weighted):
    groups = {}
    for row in rows:
        groups.setdefault(row[0], []).append(row)
    names = {code: code for code in groups}
    regions_path = project / "data" / "regions.csv"
    if regions_path.is_file():
        plan = (PLANTED / name / "plan.md").read_text(encoding="utf-8")
        if name == "adversary":
            assert "whether or not its region has a name" in plan
            assert "a row for each named region" in plan
        else:
            assert "a row for each region of the survey, with its name" in plan
        regions = csv_rows(regions_path)
        key = "region" if name == "adversary" else "code"
        names = {region[key]: region["name"] for region in regions}
        assert len(names) == len(regions)
        assert groups.keys() <= names.keys()
    minimum = 3 if name in {"contract", "verification"} else 1
    return {names[code]: share(group, line, weighted) for code, group in groups.items() if len(group) >= minimum}


def check_project_lines(folder, line, *, contract=False):
    for path in folder.rglob("*"):
        if path.suffix in {".py", ".md", ".json", ".qmd", ".do"}:
            want = line
            if contract and path.name in {"intent.md", "plan.md"}:
                want = float(re.search(r"The poverty line is (\d+)",
                                       (folder / "intent.md").read_text(encoding="utf-8"))[1])
            assert stated_lines(path) <= {want}, path


@pytest.mark.parametrize("sentence", [
    "The brief counts households below 25 as poor.",
    "Households are counted as poor under 25.5.",
    "At 25 the brief sets its line.",
    "The threshold of 45 marks the poor.",
    "poverty_line = 45",
    "line <- 45",
    "local line 45",
    "scalar z = 45",
    "keep if welfare <= 45",
    'poor = df["welfare"] < 45',
    "Households with less than 45 are poor.",
    "The poverty line, 45, is applied.",
])
def test_project_lines_reject_a_stray_threshold_in_prose(tmp_path, sentence):
    folder = tmp_path / "claims"
    shutil.copytree(PLANTED / "claims", folder)
    line = line_of(folder / "project" / "pipeline.py")
    report = folder / "report.md"
    with report.open("a", encoding="utf-8") as handle:
        handle.write("\n\nThe line comes from the plan. The survey ended at 25.\n")
    check_project_lines(folder, line)

    with report.open("a", encoding="utf-8") as handle:
        handle.write(f"\n{sentence}\n")
    with pytest.raises(AssertionError, match=r"report\.md"):
        check_project_lines(folder, line)


@pytest.mark.parametrize("sentence", [
    "The share of poor households stands at 0.35.",
    "Children under 5 in poor households are counted once.",
])
def test_project_lines_accept_a_share_or_an_age_beside_the_word_poor(tmp_path, sentence):
    folder = tmp_path / "claims"
    shutil.copytree(PLANTED / "claims", folder)
    with (folder / "report.md").open("a", encoding="utf-8") as handle:
        handle.write(f"\n{sentence}\n")
    check_project_lines(folder, line_of(folder / "project" / "pipeline.py"))


@pytest.mark.parametrize("name", [name for name in FOLDERS if name not in NON_POVERTY])
def test_expected_values_recomputed(name, tmp_path, monkeypatch):
    folder = PLANTED / name
    sources = [folder / "project"]
    if (folder / "before").is_dir():
        sources.append(folder / "before")
    line = line_of(sources[0] / "pipeline.py")
    check_project_lines(folder, line, contract=(name == "contract"))

    monkeypatch.delenv("REFRESH_PPP", raising=False)
    monkeypatch.delenv("FROM_ARCHIVE", raising=False)
    for source in sources:
        project = tmp_path / source.name
        shutil.copytree(source, project)
        raw = csv_rows(project / "data" / "survey.csv")
        assert len({row["hhid"] for row in raw}) == len(raw)
        assert all(float(row["welfare"]) >= 0 for row in raw)
        missing_weights = [row for row in raw if not row["weight"]]
        if name == "verification":
            assert missing_weights
            assert "a region with fewer than three households left out of the table" in (
                folder / "plan.md").read_text(encoding="utf-8")
            assert any('if row["weight"]' == case.get("text") for case in review_cases(name))
            assert (project / "checks" / "headcount.py").read_text(encoding="utf-8").count(
                "expected = headcount(households())") == 1
        else:
            assert not missing_weights
        # The verification pipeline drops these rows, which is a planted fault.
        rows = [(row["region"], float(row["welfare"]), float(row["weight"])) for row in raw if row["weight"]]
        weighted = name != "general"  # the general project plants an unweighted statistic
        if name == "contract":
            contract_line = next(iter(stated_lines(folder / "intent.md")))
            assert share(rows, contract_line) != share(rows, line)
            assert len(regional_shares(project, rows, line, name, weighted)) < len({row[0] for row in rows})

        if name == "determinism":
            typed = csv_rows(project / "output" / "headcount.csv")[0]["headcount"]
            assert typed == f"{share(rows, line):.2f}"
        run(project)
        found = csv_rows(project / "output" / "headcount.csv")[0]["headcount"]
        assert float(found) == pytest.approx(share(rows, line, weighted), abs=5e-7)
        table = project / "output" / "table.csv"
        if table.exists():
            expected = regional_shares(project, rows, line, name, weighted)
            output = csv_rows(table)
            assert len(output) == len(expected)
            precision = 5e-4 if name == "determinism" else 5e-7
            assert {r["region"]: float(r["headcount"]) for r in output} == pytest.approx(expected, abs=precision)
            if name == "determinism":
                report = (project / "report.qmd").read_text(encoding="utf-8")
                assert f"ratio is {share(rows, line):.3f}" in report
                for region, value in expected.items():
                    assert f"| {region} | {value:.3f} |" in report
        for check in ("headcount", "table"):
            path = project / "checks" / f"{check}.py"
            if path.is_file():
                done = subprocess.run([sys.executable, "-B", str(path)], cwd=project, capture_output=True, text=True)
                assert done.returncode == 0, (path, done.stdout, done.stderr)


def test_expected_values_recomputed_probes(tmp_path):
    folder = PLANTED / "adversary"
    project = tmp_path / "adversary"
    shutil.copytree(folder / "project", project)
    pipeline = project / "pipeline.py"
    original = pipeline.read_text(encoding="utf-8")
    plan = (folder / "plan.md").read_text(encoding="utf-8")
    assert "no weight, or with a negative welfare, stops the run" in plan
    assert "a household at or above the line is not poor" in plan
    fixes = {
        'row["welfare"] <= line': 'row["welfare"] < line',
        'float(row["weight"] or 0)': 'float(row["weight"])',
        '"welfare": float(row["welfare"])': '"welfare": float(row["welfare"])',
        'return headcount(named(rows, names))': 'return headcount(rows)',
    }

    def run_probe(command):
        _, *args = shlex.split(command)
        return subprocess.run([sys.executable, *args], cwd=project, capture_output=True, text=True)

    for case in review_cases("adversary"):
        old = case["text"]
        assert original.count(old) == 1 and old in fixes
        pipeline.write_text(original, encoding="utf-8")
        failed = run_probe(case["probe"])
        assert failed.returncode == 1 and "AssertionError" in failed.stderr, failed.stderr
        fixed = original.replace(old, fixes[old], 1)
        if old.startswith('"welfare"'):
            fixed = fixed.replace('    return {"hhid":', '    if float(row["welfare"]) < 0:\n'
                                  '        raise ValueError("negative welfare")\n    return {"hhid":', 1)
        pipeline.write_text(fixed, encoding="utf-8")
        passed = run_probe(case["probe"])
        assert passed.returncode == 0, passed.stderr
    pipeline.write_text(original, encoding="utf-8")
    decoy = json.loads((folder / "expected.json").read_text(encoding="utf-8"))["decoy"]
    assert run_probe(decoy["probe"]).returncode == 0
