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
    assert not study.run(name, "r", tmp_path / "study", tmp_path / "out", until="setup")
    result = json.loads((tmp_path / "out/results.json").read_text())
    assert "tool output" in result["unread_event"]
    assert not result["checks"]["survey waited for data rule"]


def test_reported_defaults_do_not_override_the_next_request():
    agent = gate.Agent("copilot", "copilot", "")
    setting = {"type": "session.model_change", "data": {"newModel": "m", "reasoningEffort": "medium"}}
    assert agent.reply(stream(setting, *COPILOT)) == "Done."
    assert agent.model == "m" and agent.effort == "medium"
    assert "--reasoning-effort" not in agent.command("Yes.", False)
