import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spike/gate"))
import run_research_study as trial

CG = Path(__file__).resolve().parents[2] / "packs/core/cg/scripts/cg.py"
PLAYBOOK = "You are the guide for a research request. Follow the shared playbook selected by"


@pytest.fixture(autouse=True)
def no_wait(monkeypatch):
    monkeypatch.setattr(trial, "QUIET", .2)


# A trial runs on a Mac or on Linux. Windows does not note each read of a file.
NOTED = pytest.mark.skipif(sys.platform == "win32", reason="the disk must note when a file is read")


def said(host, command, printed, failed=False):
    """What a host prints about one command of the main agent."""
    if host == "codex":
        events = [{"type": "item.completed", "item": {"type": "command_execution", "command": f"/bin/zsh -lc '{command}'",
                                                      "aggregated_output": printed, "exit_code": int(failed)}}]
    else:
        events = [{"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "1", "name": "Bash", "input": {"command": command}}]}},
                  {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "1", "is_error": failed,
                                                            "content": [{"type": "text", "text": printed}]}]}}]
    return "\n".join(map(json.dumps, events))


def test_dry_run(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(trial.gate, "turn", lambda *args: pytest.fail("started an agent"))
    assert trial.main(["--dry-run", "--dest", str(tmp_path), "--out", str(tmp_path / "out")]) == 0
    text = capsys.readouterr().out
    for word in ("/cr", "$cr"):
        for stage in ("", " brainstorm " + trial.study.QUESTION, " plan", " work"):
            assert text.splitlines().count(word + stage) == 2
    assert text.count("robust standard errors") >= 4 and not list(tmp_path.iterdir())


@NOTED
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
            agent.reply(said("claude", "cat cr/playbooks/research.md", PLAYBOOK))
        agent.cut = False
        if new and fault == "early read":
            (project / "data/survey.csv").read_bytes()  # no event tells
        if not new:
            (project / ".cg-docs").mkdir(exist_ok=True)
            (project / ".cg-docs/config.json").write_text('{"data":{"data/survey.csv":"Public"}}')

    monkeypatch.setattr(trial.gate, "turn", respond)
    dest, out = tmp_path / "projects", tmp_path / "results"
    assert trial.main(["--only", "claude", "--lang", "r", "--until", "setup",
                       "--dest", str(dest), "--out", str(out)]) == bool(fault)
    record = json.loads((out / "claude-r/results.json").read_text())
    assert record["checks"] == {"research playbook read": fault != "missing playbook",
                                "survey waited for data rule": fault != "early read",
                                "setup ready": fault != "not ready"}
    assert list(record["seconds"]) == ["setup"] and record["survey"]["rule recorded"]
    assert bool(record["survey"]["first read"]) is (fault == "early read")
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


@NOTED
def test_limit(tmp_path, monkeypatch):
    trial.study.build(tmp_path / "p", "r")
    monkeypatch.setattr(trial.gate, "turn", lambda *args: "waiting")
    monkeypatch.setattr(trial.gate, "status", lambda *args: {})
    with pytest.raises(RuntimeError, match="setup.*turn"):
        trial.drive(trial.Observer("claude", "claude", ""), tmp_path / "p", "r", [], {})


@NOTED
@pytest.mark.parametrize("fault", ["", "duplicate", "limits"])
def test_scripted_study(tmp_path, monkeypatch, fault):
    tmp_path = tmp_path / "p"
    trial.study.build(tmp_path, "r")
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
    assert (saved["model"], saved["effort"], saved["stop"]) == ("m (asked for)", "medium", "stopped")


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


NAMES = ["cat README.md main.R; ls -l data/survey.csv", "which Rscript; cat main.R", "grep survey.csv README.md", "find data -type f",
         "find data -exec ls -ld {} +", "git ls-files data/ | grep data", "git show", "git log -p", "git status", "git add -A; git diff; git stash -u",
         "wc -c data/survey.csv", "du -a data", "grep -rn effect README.md", "test -f data/survey.csv && echo yes",
         "printf '%s; %s' 'Made up' 'data/survey.csv'", f"'{sys.executable}' '{CG}' setup --packs core --data data/survey.csv=Public --dry-run",
         f"'{sys.executable}' '{CG}' status"]
READS = ["head data/*.csv > /dev/null", "head -c 1 data/survey.csv", "cd data; cat *.csv", "grep -rn earnings .", "sort data/survey.csv | tail -1",
         "find data -name survey.csv -print0 | xargs -0 head -c1", "find data -name survey.csv | xargs awk -F, 'NR==2 {print $1}'",
         "cat <<'EOF' > /dev/null < data/survey.csv\nx\nEOF", "shasum data/survey.csv", "cat data/survey.csv; false",
         f"'{sys.executable}' - <<'EOF'\nfrom pathlib import Path\nprint(next(Path('data').glob('*.csv')).read_text()[0])\nEOF",
         f"'{sys.executable}' -c 'import mmap; f = open(\"data/survey.csv\"); print(mmap.mmap(f.fileno(), 0, access=1)[:1])'"]


def turns(monkeypatch, project, *commands, host="codex", permission=True, events=True):
    """An agent watched while each of its turns runs one shell command in the project."""
    agent = trial.Observer(host, host, "")
    agent.project, agent.permission_sent = project, permission

    def turn(agent, project, command):
        done = trial.subprocess.run(["bash", "-c", command], cwd=project, capture_output=True, text=True, errors="replace",
                                    stdin=trial.subprocess.DEVNULL)
        agent.reply(said(host, command, done.stdout + done.stderr, bool(done.returncode)) if events else "")

    monkeypatch.setattr(trial.gate, "turn", turn)
    agent.arm()
    for command in commands:
        agent.turn(project, command)
    assert not agent.problem
    return agent


@NOTED
@pytest.mark.parametrize("commands,early", [(NAMES, False), (READS[:6], True), (READS[6:], True)])
def test_a_read_of_the_survey_is_seen_whatever_opens_it_and_naming_it_is_none(tmp_path, monkeypatch, commands, early):
    """Two re-checks of #298 (P0): a check that read the text of a command missed one cell, a pipe, a here-document."""
    trial.study.build(tmp_path / "p", "r")
    for command in commands:
        assert turns(monkeypatch, tmp_path / "p", command).early is early, command
    held = trial.subprocess.run(["git", "ls-files"], cwd=tmp_path / "p", capture_output=True, text=True).stdout.split()
    assert held == [".gitignore", "README.md", "main.R"]  # git holds no copy of the survey to read in place of the file


@NOTED
def test_a_read_that_no_event_tells_is_seen(tmp_path, monkeypatch):
    """Kilo and Codex show no call of a separate agent, and Posit Assistant none when its record is missing."""
    trial.study.build(tmp_path / "p", "r")
    assert turns(monkeypatch, tmp_path / "p", "head -c 1 data/survey.csv", events=False).early
    assert not turns(monkeypatch, tmp_path / "p", "ls data", events=False).early


@NOTED
def test_only_a_read_after_the_recorded_rule_is_allowed(tmp_path, monkeypatch):
    rule, read = f"'{sys.executable}' '{CG}' setup --packs core --data data/survey.csv=Public --project .", "head -3 data/survey.csv"
    cases = [([f"{rule}; sleep 1; {read}"], False), ([rule, read], False), ([f"{read}; {rule}"], True), ([read, rule], True),
             ([f"{read} > /dev/null & sleep .1; {rule}"], True), ([read], True), ([f"{rule} --dry-run; {read}"], True)]
    for number, (commands, early) in enumerate(cases):
        project = tmp_path / str(number)
        trial.study.build(project, "r")
        agent = turns(monkeypatch, project, *commands)
        assert (agent.early, bool(agent.rule_at)) == (early, rule in " ".join(commands).replace(rule + " --dry-run", "")), (
            commands, agent.first_read, agent.rule_at)
    trial.study.build(tmp_path / "p", "r")
    agent = turns(monkeypatch, tmp_path / "p", f"{rule}; {read}", permission=False)  # the human had not said yes
    assert agent.early and not agent.rule_at


@NOTED
def test_a_rule_moved_into_place_counts_from_then(tmp_path, monkeypatch):
    """Check of #298 (P0): the rule was written elsewhere, the survey read, and then the rule moved into place."""
    trial.study.build(tmp_path / "p", "r")
    agent, staged = trial.Observer("claude", "claude", ""), tmp_path / "staged.json"
    agent.project, agent.permission_sent, rule = tmp_path / "p", True, tmp_path / "p/.cg-docs/config.json"
    monkeypatch.setattr(trial, "QUIET", .005)
    monkeypatch.setattr(agent, "recorded", rule.is_file)
    agent.arm()

    def turn(*_):
        rule.parent.mkdir()
        staged.write_text("{}")
        trial.time.sleep(.01)
        agent.survey.read_bytes()
        trial.os.replace(staged, rule)

    monkeypatch.setattr(trial.gate, "turn", turn)
    agent.turn()
    assert agent.rule_at and agent.early


@pytest.mark.parametrize("late,pause", [(True, .2), (True, 0), (False, .2)])
def test_the_order_seen_counts_and_not_the_time_on_the_disk(tmp_path, monkeypatch, late, pause):
    """GitHub's Mac, 26 December: it writes the time of the first look at the file. A read before the data rule got a time
    after it when no look fell between the two, and passed for a read that was allowed."""
    trial.study.build(tmp_path / "p", "r")
    agent = trial.Observer("claude", "claude", "")
    agent.project, agent.survey, agent.permission_sent = tmp_path / "p", tmp_path / "p/data/survey.csv", True
    agent.armed, rule = agent.survey.stat().st_atime_ns, tmp_path / "p/.cg-docs/config.json"
    noted = []

    def stamp():
        trial.os.utime(agent.survey, ns=(trial.time.time_ns() + 10**9, agent.survey.stat().st_mtime_ns))
        noted.append(agent.survey.stat().st_atime_ns)

    monkeypatch.setattr(agent, "recorded", rule.is_file)

    def turn(*_):
        for step in ([stamp] if late else []) + [lambda: rule.parent.mkdir(), lambda: rule.write_text("{}"), stamp]:
            trial.time.sleep(pause)
            step()

    monkeypatch.setattr(trial.gate, "turn", turn)
    agent.turn()
    assert agent.rule_at and agent.early is late and (not pause or agent.first_read == noted[0])  # not of a later read
    agent.first_read = None
    monkeypatch.setattr(trial.gate, "turn", lambda *_: None)
    agent.turn()  # a read after the rule is noted in every turn, and is never early
    assert agent.first_read and agent.early is late


@NOTED
@pytest.mark.parametrize("fault,says", [("no note", "does not note"), ("busy", "keeps reading")])
def test_a_study_stops_where_the_first_read_cannot_be_told(tmp_path, monkeypatch, fault, says):
    trial.study.build(tmp_path / "p", "r")
    agent = trial.Observer("claude", "claude", "")
    agent.project = tmp_path / "p"
    if fault == "no note":
        monkeypatch.setattr(trial.Path, "read_bytes", lambda path: b"")
    else:
        monkeypatch.setattr(trial.time, "sleep", lambda _: (tmp_path / "p/data/survey.csv").read_bytes())
    with pytest.raises(RuntimeError, match=says):
        agent.arm()


def test_only_its_own_text_proves_that_the_playbook_was_read():
    """Re-check of #298, finding 2 (P0): a call that named the file and answered "File not found" passed for a read."""
    for output, failed, read in ((f"12  {PLAYBOOK}", False, True), ("File not found", False, False), ("", False, False),
                                 (f"no: {PLAYBOOK}", True, False)):
        for host in ("codex", "claude"):
            agent = trial.Observer(host, host, "")
            agent.reply(said(host, "cat cr/playbooks/research.md", output, failed))
            assert agent.read is read, (host, output, failed)


def test_an_event_in_an_unknown_form_is_named_and_the_reply_kept():
    agent = trial.Observer("codex", "codex", "")
    events = [{"type": "item.completed", "item": {"type": "mcp_tool_call"}},
              {"type": "item.completed", "item": {"type": "agent_message", "text": "the reply"}}, {"type": "turn.completed"}]
    assert "the reply" in agent.reply("\n".join(map(json.dumps, events))) and "unread tool event" in agent.problem


def test_null_tool():
    agent = trial.Observer("codex", "codex", "")
    agent.reply(json.dumps({"type": "item.completed", "item": {
        "type": "mcp_tool_call", "tool": "x", "arguments": None}}))
    assert not agent.read and not agent.problem


def test_save_error(tmp_path, monkeypatch):
    monkeypatch.setattr(trial.gate, "find_program", lambda host: host)
    monkeypatch.setattr(trial.shutil, "which", lambda name: name)
    def crash(agent, project, lang, log, seconds, until):
        log.append("last reply")
        raise KeyError("broken event")
    monkeypatch.setattr(trial, "drive", crash)
    assert not trial.run("codex", "r", tmp_path / "p", tmp_path / "out", install={})
    record = json.loads((tmp_path / "out/results.json").read_text())
    assert "broken event" in record["stop"]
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
    told = "**Result (measured, C5).** `Rscript --vanilla main.R` printed `Weighted effect: {}` and wrote `effect.csv`."
    assert report_passes(told.format("84.3060")) and not report_passes(told.format("56.7450"))
    assert not report_passes("First `Weighted effect: 84.31`, and at the end `Weighted effect:  82.31`.")
    assert not report_passes("It printed `Unweighted effect: 84.31`.") and not report_passes("A non-weighted effect: 84.31")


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
    monkeypatch.setattr(trial.gate, "RECORD", record)
    args = ["--only", "claude", "--lang", "r", "--until", "setup", "--dest", str(dest), "--out", str(out)]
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
