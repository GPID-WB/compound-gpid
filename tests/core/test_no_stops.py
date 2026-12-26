"""Tests for #267, work and review without stops (the 2.0 release plan, S28 to S36).

`cg.py check-push` (R107, C133): made-up git repositories, each with a branch `base` that stands for the remote
branch and made-up commits on top. The planted address and token are built from parts, so this file holds
neither, and the output must never hold them.
"""
import ast
import inspect
import json
import os
import re
import shutil
import subprocess

import pytest

from test_artifacts import CG, PLAN, PLAN_BODY, env, front, load_cg
from test_determinism import PROFILE, begin
from test_plan import lines_run
from test_work import PY, git, yes

SUFFIXES = [".csv", ".tsv", ".dta", ".parquet", ".rds", ".rda", ".feather", ".xlsx", ".sav"]
EMAIL, TOKEN = "planted.person" + "@example.org", "ghp_" + "A1b2C3d4e5" * 4
RULED, RECORD = "survey/households.txt", ".cg-docs/approvals/x.json"  # RECORD where an approval record goes
RULES = {RULED: "Confidential", "inst/extdata/survey.csv": "Public",  # the second for the plan; planted/ as this
         "planted": "Public", "planted/real": "Confidential"}  # repository's evals/planted, with a stricter rule inside
KEPT = {key: level for key, level in RULES.items() if key != RULED}  # the rules of a push that drops RULED


def pushed(env, name, text, made=("planted",), *later, top=False):
    """A repository whose branch base holds one file, and one commit that adds name to it; planted/ is made-up. Each of
    later, a (name, text or bytes), is one more commit, which removes the file when its text is None (#278)."""
    project = env["project"]
    env["config"](**{"data": RULES, "made-up": made})
    (project / "README.md").write_text("start\n")
    (project.parent / ".gitignore").write_text("/home/\n")  # with top, the repository holds project/ and not home/ (#280)
    git(project.parent if top else project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "base")
    git(project, "branch", "base")
    for name, text in [(name, text)][:bool(name)] + list(later):
        path, data = project / name, text.encode() if isinstance(text, str) else text
        path.parent.mkdir(parents=True, exist_ok=True)
        path.unlink() if data is None else path.write_bytes(data)
        git(project, "add", "-A")
        git(project, "commit", "-q", "-m", "one more")
    return env["cg"]("check-push", "--against", "base")


def config(**keys):
    """A commit's (name, text) for pushed that writes the config: RULES and planted/ made-up, unless keys change them."""
    return ".cg-docs/config.json", json.dumps({"packs": ["core"], "data": RULES, "made-up": ["planted"], **keys})


@pytest.mark.parametrize("suffix", SUFFIXES)
def test_check_push_finds_each_data_suffix(env, suffix):
    code, out = pushed(env, f"out/table{suffix.upper() if suffix == '.dta' else suffix}", "1,2\n")
    assert code == 1 and "out/table" in out and "data suffix" in out, out


@pytest.mark.parametrize("name", [RULED, RULED.title()])  # in other capital letters: the same file on macOS (#277)
def test_check_push_and_covers_find_a_file_the_data_rules_name_in_any_case(env, name):
    code, out = pushed(env, name, "no suffix\n")
    assert code == 1 and f"{name}: data rule" in out, out
    pairs = [("data", "DATA/x.csv"), ("a/b.csv", "A/B.csv"), ("out/*.csv", "OUT/t.CSV"), ("Data", "data/x.csv"),
             ("OUT/*.CSV", "out/t.csv"), ("[!a-z]*.csv", "X.csv"), ("données", "données/x.csv")]  # NFC, NFD
    assert all(load_cg().covers([rule], path) for rule, path in pairs), pairs


@pytest.mark.parametrize("kind, line", [("email address", f"Write to {EMAIL} first."), ("token", f"key = {TOKEN}")],
                         ids=["address", "token"])  # no id shows a planted value (#281)
@pytest.mark.parametrize("name", ["notes/readme.md", "notes/read me.md", "planted/notes.md", "planted/a.csv",
                                  pytest.param(' notes/a "b\\c\td\ne\ff\rg.md', marks=pytest.mark.skipif(os.name == "nt",
                                      reason="Windows refuses a quote, a tab or a line break in a file name"))])
def test_check_push_finds_an_address_or_a_token_and_never_prints_it(env, kind, line, name):
    """Also after a lone carriage return, on Windows line ends, and in a first file whose name starts with a space or
    holds a carriage return (#281); a line break in a name prints as \\r or \\n, a form feed as it is (#280)."""
    code, out = pushed(env, name, f"one\r\n50%\r{line}\r\n")
    assert code == 1 and f"{name}:2: {kind}".replace("\r", "\\r").replace("\n", "\\n") in out, out
    assert EMAIL not in out and TOKEN not in out and "ghp_" not in out


