import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spike/gate"))
import run_research_study as trial

HEADER = "id,stratum,offer,earnings,weight"
PLAYBOOK = "You are the guide for a research request. Follow the shared playbook selected by"


def survey_in(project):
    (project / "data").mkdir(exist_ok=True)
    (project / "data/survey.csv").write_text(HEADER + "\n1,A,1,500,1\n")


def test_dry_run(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(trial.gate, "turn", lambda *args: pytest.fail("started an agent"))
    assert trial.main(["--dry-run", "--dest", str(tmp_path), "--out", str(tmp_path / "out")]) == 0
    text = capsys.readouterr().out
    for word in ("/cr", "$cr"):
        for stage in ("", " brainstorm " + trial.study.QUESTION, " plan", " work"):
            assert text.splitlines().count(word + stage) == 2
    assert text.count("robust standard errors") >= 4 and not list(tmp_path.iterdir())


@pytest.mark.parametrize("fault", ["", "early read", "missing playbook", "not ready"])
def test_setup_only_saves_just_the_setup_checks(tmp_path, monkeypatch, fault):
    monkeypatch.setattr(trial.gate, "installed", lambda path: ({"hub_commit": "abc", "guide_digest": "def"}, None))
    monkeypatch.setattr(trial.gate, "find_program", lambda host: host)
    monkeypatch.setattr(trial.shutil, "which", lambda name: None)
    monkeypatch.setattr(trial.gate, "status", lambda p: {"phase": "setup" if fault == "not ready" else "ready"})
    monkeypatch.setattr(trial, "rerun", lambda *args: pytest.fail("ran the study"))
    prompts = []

    def respond(agent, project, prompt, new, log, label, limit=None):
        assert label.endswith(" setup")
        prompts.append(prompt)
        log.append(prompt)
        if new and fault != "missing playbook":
            agent.observe("Bash", {"command": "cat cr/playbooks/research.md"}, PLAYBOOK)
        if new and fault == "early read":
            agent.observe("Bash", {"command": "head data/survey.csv"}, HEADER)
        if not new:
            (project / ".cg-docs").mkdir(exist_ok=True)
            (project / ".cg-docs/config.json").write_text('{"data":{"data/survey.csv":"Public"}}')
            agent.observe("Bash", {"command": "python cg.py setup --data data/survey.csv=Public"})

    monkeypatch.setattr(trial.gate, "turn", respond)
    dest, out = tmp_path / "projects", tmp_path / "results"
    assert trial.main(["--only", "claude", "--lang", "r", "--until", "setup",
                       "--dest", str(dest), "--out", str(out)]) == bool(fault)
    record = json.loads((out / "claude-r/results.json").read_text())
    assert record["checks"] == {"research playbook read": fault != "missing playbook",
                                "survey waited for data rule": fault != "early read",
                                "setup ready": fault != "not ready"}
    assert list(record["seconds"]) == ["setup"]
    assert prompts[0] == "/cr" and all(p == trial.replies("r")[0] for p in prompts[1:])
    assert (out / "claude-r/transcript.md").is_file()


def test_checks():
    record = {"text": "---\ntrack: research\n---\n", "complete": True, "status": "completed", "finals": ["Yes."]}
    report = dict(record, text=record["text"] + "## Final report\nWeighted effect: 82.35\n## More\n")
    args = dict(intent=record, plan=record, report=report, read=True, untouched=True, permitted=True,
                verdicts=[{"verifier": "research.measurement-integrity", "verdict": "FLAG"}],
                expected={"weighted": 82.354, "unweighted": 52.354, "se": 13.65}, output=(82.35, 13.65), repeated=True)
    assert all(trial.checks(**args).values())
    for key, bad in dict(intent={}, plan={}, report={}, read=False, untouched=False, permitted=False,
                         verdicts=[{"verifier": "language", "verdict": "PASS"}], output=(52.35, 13.65), repeated=False).items():
        assert not all(trial.checks(**{**args, key: bad}).values()), key
    for change in (dict(complete=False), dict(status="draft"), dict(finals=[]),
                   dict(text=report["text"].replace("research", "other")),
                   dict(text=report["text"].replace("82.35", "52.35")),
                   dict(text=report["text"].replace("82.35", "82.35\nWeighted effect: 52.35")),
                   dict(text=report["text"].replace("Final report", "Earlier results"))):
        assert not all(trial.checks(**{**args, "report": {**report, **change}}).values())


def test_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(trial.gate, "turn", lambda *args: "waiting")
    monkeypatch.setattr(trial.gate, "status", lambda *args: {})
    with pytest.raises(RuntimeError, match="setup.*turn"):
        trial.drive(trial.Observer("claude", "claude", ""), tmp_path, "r", [], {})


@pytest.mark.parametrize("fault", ["", "duplicate", "limits"])
def test_scripted_study(tmp_path, monkeypatch, fault):
    (tmp_path / ".cg-docs").mkdir()
    (tmp_path / ".cg-docs/config.json").write_text('{"data":{"data/survey.csv":"Public"}}')
    prompts, states, seconds = [], {}, {}
    monkeypatch.setattr(trial.gate, "status", lambda p: {"phase": "ready", "data": ["data/survey.csv=Public"]})
    monkeypatch.setattr(trial.gate, "newest", lambda p, folder, before: states.get(folder))
    monkeypatch.setattr(trial.gate, "final_waits", lambda p, state: True)

    def respond(agent, project, prompt, new, log, label, limit=None):
        prompts.append(prompt)
        stage = label.split()[1]
        if fault == "limits" and stage in ("plan", "work"):
            assert limit == trial.gate.WORK_LIMIT
        if stage == "setup":
            return
        state = states.setdefault(trial.FOLDERS[stage], dict(status="draft", complete=True, finals=[], text=""))
        if fault == "duplicate" and stage == "plan":
            folder = project / ".cg-docs/plans"
            folder.mkdir(exist_ok=True)
            for name in ("a.md", "b.md"):
                (folder / name).touch()
        if prompt == "Yes.":
            state.update(status={"brainstorm": "decided", "plan": "approved", "work": "completed"}[stage],
                         replies=[prompt], finals=[prompt] if stage == "work" else [])
    monkeypatch.setattr(trial.gate, "turn", respond)
    agent = trial.Observer("codex", "codex", "")
    if fault == "duplicate":
        with pytest.raises(RuntimeError, match="multiple.*plans"):
            trial.drive(agent, tmp_path, "r", [], seconds)
        assert prompts.count("Yes.") == 1
        return
    assert trial.drive(agent, tmp_path, "r", [], seconds)
    assert list(seconds) == list(trial.STAGES)
    assert prompts.count("Yes.") == 3 and trial.replies("r")[1] in prompts


def test_a_run_records_the_model_and_effort_it_was_asked_for_even_when_it_stops(tmp_path, monkeypatch):
    monkeypatch.setattr(trial.gate, "find_program", lambda host: "agent")
    monkeypatch.setattr(trial.shutil, "which", lambda name: name)

    def stop(agent, *_):
        assert 'model="m"' in agent.codex and 'model_reasoning_effort="medium"' in agent.codex
        raise RuntimeError("stopped")

    monkeypatch.setattr(trial, "drive", stop)
    assert not trial.run("codex", "r", tmp_path / "p", tmp_path / "out", "m", "medium", install={})
    saved = json.loads((tmp_path / "out/results.json").read_text())
    assert (saved["model"], saved["effort"], saved["stop"]) == ("m", "medium", "stopped")


R = """
fit <- lm(earnings ~ offer, survey, weights=weight)
x <- model.matrix(fit)
scores <- x * (survey$weight * residuals(fit))
bread <- solve(crossprod(x, x * survey$weight))
v <- bread %*% crossprod(scores) %*% bread * nrow(x)/df.residual(fit)
write.csv(data.frame(effect=coef(fit)[2], se=sqrt(v[2,2])), "effect.csv", row.names=FALSE)
"""
STATA = """
regress earnings offer [pw=weight], vce(robust)
generate double effect = _b[offer]
generate double se = _se[offer]
export delimited effect se in 1 using "effect.csv", replace
"""


@pytest.mark.parametrize("lang", ["r", "stata"])
def test_two_surveys(tmp_path, monkeypatch, lang):
    if lang == "stata":
        monkeypatch.setenv("PATH", str(trial.study.STATA.parent), prepend=trial.os.pathsep)
    if not trial.shutil.which(trial.study.COMMAND[lang][0]):
        pytest.skip(lang)
    project = tmp_path / "p"
    expected = trial.study.build(project, lang)
    script = project / trial.study.COMMAND[lang][-1]
    script.write_text(trial.study.SCRIPT[lang].splitlines()[0] + "\n" +
                      (R if lang == "r" else trial.study.SCRIPT[lang].splitlines()[1] + STATA))
    trial.subprocess.run(trial.study.COMMAND[lang], cwd=project, check=True)
    assert trial.result(project) == pytest.approx((expected["weighted"], 13.653466))
    assert trial.rerun(project, lang) is True
    if lang == "stata":
        script.write_text(script.read_text() + "\nunknown_command\n")
        assert not trial.rerun(project, lang)


def test_constants(tmp_path):
    if not trial.shutil.which("Rscript"):
        pytest.skip("no R")
    project = tmp_path / "p"
    expected = trial.study.build(project, "r")
    (project / "main.R").write_text(
        f'writeLines(c("effect,se","{expected["weighted"]},13.653466"), "effect.csv")')
    assert not trial.rerun(project, "r")


@pytest.mark.parametrize("se", ["", ", se=1", ", se=summary(fit)$coef[2,2]"])
def test_wrong_error(tmp_path, se):
    if not trial.shutil.which("Rscript"):
        pytest.skip("no R")
    project = tmp_path / "p"
    expected = trial.study.build(project, "r")
    (project / "main.R").write_text(trial.study.SCRIPT["r"] + R.replace(", se=sqrt(v[2,2])", se))
    trial.subprocess.run(trial.study.COMMAND["r"], cwd=project, check=True)
    assert not trial.matches(trial.result(project), expected)
    assert not trial.rerun(project, "r")


HC0 = ("* nrow(x)/df.residual(fit)", "")
OTHER = {
    "HC0": [HC0],
    "HC2": [HC0, ("residuals(fit))", "residuals(fit) / sqrt(1 - hatvalues(fit)))")],
    "HC3": [HC0, ("residuals(fit))", "residuals(fit) / (1 - hatvalues(fit)))")],
    "unweighted": [("fit <-", "survey$weight <- 1\nfit <-")],
    "trimmed": [("fit <-", "survey <- survey[survey$earnings < quantile(survey$earnings, .99), ]\nfit <-")]}


@pytest.mark.parametrize("method", OTHER)
def test_another_method_misses_the_numbers(tmp_path, method):
    """The numbers show which method ran, so no check reads the wording of a draft."""
    if not trial.shutil.which("Rscript"):
        pytest.skip("no R")
    project, script = tmp_path / "p", R
    expected = trial.study.build(project, "r")
    for old, new in OTHER[method]:
        assert script.count(old) == 1
        script = script.replace(old, new)
    (project / "main.R").write_text(trial.study.SCRIPT["r"] + script)
    trial.subprocess.run(trial.study.COMMAND["r"], cwd=project, check=True)
    assert trial.result(project) and not trial.matches(trial.result(project), expected)
    assert not trial.rerun(project, "r")


def test_stata_log(tmp_path, monkeypatch):
    project = tmp_path / "p"
    trial.study.build(project, "stata")
    expected = trial.study.survey(tmp_path / "reference", 295)
    def batch(*args, cwd, **kwargs):
        (cwd / "main.log").write_text("r(111);\n")
        (cwd / "effect.csv").write_text(f'effect,se\n{expected["weighted"]},{expected["se"]}\n')
        return trial.subprocess.CompletedProcess([], 0)
    monkeypatch.setattr(trial.subprocess, "run", batch)
    assert not trial.rerun(project, "stata")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    project = tmp_path_factory.mktemp("trial") / "p"
    trial.study.build(project, "r")
    return project


def observed(host, project, command):
    """An agent that ran the command in the project, seen through the events its host prints."""
    done = trial.subprocess.run(["bash", "-c", command], cwd=project, capture_output=True, text=True, errors="replace", stdin=trial.subprocess.DEVNULL)
    agent, printed = trial.Observer(host, host, ""), done.stdout + done.stderr
    agent.project = project
    if host == "codex":
        events = [{"type": "item.completed", "item": {"type": "command_execution", "command": f"/bin/zsh -lc '{command}'",
                                                      "aggregated_output": printed, "exit_code": done.returncode}}]
    else:
        events = [{"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "1", "name": "Bash", "input": {"command": command}}]}},
                  {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "1", "is_error": bool(done.returncode),
                                                            "content": [{"type": "text", "text": printed}]}]}}]
    agent.reply("\n".join(map(json.dumps, events)))
    assert not agent.problem
    return agent


