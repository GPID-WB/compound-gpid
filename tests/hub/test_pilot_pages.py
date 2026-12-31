"""The pilot's pages (#299): one exact version, and commands that install it as they are written."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
PILOT = HUB / ".cg-docs" / "pilot"
GUIDE = (PILOT / "participant-guide.md").read_text(encoding="utf-8")
ADDRESS = "https://github.com/GPID-WB/compound-gpid"
PASSED = ("Copilot", "Kilo", "Claude Code", "Codex")
LEFT_OUT = "Posit Assistant"  # until it passes (D644, D745): the guide asks its users to take another one


def install_lines(shell):
    """The lines of each block for that shell: on Windows also the one for a computer that does not know `py`."""
    return [line for block in re.findall(rf"```{shell}\n(.*?)\n```", GUIDE, re.S) for line in block.splitlines()]


def version():
    named = [re.findall(r"checkout --detach ([0-9a-f]{40})$", line) for shell in ("powershell", "bash")
             for line in install_lines(shell)]
    named = [sha for found in named for sha in found]
    assert len(named) == 2 and len(set(named)) == 1, named
    return named[0]


def git(*args, folder=HUB):
    return subprocess.run(["git", "-C", str(folder), *args], capture_output=True, check=True).stdout


def test_the_pilots_pages_name_one_version_and_the_same_assistants():
    sha = version()
    checklist = (PILOT / "README.md").read_text(encoding="utf-8")
    plan = (HUB / ".cg-docs" / "release" / "2.0.md").read_text(encoding="utf-8")
    pilot_row = next(line for line in plan.splitlines() if re.match(r"\| \[#243\]\(\S+\) · ", line))
    assert re.findall(r"pilot's version is `([0-9a-f]+)`", checklist) == [sha]
    assert re.findall(r"pilot's version is `([0-9a-f]+)`", pilot_row) == [sha[:8]]
    assert f"HEAD is now at {sha[:8]}`" in GUIDE  # what git answers, so that a person can compare
    invitation = (PILOT / "invitation.md").read_text(encoding="utf-8").split("\n---\n", 1)[1]  # the text that is sent
    assert f"the same version, `{sha[:8]}`" in invitation
    # The guide's table, its first lines and both versions of the message name the same assistants, and no other.
    table = GUIDE[GUIDE.index("## 1. "):GUIDE.index("## 2. ")]
    named = set(re.findall(r"^\| (?:GitHub )?(\w[\w ]*?)(?: in [\w ]+)? \| (?!Choose)", table, re.M))
    lists = [{name.replace("GitHub ", "") for name in re.split(", | or ", found)} for text in
             (GUIDE, *invitation.split("**For the developer**")) for found in re.findall(r"assistant[^()|]*\(([^()/]*)\)", text)]
    assert lists == [named] * 3 and named == set(PASSED), (named, lists)
    assert LEFT_OUT not in invitation and f"with {LEFT_OUT},** please use one of the assistants above" in table
    assert all(name in checklist and name in pilot_row for name in (*PASSED, LEFT_OUT))
    front = re.search(r'class="platform-strip">(.*?)</div>', (HUB / "docs" / "index.html").read_text(encoding="utf-8")).group(1)
    names, windows = re.search(r"<p>(.*?), on macOS\. On Windows, (.*?)\.", front).groups()  # the website's front page
    assert {name.replace("GitHub ", "") for name in re.split(", | and ", names)} == set(PASSED), names
    assert windows == "the install and short tests from the command line"
    assert "still shows version 1, whose commands are different. Do not follow it for this test." in GUIDE


def assistant_model_and_time(text):
    rows = [line.strip("|").split("|") for line in text.splitlines() if line.startswith("|")]
    return [(assistant.strip(), model.strip(), minutes.strip()) for assistant, model, _, minutes in rows[2:]]


def test_assistant_page_matches_the_pilot_table():
    public = (HUB / "docs" / "choose-assistant.md").read_text(encoding="utf-8")
    pilot_section = GUIDE[GUIDE.index("## 1. "):GUIDE.index("## 2. ")]
    assert assistant_model_and_time(public) == assistant_model_and_time(pilot_section)


def test_the_pages_commands_as_written_install_that_version(tmp_path_factory):
    """Each line runs as a person pastes it, in an empty home folder. Only the address leads to a copy of this clone,
    whose `v2` is the newest commit, so a page that forgets to choose the version installs the wrong one.
    The folder's name is short: Windows allows 260 characters, and a file of this repository takes up to 136."""
    base = tmp_path_factory.mktemp("w")
    copy, home = base / "copy.git", base / "home 1"
    home.mkdir()
    subprocess.run(["git", "clone", "-q", "--bare", str(HUB), str(copy)], check=True)
    git("--git-dir", str(copy), "update-ref", "refs/heads/v2", "HEAD")  # named, or a strict safe.bareRepository refuses it
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), GIT_CONFIG_COUNT="1",
               GIT_CONFIG_KEY_0=f"url.{copy.as_posix()}.insteadOf", GIT_CONFIG_VALUE_0=ADDRESS)
    windows = sys.platform == "win32"
    shell = ["powershell", "-NoProfile", "-Command"] if windows else ["bash", "-c"]
    for line in install_lines("powershell" if windows else "bash"):
        if (home / ".cg" / "installed.json").exists():  # the line in place of the one before: a person types one of them
            subprocess.run([sys.executable, str(home / "compound-gpid" / "install.py"), "--uninstall"], env=env, check=True)
        done = subprocess.run([*shell, line], env=env, cwd=home, capture_output=True, text=True)
        assert done.returncode == 0, f"{line}\n{done.stdout}{done.stderr}"
    sha = version()
    assert git("rev-parse", "HEAD", folder=home / "compound-gpid").decode().strip() == sha
    packs = json.loads((home / ".cg" / "installed.json").read_text(encoding="utf-8"))["packs"]
    assert set(packs) == {"core", "research", "lang-stata", "lang-r", "lang-python"}
    for skill, path in (("cg", "packs/core/cg/SKILL.md"), ("cr", "packs/research/cr/SKILL.md")):
        installed = (home / ".agents" / "skills" / skill / "SKILL.md").read_bytes()
        assert installed.replace(b"\r\n", b"\n") == git("show", f"{sha}:{path}")
    # The same for the lines that bring a new version during the pilot (review of #299).
    update = re.search(rf"```{'powershell' if windows else 'bash'}\n(git .*? fetch\n.*?)\n```",
                       (PILOT / "README.md").read_text(encoding="utf-8"), re.S).group(1)
    for line in update.replace("<commit>", sha).splitlines():
        done = subprocess.run([*shell, line], env=env, cwd=home, capture_output=True, text=True)
        assert done.returncode == 0, f"{line}\n{done.stdout}{done.stderr}"
    # The copy gets git and a name, or the first yes is refused; and it loses its link to a shared repository, or the
    # guide's push would send the records there (two reviews of #299). The link of the original stays.
    lines = re.search(r"\n```\n(cd .*?)\n```", GUIDE, re.S).group(1)
    for linked in (False, True):
        study = home / f"copy of a study {linked}"
        study.mkdir()
        if linked:
            git("init", "-q", folder=study)
            git("remote", "add", "origin", str(copy), folder=study)
        script = ("\n" if not windows else "; ").join(lines.replace("<the path of your copy>", str(study)).splitlines())
        done = subprocess.run([*shell, script + "\n"], env=env, cwd=home, capture_output=True, text=True)
        assert done.returncode == 0 and git("config", "user.name", folder=study).strip() == b"<your name>", done
        assert not git("remote", folder=study) and ("No such remote" in done.stderr) is not linked, done