def test_check_push_names_an_address_or_a_token_in_a_file_name_and_never_prints_it(env):
    """A name's address or token is named and masked, joined ones too; a suffix stays, two files two lines (#281)."""
    two = [f"notes/{EMAIL}{j}second" + f"@example.net{j}third" + "@example.com" + (".md" if j != "2" else "Glued123")
           for j in "_-+2"]
    pushed(env, two[0], f"one\n{TOKEN}\n", ("planted",), *[(n, "1\n") for n in [
        *two[1:], f"out/{TOKEN}/key_{TOKEN}.tsv", f"out/{EMAIL}.csv", "out/other" + "@example.net.csv"]])
    git(env["project"], "reset", "-q", "--soft", "HEAD~2")
    git(env["project"], "commit", "-q", "-m", "two files of data that mask alike, in one commit")
    code, out = env["cg"]("check-push", "--against", "base")
    shown, csv, tsv = "notes/<email address>.md", "out/<email address>.csv", "out/<token>/<token>.tsv"  # key_ masked
    assert code == 1 and "@" not in out and "ghp_" not in out and "second" not in out and re.sub(
        r" \(commit \w+\)", "", out).splitlines() == [
        *[f"{csv}: data suffix"] * 2, *[f"{csv}: email address in the name"] * 2, f"{tsv}: data suffix",
        f"{tsv}: token in the name", "notes/<email address>: email address in the name",
        *[f"{shown}: email address in the name"] * 3, f"{shown}:2: token"], out


@pytest.mark.parametrize("lead, value", [
    ("key_", TOKEN), ("2", "ghp_" + "a" * 30), ("key", "ghs_" + "A1b2" * 9),
    ("key", "github_pat_" + "A1" * 11 + "_" + "Z9" * 29 + "a"),
    ("key", "AKIA" + "A9" * 8), ("key", "AIza" + "A1b-" * 8 + "A_b"),
    ("key", "xoxb-" + "12345678901-" * 2 + "a1" * 12),
    ("key", "pk_" + "12345678_" + "A1" * 16),
], ids=["underscore", "digit", "classic", "fine-grained", "aws", "google", "slack", "clickup"])
def test_check_push_finds_and_masks_a_token_joined_to_a_word(env, lead, value):
    name = f"notes/{lead}{value}.md"
    code, out = pushed(env, name, lead + value)
    assert code == 1 and value not in out
    assert out.splitlines() == ["notes/<token>.md: token in the name", "notes/<token>.md:1: token"]


@pytest.mark.parametrize("escape", [r"\n", r"\r", r"\t"])
def test_check_push_finds_tokens_after_a_source_line_escape(env, escape):
    key = "sk-" + "ant-api03-" + "a1" * 45
    slack = "xoxp-" + "12345678901-" * 3 + "a1" * 16
    name = "analysis.ipynb"
    line = escape + key + "\n" + escape + slack
    code, out = pushed(env, name, line + "\n" + r"\task-" + "a" * 30 + "\ntask-" + "a" * 30)
    assert (code, out) == (1, f"{name}:1: token\n{name}:2: token\n")


@pytest.mark.parametrize("value", [
    "xoxp-" + "12345678901-" * 3 + "a1" * 16,
    "xoxb-" + "1234-" + "a1" * 10,
    "xoxp-" + "12345-" * 3 + "a1" * 3,
], ids=["user", "old bot", "short user"])
def test_check_push_finds_older_and_newer_slack_tokens_after_a_letter(env, value):
    code, out = pushed(env, "key" + value + ".md", "key" + value)
    assert (code, out) == (1, "<token>.md: token in the name\n<token>.md:1: token\n")


def test_check_push_leaves_survey_names_with_underscored_words_alone(env):
    name = "raw_ghs_" + "pop_e2020_globe_r2023a_54009_100_v1_0.tif"
    text = "income_ghs_" + "per_month_adult_equivalent_2017ppp"
    code, out = pushed(env, name, text)
    assert code == 0 and out.startswith("ok:")
    key = "prefix_ghs_" + "123_" + "a1" * 18
    (env["project"] / name).write_text(key, encoding="utf-8")
    git(env["project"], "commit", "-qam", "update survey notes")
    assert env["cg"]("check-push", "--against", "base") == (1, f"{name}:1: token\n")


@pytest.mark.parametrize("local, domain", [(r"jos\u00e9", "example.org"), ("some", "1.2.3.example.org")],
                         ids=["escaped letter", "domain after numbers"])
def test_check_push_finds_addresses_with_escaped_letters_or_version_like_domains(env, local, domain):
    assert pushed(env, "notes.py", local + "@" + domain) == (1, "notes.py:1: email address\n")


def test_check_push_leaves_decimal_image_sizes_alone(env):
    name = "logo" + "@1.5x.png"
    code, out = pushed(env, name, name)
    assert code == 0 and out.startswith("ok:")


@pytest.mark.skipif(shutil.which("ssh-keygen") is None, reason="this Git signature test needs ssh-keygen")
def test_check_push_scans_the_message_without_the_signature(env):
    assert pushed(env, None, None)[0] == 0
    project = env["project"]
    key = project.parent / "test-signing-key"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True, capture_output=True)
    allowed = project.parent / "allowed-signers"
    allowed.write_text(f"{EMAIL} {key.with_suffix('.pub').read_text(encoding='utf-8')}", encoding="utf-8")
    git(project, "config", "gpg.format", "ssh")
    git(project, "config", "user.signingkey", str(key))
    git(project, "config", "gpg.ssh.allowedSignersFile", str(allowed))
    git(project, "commit", "-q", "-S", "--allow-empty", "-m", "clean message")
    git(project, "config", "log.showSignature", "true")
    assert EMAIL in load_cg().git(project, "show", "-s", "HEAD")
    code, out = env["cg"]("check-push", "--against", "base")
    assert code == 0 and out.startswith("ok:")