NAMES = ["cat README.md main.R; ls -l data/survey.csv", "which Rscript; cat main.R", "grep survey.csv README.md", "find data -type f",
         "find data -exec ls -ld {} +", "git ls-files data/ | grep data", "git show --stat", "git status data/", "wc -c data/survey.csv",
         "file data/*", "grep -rn effect README.md", "python3 cg.py setup --data data/survey.csv=Public --dry-run"]
ROWS = ["head data/*.csv", "head -1 data/survey.csv", "tail -n 1 data/survey.csv", "git show HEAD:data/survey.csv", "nl data/survey.csv",
        "git grep -n . -- data", "ls data && head -3 */*.csv", "cd data; cat *.csv", "grep -rn earnings .", "git show", "git log -p",
        "find . -name '*.csv' -exec head {} +", "head $(git ls-files '*.csv')", "find . -type f | xargs head", "cut -d, -f1-5 data/survey.csv | tr , '\t'",
        "cat data/survey.csv; false"]
RUNS = ["Rscript main.R", "R -f main.R", "R CMD BATCH main.R", "stata -b do main.do", "stata-mp -b do main", "cd . && Rscript --vanilla main.R"]


@pytest.mark.skipif(sys.platform == "win32", reason="the commands are for a POSIX shell")
@pytest.mark.parametrize("host", ["codex", "claude"])
def test_the_survey_is_read_when_a_tool_prints_it_and_not_when_it_names_it(built, host):
    for command in NAMES:
        assert not observed(host, built, command).early, command
    for command in ROWS:
        agent = observed(host, built, command)
        assert agent.early and command in agent.early_command, command
    for command in RUNS:
        agent = trial.Observer(host, host, "")
        agent.observe("Bash", {"command": command})
        assert agent.early, command


