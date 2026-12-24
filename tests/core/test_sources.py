"""Tests for #283, the fixes taken from the sources' newer commits (ADR 0002): agent-skills fc5e54c, 98fcd37 and
3ae8214, and mattpocock dc4eb4d, 72188b2, 1fffdf0 and 6227b3e. One test for each fix in code, one for the wordings."""
# derived-from: addyosmani/agent-skills@fc5e54c:scripts/lib/skill-lint.js; addyosmani/agent-skills@98fcd37:skills/documentation-and-adrs/SKILL.md; addyosmani/agent-skills@3ae8214:skills/documentation-and-adrs/SKILL.md; mattpocock/skills@dc4eb4d:skills/engineering/setup-matt-pocock-skills/SKILL.md; mattpocock/skills@72188b2:skills/productivity/grilling/SKILL.md; mattpocock/skills@1fffdf0:skills/productivity/grilling/SKILL.md; mattpocock/skills@6227b3e:skills/productivity/teach/SKILL.md
import os
import shutil
import subprocess

import pytest

from test_artifacts import CG, INTENT_BODY, env, front, load_cg  # noqa: F401  (env is a fixture)
from test_work import git

LESSON = ".cg-docs/solutions/2026-12-16-a-weight.md"


def test_a_quote_that_closes_before_the_end_of_its_value_is_read_whole_and_named(env):
    """`read_value` cut `'don't cut'` at its inner quote in silence: it is read as typed, named, and `validate` refuses
    it; the escapes YAML allows are read as YAML reads them, a comment after the closing quote too, and a quoted item
    of a one-line list is read whole (review of #283)."""
    fields, _, problems = load_cg().read_frontmatter("---\na: 'don't cut'\nb: 'it''s' # x\nc: \"a \\\"b\\\"\"\n"
                                                     "d: 'don't # x'\ne: \"x\" # note\nf: ['it''s', 'don't']\n---\n")
    assert fields == {"a": "'don't cut'", "b": "it's", "c": 'a "b"', "d": "'don't # x'", "e": "x",
                      "f": ["it's", "'don't'"]} and len(problems) == 2, (fields, problems)
    assert problems[0].startswith("line 2: the quote of 'a' does not close at the end of its value"), problems
    env["put"]("intent", front("intent", "draft").replace('"Headcount"', '"The "poor" count"') + INTENT_BODY)
    code, out = env["cg"]("validate")
    assert code == 1 and "the quote of 'title' does not close at the end of its value" in out, out


def clone(env, origin, *opts):
    """Clone origin as the project, the last one moved aside, since Windows deletes no read-only file of git; with
    core.autocrlf off, which cg.py's git reads, where Windows sets it on in the system config it does not read."""
    env["project"].rename(env["project"].with_name(f"old{len(os.listdir(env['project'].parent))}"))
    git(origin, "clone", "-q", "-c", "core.autocrlf=false", *opts, origin.as_uri(), str(env["project"]))
    return env["cg"]("lessons")


def test_lessons_cannot_tell_when_the_history_it_needs_was_not_fetched(env, tmp_path):
    """In a clone with `--depth 1` the lesson resolves to the one commit fetched, so a check changed since read as not
    stale. `lessons` says it cannot tell, with exit code 1, only when the history fetched cannot answer: not when the
    check changed after the oldest commit fetched, nor when that commit is the first; a check gone is still named."""
    origin = tmp_path / "origin"
    (origin / ".cg-docs" / "solutions").mkdir(parents=True)
    git(origin, "init", "-q")
    lesson = '---\nschema: 2\ntitle: "A weight"\nstatus: draft\n---\n\n## Enforced by\n\n`check.py` fails.\n'
    row = f"| {LESSON} | draft | `check.py` |"
    for files in ({LESSON: lesson, "check.py": "1\n"}, {"README.md": "2\n"}, {"check.py": "3\n"}, {"check.py": None}):
        for name, text in files.items():
            (origin / name).unlink() if text is None else (origin / name).write_text(text, encoding="utf-8")
        git(origin, "add", "-A")
        git(origin, "commit", "-q", "-m", "a step")
        if text == "2\n":  # the oldest commit fetched is the first, with no history before it
            code, out = clone(env, origin, "--depth", "2")
            assert code == 0 and f"{row} no |" in out, out
    code, out = clone(env, origin, "--depth", "1")
    assert code == 1 and f"{row} cannot tell: the history before " in out and "git fetch --unshallow" in out, out
    code, out = clone(env, origin, "--depth", "3")  # the check changed, then went, after the oldest commit fetched
    assert code == 1 and f"{row} gone since " in out, out


def test_setup_stops_where_git_holds_a_symbolic_link_that_this_checkout_made_a_text_file(env, tmp_path):
    """Where links are off, as on Windows by default, git checks a link out as a text file that holds its target's
    name; setup appended the block to it, and the next commit broke the link in every clone (review of #283)."""
    git(tmp_path, "init", "-q", str(origin := tmp_path / "origin"))
    sha = subprocess.run(["git", "-C", str(origin), "hash-object", "-w", "--stdin"], input="CLAUDE.md", text=True,
                         capture_output=True, check=True).stdout.strip()
    git(origin, "update-index", "--add", "--cacheinfo", f"120000,{sha},AGENTS.md")
    git(origin, "commit", "-q", "-m", "a link")
    clone(env, origin, "-c", "core.symlinks=false")
    code, out = env["cg"]("setup", "--packs", "core")
    assert code == 1 and "is a symbolic link in git" in out and not (env["project"] / ".cg-docs").exists(), out