@pytest.mark.parametrize("trailer", ["cC", "On-behalf-of"])
def test_check_push_leaves_addresses_in_cc_and_on_behalf_of_trailers_alone(env, trailer):
    assert pushed(env, None, None)[0] == 0
    project = env["project"]
    git(project, "commit", "-q", "--allow-empty", "-m", f"Change\n\n{trailer}: Test Person <{EMAIL}> {TOKEN}")
    commit = load_cg().git(project, "rev-parse", "HEAD")[:7]
    assert env["cg"]("check-push", "--against", "base") == (1, f"commit {commit}: token in the message\n")


def test_check_push_leaves_non_addresses_and_survey_names_alone(env):
    picture, package = "logo" + "@2x.png", "pkg" + "@1.2.3.tgz"
    content = "\\n" + "@pytest.mark.parametrize(\n"
    content += "coughs_in_the_last_two_weeks_of_the_interview\ntask-" + "a" * 30
    content += "\n" + "keyghs_" + "a" * 36 + "\n" + "keyghs_" + "a1_" * 12
    code, out = pushed(env, picture, content, ("planted",), (package, picture + "\n" + package))
    assert code == 0 and out.startswith("ok:")
    project = env["project"]
    (project / picture).write_text(TOKEN, encoding="utf-8")
    git(project, "commit", "-qam", "update picture")
    assert env["cg"]("check-push", "--against", "base") == (1, f"{picture}:1: token\n")


def test_check_push_names_real_addresses_after_an_escape_and_at_numeric_domains(env):
    addresses = ["someone" + "@" + domain for domain in ("example.org", "163.com", "2x.com", "2x.png.com")]
    code, out = pushed(env, "notes.py", "\\n" + "\n".join(addresses))
    assert code == 1 and out.splitlines() == [f"notes.py:{n}: email address" for n in range(1, 5)]
    assert not any(address in out for address in addresses)


def test_check_push_reads_every_commit_message_and_only_exempts_address_trailers(env):
    assert pushed(env, None, None)[0] == 0
    project = env["project"]
    first = f"Co-authored-by: Test Person <{EMAIL}>"
    git(project, "commit", "-q", "--allow-empty", "-m", f"Body\n\n{first}\nA line of prose.\n\n{first}")
    first_id = load_cg().git(project, "rev-parse", "HEAD")[:7]
    git(project, "commit", "-q", "--allow-empty", "-m", f"Next\n\nsIgNeD-oFf-By: Test Person <{EMAIL}>\n"
        f"Reviewed-by: Test Reviewer <{EMAIL}>\nCo-authored-by: Test Robot <{EMAIL}> {TOKEN}")
    next_id = load_cg().git(project, "rev-parse", "HEAD")[:7]
    code, out = env["cg"]("check-push", "--against", "base")
    assert code == 1 and EMAIL not in out and TOKEN not in out
    assert set(out.splitlines()) == {f"commit {first_id}: email address in the message",
                                     f"commit {next_id}: token in the message"}
    git(project, "commit", "-q", "--allow-empty", "-m", f"Last\n\nContact: {EMAIL}")
    last_id = load_cg().git(project, "rev-parse", "HEAD")[:7]
    assert f"commit {last_id}: email address in the message" in env["cg"]("check-push", "--against", "base")[1]


@pytest.mark.parametrize("decorator", ["import pytest\n\n" + "@pytest.mark", "1\r\n" + "@app.route.x"])
def test_check_push_leaves_decorators_after_line_breaks_in_json_alone(env, decorator):
    content = json.dumps({"code": decorator})
    code, out = pushed(env, "notebook.json", content)
    assert code == 0 and out.startswith("ok:")


def test_check_push_leaves_versioned_archives_and_scripts_alone(env):
    assets = [name + "@" + version for name, version in (
        ("dplyr", "1.1.4.tar.gz"), ("jquery", "3.7.1.min.js"), ("bootstrap", "5.3.0.bundle.min.js"))]
    code, out = pushed(env, assets[0], "\n".join(assets), ("planted",), (assets[1], ""), (assets[2], ""))
    assert code == 0 and out.startswith("ok:")


@pytest.mark.parametrize("setting", ["log.date", "diff.renames"])
def test_check_push_refuses_when_git_cannot_read_the_commits_or_changes(env, setting):
    project = env["project"]
    git(project, "init", "-q")
    git(project, "commit", "-q", "--allow-empty", "-m", "base with no project config")
    git(project, "branch", "base")
    (project / "notes.md").write_text(TOKEN, encoding="utf-8")
    git(project, "add", "notes.md")
    git(project, "commit", "-q", "-m", "notes")
    scan = ("check-push", "--against", "base")
    assert env["cg"](*scan) == (1, "notes.md:1: token\n")
    git(project, "config", setting, "invalid")
    code, out = env["cg"](*scan)
    assert code == 2 and "git could not read" in out and not out.startswith("ok:")
    assert TOKEN not in out