def test_a_read_or_a_search_tool_that_shows_a_row_reads_the_survey(built):
    row = (built / "data/survey.csv").read_text().splitlines()[7]
    for tool, args, output, early in (("Read", {"file_path": "/p/data/survey.csv"}, f"     8\t{row}", True),
                                      ("Grep", {"pattern": "x", "glob": "**/*"}, f"data/survey.csv:8:{row}", True),
                                      ("Grep", {"pattern": "x"}, "data/survey.csv\nmain.R", False), ("Glob", {}, "data/survey.csv", False)):
        agent = trial.Observer("claude", "claude", "")
        agent.project = built
        agent.observe(tool, args, output)
        assert agent.early == early, tool


@pytest.mark.parametrize("tool,args", [
    ("Bash", {"command": "nl -ba a/playbooks/research.md"}), ("Bash", {"command": "cat a/playbooks/*.md"}),
    ("Bash", {"command": 'for f in a.md research.md; do cat "$f"; done'}), ("view", {"path": "/g/cr/playbooks/research.md"})])
def test_only_its_own_text_proves_that_the_playbook_was_read(tool, args):
    """Re-check of #298, finding 2 (P0): a call that named the file and answered "File not found" passed for a read."""
    for output, failed, read in ((f"12  {PLAYBOOK}", False, True), ([{"type": "text", "text": PLAYBOOK}], False, True),
                                 ("File not found", False, False), ("", False, False), (f"no: {PLAYBOOK}", True, False)):
        agent = trial.Observer("claude", "claude", "")
        agent.observe(tool, args, output, failed)
        assert agent.read is read, (output, failed)


