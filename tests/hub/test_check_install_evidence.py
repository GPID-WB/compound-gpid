"""Tests for tools/admin/check_install_evidence.py (S16 of the 2.0 release plan, R60, C85).

Each test builds a made-up project in a temporary folder: a one-page start with two code blocks, a checklist that
names it in its first line, and records written by cg.py's own add_record, as `cg.py evidence --run` writes them.
No command here stands for the real page; the real checklist is only parsed, never run.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[2]
REPORT = ".cg-docs/work-reports/2026-12-23-made-up-install.md"


def load(name):
    spec = importlib.util.spec_from_file_location(name, HUB / "tools" / "admin" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cie = load("check_install_evidence")
cg = cie.cg

PAGE = """# A made-up start

```powershell
git --version
py -3 "$env:USERPROFILE\\hub\\install.py" --profile x --dry-run
```

Some text with `inline code` that is no command.

```powershell
git -C "$env:USERPROFILE\\hub" pull
```
"""
PREFIX = ('py -3 "$env:USERPROFILE\\clone\\packs\\core\\cg\\scripts\\cg.py" evidence '
          f'--report {REPORT} --project "$env:USERPROFILE\\clone" --run --% ')
OWN = ["cmd /c ver", "git add .cg-docs/evidence", 'git commit -m "docs: made-up records"', "git push origin v2"]


def checklist(steps=OWN, page="docs/v2/start.md"):
    lines = [f"# Made-up checklist of `{page}`", "", "## Steps", ""]
    for n, step in enumerate(steps, 1):
        lines += [f"{n}. A step.", "", "```powershell", PREFIX + subprocess.list2cmdline([step]), "```", ""]
    lines += ["Not a step:", "", "```powershell", "git push", "```"]
    return "\n".join(lines) + "\n"


def project(tmp_path, steps=OWN, page=PAGE):
    (tmp_path / "docs" / "v2").mkdir(parents=True)
    if page is not None:
        (tmp_path / "docs" / "v2" / "start.md").write_text(page, encoding="utf-8")
    (tmp_path / ".cg-docs").mkdir()
    (tmp_path / ".cg-docs" / "windows-install-checklist.md").write_text(checklist(steps), encoding="utf-8")
    return tmp_path


def record(root, command, exit_code=0):
    """One record as cg.py evidence --run writes it: its own add_record, with the fields that command writes."""
    report = {"name": Path(REPORT).name, "path": REPORT}
    cg.add_record(root, report, "ad-hoc", {"kind": "check", "check": "ad hoc", "label": "ad hoc",
                                           "command": command[:300], "command-digest": cg.sha_of(command),
                                           "exit": exit_code, "verdict": "verified" if exit_code == 0 else "not verified"})


def wanted():
    return OWN + [cie.wrap(c) for c in cie.page_commands(PAGE)]


def complete(root, skip=(), exits=None):
    for command in wanted():
        if command not in skip:
            record(root, command, (exits or {}).get(command, 0))
    return root


def run(root, *args):
    return cie.main(["--project", str(root), *args])


def test_page_commands_are_the_lines_of_every_code_block_in_order():
    assert cie.page_commands(PAGE) == ["git --version", 'py -3 "$env:USERPROFILE\\hub\\install.py" --profile x --dry-run',
                                       'git -C "$env:USERPROFILE\\hub" pull']


def test_a_complete_set_passes(tmp_path, capsys):
    assert run(complete(project(tmp_path))) == 0
    assert capsys.readouterr().out.startswith("ok: 4 steps and 3 page commands")


def test_a_missing_step_fails(tmp_path, capsys):
    assert run(complete(project(tmp_path), skip={"git push origin v2"})) == 1
    assert "no record: step 4: git push origin v2" in capsys.readouterr().out


def test_a_step_is_named_by_its_number_in_the_checklist(tmp_path, capsys):
    root = complete(project(tmp_path), skip={"git push origin v2"})
    text = checklist().replace("4. A step.", "4. Look; no command.\n\n5. A step.")
    (root / ".cg-docs" / "windows-install-checklist.md").write_text(text, encoding="utf-8")
    assert run(root) == 1
    assert "no record: step 5: git push origin v2" in capsys.readouterr().out


def test_a_non_zero_exit_fails(tmp_path, capsys):
    page = cie.wrap("git --version")
    assert run(complete(project(tmp_path), exits={page: 1})) == 1
    assert f"exit 1: page command 1: {page}" in capsys.readouterr().out


def test_the_newest_record_of_a_command_counts(tmp_path):
    root = complete(project(tmp_path), exits={"git add .cg-docs/evidence": 128})
    assert run(root) == 1
    record(root, "git add .cg-docs/evidence", 0)
    assert run(root) == 0


def test_a_missing_ver_fails(tmp_path, capsys):
    assert run(complete(project(tmp_path), skip={"cmd /c ver"})) == 1
    assert "no record: step 1: cmd /c ver" in capsys.readouterr().out


def test_a_first_step_other_than_ver_fails(tmp_path, capsys):
    root = project(tmp_path, steps=OWN[1:] + OWN[:1])
    assert run(complete(root)) == 1
    assert "the first step is not cmd /c ver" in capsys.readouterr().out


def test_a_missing_page_command_fails(tmp_path, capsys):
    page = cie.wrap('git -C "$env:USERPROFILE\\hub" pull')
    assert run(complete(project(tmp_path), skip={page})) == 1
    assert f"no record: page command 3: {page}" in capsys.readouterr().out


def test_a_page_with_no_code_block_fails(tmp_path, capsys):
    assert run(complete(project(tmp_path, page="# A page\n\nNo commands.\n"))) == 1
    assert "no command in a code block" in capsys.readouterr().out


@pytest.mark.parametrize("missing", ["checklist", "page"])
def test_a_missing_checklist_or_page_exits_2(tmp_path, missing):
    root = project(tmp_path, page=None if missing == "page" else PAGE)
    if missing == "checklist":
        (root / ".cg-docs" / "windows-install-checklist.md").unlink()
    assert run(root) == 2


def test_lines_print_what_the_maintainer_types_and_the_check_reads_it_back(tmp_path, capsys):
    root = project(tmp_path)
    assert run(root, "--lines") == 0
    printed = capsys.readouterr().out.splitlines()
    assert len(printed) == 3 and all(line.startswith(PREFIX) for line in printed)
    assert [cie.msvc_split(line[len(PREFIX):]) for line in printed] == [[w] for w in wanted()[4:]]


def test_a_record_cg_py_wrote_is_read(tmp_path, capsys):
    root = project(tmp_path)
    cg_py = [sys.executable, str(HUB / "packs" / "core" / "cg" / "scripts" / "cg.py")]
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "t"],
                   cwd=root, check=True)
    for args in (["new", "work-report", "made", "up", "install", "--date", "2026-12-23"],
                 ["tier", *[f"--fact={f}=no" for f in cg.FACTS], "--touches", ".cg-docs/evidence", "--reads", "none",
                  "--report", REPORT], ["evidence", "--run", "exit 3", "--report", REPORT]):
        subprocess.run([*cg_py, *args, "--project", str(root)], capture_output=True)
    root.joinpath(".cg-docs", "windows-install-checklist.md").write_text(checklist(["exit 3", *OWN]), encoding="utf-8")
    assert run(root) == 1
    assert "exit 3: step 1: exit 3" in capsys.readouterr().out


def test_the_real_checklist_names_the_page_and_starts_with_ver():
    text = (HUB / ".cg-docs" / "windows-install-checklist.md").read_text(encoding="utf-8")
    page, report, prefix, steps = cie.read_checklist(text)
    assert (HUB / page).is_file() and cie.page_commands((HUB / page).read_text(encoding="utf-8"))
    assert report.startswith(".cg-docs/work-reports/") and steps[0] == "cmd /c ver"
    assert prefix.endswith("--run --% ") and f"--report {report} " in prefix