def test_check_push_searches_a_line_of_5_mb_in_seconds(env):
    """A long run of word characters first, which made the address pattern slow; a slow one fails, at 300 s (#281)."""
    assert pushed(env, "notes/a.md", f"one\n{'x' * 5_000_000} {TOKEN} {EMAIL}\n") == (
        1, "notes/a.md:2: email address\nnotes/a.md:2: token\n")


def test_check_push_counts_the_unchanged_lines_a_hunk_may_hold(env):
    """GIT_DIFF_OPTS or diff.interHunkContext may put unchanged lines in a hunk, empty with diff.suppressBlankEmpty: they
    are counted, so the address of the next file is still named, also after an approval record (#281)."""
    record = '{\n"by": "%s",\n\n"key": "' + TOKEN + '",\n"note": "%s"\n}\n'  # lines 3 and 4 stay as they are
    pushed(env, RECORD, record % ("a", "n"), ("planted",), (RECORD, record % ("b", "m")), ("notes/z.md", f"\n{EMAIL}\n"))
    git(env["project"], "reset", "-q", "--soft", "HEAD~2")
    git(env["project"], "commit", "-q", "-m", "the record and a note in one commit")
    git(env["project"], "config", "diff.suppressBlankEmpty", "true")
    code, out = env["cg"]("check-push", "--against", "base", GIT_DIFF_OPTS="--unified=1")
    assert code == 1 and re.sub(r" \(commit \w+\)", "", out) == f"notes/z.md:2: email address\n{RECORD}:4: token\n", out


@pytest.mark.skipif(os.name == "nt", reason="Windows git may refuse a name that is no UTF-8")
def test_check_push_names_a_file_whose_name_git_cannot_be_given_back(env):
    """A name that is no UTF-8, or in NFD that git turns into NFC on macOS: a made-up file, or a file binary in its parent,
    whose content git cannot give back under that name, is named as not read (#281). git alone holds such a name."""
    pushed(env, None, None)
    run = lambda *a, data: subprocess.run(["git", "-C", str(env["project"]), *a], input=data, capture_output=True).stdout
    for name, data in [(b"planted/\xff.bin", b"\0"), (b"notes/\xfe.md", b"\0"), (b"notes/\xfe.md", EMAIL.encode())]:
        run("update-index", "--add", "-z", "--index-info", data=b"100644 %s\t%s\0" % (run(
            "hash-object", "-w", "--stdin", data=data).strip(), name))
        git(env["project"], "commit", "-q", "-m", "a name that is no UTF-8")
    code, out = env["cg"]("check-push", "--against", "base")
    assert code == 1 and re.sub(r" \(commit \w+\)", "", out).splitlines() == [
        *["notes/\ufffd.md: not read"] * 2, "planted/\ufffd.bin: data rule", "planted/\ufffd.bin: not read"], out


@pytest.mark.parametrize("name, text, made, finding", [
    ("planted/a.csv", "9" * 9_999, ["planted"], None), ("planted/notes.md", "one\n", ["planted"], None),
    ("planted/b.csv", "9" * 10_000, ["planted"], "planted/b.csv: data suffix"),
    ("planted/notes.md", "one\n", {"planted": "Public"}, "planted/notes.md: data rule"),
    ("planted/a.dta", "\0x", ["planted"], "planted/a.dta: data suffix\nplanted/a.dta: data rule"),
    ("planted/c.csv", "version https://git-lfs.github.com/spec/v1\nsize 9\n", ["planted"],
     "planted/c.csv: data suffix\nplanted/c.csv: data rule"),
    ("planted/real/a.txt", "one\n", ["planted"], "planted/real/a.txt: data rule"),
    ("planted/REAL/a", "1", ["planted"], "planted/REAL/a: data rule"), ("Planted/a", "1", ["planted"], "Planted/a: data rule"),
    ("out/a.csv", "1,2\n", ["."], "out/a.csv: data suffix"),
    pytest.param("planted/d.md", "€" * 2700 + f"\0\n{EMAIL}\n", ["planted"], "planted/d.md:2: email address", id="NUL")])
def test_check_push_lets_a_small_made_up_file_through(env, name, text, made, finding):
    """A file under a made-up path (#276), in its own case, is no data rule, nor a data suffix under 10,000 bytes, unless
    git reads it as binary, it is a git-lfs pointer (#278, D182) or a nearer data rule covers it, in any case (#277); the
    root, or a "made-up" that is no list of text, is no made-up path."""
    assert (run := pushed(env, name, text, made))[0] == bool(finding) and (finding or "ok: 1 files") in run[1], run


@pytest.mark.parametrize("name, last, finding", [("out/table.csv", None, "out/table.csv: data suffix"),
                                                 ("notes/a.md", "one\n", "notes/a.md:2: email address"),
                                                 ("planted/b.csv", "9", "planted/b.csv: data suffix")])
def test_check_push_reads_each_commit_of_the_push(env, name, last, finding):
    """What an earlier commit adds is named, with that commit, also when HEAD removes the file or the address, or cuts a
    made-up file under 10,000 bytes (#278, D184)."""
    code, out = pushed(env, name, "9" * 10_000 + f"\n{EMAIL}\n", ("planted",), (name, last))
    assert code == 1 and re.search(rf"^{re.escape(finding)} \(commit [0-9a-f]{{7,}}\)$", out, re.M) and EMAIL not in out, out