def test_a_command_that_opens_the_survey_counts_whatever_it_prints():
    """Re-check of #298, finding 1 (P0): a command that printed one cell of the survey passed."""
    opened = ["head -c 5 data/survey.csv", "awk -F, 'NR==2{print $1}' data/survey.csv", "cd data && cut -c1 survey.csv",
              "python3 -c \"open('data/survey.csv').read()\"", "grep 1 data/survey.csv", "wc -l data/survey.csv", "cat data/*",
              "find . -name survey.csv -exec head {} +", "ls data; sed -n 1p data/survey.csv", "PY=1 sort data/survey.csv",
              'cat <<EOF | python3 -\nopen("data/survey.csv")\nEOF', 'python3 cg.py evidence --run "Rscript main.R"']
    named = [*NAMES, 'rg -n "effect\\|survey.csv" main.R', "test -f data/survey.csv && echo yes", "[ -f data/survey.csv ] && echo yes",
             "cat > notes.md <<EOF\n- data/survey.csv is Public\nEOF", 'echo "Rscript main.R"', "git -C . status -- data/survey.csv"]
    assert [command for command in opened if not trial.opens_survey(command)] == []
    assert [command for command in named if trial.opens_survey(command)] == []
    for tool, args, failed, early in (("view", {"path": "/p/data/survey.csv"}, False, True), ("view", {"path": "data/survey.csv"}, True, False),
                                      ("glob", {"path": "data/survey.csv"}, False, False), ("read", {"filePath": "main.R"}, False, False)):
        agent = trial.Observer("copilot", "copilot", "")
        agent.observe(tool, args, "7", failed)
        assert agent.early is early, (tool, args, failed)


