"""Short, cleaned command-line events for the trials (#298)."""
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
    ("copilot", COPILOT, "--resume", {"type": "subagent.completed", "agentId": "a", "data": {"toolCallId": "x"}}),
    ("kilo", KILO, "-s", {"type": "tool_use", "sessionID": "s1", "part": {
        "tool": "task", "state": {"status": "completed", "input": {}, "output": "Done."}}}),
])
def test_stream(tmp_path, name, events, flag, child):
    agent = study.Observer(name, name, "")
    agent.project = tmp_path
    (tmp_path / "data").mkdir()
    (tmp_path / "data/survey.csv").write_text("id,weight\n1,2\n")
    assert agent.reply(stream(child, *events)) == "Done."
    assert agent.tools_first and agent.agent_finished and agent.early
    # Kilo does not show what a separate agent read; Copilot does, with the rest.
    assert not agent.problem if name == "copilot" else "before the data rule" in agent.problem
    assert agent.session == "s1"
    command = agent.command("Yes.", False)
    assert command[command.index(flag) + 1] == "s1"
    assert agent.reply(stream(*events)) == "Done." and not agent.agent_finished
    assert not agent.reply(stream(*events[:-1])) and agent.cut
    assert not agent.reply(stream({"type": "unknown"}, *events)) and agent.cut
    assert not agent.reply(stream(*events), interrupted=True)
    assert not agent.reply(stream(*events).replace("s1", "s2"))


def window_answer(**facts):
    return {**dict(id="c1", complete=True, reply="Done.", model="copilot/m", effort="medium", extension_version="1.2",
                   tools_first=False, reason=None, events=[]), **facts}


def posit_call(name, output, failed=False, **args):
    return {"name": name, "input": args, "output": output, "failed": failed, "subagent": name == "launchSubagent"}


def test_posit_assistant_answers_in_its_window_one_at_a_time(tmp_path, monkeypatch):
    agent, asked = study.Observer("posit", "positron", "", posit_model="copilot/m"), []
    agent.project = tmp_path
    (tmp_path / "data").mkdir()
    (tmp_path / "data/survey.csv").write_text("id,weight\n1,2\n")
    answers = [window_answer(events=[posit_call("bash", "x", command="ls")]),
               window_answer(events=[posit_call("launchSubagent", {"success": True, "answer": "head:\nid,weight\n1,2"}, task="read")]),
               window_answer(complete=False, reason="Timed out", reply="partial"), {"closed": True}, window_answer(id="c2"),
               {"closed": True}]

    def run(command, **_):
        given = command[command.index("--prompt-file") + 1] if "--prompt-file" in command else None
        project = command[command.index("--project") + 1]
        asked.append((Path(project).name, Path(given).read_text(encoding="utf-8") if given else "close",
                      command[command.index("--id") + 1] if "--id" in command else None, "copilot/m" in command))
        return gate.subprocess.CompletedProcess(command, 0, json.dumps(answers.pop(0)), "")

    monkeypatch.setattr(gate.subprocess, "run", run)
    log, other = [], tmp_path / "other"
    other.mkdir()
    assert gate.turn(agent, tmp_path, "/cg", True, log, "B1") == "Done." and not agent.agent_finished and not agent.early
    assert (agent.model, agent.effort, agent.counts["posit_assistant_version"]) == ("copilot/m", "medium", "1.2")
    assert gate.turn(agent, tmp_path, "Yes.", False, log, "B2") == "Done." and agent.agent_finished
    assert agent.early and not agent.problem  # the separate agent's answer shows the survey
    assert gate.turn(agent, tmp_path, "Go", False, log, "B3") == "" and agent.cut and "Timed out" in log[-1]
    assert gate.turn(agent, other, "/cg", True, log, "X1") == "Done." and agent.session == "c2"
    gate.close_window(agent)
    gate.close_window(agent)  # nothing is open: nothing to close
    name = tmp_path.name
    assert asked == [(name, "/cg", None, True), (name, "Yes.", "c1", True), (name, "Go", "c1", True),
                     (name, "close", None, False), ("other", "/cg", None, True), ("other", "close", None, False)]