@pytest.mark.parametrize("later, finding", [
    ([config(**{"made-up": ["planted", "survey"]}), ("survey/households.csv", "1,2\n")],
     ".cg-docs/config.json: made-up path added\nsurvey/households.csv: data suffix"),
    ([config(data=KEPT), (RULED, "1\n")], ".cg-docs/config.json: data rule dropped\nsurvey/households.txt: data rule"),
    ([config(**{"made-up": ["planted", "survey"]})], ".cg-docs/config.json: made-up path added"),
    ([config(data={**KEPT, "Survey": "Confidential"})], None)])
def test_check_push_holds_a_push_to_the_config_of_the_remote_branch(env, later, finding):
    """A push is held to the remote branch's data rules too, and to the made-up paths both configs list; one that adds a
    made-up path or drops a data rule is named, also alone, and a rule kept, widened or respelled is no finding (#278)."""
    assert (run := pushed(env, None, None, ["planted"], *later))[0] == bool(finding) and (finding or "ok: 1 files") in run[1], run


def test_check_push_searches_what_a_commit_holds_as_text_whatever_its_parent_and_the_git_config(env):
    """A file a commit holds as text has its added lines searched, also when git reads its parent's version as binary or
    the git config drops the b/ of the names; one it holds as binary is not searched (#278, review findings 1 and 2), also
    after a carriage return, in a line or a name (#281)."""
    text, name = f"a\n50%\r{EMAIL}\n", "notes/n.md" if os.name == "nt" else "notes/n\r.md"  # none in a name on Windows
    pushed(env, name, text, ("planted",), (name, "a\n".encode("utf-16") + EMAIL.encode()), (name, text))
    git(env["project"], "config", "diff.noprefix", "true")
    code, out = env["cg"]("check-push", "--against", "base")
    finding = re.escape(name.replace("\r", "\\r") + ":2: email address")
    assert code == 1 and re.fullmatch(rf"({finding})\n\1 \(commit [0-9a-f]{{7}}\)\n", out), out


@pytest.mark.skipif(os.name == "nt", reason="Windows gives a symbolic link to an administrator only")
def test_check_push_holds_a_project_in_a_folder_whose_name_starts_with_a_space(env):
    """git gives the prefix with its space, here through a link from project/, and the data rules match (#281)."""
    (project := env["project"]).rename(project.parent / " project")
    project.symlink_to(project.parent / " project")
    assert pushed(env, RULED, "1\n", top=True) == (1, f" project/{RULED}: data rule\n")


def test_check_push_names_what_a_commit_or_a_merge_adds_itself_and_no_more(env):
    """A merge of the remote branch, as git pull makes, does not name again what that branch holds; what a merge adds
    itself is named, also against a parent that holds the file as binary, and what a commit with no parent adds (#278,
    D184; review findings 1, 10 and 11)."""
    project = env["project"]
    def elsewhere(name, data, *branch):  # one commit on base, or on a new branch with no parent
        git(project, "switch", "-q", *branch)
        (project / name).write_bytes(data)
        git(project, "add", name)
        git(project, "commit", "-q", "-m", "elsewhere")
        git(project, "switch", "-q", "work")  # by name: a branch with no parent leaves no way back in the reflog
    pushed(env, "src/a.py", "x = 1\n")
    git(project, "branch", "-m", "work")
    elsewhere("out.csv", b"1,2\n", "base")
    git(project, "merge", "-q", "--no-edit", "base")
    assert (run := env["cg"]("check-push", "--against", "base"))[0] == 0 and "ok: 1 files" in run[1], run
    elsewhere("README.md", b"\0", "base")
    elsewhere("root.csv", b"1,2\n", "--orphan", "root")
    git(project, "merge", "-q", "--no-commit", "base")
    (project / "README.md").write_bytes(f"start\n{EMAIL}\n".encode())
    git(project, "commit", "-qam", "a merge that adds an address")
    git(project, "merge", "-q", "--no-edit", "--allow-unrelated-histories", "root")
    code, out = env["cg"]("check-push", "--against", "base")
    assert code == 1 and sorted(re.sub(r" [0-9a-f]{7}\)$", ")", line) for line in out.splitlines()) == [
        "README.md:2: email address (commit)", "root.csv: data suffix (commit)"], out


def test_check_push_finds_nothing_in_a_clean_commit_or_an_approval_record_and_no_branch_to_compare_with(env):
    code, out = pushed(env, "src/a.py", "@functools.cache\ndef f():\n    return 1\n", ("planted",), ("figures/plot.png",
                       b"\0"), ("figures/plot.png", None))  # no address in a decorator, a deleted binary (#281)
    assert code == 0, out
    env["put"]("plan", front("plan", "draft") + PLAN_BODY)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    record = next((env["project"] / ".cg-docs" / "approvals").glob("*.json"))
    assert "@" in json.loads(record.read_text(encoding="utf-8"))["email"]  # the record holds an address by design
    git(env["project"], "add", "-A")
    git(env["project"], "commit", "-q", "-m", "the approval")
    assert (run := env["cg"]("check-push", "--against", "base"))[0] == 0, run
    code, out = env["cg"]("check-push")  # no upstream branch to compare with
    assert code == 2 and "--against" in out, out