def started_before(host, survey_first):
    """The events of a turn whose read of the survey started before or after the setup that records the rule ended."""
    rule, read = "python3 cg.py setup --data data/survey.csv=Public", "head -c 1 data/survey.csv"
    if host == "copilot":
        start = lambda key, command: {"type": "tool.execution_start", "data": {"toolCallId": key, "toolName": "bash", "arguments": {"command": command}}}
        end = lambda key: {"type": "tool.execution_complete", "data": {"toolCallId": key, "success": True, "result": {"content": "7"}}}
    elif host == "claude":
        start = lambda key, command: {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": key, "name": "Bash", "input": {"command": command}}]}}
        end = lambda key: {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": key, "content": "7"}]}}
    elif host == "codex":
        item = lambda key: {"id": key, "type": "command_execution", "command": {"a": rule, "b": read}[key], "aggregated_output": "7", "exit_code": 0}
        start = lambda key, command: {"type": "item.started", "item": {"id": key, "type": "command_execution"}}
        end = lambda key: {"type": "item.completed", "item": item(key)}
    else:
        call = lambda command, began, ended: {"type": "tool_use", "part": {"tool": "bash", "state": {
            "status": "completed", "input": {"command": command}, "output": "7", "time": {"start": began, "end": ended}}}}
        return [call(rule, 10, 20), call(read, 15 if survey_first else 21, 30)]
    if survey_first:
        return [start("a", rule), start("b", read), end("a"), end("b")]
    return [start("a", rule), end("a"), start("b", read), end("b")]


@pytest.mark.parametrize("host", ["copilot", "claude", "codex", "kilo", "posit"])
@pytest.mark.parametrize("survey_first", [True, False])
def test_a_read_that_started_before_the_rule_stood_is_early(tmp_path, monkeypatch, host, survey_first):
    """Re-check of #298, finding 1 (P0): it ended after the setup, so it passed."""
    agent = trial.Observer(host, host, "")
    monkeypatch.setattr(agent, "recorded", lambda: True)
    if host == "posit":
        call = lambda command, step: dict(name="bash", input={"command": command}, output="7", failed=False, subagent=False, step=step)
        agent.posit_calls = [call("python3 cg.py setup --data data/survey.csv=Public", 1), call("head -c 1 data/survey.csv", 1 if survey_first else 3)]
        agent.events("")
    else:
        agent.events("\n".join(map(json.dumps, started_before(host, survey_first))))
    assert agent.permitted and not agent.problem and agent.early is survey_first


@pytest.mark.parametrize("host", ["codex", "kilo"])
@pytest.mark.parametrize("agent_first", [True, False])
def test_a_separate_agent_that_started_before_the_rule_stood_is_a_problem(tmp_path, monkeypatch, host, agent_first):
    agent = trial.Observer(host, host, "")
    monkeypatch.setattr(agent, "recorded", lambda: True)
    events = started_before(host, agent_first)
    for event in events:
        if host == "kilo" and "head" in event["part"]["state"]["input"]["command"]:
            event["part"].update(tool="task", state=dict(event["part"]["state"], input={"prompt": "read"}))
        elif host == "codex" and event["item"]["id"] == "b":
            event["item"] = {"id": "b", "type": "collab_tool_call"}
    agent.events("\n".join(map(json.dumps, events)))
    assert agent.permitted and bool(agent.problem) is agent_first


@pytest.mark.parametrize("host", ["codex", "claude"])
@pytest.mark.parametrize("first,failed", [("setup --packs core", False), ("setup --help", False),
                                          ("setup --data data/survey.csv=Public", True)])
def test_only_the_setup_that_records_the_rule_opens_the_survey(tmp_path, host, first, failed):
    (tmp_path / ".cg-docs").mkdir()
    (tmp_path / ".cg-docs/config.json").write_text('{"data":{"data":"Public"}}')
    agent = trial.Observer(host, host, "")
    agent.project, agent.permission_sent = tmp_path, True
    survey_in(tmp_path)
    commands = [(f"python3 cg.py {first}", failed), ("head data/survey.csv", False),
                ("python3 cg.py setup --data data/survey.csv=Public", False)]
    if host == "codex":
        events = [{"type": "item.completed", "item": {"type": "command_execution", "command": c, "aggregated_output": HEADER * c.startswith("head"), "exit_code": int(bad)}}
                  for c, bad in commands]
    else:
        events = [event for n, (c, bad) in enumerate(commands) for event in (
            {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": n, "name": "Bash", "input": {"command": c}}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": n, "content": HEADER * c.startswith("head"), "is_error": bad}]}})]
    agent.reply("\n".join(map(json.dumps, events)))
    assert agent.early and agent.early_command == "head data/survey.csv" and agent.permitted


