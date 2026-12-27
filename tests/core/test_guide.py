"""Checks on the text of the guide, its playbooks and the pointer block (task 1.3).

These hold rules that code can check: ADR 0001 (no file of the core pack names
python3; the pointer block is in AGENTS.md only), the issue's limits (a pointer
block of ten lines at most; every playbook opens with what the agent owns and
ends with a Reply contract), and that what cg.py points at exists. Each rule
is also shown to fail on the mistake it guards against.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
CG = HUB / "packs" / "core" / "cg"
BLOCK = (CG / "templates" / "pointer-block.md").read_text(encoding="utf-8")


def names_python3(text: str) -> bool:
    return re.search(r"python3", text) is not None


def playbook_problems(text: str):
    """What a playbook must hold: an ownership statement first, a Reply contract last."""
    problems = []
    body = text.split("\n---\n", 1)[-1]
    paragraphs = [p.strip() for p in body.split("\n\n")]
    paragraphs = [p for p in paragraphs if p and not p.startswith(("#", "<!--"))]
    if not paragraphs or not paragraphs[0].startswith("**You own"):
        problems.append("the first paragraph is not the ownership statement (**You own ...)")
    if not paragraphs or not paragraphs[-1].startswith("**Reply:**"):
        problems.append("the last paragraph is not the Reply contract (**Reply:** ...)")
    return problems


def test_no_file_of_the_core_pack_names_python3():
    for path in sorted(CG.rglob("*.md")) + sorted(CG.rglob("*.yaml")):
        assert not names_python3(path.read_text(encoding="utf-8")), path
    assert names_python3("Run `python3 cg.py status`.")


def test_every_playbook_states_ownership_and_ends_with_a_reply_contract():
    playbooks = sorted((CG / "playbooks").glob("*.md"))
    assert {p.stem for p in playbooks} >= {"setup", "quick"}
    for path in playbooks:
        assert playbook_problems(path.read_text(encoding="utf-8")) == [], path
    assert len(playbook_problems("# Plan\n\n1. Do the work.\n\nThanks.\n")) == 2


def test_pointer_block_is_ten_lines_at_most_between_its_markers():
    lines = BLOCK.splitlines()
    assert len(lines) <= 10
    assert lines[0].startswith("<!-- cg:start") and lines[-1] == "<!-- cg:end -->"
    assert "/cg" in BLOCK and "launcher.json" in BLOCK


def test_this_repository_holds_the_pointer_block_once_and_only_in_agents_md():
    assert (HUB / "AGENTS.md").read_text(encoding="utf-8").count(BLOCK.strip()) == 1
    assert (HUB / "CLAUDE.md").read_text(encoding="utf-8").strip() == "@AGENTS.md"
    assert not (HUB / ".github" / "copilot-instructions.md").exists()


def test_the_guide_is_user_invoked_and_reads_state_through_the_launcher():
    text = (CG / "SKILL.md").read_text(encoding="utf-8")
    assert "disable-model-invocation: true" in text.split("\n---\n", 1)[0]
    assert "launcher.json" in text and "status --guide --project" in text
    # The pointer block runs plain status, which names no playbook (#223).
    assert "status --project" in BLOCK and "--guide" not in BLOCK


def test_data_stays_closed_before_status_in_the_guide_and_every_track_alias():
    guide = (CG / "SKILL.md").read_text(encoding="utf-8").split("## 1. Read the state", 1)[1]
    before_status = guide.split('"<python>" "<cg>" status', 1)[0]
    aliases = [manifest.parent / "SKILL.md" for manifest in (HUB / "packs").glob("*/*/pack.json")
               if any(track.get("alias") for track in json.loads(manifest.read_text())["tracks"])]
    assert aliases
    entries = [before_status, *(path.read_text().split("launcher.json", 1)[0] for path in aliases)]
    for entry in entries:
        assert all(words in entry for words in (
            "Look at the contents of no data file, by any command", "first rows or column names", "`data` line of status",
            "coding agent", "public or made up", "A log or a notebook", "names, sizes and the code", "P12",
        ))


def named_commands(text: str):
    """The cg.py commands a text tells the agent to run, outside HTML comments,
    leaving out lines that say the command is not installed yet."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return {m.group(1) for line in text.splitlines() if "once installed" not in line
            for span in re.findall(r"`([^`]+)`", line)
            for m in re.finditer(r"(?:cg\.py|\"<cg>\")\s+([a-z][a-z-]*)", span)}


