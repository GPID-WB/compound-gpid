"""Tests for the runner of the planted cases, evals/planted/run_planted.py (task 2.6, #229).

The runner starts a coding agent on a verifier's kickoff, so CI never runs it in full. These tests
hold what it judges from a reply and from the files, and that a dry run builds the project and the
kickoff of each stage, with the lens in it, and starts no agent.
"""
import json
import os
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