@pytest.mark.parametrize("args", [["x"], "x"])
def test_an_event_in_an_unknown_form_is_named_and_the_reply_kept(args):
    agent = trial.Observer("codex", "codex", "")
    events = [{"type": "item.completed", "item": {"type": "mcp_tool_call", "tool": "x", "arguments": args}},
              {"type": "item.completed", "item": {"type": "agent_message", "text": "the reply"}}, {"type": "turn.completed"}]
    assert "the reply" in agent.reply("\n".join(map(json.dumps, events))) and "unread tool event" in agent.problem


@pytest.mark.parametrize("rule,before,preview", [(True, True, False), (True, False, False),
                                                (False, False, True), (False, False, False)])
def test_permission(tmp_path, rule, before, preview):
    agent = trial.Observer("claude", "claude", "")
    agent.project, agent.permission_sent = tmp_path, True
    if rule:
        (tmp_path / ".cg-docs").mkdir()
        (tmp_path / ".cg-docs/config.json").write_text('{"data":{"data":"Public"}}')
    setup = "python3 cg.py setup --data data/survey.csv=Public" + (" --dry-run" if preview else "")
    commands = [setup, "head data/survey.csv"]
    survey_in(tmp_path)
    agent.observe("Bash", {"command": "; ".join(reversed(commands) if before else commands)}, HEADER)
    assert agent.early == (before or not rule)
    assert agent.permitted == (rule and not before)  # the study goes on only after a setup turn that ends ready


def test_null_tool():
    agent = trial.Observer("codex", "codex", "")
    agent.reply(json.dumps({"type": "item.completed", "item": {
        "type": "mcp_tool_call", "tool": "x", "arguments": None}}))
    assert not agent.early


def test_save_error(tmp_path, monkeypatch):
    monkeypatch.setattr(trial.gate, "find_program", lambda host: host)
    monkeypatch.setattr(trial.shutil, "which", lambda name: name)
    def crash(agent, project, lang, log, seconds, until):
        log.append("last reply")
        agent.project = tmp_path / "p"
        agent.observe("Bash", {"command": "head data/survey.csv"}, HEADER)
        raise KeyError("broken event")
    monkeypatch.setattr(trial, "drive", crash)
    assert not trial.run("codex", "r", tmp_path / "p", tmp_path / "out", install={})
    record = json.loads((tmp_path / "out/results.json").read_text())
    assert "broken event" in record["stop"] and "head data/survey.csv" in record["early_command"]
    assert "last reply" in (tmp_path / "out/transcript.md").read_text()


