"""Tests for compound and the `lesson` verifier (#234, task 2.11, slice S8), one for each behaviour its decisions ask.

A lesson enforced by a check cites two records of that check from the work that fixed the mistake, the earlier failed
and the later passed, and `validate` and `approve` refuse it without them; one "By judgement" gives why no check can
catch the mistake (D244). The human's plain yes, recorded by `approve`, keeps a lesson and sets it `verified` (D246).
`cg.py lessons` is the rule table, made by code: each lesson beside what enforces it, the near duplicates, version 1's
records included, and the stale lessons (D247). Compound runs at the human's `/cg compound`, and on one short question
after work that fixed a mistake (D245); its lens is read at the compound stage.
"""
import json
import re

from test_artifacts import ALL_NO, CG, HUB, env  # noqa: F401  (env is a fixture)
from test_plan import lines_run
from test_verifiers import dispatched, give
from test_work import CODE, FIXED, PY, QUICK, REPORT, git, start

LESSON = ".cg-docs/solutions/2026-11-26-a-missing-weight-stops-the-headcount.md"
CHECK = f"{PY} check2.py"
ENFORCED = "`check2.py` fails while a household with a missing weight passes the headcount."


def fixed(env):
    """Quick work that fixed a fault: check2.py failed on the old code and passed on the fix, then check1.py passed.
    Returns the paths of the three records, in the order they ran."""
    project = start(env, plan=False)
    assert env["cg"]("tier", *ALL_NO, *QUICK)[0] == 0
    assert env["cg"]("evidence", "--run", CHECK, "--report", REPORT)[0] == 1
    (project / CODE).write_text(FIXED, encoding="utf-8")
    for command in (CHECK, f"{PY} check1.py"):
        assert env["cg"]("evidence", "--run", command, "--report", REPORT)[0] == 0
    return [p.relative_to(project).as_posix() for p in sorted(project.glob(".cg-docs/evidence/*/*-ad-hoc.json"))]


def write(env, records, enforced=ENFORCED):
    """The lesson as the playbook has it written: made by `new`, then its frontmatter and its two sections filled."""
    path = env["project"] / LESSON
    if not path.exists():
        assert env["cg"]("new", "solution", "A missing weight stops the headcount", "--date", "2026-11-26")[0] == 0
    head = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
    for key, value in (("tags", "[weights, missing, headcount]"), ("work-report", REPORT),
                       ("evidence", f"[{', '.join(records)}]")):
        head = re.sub(rf"^{key}:.*$", f"{key}: {value}", head, flags=re.M)
    path.write_text(head + "\n---\n\n# A missing weight stops the headcount\n\n## Lesson\n\nA household with a missing "
                    f"weight stops the headcount with an error, and is never dropped.\n\n## Enforced by\n\n{enforced}\n",
                    encoding="utf-8")
    return path


