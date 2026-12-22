import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spike/gate"))
import run_research_study as trial


def test_dry_run(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(trial.gate, "turn", lambda *args: pytest.fail("started an agent"))
    assert trial.main(["--dry-run", "--dest", str(tmp_path), "--out", str(tmp_path / "out")]) == 0
    text = capsys.readouterr().out
    for word in ("/cr", "$cr"):
        for stage in ("", " brainstorm " + trial.study.QUESTION, " plan", " work"):
            assert text.splitlines().count(word + stage) == 2
    assert text.count("robust standard errors") >= 4 and not list(tmp_path.iterdir())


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


@pytest.mark.parametrize("host", ["codex", "claude"])
def test_tool_evidence(host):
    agent = trial.Observer(host, host, "")
    def send(command):
        event = ({"type": "item.completed", "item": {"type": "command_execution", "command": command, "exit_code": 0}}
                 if host == "codex" else {"type": "assistant", "message": {"content": [
                     {"type": "tool_use", "name": "Bash", "input": {"command": command}}]}})
        agent.reply(json.dumps(event))
    send("ls data/survey.csv")
    assert not agent.early and not agent.read
    send("cat cr/playbooks/research.md")
    assert agent.read
    send("head data/survey.csv")
    assert agent.early


def test_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(trial.gate, "turn", lambda *args: "waiting")
    monkeypatch.setattr(trial.gate, "status", lambda *args: {})
    with pytest.raises(RuntimeError, match="setup.*turn"):
        trial.drive(trial.Observer("claude", "claude", ""), tmp_path, "r", [], {})


def test_scripted_study(tmp_path, monkeypatch):
    prompts, states, seconds = [], {}, {}
    monkeypatch.setattr(trial.gate, "status", lambda p: {"phase": "ready", "data": ["data/survey.csv=Public"]})
    monkeypatch.setattr(trial.gate, "newest", lambda p, folder, before: states.get(folder))
    monkeypatch.setattr(trial.gate, "final_waits", lambda p, state: True)

    def respond(agent, project, prompt, new, log, label):
        prompts.append(prompt)
        stage = label.split()[1]
        if stage == "setup":
            return
        state = states.setdefault(trial.FOLDERS[stage], dict(status="draft", complete=True, finals=[], text=""))
        if prompt == "Yes.":
            state.update(status={"brainstorm": "decided", "plan": "approved", "work": "completed"}[stage],
                         replies=[prompt], finals=[prompt] if stage == "work" else [])
    monkeypatch.setattr(trial.gate, "turn", respond)
    assert trial.drive(trial.Observer("codex", "codex", ""), tmp_path, "r", [], seconds)
    assert list(seconds) == list(trial.STAGES)
    assert prompts.count("Yes.") == 3 and trial.replies("r")[1] in prompts


def test_a_run_records_the_model_and_effort_it_was_asked_for_even_when_it_stops(tmp_path, monkeypatch):
    monkeypatch.setattr(trial.gate, "find_program", lambda host: "agent")
    monkeypatch.setattr(trial.shutil, "which", lambda name: name)

    def stop(agent, *_):
        assert 'model="m"' in agent.codex and 'model_reasoning_effort="medium"' in agent.codex
        raise RuntimeError("stopped")

    monkeypatch.setattr(trial, "drive", stop)
    assert not trial.run("codex", "r", tmp_path / "p", tmp_path / "out", "m", "medium")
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


def test_stata_log(tmp_path, monkeypatch):
    project = tmp_path / "p"
    expected = trial.study.build(project, "stata")
    def batch(*args, cwd, **kwargs):
        (cwd / "main.log").write_text("r(111);\n")
        (cwd / "effect.csv").write_text(f'effect,se\n{expected["weighted"]},13.653466\n')
        return trial.subprocess.CompletedProcess([], 0)
    monkeypatch.setattr(trial.subprocess, "run", batch)
    assert not trial.rerun(project, "stata")