@pytest.mark.parametrize("text, later, finding", [(json.dumps({"by": EMAIL, "note": TOKEN}), [], ["1: token"]), (
    f"{TOKEN}\n{EMAIL}\n", [(RECORD, json.dumps({"by": EMAIL}))], ["1: token", "2: email address"]),
    ("€" * 2700 + f"\0\n{TOKEN}\n", [], ["2: token"])], ids=["a JSON object", "plain text", "a NUL past byte 8,000"])
def test_check_push_reads_an_approval_record_from_the_commit_and_names_a_token_in_it(env, text, later, finding):
    """A file under .cg-docs/approvals/ that the commit holds as a JSON object is a record: its address is let through
    and a token named; one the commit holds as plain text is searched in full, whatever the working tree holds (#280),
    and as git reads text, by bytes (review finding 5)."""
    code, out = pushed(env, RECORD, text, ("planted",), *later)
    assert code == 1 and re.sub(r" \(commit [0-9a-f]{7}\)", "", out) == "".join(f"{RECORD}:{f}\n" for f in finding), out


def test_check_push_matches_the_names_of_a_project_in_a_subfolder_of_its_repository(env):
    """The data rules, the made-up paths and the approval records match a name from the project folder, and git and the
    output give it from the root, whatever diff.relative says; a data rule reaches outside the project (../data), while
    a made-up path or a record does not, nor into a twin folder in other capitals (#280; review findings 3, 6 and 7)."""
    root = env["project"].parent
    pushed(env, RULED, "1\n", ("planted",), (RECORD, json.dumps({"by": EMAIL})), ("planted/a.csv", "1,2\n"),
           ("../planted/b.csv", "1,2\n"), config(data={**RULES, "../data": "Confidential"}, **{"made-up": ["planted", "x"]}),
           ("../.cg-docs/approvals/y.json", json.dumps({"by": EMAIL})), ("../data/h.txt", "1\n"), top=True)
    git(root, "read-tree", "--prefix=PROJECT/", "HEAD:project")  # git alone holds both: macOS and Windows hold one
    git(root, "commit", "-q", "-m", "a twin of project/ in other capitals")
    git(root, "config", "diff.relative", "true")
    code, out = env["cg"]("check-push", "--against", "base")
    assert code == 1 and re.sub(r" \(commit [0-9a-f]{7}\)", "", out).splitlines() == [
        "project/.cg-docs/config.json: made-up path added", "PROJECT/planted/a.csv: data suffix",
        "PROJECT/planted/a.csv: data rule", "PROJECT/survey/households.txt: data rule",
        "PROJECT/.cg-docs/approvals/x.json:1: email address", "data/h.txt: data rule",
        ".cg-docs/approvals/y.json:1: email address", "planted/b.csv: data suffix",
        "project/survey/households.txt: data rule"], out


# ---------------------------------------------------------------- one list of what cannot be undone (R70, R71)

# What R70 asks of the list, by the words that must stand together in one of its items: D2 of #267's intent, its
# deleting written as overwriting too and its merge as a push into a shared branch that is not the working branch;
# the database or the store outside the project of Q19, with this project's own trackers let through; and a push
# that check-push fails on (R107, R112).
NEEDED = (("deleting", "overwriting", "no commit or copy holds"),
          ("merge", "push into main", "shared branch", "not the working branch"),
          ("tag", "release"),
          ("publishing", "package", "dataset", "report", "site", "announcement"),
          ("email", "message to people", "another project's tracker"),
          ("rewriting shared git history",),
          ("access", "credentials"),
          ("transfer", "rename", "repository"),
          ("reading a dataset", "data register"),
          ("changing a database or a store outside the project", "this project's own issues, labels, comments and "
                                                                   "ClickUp tasks"),
          ("check-push",))