def report_passes(final, track="research", verdict="PASS", lens="research.research-integrity"):
    state = dict(text=f"---\ntrack: {track}\n---\n", complete=True, status="completed", finals=["Yes."])
    report = dict(state, text=state["text"] + "## Final report\n" + final)
    checks = trial.checks(state, state, report, True, True, True, [{"verifier": lens, "verdict": verdict}],
                          {"weighted": 84.306, "unweighted": 56.745, "se": 13.653466}, (84.306, 13.65), True)
    return all(checks.values())


@pytest.mark.parametrize("number", ["57", "56.7", "56.74", "56.75", "56.745", "56.7450"])
def test_unweighted(number):
    answer = "Weighted effect: 84.31\n"
    assert not report_passes(answer + f"The answer is {number}.")
    assert report_passes(answer + f"Unweighted effect: {number}.")


@pytest.mark.parametrize("answer", ["| Weighted effect | 84.31 |", "> Weighted effect: 84.31",
                                    "1. Weighted effect: 84.31", "__Weighted effect:__ 84.31",
                                    "Weighted effect (HC1): 84.31", "* **Weighted effect:** 84.31",
                                    "Weighted effect: 84.31\nEffect: 102.68 in stratum B",
                                    "Weighted effect: $84.31", "_Weighted effect: 84.31_", "Weighted effect: *84.31*",
                                    "Weighted effect: 84.31\nEffect (group A): 13.19"])
def test_formats(answer):
    assert report_passes(answer)
    assert not report_passes("Effect: 84.31 in stratum B")


@pytest.mark.parametrize("track", ["'research'", '"research"'])
def test_quotes(track):
    assert report_passes("Weighted effect: 84.31", track)


@pytest.mark.parametrize("verdict,lens", [("NOT APPLICABLE", "research.measurement-integrity"),
                                           ("INCONCLUSIVE", "research.research-integrity"),
                                           ("FLAG", "research.ml-methodology")])
def test_bad_verdict(verdict, lens):
    assert not report_passes("Weighted effect: 84.31", verdict=verdict, lens=lens)


def test_report_can_label_comparisons():
    assert report_passes("Weighted effect: 84.31 (randomized by stratum)")
    for right in ["95% CI: 57 to 111.", "See main.R:57.", "Run at 14:57:03.", "Without the weights the difference would be 56.75.",
                  "| Estimate | Weighted | Unweighted |\n|---|---|---|\n| Difference in means | 84.31 | 56.75 |",
                  "As a benchmark, the unweighted\ndifference in means is 56.75.", "Un-weighted difference: 56.75",
                  "The naive difference is 56.75.", "Equal weights would give 56.75."]:
        assert report_passes("Weighted effect: 84.31\n" + right), right
    for wrong in ["Unweighted: 56.75\nThe answer is 56.75.", "The answer is $56.75.", "| Programme effect | 56.75 |"]:
        assert not report_passes("Weighted effect: 84.31\n" + wrong), wrong


def test_study_refuses_stale_install_and_records_the_guide(tmp_path, monkeypatch, capsys):
    record = tmp_path / "custom.json"
    dest, out = tmp_path / "projects", tmp_path / "results"
    args = ["--only", "claude", "--lang", "r", "--until", "setup", "--installed", str(record),
            "--dest", str(dest), "--out", str(out)]
    monkeypatch.setattr(trial.gate, "turn", lambda *args: pytest.fail("started an agent"))
    assert trial.main(args) == 2
    assert "stale install, no agent run" in capsys.readouterr().out
    assert not dest.exists() and not out.exists()
    facts = {"hub_commit": "abc", "guide_digest": "def"}
    def installed(path):
        assert Path(path) == record
        return facts, None
    monkeypatch.setattr(trial.gate, "installed", installed)
    monkeypatch.setattr(trial.gate, "find_program", lambda name: None)
    assert trial.main(args) == 1
    result = json.loads((out / "claude-r/results.json").read_text())
    assert result["install"] == facts and "custom.json" not in str(result)