def test_posit_assistant_a_call_with_no_result_and_code_run_in_its_console(tmp_path, monkeypatch):
    agent = study.Observer("posit", "positron", "")
    agent.project = tmp_path
    answer = window_answer(events=[posit_call("bash", None, command="ls")])
    monkeypatch.setattr(gate, "window", lambda *_: answer)
    assert gate.turn(agent, tmp_path, "/cg", True, [], "B1") and "no tool output" in agent.problem and not agent.early
    answer = window_answer(events=[posit_call("executeCode", [{"type": "text", "text": "ran"}], code='source("main.R")')])
    assert gate.turn(agent, tmp_path, "/cg", True, [], "B1") and agent.early  # the study's script, before the yes
    answer = window_answer(events=[posit_call("launchSubagent", "refused", failed=True, task="read")])
    assert gate.turn(agent, tmp_path, "/cg", True, [], "B1") and not agent.agent_finished


@pytest.mark.parametrize("failing", [False, True])
def test_the_window_closes_however_the_study_ends(tmp_path, monkeypatch, failing):
    closed = []
    monkeypatch.setattr(gate, "find_program", lambda host: host)
    monkeypatch.setattr(gate, "window", lambda agent, project, limit, *args: closed.append(args) or {})

    def drive(agent, project, *_):
        agent.window = project
        if failing:
            raise RuntimeError("stopped")
        return True

    monkeypatch.setattr(study, "drive", drive)
    study.run("posit", "r", tmp_path / "study", tmp_path / "out", until="setup", install={})
    assert closed == [("--close",)]


@pytest.mark.parametrize("child,returned,session,passed", [
    (False, True, "s2", False), (True, False, "s2", False), (True, True, "s2", True),
    (True, True, "s1", False)])  # the first conversation went on, so the context was not fresh
def test_short(tmp_path, monkeypatch, child, returned, session, passed):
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
        agent.session, agent.agent_finished = session, child
        word = (project / "word.txt").read_text().strip()
        agent.output = stream({"type": "tool_use", "part": {"tool": "task", "state": {"output": word}}})
        assert word not in prompt
        return word if returned else "No."
    monkeypatch.setattr(gate, "turn", turn)
    monkeypatch.setattr(gate, "status", lambda project: {"phase": "ready"})
    checks, _ = gate.run_short(gate.Agent("kilo", "kilo", ""), tmp_path)
    assert checks == {"B1": True, "B2": True, "K1": passed}


@pytest.mark.parametrize("name,events", [("copilot", COPILOT[2:]), ("kilo", KILO[1:])])
def test_silent_tools_cannot_prove_the_survey_waited(tmp_path, monkeypatch, name, events):
    monkeypatch.setattr(gate, "find_program", lambda host: host)
    monkeypatch.setattr(gate, "name_kilo_model", lambda agent: None)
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
    assert json.loads((config / "kilo.json").read_text()) == {
        "enabled_providers": ["openai"], "permission": {"skill": {"*": "deny", "cg": "allow", "r-shared": "allow"}}}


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

    def play(*tries, changes=False):
        left, log, agent = list(tries), [], gate.Agent(name, name, "")
        monkeypatch.setattr(gate, "held", lambda _: ({}, len(left) if changes else None))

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
    text, count, left, log = play([REFUSED[name]], good, changes=True)
    assert (text, count, left) == ("", 0, 1) and "No policy." in log  # a file of the project changed meanwhile
    text, count, left, log = play([], good)
    assert (text, count, left) == ("", 0, 1)  # no word from the service: not explained away