def test_what_the_agent_runs_names_only_cg_py_commands_that_exist():
    """Gate M1 (#223): P04 named `cg.py guard`, which arrives in task 2.4; an agent
    that ran it got exit 2 and could not complete quick work. The guide and the
    playbooks name only installed commands. Principles may name planned ones,
    because the guide says to run only what `cg.py --help` lists."""
    parser_help = subprocess.run([sys.executable, str(CG / "scripts" / "cg.py"), "--help"],
                                 capture_output=True, text=True).stdout
    existing = set(re.search(r"\{([a-z,-]+)\}", parser_help).group(1).split(","))
    for path in [CG / "SKILL.md", *sorted((CG / "playbooks").glob("*.md")), *sorted((CG / "templates").glob("*.md"))]:
        unknown = named_commands(path.read_text(encoding="utf-8")) - existing
        assert not unknown, f"{path.relative_to(HUB)} names cg.py {sorted(unknown)}"
    assert "--help" in (CG / "SKILL.md").read_text(encoding="utf-8")
    planned = set()
    for path in sorted((CG / "principles").glob("*.md")):
        planned |= named_commands(path.read_text(encoding="utf-8"))
    assert not planned - existing  # guard came in task 2.4 and repro in task 2.6: none is planned now
    assert named_commands("Run `cg.py guard` now.") == {"guard"}
    assert named_commands("- `cg.py guard`, once installed: no skipped checks.") == set()


def test_no_file_of_the_core_pack_holds_an_email_address():
    """The maintainer removed the organization contacts from P12 (#223)."""
    address = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
    for path in sorted(CG.rglob("*.md")):
        assert not address.search(path.read_text(encoding="utf-8")), path
    assert address.search("Use of AI: ai@example.org")


def run_cg(home: Path, project: Path, *args):
    environ = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    done = subprocess.run([sys.executable, str(home / ".agents" / "skills" / "cg" / "scripts" / "cg.py"),
                           *args, "--project", str(project)], capture_output=True, text=True, encoding="utf-8",
                          env=environ)
    return done.returncode, done.stdout + done.stderr


def test_status_names_a_playbook_that_exists_before_and_after_setup(tmp_path):
    home, project = tmp_path.resolve() / "home", tmp_path.resolve() / "project"
    shutil.copytree(CG, home / ".agents" / "skills" / "cg", ignore=shutil.ignore_patterns("__pycache__"))
    project.mkdir()
    code, out = run_cg(home, project, "status", "--json", "--guide")
    state = json.loads(out)
    assert code == 0 and state["phase"] == "setup" and Path(state["playbook"]).is_file()
    # What the setup playbook tells the agent to write must be a config that status accepts.
    example = re.search(r"```json\n(.*?)```", (CG / "playbooks" / "setup.md").read_text(encoding="utf-8"), re.S)
    config = json.loads(example.group(1))
    config.update(packs=["core"], **{"requires-core": state["core"]})
    (project / ".cg-docs").mkdir()
    (project / ".cg-docs" / "config.json").write_text(json.dumps(config), encoding="utf-8")
    code, out = run_cg(home, project, "status", "--json", "--guide")
    state = json.loads(out)
    assert code == 0 and state["phase"] == "ready" and state["stops"] == [], out
    assert Path(state["playbook"]).is_file() and state["settings"] == ["<pack>.<setting>=<value>"]


def test_quick_work_gets_a_work_report_with_room_for_evidence(tmp_path):
    home, project = tmp_path.resolve() / "home", tmp_path.resolve() / "project"
    shutil.copytree(CG, home / ".agents" / "skills" / "cg", ignore=shutil.ignore_patterns("__pycache__"))
    project.mkdir()
    code, out = run_cg(home, project, "new", "work-report", "Fix the axis label", "--date", "2026-11-24")
    assert code == 0, out
    text = (project / ".cg-docs" / "work-reports" / "2026-11-24-fix-the-axis-label.md").read_text(encoding="utf-8")
    assert "PLACEHOLDER" not in text and 'title: "Fix the axis label"' in text
    for heading in ("## Checks", "## Evidence", "## Self-review", "## Not checked"):
        assert heading in text