def test_a_lesson_enforced_by_a_check_is_kept_only_with_its_check_failing_before_the_fix_and_passing_after(env):
    """D244: with no pair, one record, two records of two commands, a pass before a failure in any order or spelling,
    a record from outside the work's folder or of another work report, `approve` refuses the lesson; a draft waits for
    its pair with no warning, and status names no lesson as the active work (R7); the record that failed and then the record that
    passed, of one command of its work, let it through, until `lesson` flags a P1 (R1). "By judgement" needs why."""
    project = env["project"]
    failed, passed, other = fixed(env)
    (project / CODE).write_text("headcount <- function(dt) 1\n", encoding="utf-8")  # the fault back, and its run
    assert env["cg"]("evidence", "--run", CHECK, "--report", REPORT)[0] == 1
    again = sorted(project.glob(".cg-docs/evidence/*/*-ad-hoc.json"))[-1].relative_to(project).as_posix()
    folder, held = failed.rsplit("/", 1)[0], json.loads((project / failed).read_text(encoding="utf-8"))
    (project / "notes").mkdir()
    (project / "notes" / "0001-a-fail.json").write_text(json.dumps(held), encoding="utf-8")
    (project / folder / "0000-another.json").write_text(json.dumps({**held, "report": "x.md"}), encoding="utf-8")
    dotted, outside = f"{folder}/./{again.rsplit('/', 1)[1]}", f"{folder}/../../../notes/0001-a-fail.json"
    for records in ([], [failed], [failed, other], [passed, other], [passed, again], [again, passed], [passed, dotted],
                    [outside, passed], [f"{folder}/0000-another.json", passed]):
        write(env, records)
        assert env["cg"]("validate", "--strict", LESSON)[0] == 0, records
        code, out = env["cg"]("approve", LESSON, "--reply", "Yes.")
        assert code == 1 and "two records of one command" in out and not list(
            project.glob(".cg-docs/approvals/*a-missing-weight*")), (records, out)
    closed = (project / REPORT).read_text(encoding="utf-8").replace("status: in-progress", "status: completed")
    (project / REPORT).write_text(closed, encoding="utf-8")  # the work done, a lesson open: no active work (R7)
    assert json.loads(env["cg"]("status", "--json")[1])["active"] is None
    write(env, [failed, passed])
    assert env["cg"]("validate", "--strict", LESSON)[0] == 0
    assert give(env, LESSON, "compound", "lesson", "FLAG", "self-review", "--finding",
                f"{LESSON}:8: the check failed on a missing file (P1; fix: a pair that failed on the mistake)")[0] == 0
    code, out = env["cg"]("approve", LESSON, "--reply", "Yes.")
    assert code == 1 and "holds a finding of P1" in out and "status: draft" in (project / LESSON).read_text(encoding="utf-8"), out
    for enforced in ("By judgement.", "By judgement: n/a."):
        code, out = env["cg"]("validate", "--strict", str(write(env, [], enforced)))
        assert code == 1 and "why no check can catch" in out, (enforced, out)
    assert env["cg"]("validate", "--strict", str(write(env, [], "By judgement: whether a household counts as one "
                                                            "depends on the survey's design, which no check sees.")))[0] == 0


def test_approve_keeps_a_lesson_verified_on_a_plain_yes_and_refuses_a_hedged_reply(env):
    """D246: a lesson typed `verified` with no yes on record fails `validate`; a hedged reply is refused and leaves it a
    draft; a plain yes waits for the verdict of `lesson`, then is recorded, sets it `verified` and names its record."""
    path = write(env, fixed(env)[:2])
    path.write_text(path.read_text(encoding="utf-8").replace("status: draft", "status: verified"), encoding="utf-8")
    code, out = env["cg"]("validate", LESSON)
    assert code == 1 and "no approval is recorded for the solution as it now reads" in out, out
    path.write_text(path.read_text(encoding="utf-8").replace("status: verified", "status: draft"), encoding="utf-8")
    code, out = env["cg"]("approve", LESSON, "--reply", "I guess so.")
    assert code == 1 and "agrees without deciding" in out and "status: draft" in path.read_text(encoding="utf-8"), out
    code, out = env["cg"]("approve", LESSON, "--reply", "Yes.")
    assert code == 1 and "the verifier lesson has given no verdict" in out, out
    assert give(env, LESSON, "compound", "lesson")[0] == 0
    code, out = env["cg"]("approve", LESSON, "--reply", "Yes.")
    text = path.read_text(encoding="utf-8")
    assert code == 0 and "status: verified" in text and "\napproval: .cg-docs/approvals/" in text, out
    assert env["cg"]("validate", "--strict", LESSON)[0] == 0