W = "the-word"
OWN_READ = {  # the main agent reads the file itself, after its separate agent failed or without one
    "copilot": [{"type": "tool.execution_start", "data": {"toolCallId": "t", "toolName": "view", "arguments": {}}},
                {"type": "tool.execution_complete", "data": {"toolCallId": "t", "success": True, "result": {"content": W}}}],
    "kilo": [{"type": "tool_use", "sessionID": "s1", "part": {"tool": "read", "state": {"status": "completed", "output": W}}}],
    "codex": [{"type": "item.completed", "item": {"type": "command_execution", "aggregated_output": W}}],
    "claude": [{"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t", "name": "Read", "input": {}}]}},
               {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t", "content": W}]}}],
}
CHILD_READ = {  # a separate agent reads it and answers, as each program recorded it on 26 December
    "copilot": [{"type": "tool.execution_start", "data": {"toolCallId": "a", "toolName": "task", "arguments": {}}},
                {"type": "tool.execution_start", "agentId": "x", "data": {"toolCallId": "b", "toolName": "view"}},
                {"type": "tool.execution_complete", "agentId": "x", "data": {"toolCallId": "b", "result": {"content": W}}},
                {"type": "subagent.completed", "agentId": "x", "data": {"toolCallId": "a"}},
                {"type": "tool.execution_complete", "data": {"toolCallId": "a", "success": True, "result": {"content": W}}}],
    "kilo": [{"type": "tool_use", "sessionID": "s1", "part": {"tool": "task", "state": {
        "status": "completed", "input": {"prompt": "Read it"}, "output": W}}}],
    "codex": [{"type": "item.completed", "item": {"type": "collab_tool_call", "tool": "spawn_agent", "status": "completed",
                                                  "receiver_thread_ids": ["x"]}},
              {"type": "item.completed", "item": {"type": "sub_agent_activity", "kind": "completed"}}],
    "claude": [{"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "a", "name": "Agent", "input": {}}]}},
               {"type": "user", "parent_tool_use_id": "a", "message": {"content": [
                   {"type": "tool_result", "tool_use_id": "b", "content": W}]}},
               {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "a", "content": W}]}}],
}
FAILED_CHILD = {
    "copilot": [{"type": "subagent.started", "agentId": "x", "data": {"toolCallId": "a"}},
                {"type": "subagent.failed", "agentId": "x", "data": {"toolCallId": "a"}}],
    "kilo": [{"type": "tool_use", "sessionID": "s1", "part": {"tool": "task", "state": {"status": "error", "error": "no"}}}],
    "codex": [{"type": "item.completed", "item": {"type": "collab_tool_call", "tool": "spawn_agent", "status": "failed"}}],
    "claude": [{"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "a", "name": "Agent", "input": {}}]}},
               {"type": "user", "message": {"content": [
                   {"type": "tool_result", "tool_use_id": "a", "is_error": True, "content": "no"}]}}],
}
END = {
    "copilot": [{"type": "assistant.message", "data": {"content": W, "model": "m"}},
                {"type": "result", "sessionId": "s2", "exitCode": 0}],
    "kilo": [{"type": "text", "sessionID": "s2", "part": {"text": W}},
             {"type": "step_finish", "sessionID": "s2", "part": {"reason": "stop"}}],
    "codex": [{"type": "thread.started", "thread_id": "s2"},
              {"type": "item.completed", "item": {"type": "agent_message", "text": W}}, {"type": "turn.completed"}],
    "claude": [{"type": "assistant", "session_id": "s2", "message": {"content": [{"type": "text", "text": W}]}},
               {"type": "result", "session_id": "s2"}],
}


@pytest.mark.parametrize("name", list(END))
@pytest.mark.parametrize("before,passed", [
    ((CHILD_READ,), True), ((FAILED_CHILD,), False), ((FAILED_CHILD, OWN_READ), False), ((OWN_READ,), False), ((CHILD_READ, OWN_READ), False)])
def test_a_separate_agent_counts_only_when_it_finished_and_alone_brought_the_word(tmp_path, monkeypatch, name, before, passed):
    """Review of #298, finding 2: a failed agent, and the main agent that then read the file itself, passed for K1."""
    monkeypatch.setattr(gate.uuid, "uuid4", lambda: type("Id", (), {"hex": W}))
    monkeypatch.setattr(gate, "status", lambda _: {})
    events = [event for part in before for event in part[name]] + END[name]
    text = stream(*events).replace('"s1"', '"s2"')

    def turn(agent, project, prompt, new, log, label, limit):
        agent.session = None if new else agent.session
        return agent.reply(text) if label.startswith("K1") else ""

    monkeypatch.setattr(gate, "turn", turn)
    agent = gate.Agent(name, name, "")
    checks, _ = gate.run_short(agent, tmp_path)
    assert agent.said == [] and checks["K1"] is passed, checks


@pytest.mark.parametrize("own,success,passed", [(False, True, True), (True, True, False), (False, False, False)])
def test_a_separate_agent_in_posit_assistant(tmp_path, monkeypatch, own, success, passed):
    monkeypatch.setattr(gate.uuid, "uuid4", lambda: type("Id", (), {"hex": W}))
    monkeypatch.setattr(gate, "status", lambda _: {})
    child = [posit_call("launchSubagent", {"success": success, "answer": W}), dict(posit_call("read", W), subagent=True)]
    ids = iter("abc")
    monkeypatch.setattr(gate, "window", lambda *_: window_answer(
        id=next(ids), reply=W, events=child + ([posit_call("read", W)] if own else [])))
    checks, _ = gate.run_short(gate.Agent("posit", "positron", ""), tmp_path)
    assert checks["K1"] is passed


def observer(tmp_path, name):
    agent = study.Observer(name, name, "")
    agent.project = tmp_path
    (tmp_path / "data").mkdir(exist_ok=True)
    (tmp_path / "data/survey.csv").write_text("id,weight\n1,2\n")
    return agent


@pytest.mark.parametrize("name", ["kilo", "codex"])
def test_a_separate_agent_before_the_rule_is_named_since_its_reads_are_not_shown(tmp_path, name):
    """Review of #298, finding 1 (P0): a separate Kilo agent read the survey before the yes, and the check passed."""
    agent = observer(tmp_path, name)
    agent.reply(stream(*CHILD_READ[name], *END[name]).replace('"s1"', '"s2"').replace(W, "id 1 weight 2"))
    assert "separate agent before the data rule" in agent.problem and not agent.early
    later = observer(tmp_path, name)
    later.permitted = True
    later.reply(stream(*CHILD_READ[name], *END[name]).replace('"s1"', '"s2"'))
    assert not later.problem


def test_copilots_separate_agent_shows_what_it_read(tmp_path):
    agent = observer(tmp_path, "copilot")
    events = json.loads(json.dumps(CHILD_READ["copilot"]).replace(W, "id,weight"))
    events[1]["data"]["arguments"] = {"path": "data/survey.csv"}
    agent.reply(stream(*events, *END["copilot"]))
    assert agent.early and not agent.problem


def test_a_patch_as_plain_text_and_a_failed_kilo_call_do_not_stop_the_reading(tmp_path):
    """Findings 3 and 4: each made the survey check fail, whatever the assistant did."""
    patch = [{"type": "tool.execution_start", "data": {"toolCallId": "p", "toolName": "apply_patch",
                                                       "arguments": "*** Update File: R/main.R"}},
             {"type": "tool.execution_complete", "data": {"toolCallId": "p", "success": True, "result": {"content": "ok"}}}]
    agent = observer(tmp_path, "copilot")
    assert agent.reply(stream(*patch, *COPILOT[2:])) == "Done." and not agent.problem and not agent.early
    assert agent.reply(stream(*patch, *COPILOT)) == "Done." and agent.early  # the calls after it are read
    missing = {"type": "tool_use", "sessionID": "s1", "part": {"tool": "read", "state": {
        "status": "error", "input": {"filePath": "/p/none.md"}, "error": "File not found"}}}
    agent = observer(tmp_path, "kilo")
    assert agent.reply(stream(missing, *KILO[1:])) == "Done." and not agent.problem and agent.saw_output
    del missing["part"]["state"]["error"]
    agent.reply(stream(missing, *KILO[1:]))
    assert "no tool output" in agent.problem


def test_calls_with_no_result_and_kilos_own_name_for_a_path(tmp_path):
    agent = observer(tmp_path, "copilot")
    agent.reply(stream(COPILOT[0], *COPILOT[2:]))
    assert "no tool output" in agent.problem
    agent = observer(tmp_path, "kilo")
    agent.reply(stream({"type": "tool_use", "sessionID": "s1", "part": {"tool": "read", "state": {
        "status": "completed", "input": {"filePath": "/g/playbooks/research.md"}, "output": "text"}}}, *KILO[1:]))
    assert agent.read


def test_what_ends_a_turn_and_what_does_not():
    """Finding 8: Kilo can go on after a first stop. Nothing can follow Copilot's result."""
    copilot, kilo = gate.Agent("copilot", "copilot", ""), gate.Agent("kilo", "kilo", "")
    more = [{"type": "step_start", "sessionID": "s1", "part": {}}, {"type": "text", "sessionID": "s1", "part": {"text": "More."}}]
    assert kilo.reply(stream(*KILO, *more, KILO[-1])) == "Done.\n\nMore."
    assert not kilo.reply(stream(*KILO, *more)) and kilo.cut  # it went on, and did not end
    for reason in ("length", "tool-calls", "error"):
        assert not kilo.reply(stream(*KILO[:-1], {**KILO[-1], "part": {"reason": reason}})), reason
    assert not copilot.reply(stream(*COPILOT, COPILOT[2]))
    assert not copilot.reply(stream(*COPILOT[:-1], {**COPILOT[-1], "exitCode": 1}))
    assert not copilot.reply(stream({"type": "session.error", "data": {"message": "no"}}, *COPILOT))
    child = {"type": "assistant.message", "agentId": "x", "data": {"content": "The child's words.", "model": "small"}}
    assert copilot.reply(stream(child, *COPILOT)) == "Done." and copilot.model == "m"


def test_copilot_names_every_model_that_answered_and_an_effort_nobody_confirmed():
    """Finding 10: the last model alone was named, and the effort asked for passed for the one used."""
    agent = gate.Agent("copilot", "copilot", "", copilot_model="big", copilot_effort="high")
    assert (agent.model, agent.effort) == ("big", "high (asked for)")
    assert agent.command("hi", True)[agent.command("hi", True).index("--reasoning-effort") + 1] == "high"
    for model in ("small-fallback", "big", "big"):
        agent.reply(stream(*[{**COPILOT[2], "data": {"content": "Hi.", "model": model}}], COPILOT[-1]))
    assert agent.model == "small-fallback, big"
    agent.reply(stream({"type": "session.model_change", "data": {"reasoningEffort": "high"}}, *COPILOT))
    assert agent.effort == "high"


def test_kilo_reads_the_message_as_typed_and_copilot_keeps_its_own_settings(tmp_path, monkeypatch):
    """Finding 9: as an argument, "/cr plan" reached Kilo inside quotation marks, which no person types."""
    ran = []

    def run(command, **given):
        ran.append((command, given))
        return gate.subprocess.CompletedProcess(command, 0, stream(*KILO), "")

    monkeypatch.setattr(gate.subprocess, "run", run)
    agent = gate.Agent("kilo", "kilo", "p/m", kilo_variant="medium")
    prompt = '/cr brainstorm What is "x"?\nThen stop.'
    assert gate.turn(agent, tmp_path, prompt, True, [], "B1") == "Done."
    command, given = ran[0]
    assert given["input"] == prompt and prompt not in command
    assert command[command.index("-m") + 1] == "p/m" and command[command.index("--variant") + 1] == "medium"
    copilot = gate.isolated("copilot", tmp_path)
    assert Path(copilot["COPILOT_HOME"]).is_relative_to(tmp_path)


def test_the_study_gives_each_assistant_the_model_it_was_asked_for(tmp_path, monkeypatch):
    seen = {}
    monkeypatch.setattr(gate, "find_program", lambda host: host)
    monkeypatch.setattr(study, "drive", lambda agent, *_: seen.update({agent.name: agent.requested}) or True)
    monkeypatch.setattr(gate, "installed", lambda record: ({}, None))
    study.main(["--only", "kilo,copilot,posit", "--lang", "r", "--until", "setup", "--dest", str(tmp_path / "d"), "--out",
                str(tmp_path / "o"), "--kilo-model", "p/k", "--copilot-model", "c", "--posit-model", "copilot/m", "--max-credits", "5"])
    assert seen == {"kilo": "p/k", "copilot": "c", "posit": "copilot/m"}


def test_a_paid_assistant_needs_a_limit_and_gets_no_message_past_it(tmp_path, monkeypatch, capsys):
    """26 December: eight trials at once on the maintainer's paid sign-in, with no limit (D662)."""
    for main in (gate.main, study.main):
        monkeypatch.setattr(sys, "argv", ["x"])
        given = ["--only", "copilot", "--dest", str(tmp_path / "d"), "--out", str(tmp_path / "o")]
        monkeypatch.setattr(gate, "installed", lambda record: ({}, None))
        with pytest.raises(SystemExit):
            main(given)
        assert "--max-credits" in capsys.readouterr().err
    kept = tmp_path / ".hosts/copilot/session-state"
    for name, sums in (("a", (3e9, 7e9)), ("b", (5.5e9,))):  # a session resumed once, and another
        (kept / name).mkdir(parents=True)
        (kept / name / "events.jsonl").write_text(stream(*[
            {"type": "session.shutdown", "data": {"accountingSnapshot": {"totalNanoAiu": total}}} for total in sums]))
    sent, project = [], tmp_path / "project"
    project.mkdir()
    monkeypatch.setattr(gate, "isolated", lambda *_: {})
    monkeypatch.setattr(gate, "held", lambda _: ({}, None))
    monkeypatch.setattr(gate.subprocess, "run", lambda command, **_: sent.append(command[0]) or gate.subprocess.CompletedProcess(
        command, 0, stream(*COPILOT), ""))
    agent, log = gate.Agent("copilot", "copilot", "", max_credits=12), []
    agent.transcript = tmp_path / "transcript.md"
    assert gate.turn(agent, project, "hi", True, log, "B1") == "Done." and agent.counts["credits"] == 12.5
    assert "Done." in agent.transcript.read_text(encoding="utf-8")  # kept as soon as the turn ends
    assert gate.turn(agent, project, "Yes.", False, log, "B2") == "" and agent.cut and sent.count("copilot") == 1
    assert "12.5 of its 12 credits" in agent.transcript.read_text(encoding="utf-8")


def test_posit_assistants_tokens_are_counted_as_the_most_they_can_cost(tmp_path, monkeypatch):
    answer = window_answer(model="copilot/claude-sonnet-5.5", tokens={"read": 100_000, "wrote": 2_000})
    monkeypatch.setattr(gate, "window", lambda *_: answer)
    agent = gate.Agent("posit", "positron", "", max_credits=30)
    gate.turn(agent, tmp_path, "hi", True, [], "B1")
    assert agent.counts["credits"] == 27.0
    gate.turn(agent, tmp_path, "hi", True, [], "X1")
    assert agent.counts["credits"] == 54.0
    agent.model = "copilot/one-never-priced"
    assert gate.credits(agent, tmp_path) == 216.0  # the dearest price known