def test_setup_lists_the_files_it_will_write_from_a_dry_run():
    """Rerun of gate M1 (#223): Kilo listed four files and setup wrote five
    (.Rbuildignore in an R package). The list comes from cg.py, not memory."""
    text = (CG / "playbooks" / "setup.md").read_text(encoding="utf-8")
    proposal = text[text.index("## 2. Propose"):text.index("## 3. Confirm")]
    assert "--dry-run" in proposal


def test_quick_work_can_complete_without_a_doctor_command():
    """Rerun of gate M1 (#223): Codex kept a report open because the new project's
    verification profile had no Doctor command, which is "not found" in most new
    projects. Quick work must say that a missing step does not keep it open."""
    text = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    record = text[text.index("## 5. Record"):]
    assert "Doctor" in record and "does not keep the work open" in record


def test_the_pointer_block_gives_the_sentence_on_cg_word_for_word_before_any_tool_call():
    """Gate M1 (#223): Claude Code missed the sentence when the block only described it.
    #238 G15: it ran the status command first; 0 of 5 probes, 5 of 5 once before any tool call.
    #238 Q4 (review of 70c7c508): the order stands in one place, the sentence, then the status check, then the change.
    #298, D718: Copilot met "write the code now" with "which code?", no sentence and no look at the open work."""
    line = next(row for row in BLOCK.splitlines() if "would run this change" in row)
    assert '"`/cg` would run this change with checks and a record."' in line
    assert line.index("before any tool call or question") < line.index("would run this change")
    order = [line.index(words) for words in ("holds neither `/cg` nor `$cg`", "in this order", "say this sentence first",
             "would run this change", "then run the status check", "then make the change", "name the open work", "only `/cg` goes on with it", "and ask")]
    assert order == sorted(order), order
    assert line.count("would run this change") == 1 and "status" in BLOCK.split(line)[0]  # the check it points to is above
    # #298, D738: "Yes, but add one line" got the sentence; Kilo left the plan playbook, ran no verifier and asked no more.
    # Only an answer goes there: `/cr status` or another request, while a question waits, does not (review of a4327027).
    answers = line.index("When their message answers a question the guide asked in this conversation, with a correction as much as with")
    assert answers < line.index("go on with the playbook that asked, and do what it says about such a reply. Otherwise, when they ask") < order[0]


def test_quick_work_is_not_held_open_by_a_failure_that_was_there_before():
    """Rerun of gate M1 (#223): Codex kept a report open over an R CMD check
    warning on code it had not touched."""
    text = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    assert "before your change" in text[text.index("## 5. Record"):]


def test_quick_work_reads_the_lead_skill_of_each_expected_pack_before_writing_code():
    """Gate M1 (#223, decision 1): Claude Code loaded no r-* skill in 15 rerun
    sessions, Kilo in 3 of 6, from the descriptions alone."""
    text = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    change = text[text.index("## 3. Change"):text.index("## 4. Prove")]
    assert "lead skill" in change and "packs-expected" in change and "packs --json" in change


def test_quick_work_takes_its_tier_from_code_and_the_line_runs_as_written(tmp_path):
    """Gate M1 (#223): two agents skipped the hard stop on an estimate because they
    read the risk table differently. The table now only defines the facts; code
    computes the tier (task 2.1). The line in the playbook must hold every fact
    cg.py wants, and must run."""
    sys.path.insert(0, str(CG / "scripts"))
    import cg
    text = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    risk = text[text.index("## 2. Check the risk"):text.index("## 3. Change")]
    line = next(span for span in re.findall(r"`([^`\n]+)`", risk) if '"<cg>" tier ' in span)
    for name in cg.FACTS:
        assert f"| `{name}` |" in risk and f"--fact {name}=<yes or no>" in line, name
    assert "**`tier: elevated`.** This is a hard stop." in risk and "**`tier: low`.**" in risk
    assert not re.search(r"\bline \d", text), "the facts have names now, not line numbers"
    home, project = tmp_path.resolve() / "home", tmp_path.resolve() / "project"
    shutil.copytree(CG, home / ".agents" / "skills" / "cg", ignore=shutil.ignore_patterns("__pycache__"))
    project.mkdir()
    # Since task 2.4 the line names the work report, where code writes what it prints.
    assert run_cg(home, project, "new", "work-report", "Label", "--date", "2026-11-24")[0] == 0
    args = (line.split('"<cg>" ', 1)[1].replace("<yes or no>", "no").replace(' --project "<project root>"', "")
            .replace("<the work report>", ".cg-docs/work-reports/2026-11-24-label.md"))
    code, out = run_cg(home, project, *shlex.split(args))
    assert code == 0 and out.startswith("tier: elevated\nreasons: data: <data file> is not cleared"), out


