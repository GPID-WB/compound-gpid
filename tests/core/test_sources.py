"""Tests for #283, the fixes taken from the sources' newer commits (ADR 0002): agent-skills fc5e54c, 98fcd37 and
3ae8214, and mattpocock dc4eb4d, 72188b2, 1fffdf0 and 6227b3e. One test for each fix in code, one for the wordings."""
import shutil
import subprocess

from test_artifacts import INTENT_BODY, env, front, load_cg  # noqa: F401  (env is a fixture)
from test_work import git

LESSON = ".cg-docs/solutions/2026-12-16-a-weight.md"


def test_a_quote_that_closes_before_the_end_of_its_value_is_read_whole_and_named(env):
    """`read_value` cut `'don't cut'` at its inner quote in silence: it is read as typed, named, and `validate` refuses
    it; the escapes YAML allows are read as YAML reads them."""
    fields, _, problems = load_cg().read_frontmatter("---\na: 'don't cut'\nb: 'it''s' # x\nc: \"a \\\"b\\\"\"\n---\n")
    assert fields == {"a": "'don't cut'", "b": "it's", "c": 'a "b"'} and len(problems) == 1, (fields, problems)
    assert problems[0].startswith("line 2: the quote of 'a' does not close at the end of its value"), problems
    env["put"]("intent", front("intent", "draft").replace('"Headcount"', '"The "poor" count"') + INTENT_BODY)
    code, out = env["cg"]("validate")
    assert code == 1 and "the quote of 'title' does not close at the end of its value" in out, out


def clone(env, origin, *depth):
    shutil.rmtree(env["project"])
    subprocess.run(["git", "clone", "-q", *depth, origin.as_uri(), str(env["project"])], check=True, capture_output=True)
    return env["cg"]("lessons")


def test_lessons_cannot_tell_when_the_history_it_needs_was_not_fetched(env, tmp_path):
    """In a clone with `--depth 1` the lesson resolves to the one commit fetched, so a check changed since read as not
    stale. `lessons` says it cannot tell, with exit code 1; a lesson committed inside the history fetched still gets
    its answer."""
    origin = tmp_path / "origin"
    (origin / ".cg-docs" / "solutions").mkdir(parents=True)
    git(origin, "init", "-q")
    lesson = '---\nschema: 2\ntitle: "A weight"\nstatus: draft\n---\n\n## Enforced by\n\n`check.py` fails.\n'
    for files in ({LESSON: lesson, "check.py": "1\n"}, {"check.py": "2\n"}, {"README.md": "3\n"}):
        for name, text in files.items():
            (origin / name).write_text(text, encoding="utf-8")
        git(origin, "add", "-A")
        git(origin, "commit", "-q", "-m", "a step")
    row = f"| {LESSON} | draft | `check.py` |"
    code, out = clone(env, origin)
    assert code == 1 and f"{row} changed since " in out, out
    code, out = clone(env, origin, "--depth", "1")
    assert code == 1 and f"{row} cannot tell: the history before " in out and "git fetch --unshallow" in out, out
    (origin / LESSON).write_text(lesson.replace("A weight", "A missing weight"), encoding="utf-8")
    git(origin, "commit", "-q", "-am", "the lesson again")
    code, out = clone(env, origin, "--depth", "2")
    assert code == 0 and f"{row} no |" in out, out
