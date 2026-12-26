"""Short, cleaned command-line events for the trials (#298). Posit examples are simulated."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spike/gate"))
import run_research_study as study
import run_cli_gate as gate


def stream(*events):
    return "\n".join(map(json.dumps, events))


COPILOT = [
    {"type": "tool.execution_start", "data": {"toolCallId": "t", "toolName": "bash",
                                               "arguments": {"command": "head data/survey.csv"}}},
    {"type": "tool.execution_complete", "data": {"toolCallId": "t", "success": True,
                                                  "result": {"content": "id,weight"}}},
    {"type": "assistant.message", "data": {"content": "Done.", "model": "m", "toolRequests": []}},
    {"type": "result", "sessionId": "s1", "exitCode": 0},
]
KILO = [
    {"type": "tool_use", "sessionID": "s1", "part": {"tool": "bash", "state": {
        "status": "completed", "input": {"command": "head data/survey.csv"}, "output": "id,weight"}}},
    {"type": "text", "sessionID": "s1", "part": {"text": "Done."}},
    {"type": "step_finish", "sessionID": "s1", "part": {"reason": "stop"}},
]


@pytest.mark.parametrize("name,events,flag,child", [
    ("copilot", COPILOT, "--resume", {"type": "subagent.started", "data": {"toolCallId": "x"}}),
    ("kilo", KILO, "-s", {"type": "tool_use", "sessionID": "s1", "part": {
        "tool": "task", "state": {"status": "completed", "input": {}, "output": "Done."}}}),
])
def test_stream(tmp_path, name, events, flag, child):
    agent = study.Observer(name, name, "")
    agent.project = tmp_path
    (tmp_path / "data").mkdir()
    (tmp_path / "data/survey.csv").write_text("id,weight\n1,2\n")
    assert agent.reply(stream(child, *events)) == "Done."
    assert agent.tools_first and agent.started_agent and agent.early and not agent.problem
    assert agent.session == "s1"
    command = agent.command("Yes.", False)
    assert command[command.index(flag) + 1] == "s1"
    assert agent.reply(stream(*events)) == "Done." and not agent.started_agent
    assert not agent.reply(stream(*events[:-1])) and agent.cut
    assert not agent.reply(stream({"type": "unknown"}, *events)) and agent.cut
    assert not agent.reply(stream(*events), interrupted=True)
    assert not agent.reply(stream(*events).replace("s1", "s2"))


def test_posit(tmp_path, monkeypatch):
    agent = study.Observer("posit", "pa", "", posit_model="p/m")
    seen = []
    def run(cmd, **kwargs):
        seen.append(cmd)
        assert "OPENROUTER_API_KEY" not in kwargs["env"]
        assert kwargs["env"]["NODE_EXTRA_CA_CERTS"] == "roots"
        return gate.subprocess.CompletedProcess(cmd, 0, gate.POINTER_SENTENCE, f"[session-id: {cmd[cmd.index('--id') + 1]}]")
    monkeypatch.setenv("OPENROUTER_API_KEY", "unused")
    monkeypatch.setenv("NODE_EXTRA_CA_CERTS", "roots")
    monkeypatch.setattr(gate.subprocess, "run", run)
    for new in (True, False):
        assert gate.turn(agent, tmp_path, "Go", new, [], "B1") == gate.POINTER_SENTENCE
    assert agent.session and agent.session in seen[0] and agent.session in seen[1] and "p/m" in seen[0]
    assert agent.tools_first is None and not gate.pointer_warning(gate.POINTER_SENTENCE, agent)
    assert "tool output" in agent.problem and not agent.started_agent
    assert not agent.reply("partial", interrupted=True) and agent.cut


@pytest.mark.parametrize("child,returned,passed", [(False, True, False), (True, False, False), (True, True, True)])
def test_short(tmp_path, monkeypatch, child, returned, passed):
    def turn(agent, project, prompt, new, log, label, limit):
        assert 0 < limit < 300
        if label.startswith("B1"):
            assert new
            agent.session = "s1"
            return "Use lang-r and data.table-collapse?"
        if label.startswith("B2"):
            assert not new and agent.session == "s1"
            return "Ready."
        assert new and "fresh context" in prompt
        agent.session, agent.started_agent = "s2", child
        word = (project / "word.txt").read_text().strip()
        assert word not in prompt
        return word if returned else "No."
    monkeypatch.setattr(gate, "turn", turn)
    monkeypatch.setattr(gate, "status", lambda project: {"phase": "ready"})
    checks, _ = gate.run_short(gate.Agent("kilo", "kilo", ""), tmp_path)
    assert checks == {"B1": True, "B2": True, "K1": passed}


def test_posit_tool_records(tmp_path):
    agent = study.Observer("posit", "pa", "")
    agent.project = tmp_path
    (tmp_path / "data").mkdir()
    (tmp_path / "data/survey.csv").write_text("id,weight\n1,2\n")
    call = ('<div><tool-call id="t"><script type="application/json">'
            '{"name":"task","input":{"task":"Read the file"}}'
            '</script></tool-call></div>')
    result = ('<div><tool-result call-id="t"><script type="application/json">'
              '{"status":"success","subagentTreeId":"child","result":{"type":"text","value":"id,weight"}}'
              '</script></tool-result></div>')
    assert agent.reply(call + result + "Done.") == "Done."
    assert agent.early and agent.tools_first and agent.started_agent
    assert not agent.reply(call + "partial")
    assert not agent.reply(call + result.replace('"result":', '"unexpected":') + "Done.")


@pytest.mark.parametrize("name,events", [("copilot", COPILOT[2:]), ("kilo", KILO[1:])])
def test_silent_tools_cannot_prove_the_survey_waited(tmp_path, monkeypatch, name, events):
    monkeypatch.setattr(gate, "find_program", lambda host: host)
    def drive(agent, *args):
        agent.reply(stream(*events))
        agent.read = agent.ready = agent.permitted = True
        return True
    monkeypatch.setattr(study, "drive", drive)
    assert not study.run(name, "r", tmp_path / "study", tmp_path / "out", until="setup", install={})
    result = json.loads((tmp_path / "out/results.json").read_text())
    assert "tool output" in result["unread_event"]
    assert not result["checks"]["survey waited for data rule"]


def test_reported_defaults_do_not_override_the_next_request():
    agent = gate.Agent("copilot", "copilot", "")
    setting = {"type": "session.model_change", "data": {"newModel": "m", "reasoningEffort": "medium"}}
    assert agent.reply(stream(setting, *COPILOT)) == "Done."
    assert agent.model == "m" and agent.effort == "medium"
    assert "--reasoning-effort" not in agent.command("Yes.", False)


@pytest.mark.parametrize("name", ["cg", "cr"])
def test_copilot_typed_skill(tmp_path, monkeypatch, name):
    """The interactive /cg status capture, shortened and with its date removed."""
    monkeypatch.setattr(gate, "SKILL", tmp_path / "cg")
    folder = tmp_path / name
    (folder / "agents").mkdir(parents=True)
    (folder / "SKILL.md").write_text("---\nname: example\n---\n\n# The guide\n")
    (folder / "agents/openai.yaml").touch()
    (folder / "GLOSSARY.md").touch()
    expected = f'''The user explicitly invoked the "/{name}" skill. Follow its instructions now.

<skill-context name="{name}">
Base directory for this skill: {folder}

Additional skill files available if needed (use as directed by SKILL.md):
  - {folder / "GLOSSARY.md"}
  - {folder / "agents" / "openai.yaml"}

# The guide


ARGUMENTS: status
</skill-context>'''
    agent = gate.Agent("copilot", "copilot", "")
    actual = agent.guide("status") if name == "cg" else gate.invocation("copilot", name, "status")
    assert actual == expected
    assert "ARGUMENTS:" not in gate.invocation("copilot", name)
    agent.session = "s1"
    assert agent.command("Yes.", False)[2] == "Yes."


def test_copilot_counts():
    agent = gate.Agent("copilot", "copilot", "")
    loaded = {"type": "session.skills_loaded", "data": {"skills": [{}, {}, {}], "truncation": {"truncatedCount": 1}}}
    warning = {"type": "session.warning", "data": {"warningType": "skill_budget",
                                                    "message": "1 of 2 skills exceeded the 15,000-character skill prompt budget"}}
    assert agent.reply(stream(loaded, warning, *COPILOT))
    assert agent.counts == {"skills_loaded": 3, "skills_in_budget": 2, "skills_cut": 1}
    assert agent.reply(stream(*COPILOT)) and agent.counts["skills_cut"] == 1


def test_copilot_resume_with_cache_events():
    agent = gate.Agent("copilot", "copilot", "")
    agent.session = "s1"
    events = [{"type": "session.resume", "data": {"eventCount": 20}},
              {"type": "prompt_cache_prefix_change", "ephemeral": True, "data": {"model": "m", "changes": []}},
              {"type": "prompt_cache_break", "ephemeral": True, "data": {"primaryReason": "change"}}]
    assert agent.reply(stream(*events, *COPILOT)) == "Done."
    assert agent.session == "s1"
    assert not agent.reply(stream(*events, *COPILOT[:-1]))


def test_copilot_sees_the_installed_skills_alone_and_kilo_one_sign_in(tmp_path, monkeypatch):
    """A participant's machine has the skills install.py put there, not the many of this machine's owner."""
    home, base = tmp_path / "home", tmp_path / "run"
    for name in ("cg", "r-shared", "someone-elses"):
        (home / ".agents/skills" / name).mkdir(parents=True)
    (home / ".cg").mkdir()
    (home / ".cg/installed.json").write_text(json.dumps({"skills": {"cg": {}, "r-shared": {}}}))
    monkeypatch.setattr(gate, "SKILL", home / ".agents/skills/cg")
    monkeypatch.setattr(gate.Path, "home", lambda: home)
    for _ in range(2):  # each turn of a run asks again
        seen = Path(gate.isolated("copilot", base)["COPILOT_SKILLS_DIRS"])
    assert sorted(path.name for path in seen.iterdir()) == ["cg", "r-shared"]
    assert (seen / "cg").resolve() == (home / ".agents/skills/cg").resolve()
    kilo = gate.isolated("kilo", base)
    assert kilo["KILO_DISABLE_SHARE"] == kilo["KILO_DISABLE_SESSION_INGEST"] == "1"  # no copy in Kilo's own cloud
    config = Path(kilo["XDG_CONFIG_HOME"]) / "kilo"
    assert json.loads((config / "kilo.json").read_text()) == {"enabled_providers": ["github-copilot"]}


def test_kilos_model_and_effort_come_from_kilos_own_record_never_from_the_request(monkeypatch):
    """Its events name no model: the result said "unknown", or named the model asked for as if it had answered."""
    def reply(**facts):
        return {"info": {"role": "assistant", "providerID": "p", "modelID": "big", **facts}}

    records = {"s1": {"messages": [{"info": {"role": "user", "modelID": "asked"}}, reply(variant="medium")]},
               "s2": {"messages": [reply(modelID="small")]}, "empty": {"messages": []}}
    calls = []

    def run(command, **_):
        calls.append(command)
        text = json.dumps(records[command[2]]) if command[2] in records else "Session not found"
        return gate.subprocess.CompletedProcess(command, 0, text, "")

    monkeypatch.setattr(gate.subprocess, "run", run)
    agent = gate.Agent("kilo", "kilo", "p/asked")
    for session in ("s1", "s1", "s2"):  # two sessions of one run, the first resumed once
        agent.session = session
        assert agent.reply(stream(*[dict(event, sessionID=session) for event in KILO])) == "Done."
    gate.name_kilo_model(agent)
    assert (agent.model, agent.effort) == ("p/big, p/small", "default, medium")
    assert calls == [["kilo", "export", "s1", "--sanitize"], ["kilo", "export", "s2", "--sanitize"]]
    agent.sessions = ["s2", "gone"]
    gate.name_kilo_model(agent)
    assert agent.model == "p/small, unknown"  # one session of the run is unaccounted for
    for sessions in (["gone"], ["empty"], []):
        agent.model, agent.sessions = "p/asked", sessions
        gate.name_kilo_model(agent)
        assert (agent.model, agent.effort) == ("", "")
    other = gate.Agent("codex", "codex", "", "m")
    gate.name_kilo_model(other)
    assert other.model == "m"


REFUSED = {"copilot": {"type": "session.error", "data": {"errorType": "policy", "message": "No policy."}},
           "kilo": {"type": "error", "sessionID": "s1", "error": {"name": "APIError", "data": {"message": "No policy."}}}}


@pytest.mark.parametrize("name,good", [("copilot", COPILOT), ("kilo", KILO)])
def test_a_message_the_service_refused_is_sent_once_more_and_the_record_says_so(tmp_path, monkeypatch, name, good):
    """Kilo's study stopped on 26 December: "The organization policy is unavailable. Inference was not sent." No model
    saw the message, so it says nothing about the guide. A turn in which the agent did anything is never sent again."""
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.setattr(gate, "PAUSE", 0)
    monkeypatch.setattr(gate, "isolated", lambda *_: {})
    monkeypatch.setattr(gate, "held", lambda _: ({}, None))

    def play(*tries):
        left, log, agent = list(tries), [], gate.Agent(name, name, "")

        def run(command, **_):
            events = left.pop(0)
            return gate.subprocess.CompletedProcess(command, int(events is not good), stream(*events), "")

        monkeypatch.setattr(gate.subprocess, "run", run)
        text = gate.turn(agent, project, "hi", True, log, "B1 setup")
        return text, agent.counts.get("service_refusals", 0), len(left), "\n".join(log)

    text, count, left, log = play([REFUSED[name]], good)
    assert (text, count, left) == ("Done.", 1, 0) and "sent again]" not in log and "[No policy.]" in log
    text, count, left, log = play([REFUSED[name]], [REFUSED[name]], good)
    assert (text, count, left) == ("", 1, 1) and "[exit code: 1: No policy.]" in log  # once, not until it works
    text, count, left, log = play([good[0], REFUSED[name]], good)
    assert (text, count, left) == ("", 0, 1) and "[exit code: 1]" in log  # the agent had already acted
    text, count, left, log = play([], good)
    assert (text, count, left) == ("", 0, 1)  # no word from the service: not explained away
