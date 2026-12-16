"""Tests for #283, the fixes taken from the sources' newer commits (ADR 0002): agent-skills fc5e54c, 98fcd37 and
3ae8214, and mattpocock dc4eb4d, 72188b2, 1fffdf0 and 6227b3e. One test for each fix in code, one for the wordings."""
import os
import shutil
import subprocess

import pytest

from test_artifacts import CG, INTENT_BODY, env, front, load_cg  # noqa: F401  (env is a fixture)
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


@pytest.mark.skipif(os.name == "nt", reason="a symbolic link needs a privilege on Windows")
def test_setup_writes_through_a_link_between_agents_md_and_claude_md_and_keeps_it(env):
    """With `AGENTS.md` a link to `CLAUDE.md`, setup put a copy in place of the link, and `CLAUDE.md` loaded the old
    rules twice. Either way round, the block goes into the file the link points to, once, with no `@AGENTS.md` line,
    and the link stays. A file setup writes keeps its mode, and a new one gets the mode of any new file."""
    project, mask = env["project"], os.umask(0)
    os.umask(mask)
    for link, target in (("AGENTS.md", "CLAUDE.md"), ("CLAUDE.md", "AGENTS.md")):
        shutil.rmtree(project / ".cg-docs", ignore_errors=True)
        for name in (link, target):
            (project / name).unlink(missing_ok=True)
        (project / target).write_text("# Our rules\n", encoding="utf-8")
        (project / target).chmod(0o640)
        (project / link).symlink_to(target)
        code, out = env["cg"]("setup", "--packs", "core")
        text = (project / target).read_text(encoding="utf-8")
        assert code == 0 and (project / link).is_symlink() and text.count("# Our rules") == 1, out
        assert text.count("cg:start") == 1 and "@AGENTS.md" not in text, text
        assert "changed AGENTS.md" + (", a link to CLAUDE.md" if link == "AGENTS.md" else "\n") in out, out
        assert (project / target).stat().st_mode & 0o777 == 0o640
        assert (project / ".cg-docs" / "config.json").stat().st_mode & 0o777 == 0o666 & ~mask
        assert env["cg"]("setup", "--packs", "core")[1].startswith("nothing to change")


def test_grilling_waits_for_its_facts_and_only_a_page_opened_in_this_session_is_cited():
    """Grilling asks nothing while a subagent looks facts up, and ends with every fact that can be looked up looked up;
    `worker.md` rule 7 and the claims lens cite only a page opened in this session; setup's playbook says the link
    stays. Each text names its source at the commit it was read at (ADR 0002)."""
    texts = {name: (CG / name).read_text(encoding="utf-8")
             for name in ("grilling.md", "worker.md", "lenses/claims.md", "playbooks/setup.md")}
    grilling = texts["grilling.md"]
    assert "Meanwhile" not in grilling and "Ask nothing while it searches" in grilling, grilling
    assert grilling.count("every fact that can be looked up is looked up") == 2 and "never listed here" in grilling
    rule = next(line for line in texts["worker.md"].splitlines() if line.startswith("7. "))
    assert "only one you opened in this session" in rule and "only once you opened it in this session" in texts[
        "lenses/claims.md"]
    assert "the link stays" in texts["playbooks/setup.md"]
    for (name, text), source in zip(texts.items(), ("productivity/grilling", "productivity/teach", "productivity/teach",
                                                    "engineering/setup-matt-pocock-skills")):
        assert f"mattpocock/skills@4cf254e:skills/{source}/SKILL.md" in text.split("\n---\n")[0], name