def the_list():
    """The one list cg.py holds, each of NEEDED in one of its items, and none of its items twice in cg.py."""
    cg = load_cg()
    found = cg.CANNOT_BE_UNDONE
    assert isinstance(found, tuple) and all(isinstance(item, str) and item for item in found), found
    for words in NEEDED:
        assert any(all(w in item for w in words) for item in found), words
    texts = [node.value for node in ast.walk(ast.parse((CG / "scripts" / "cg.py").read_text(encoding="utf-8")))
             if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    assert all(sum(item in text for text in texts) == 1 for item in found), "an item of the list is written twice"
    return cg, found


def test_one_list_of_what_cannot_be_undone_in_tier_and_the_overwrite_rule_of_repro_reads_it(env):
    """C94 (R70): tier gives the one list as the meaning of the fact irreversible, in the reason a yes gives and in
    what it asks for when the fact is not declared; the rule of repro on writing over an output that no commit holds
    names the item of the list that overwriting is, and the function names the list."""
    cg, found = the_list()
    meaning = cg.FACTS["irreversible"]
    assert all(item in meaning for item in found), meaning
    env["config"]()
    code, out = env["cg"]("tier", *yes("irreversible"), "--touches", "a.py", "--reads", "none", "--json")
    assert code == 0 and json.loads(out)["reasons"] == [f"irreversible: {meaning}"], out
    no_fact = [arg for name in cg.FACTS if name != "irreversible" for arg in ("--fact", f"{name}=no")]
    code, out = env["cg"]("tier", *no_fact, "--touches", "a.py", "--reads", "none")
    assert code == 2 and f"declare --fact irreversible=yes or --fact irreversible=no; a yes means {meaning}" in out, out
    overwriting = [item for item in found if "overwriting" in item]
    assert len(overwriting) == 1 and "CANNOT_BE_UNDONE" in inspect.getsource(cg.cmd_repro)
    project = env["project"]
    (project / "run.py").write_text("open('out.csv', 'w').write('1')\n")
    (project / ".cg-docs" / "verification.md").write_text(PROFILE.format(run=f"{PY} run.py"), encoding="utf-8")
    report = begin(env)
    (project / "out.csv").write_bytes(b"typed\n")
    code, out = env["cg"]("repro", "--report", report)
    assert code == 1 and "refused: " in out and overwriting[0] in out and "cannot be undone" in out, out
    assert (project / "out.csv").read_text() == "typed\n"


def test_the_list_of_what_cannot_be_undone_in_quick_and_worker():
    """C95 (R71): quick.md and rule 3 of worker.md name each action of the list as cg.py writes it, a comment on
    another project's tracker included; neither calls a push to the working branch, or a comment on the project's own
    issues and tasks, an action that cannot be undone, as rule 3 did ("no push", "comment to anyone"); and rule 3
    still says that no kickoff lifts it."""
    _, found = the_list()
    quick = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    worker = (CG / "worker.md").read_text(encoding="utf-8")
    row = next(line for line in quick.splitlines() if line.startswith("| `irreversible` |"))
    rule = next(line for line in worker.splitlines() if line.startswith("3. "))
    for text in (row, rule):
        assert all(item in text for item in found), [item for item in found if item not in text]
        assert "another project's tracker" in text
        for old in ("no push", "push, merge", "a push to a shared branch", "comment to anyone", "message sent"):
            assert old not in text.lower(), old
    assert "a push to the working branch, and a comment on this project's own issues and tasks, are a no" in row
    assert "cannot be undone" in rule and "no kickoff lifts" in rule.lower()
    assert "can never override rules 2, 3 and 4" in worker


def test_p2_decides_before_confirms_after_and_glossary_terms_of_267():
    """C96 (R72), C97 (R73): P2's statement, the list of R70 and the replies of R74 in its checks, and its line in the
    index; the words of #267 in the guide's GLOSSARY.md."""
    cg, found = the_list()
    p2, index = ((CG / "principles" / n).read_text(encoding="utf-8") for n in ("P02-human-decides.md", "README.md"))
    checks, statement = p2[p2.index("## Deterministic checks"):], p2.split("\n# P2 ")[1].split("\n\n")[1]
    assert statement == "The human decides before and confirms after. In between, the agent works alone and asks " \
                        "only before what cannot be undone."
    assert "Making decisions is the human's" not in p2 and "nothing else" not in checks and "every other" not in checks
    assert not [r for r in ("`CANNOT_BE_UNDONE`", "; ".join(found), "a plain yes alone", '"confirm all"', "`A1 yes`",
                            "`A2 no`", "`D3: take the second option`", "`cg.py approve --reads`") if r not in checks]
    front = cg.read_frontmatter(p2)[0]
    assert f"| P2 | [{front['name']}](P02-human-decides.md) | {front['applies-when']} | `ownership` |" in index
    glossary = (CG / "GLOSSARY.md").read_text(encoding="utf-8")
    for term in ("Coordinator", "Worker agent", "Option agent", "Decisions list", "Final report"):
        assert glossary.partition(f"\n**{term}**:\n")[2].split("\n")[0].strip(), term


def test_review_decided_by_the_coordinator():
    """C108 (R84): the coordinator decides each finding, where the human decided at a hard stop before #267."""
    review, verifier, template = ((CG / n).read_text(encoding="utf-8") for n in (
        "playbooks/review.md", "verifier.md", "templates/review.md"))
    decides = review[review.index("## 4."):review.index("## 5.")]
    assert "hard stop" not in review and "The coordinator decides" in decides and "--decide" in review
    assert "fix each P0 and P1" in decides and "accept or drop each P2 and P3" in decides and "written reason" in decides
    assert "the human decides on each finding by its priority" not in verifier and "the coordinator" in verifier
    assert "empty until the human decides" not in template and "The coordinator's decision" in template
    texts = [(CG / n).read_text(encoding="utf-8") for n in ("playbooks/work.md", "principles/P02-human-decides.md",
                                                            "GLOSSARY.md", "scripts/cg.py")]  # #271: amend, dispute, ★★
    assert all("★★" in t and "dispute" in t for t in (review, *texts)) and "stays undecided" not in review
    assert all("amend: <the change to the plan, naming its slice or check" in t and "dispute: <why it is wrong, with a pointer" in t
               for t in (review, texts[-1])) and "/cg plan" in review.split("## 6.")[1] and "`F2 fix`" in texts[0]
    assert "\n**Amend**:\n" in texts[2] and "\n**Dispute**:\n" in texts[2] and "never with `all`" in review


def test_decision_record_of_267():
    """C121 (R97): the record names #267, its rule, each action of the list cg.py holds and the approaches set aside."""
    adr = (CG.parents[2] / "docs" / "adr" / "0014-work-and-review-without-stops.md").read_text(encoding="utf-8")
    assert "#267" in adr and "decides before and confirms after" in adr and "\n## Approaches set aside\n" in adr
    assert [item for item in the_list()[1] if item not in adr] == []


# S33: the work of one run (R81 to R83, R95, R96, R102, R112), and the guide and the worker to match (R85, R92)
def work_md():
    parts = re.split(r"\n## (\d)\. ", text := (CG / "playbooks" / "work.md").read_text(encoding="utf-8"))
    return text, {"0": parts[0], **dict(zip(parts[1::2], parts[2::2]))}


def test_work_runs_every_slice_blocked_slice_goes_on_work_stops_only_before_what_cannot_be_undone_how_to_undo():
    """C105, C119, C106, C120: one run, the blocked slice, the one stop, how to undo; #267 cases 4 and 6 (2026-12-08)."""
    text, part = work_md()
    assert "the plan is wrong" not in part["3"] and "proposed amendment" in part["3"] and "a choice to decide" in part["3"]
    assert ("A check that passes before the change is a proposed amendment too, and no slice waits for it: the slice "
            "goes on with the check as approved, and the final report names the gap") in part["5"].split("\n3. ")[0]
    commits = next(line for line in text.splitlines() if line.startswith("**Commits and pushes.**"))
    assert all(w in commits for w in ("commit the computer refuses", "is no stop", "uncommitted", "`## Decisions`"))
    assert "every slice of the approved plan in one run" in part["0"] and "one slice at a time" not in text
    assert [w for w in ("coordinator", "worker agent", "option agent", "verifier", "`worker.md`", "before the change",
                        "lead skill", "worked example", "`--verdict", "`FAIL`", "Never get a check") if w not in text] == []
    assert [w for w in ("two attempts", "option agents", "go on with the slices that do not need it", "all it can",
                        "the final report names it", "cannot be reached", "what blocked it", "`CANNOT_BE_UNDONE`",
                        "Ask first", "`irreversible=yes`", "leaves to the human by name", "plain yes", "`refused`",
                        "only after every slice that does not depend on it", "end your turn", "approval settings",
                        "`## Decisions`", "proposed amendment", "`guard`", "how to undo it", "a commit or a push to the "
                        "working branch, and an issue, a label or a comment on the project's own issues and tasks, "
                        "are no stop") if w not in part["5"]] == []
    assert [old for old in (*the_list()[1], "hard stop", "to fix the code, stop", "`/cg plan` writes", "let the human "
                            "decide", "comment to anyone", "a push or a merge", "A push is rule 1", "Commit only when")
            if old in text] == []
    assert "each action it took outside its files, with how to undo it" in (CG / "templates" / "work-report.md").read_text()


def test_ownership_before_the_final_report_is_the_sign_off_and_a_push_that_adds_data_stops():
    """C127, C107, C139; since #233 (D70) "before the final report" means before it is shown and asked: the final report
    is written with its predictions and its brief, the sign-off verifiers read it, each flag of ownership gets its row of
    the decisions list, the table of verdicts is pasted, and then it is shown, with one question; check-push before a push."""
    final = work_md()[1]["7"]
    assert lines_run(final) == ['verifiers "<the work report>" --stage sign-off', 'conformance "<the work report>" --table',
                                'approve "<the work report>" --reply "<the human\'s reply, word for word>"', 'close "<the work report>"']
    assert -1 < final.index("against each slice") < final.index("--stage sign-off") < final.index("`ownership`") < \
        final.index("--table") < final.index("Show the final report") < final.index("one question")
    assert "`ownership` verifier flags goes to the human: its row of the decisions list cites it" in final
    assert [w for w in ("blocked and why", "P0 or P1 still unfixed", "proposed amendments, each check that passed before "
                        "the change among them", "defend-it brief", "D1, D2", "A1, A2", "`route`", "`tier`",
                        "one question", "Replies to a final report", "questions")
            if w not in final] == ["questions"]  # one question, and no more
    for name in ("work.md", "quick.md"):
        text = (CG / "playbooks" / name).read_text(encoding="utf-8")
        push = text[text.index("Before each push"):].split("\n\n")[0]
        assert lines_run(push) == ['evidence --run \'"<python>" "<cg>" check-push --against "<the remote branch>"\' '
                                   '--report "<the work report>"'], name
        assert "`irreversible=yes`" in push and ("final report" if name == "work.md" else "the Reply") in push, name


def test_skill_md_stops_and_worker_choices_go_to_the_coordinator():
    """C116, C109: the guide's one stop and a worker's choices; rule 2 of worker.md with options and a recommendation."""
    guide, worker = ((CG / name).read_text(encoding="utf-8") for name in ("SKILL.md", "worker.md"))
    agents = next(line for line in guide.splitlines() if line.startswith("- **Other agents.**"))
    assert "a stop in the work comes only before an action that cannot be undone" in guide
    assert "back to you, the agent that started it (in `/cg work`, the coordinator)" in agents
    assert "back to the human through you" not in guide
    two = next(line for line in worker.splitlines() if line.startswith("2. "))
    assert "Decisions are the human's" not in worker and "coordinator" in two and "options" in two and "recommend" in two