def test_quick_work_has_code_check_its_record():
    text = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    record = text[text.index("## 5. Record"):]
    assert '"<cg>" validate "<the work report>"' in record and "FAIL" in record


def test_setup_says_a_data_rule_may_name_a_folder():
    """Gate M1 (#223), the maintainer's third decision: data rules by folder came with cg.py tier."""
    text = (CG / "playbooks" / "setup.md").read_text(encoding="utf-8")
    assert "folder" in text[text.index("**Data rules**"):text.index("## 3. Confirm")]
    assert '--data "<file or folder>=<level>"' in text[text.index("## 4. Write"):]


def test_quick_work_lets_the_human_decide_on_data_and_the_line_that_records_it_runs_as_written(tmp_path):
    """The maintainer's rule of 2026-11-25 (#224): the human answers for the data. The
    agent warns, the human may go on, and code records the decision before a file is opened."""
    text = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    risk = text[text.index("## 2. Check the risk"):text.index("## 3. Change")]
    assert "the company that runs the model" in risk and "before you open" in risk
    line = next(span for span in re.findall(r"`([^`\n]+)`", risk) if '"<cg>" approve --reads' in span)
    home, project = tmp_path.resolve() / "home", tmp_path.resolve() / "project"
    shutil.copytree(CG, home / ".agents" / "skills" / "cg", ignore=shutil.ignore_patterns("__pycache__"))
    project.mkdir()
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    subprocess.run(["git", "-C", str(project), "config", "user.name", "Test Human"], check=True)
    args = line.split('"<cg>" ', 1)[1].replace(' --project "<project root>"', "")
    assert "holds no plain yes" in run_cg(home, project, *shlex.split(args))[1]  # the placeholder is no reply
    code, out = run_cg(home, project, *shlex.split(args.replace("<the human's reply, word for word>", "Yes, read it.")))
    assert code == 0 and "recorded: <this coding agent> reads <file or folder>" in out, out


def test_p12_says_the_human_answers_for_the_data_and_its_check_line_is_what_tier_does():
    """The check line said the tier is raised for any dataset above Public. The code
    raises it only for a file this coding agent is not cleared for, with no decision recorded."""
    text = (CG / "principles" / "P12-governed-data.md").read_text(encoding="utf-8")
    checks = text[text.index("## Deterministic checks"):]
    assert "above Public or unclassified" not in checks and "not cleared" in checks and "decision" in checks
    assert "The human answers for the data" in text and "`cg.py approve --reads`" in text


def test_quick_work_says_what_a_decision_on_data_covers_and_what_refused_means():
    """Review of task 2.1 by Opus 5.5 (#224), findings 8 to 11, all in step 2 of quick work."""
    text = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    risk = text[text.index("## 2. Check the risk"):text.index("## 3. Change")]
    stop = risk[risk.index("**`tier: elevated`.**"):risk.index("**When the human answers a data question,**")]
    decision = risk[risk.index("**When the human decides that you read a file"):]
    # 8: P12 names three things to warn of, and the playbook gave two.
    assert "the company that runs the model" in stop and "organization's rules" in stop and "their name" in stop
    # 9: a yes to reading a file is not a yes to the contract.
    assert "not a yes to the contract" in decision
    # 10: the place recorded is the one the human named.
    assert "the human named" in decision and "nothing wider" in decision
    # 11: refused has three causes, and only one of them calls for asking again.
    refused = decision[decision.index("`refused`"):]
    assert "do not ask again" in refused and "plain yes" in refused and "user name" in refused


def test_p12_names_the_place_of_a_decision_and_its_check_line_is_as_wide_as_the_code():
    """Review of task 2.1 by Opus 5.5 (#224), findings 12 and 13."""
    text = (CG / "principles" / "P12-governed-data.md").read_text(encoding="utf-8")
    holds = next(line for line in text.splitlines() if "`cg.py approve --reads`" in line)
    assert "file or folder" in holds[holds.index("holds for"):]
    checks = text[text.index("## Deterministic checks"):]
    assert "less restricted" in checks and "folder" in checks