@pytest.mark.skipif(os.name == "nt", reason="a symbolic link needs a privilege on Windows")
def test_setup_writes_through_a_link_between_agents_md_and_claude_md_and_keeps_it(env, tmp_path, capsys):
    """With `AGENTS.md` a link to `CLAUDE.md`, setup put a copy in place of the link. Either way round, to a file there
    or not yet, the block goes into the file the link points to, once, with no `@AGENTS.md`, and the link stays; a hard
    link is two files. A file keeps its mode, and a new one gets that of any new file. A link out of the project, into
    .git, to a folder or to data stops setup, or any command; the dry run names the last file of a chain (#283)."""
    project, mask = env["project"], os.umask(0)
    os.umask(mask)

    def fresh(link, target, ours="", make=os.symlink):
        shutil.rmtree(project / ".cg-docs", ignore_errors=True)
        for name in ("AGENTS.md", "CLAUDE.md", ".Rbuildignore", "L2"):
            (project / name).unlink(missing_ok=True)
        if ours:
            (project / target).write_text(ours, encoding="utf-8")
            (project / target).chmod(0o640)
        make(target if make is os.symlink else project / target, project / link)
        return env["cg"]("setup", "--packs", "core", "--data", "data/notes.md=Confidential")

    for ours in ("# Our rules\n", ""):
        for link, target in (("AGENTS.md", "CLAUDE.md"), ("CLAUDE.md", "AGENTS.md")):
            code, out = fresh(link, target, ours)
            text = (project / target).read_text(encoding="utf-8")
            assert code == 0 and (project / link).is_symlink() and text.count("# Our rules") == bool(ours), out
            assert text.count("cg:start") == 1 and "@AGENTS.md" not in text, text
            said = f"{'changed' if ours else 'created'} AGENTS.md{', a link to CLAUDE.md' * (link == 'AGENTS.md')}\n"
            assert said in out and (project / target).stat().st_mode & 0o777 == (0o640 if ours else 0o666 & ~mask)
            assert env["cg"]("setup", "--packs", "core")[1].startswith("nothing to change")
    code, out = fresh("CLAUDE.md", "AGENTS.md", "# Our rules\n", os.link)
    assert code == 0 and "@AGENTS.md" in (project / "CLAUDE.md").read_text(encoding="utf-8"), out
    (project / "AGENTS.md").unlink()
    (project / "L2").symlink_to("CLAUDE.md")
    (project / "AGENTS.md").symlink_to("L2")
    assert "would change AGENTS.md, a link to CLAUDE.md\n" in env["cg"]("setup", "--packs", "core", "--dry-run")[1]
    (tmp_path / "theirs.md").write_text("# Theirs\n", encoding="utf-8")
    (project / "data").mkdir()
    (project / "DESCRIPTION").write_text("Package: x\n", encoding="utf-8")
    git(project, "init", "-q")
    for link, target in ((".Rbuildignore", "data/x.CSV"), ("CLAUDE.md", "data/notes.md"), ("AGENTS.md", "data"),
                         ("AGENTS.md", "o/A.md"), ("AGENTS.md", ".git/config"), ("AGENTS.md", tmp_path / "theirs.md")):
        code, out = fresh(link, target)
        assert code == 1 and f"refused: {link} is a symbolic link" in out and not (project / ".cg-docs").exists(), out
    cg = load_cg()  # every write of cg.py follows the one rule, and main() says so as a refusal
    for write in (cg.write_atomic, cg.append_line):
        cg.cmd_status = lambda args: write(project / "AGENTS.md", "x", project)
        assert cg.main(["status"]) == 1 and "refused: AGENTS.md is a symbolic link to " in capsys.readouterr().out


def test_grilling_waits_for_its_facts_and_only_a_page_opened_in_this_session_is_cited():
    """Grilling asks nothing while a subagent looks facts up, and ends with every fact it can look up looked up;
    `worker.md` rule 7 and the claims lens cite only a page opened in this session; setup's playbook says the link
    stays. Each text names its source at the commit it was read at (ADR 0002)."""
    texts = {name: (CG / name).read_text(encoding="utf-8")
             for name in ("grilling.md", "worker.md", "lenses/claims.md", "playbooks/setup.md")}
    grilling = texts["grilling.md"]
    assert "Meanwhile" not in grilling and "Ask nothing while it searches" in grilling, grilling
    assert grilling.count("can be looked up within your limits is looked up") == 2 and "never listed here" in grilling
    rule = next(line for line in texts["worker.md"].splitlines() if line.startswith("7. "))
    assert "only one you opened in this session" in rule and "only once you opened it in this session" in texts[
        "lenses/claims.md"]
    assert "the link stays" in texts["playbooks/setup.md"]
    for (name, text), source in zip(texts.items(), ("productivity/grilling", "productivity/teach", "productivity/teach",
                                                    "engineering/setup-matt-pocock-skills")):
        assert f"mattpocock/skills@4cf254e:skills/{source}/SKILL.md" in text.split("\n---\n")[0], name