def test_the_rule_table_shows_each_lesson_beside_its_check_and_names_a_near_duplicate_and_a_stale_lesson(env):
    """D247: `cg.py lessons` gives each lesson's row with what enforces it, and names a version 1 record whose title and
    tags are near, also for a lesson not yet written (`--like`); once the lesson is committed, its check's file changed
    or gone makes it stale, and the exit code 1."""
    project = env["project"]
    write(env, fixed(env)[:2])
    env["put"]("solution", '---\ntitle: "Missing weights in the headcount"\ntags: [weights, headcount]\n---\n',
               "data-quality/2026-01-01-weights.md")
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "the lesson")
    old = ".cg-docs/solutions/data-quality/2026-01-01-weights.md"
    code, out = env["cg"]("lessons")
    assert code == 0 and f"| {LESSON} | draft | `check2.py` | no |" in out and f"near: {LESSON} and {old}" in out, out
    assert f"near: {old}" in env["cg"]("lessons", "--like", "the headcount drops missing weights")[1]
    assert env["cg"]("lessons", "--like", "Check that the survey frame lists each village once")[1].strip() == "near: none"
    (project / "check2.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    code, out = env["cg"]("lessons")
    assert code == 1 and re.search(rf"\| {re.escape(LESSON)} \| draft \| `check2.py` \| changed since \w+: check2.py \|",
                                   out), out
    (project / "check2.py").unlink()
    assert "| gone since " in env["cg"]("lessons")[1]


def test_the_lesson_verifier_reads_its_lens_and_the_records_of_the_work_at_the_compound_stage(env):
    """The lens is listed with no change to the dispatch (ADR 0008), and the kickoff names where the records are."""
    write(env, fixed(env)[:2])
    (lesson,) = dispatched(env, LESSON, "compound")
    assert lesson["verifier"] == "lesson" and lesson["reads"][-1].endswith("cg/lenses/lesson.md"), lesson
    assert "What code recorded: the records under .cg-docs/evidence/" in lesson["kickoff"], lesson["kickoff"]


def test_compound_runs_at_the_humans_word_and_on_one_short_question_after_work_that_fixed_a_mistake():
    """D245, D246: the guide's row for `compound`; work.md and quick.md ask one short question once the reply is
    recorded, a yes runs status with `--playbook compound`, and neither gains a line; the playbook runs its lines in
    order, ends its turn once, at its one question, and records the reply with `approve`; the lens has the shape of
    the others; the glossary and ADR 0018 name what was built."""
    guide = (CG / "SKILL.md").read_text(encoding="utf-8")
    assert "--playbook compound" in next(line for line in guide.splitlines() if line.startswith(
        "| The human, with `compound` after `/cg`"))
    for name in ("work.md", "quick.md"):
        text = (CG / "playbooks" / name).read_text(encoding="utf-8")
        line = next(line for line in text.splitlines() if "--playbook compound" in line)
        assert "one short question" in line and "plain yes" in line and len(text.splitlines()) <= 118, name
        assert text.index("--playbook compound") > text.rindex('approve "<the work report>"'), name
        assert "fail through `evidence --run`" in text.split("## 6. Close")[-1].split("## 7.")[0], name  # R9
    text = (CG / "playbooks" / "compound.md").read_text(encoding="utf-8")
    assert [line.split()[0] for line in lines_run(text)] == ["evidence", "lessons", "new", "verifiers", "validate",
                                                             "lessons", "approve"]
    assert len(text.splitlines()) <= 120 and text.count("end your turn") == 1 and "--stage compound" in text
    assert "v1:.agents/commands/cg-compound.md" in text.split("\n---\n", 1)[0]
    lens = (CG / "lenses" / "lesson.md").read_text(encoding="utf-8")
    head, body = lens.split("\n---\n", 1)
    assert len(lens.splitlines()) <= 60 and "principle: P9" in head and "derived-from:" in head
    assert [w for w in ("## The flags", "## Prove and propose", "## Leave alone", "By judgement", "another reason")
            if w not in body] == []
    assert "**Lesson**" in (CG / "GLOSSARY.md").read_text(encoding="utf-8") and list(
        (HUB / "docs" / "adr").glob("0018-*.md"))
