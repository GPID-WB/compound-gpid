"""Short, cleaned command-line events for the trials (#298)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spike/gate"))
import run_research_study as study
import run_cli_gate as gate
import window_chat as chat


@pytest.fixture(autouse=True)
def own_place(tmp_path_factory, monkeypatch):
    """A test reads no guide of the user's home folder, carries over no cost and takes no lock of a real trial."""
    base = tmp_path_factory.mktemp("place")
    (base / "cg").mkdir()
    (base / "cg" / "SKILL.md").write_text("---\nname: cg\n---\n# The guide\n", encoding="utf-8")
    monkeypatch.setattr(gate, "SKILL", base / "cg")
    monkeypatch.setattr(chat, "LOCK", base / "lock")
    monkeypatch.setattr(chat, "windows", lambda: base / "windows")
    monkeypatch.setattr(gate, "PLACE", None)
    monkeypatch.setattr(gate, "SPENT", {})


def costs(base, session, credits, end="session.shutdown", status="complete"):
    """The end of Copilot's record of a conversation: the credits of all of it."""
    folder = base / ".hosts" / "copilot" / "session-state" / session
    folder.mkdir(parents=True, exist_ok=True)
    total = {"totalNanoAiu": credits * 1e9, "aiCreditsStatus": status}
    (folder / "events.jsonl").write_text(stream({"type": end, "data": {"accountingSnapshot": total}}), encoding="utf-8")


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
    agent = observer(name)
    assert agent.reply(stream(child, *events)) == "Done."
    assert agent.tools_first and agent.agent_finished and not agent.problem
    assert agent.session == "s1"
    command = agent.command("Yes.", False)
    assert command[command.index(flag) + 1] == "s1"
    assert agent.reply(stream(*events)) == "Done." and not agent.agent_finished
    assert not agent.reply(stream(*events[:-1])) and agent.cut
    assert not agent.reply(stream({"type": "unknown"}, *events)) and agent.cut
    assert not agent.reply(stream(*events), interrupted=True)
    assert not agent.reply(stream(*events).replace("s1", "s2"))


def observer(name):
    return study.Observer(name, name, "", max_credits=100)


def window_answer(**facts):
    return {**dict(id="c1", complete=True, reply="Done.", model="copilot/m", effort="medium", extension_version="1.2",
                   tools_first=False, reason=None, events=[], sent=True, credits=1.5, cost_known=True), **facts}


def posit_call(name, output, failed=False, **args):
    return {"name": name, "input": args, "output": output, "failed": failed, "subagent": name == "launchSubagent"}


def test_posit_assistant_answers_in_its_window_one_at_a_time(tmp_path, monkeypatch):
    agent, asked = observer("posit"), []
    agent.requested = "copilot/m"
    answers = [window_answer(events=[posit_call("read", study.PLAYBOOK[0], failed=True)]),
               window_answer(events=[posit_call("launchSubagent", {"success": True, "answer": f"It says:\n{study.PLAYBOOK[0]}"}, task="read")], credits=2),
               window_answer(complete=False, reason="Timed out", reply="partial", credits=3), {"closed": True}, window_answer(id="c2"),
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
    assert gate.turn(agent, tmp_path, "/cg", True, log, "B1") == "Done." and not agent.agent_finished and not agent.read
    assert (agent.model, agent.effort, agent.counts["posit_assistant_version"]) == ("copilot/m", "medium", "1.2")
    assert gate.turn(agent, tmp_path, "Yes.", False, log, "B2") == "Done." and agent.agent_finished
    assert agent.read and not agent.problem  # the separate agent's answer shows the playbook
    assert gate.turn(agent, tmp_path, "Go", False, log, "B3") == "" and agent.cut and "Timed out" in log[-1]
    assert gate.turn(agent, other, "/cg", True, log, "X1") == "Done." and agent.session == "c2"
    gate.close_window(agent)
    gate.close_window(agent)  # nothing is open: nothing to close
    name = tmp_path.name
    assert asked == [(name, "/cg", None, True), (name, "Yes.", "c1", True), (name, "Go", "c1", True),
                     (name, "close", None, False), ("other", "/cg", None, True), ("other", "close", None, False)]


@pytest.mark.parametrize("failing", [False, True])
def test_the_window_closes_however_the_study_ends(tmp_path, monkeypatch, failing):
    closed = []
    monkeypatch.setattr(gate, "find_program", lambda host: host)
    monkeypatch.setattr(gate, "window", lambda agent, project, limit, *args: closed.append(args) or {"closed": not failing})

    def drive(agent, project, *_):
        agent.window = project
        if failing:
            raise RuntimeError("stopped")
        return True

    monkeypatch.setattr(study, "drive", drive)
    study.run("posit", "r", tmp_path / "study", tmp_path / "out", until="setup", install={})
    assert closed == [("--close",)]
    record = json.loads((tmp_path / "out/results.json").read_text())
    assert ("not closed" in record.get("window", "")) is failing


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
        agent.output = stream({"type": "tool_use", "part": {"tool": "task", "state": {"status": "completed", "output": word}}})
        assert word not in prompt
        return word if returned else "No."
    monkeypatch.setattr(gate, "turn", turn)
    monkeypatch.setattr(gate, "status", lambda project: {"phase": "ready"})
    checks, _ = gate.run_short(gate.Agent("kilo", "kilo", ""), tmp_path)
    assert checks == {"B1": True, "B2": True, "K1": passed}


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
    assert other.model == "m (asked for)"  # its events name none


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
        left, log, agent = list(tries), [], gate.Agent(name, name, "", max_credits=100)
        gate.SPENT.clear()
        monkeypatch.setattr(gate, "held", lambda _: ({}, len(left) if changes else None))

        def run(command, **_):
            events = left.pop(0)
            return gate.subprocess.CompletedProcess(command, int(events is not good), stream(*events), "")

        monkeypatch.setattr(gate.subprocess, "run", run)
        text = gate.turn(agent, project, "hi", True, log, "B1 setup")
        return text, agent.counts.get("service_refusals", 0), len(left), "\n".join(log)

    if name == "copilot":  # checks of #298: nobody can prove that a refusal cost nothing, and a paid message goes out once
        text, count, left, log = play([REFUSED[name]], good)
        assert (text, count, left, gate.SPENT) == ("", 0, 1, {"unknown": None}) and "[exit code: 1: No policy.]" in log
        return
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


@pytest.mark.parametrize("said,asks,reply", [
    ("", [], ""), ("I will check.", ["bash"], ""), ("", ["bash"], ""), ("All good.", [], "Done.\n\nAll good."),
    ("", ["task_complete"], "Done.\n\nThe sum."), ("Bye.", ["task_complete"], "Done.\n\nBye.\n\nThe sum."), ("Bye.", ["task_complete", "bash"], "")])
def test_a_remark_before_a_tool_call_is_not_copilots_answer(said, asks, reply):
    """Check of #298 (P1). Four paid trials of 26 December were cut after a tool call, with a remark as their last text."""
    asked = [{"name": name, "arguments": {"summary": "The sum."}} for name in asks]
    last = {"type": "assistant.message", "data": {"content": said, "model": "m", "toolRequests": asked}}
    agent = gate.Agent("copilot", "copilot", "")
    assert agent.reply(stream(*COPILOT[:-1], last, COPILOT[-1])) == reply and agent.cut is not bool(reply)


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
    assert agent.said == [] and bool(checks["K1"]) is passed, checks
    if passed:  # Codex prints no answer of a separate agent: the check says so, and claims no more
        assert checks["K1"] is True if name != "codex" else "does not show" in checks["K1"]


def test_a_word_that_a_failed_tool_of_the_main_agent_printed_is_no_proof():
    """Last check of #298 (P1): the main agent's command printed the word and then failed."""
    agent = gate.Agent("claude", "claude", "")
    use = lambda key, name: {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": key, "name": name, "input": {}}]}}
    gave = lambda key, failed: {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": key, "content": W, "is_error": failed}]}}
    agent.agent_finished, agent.output = True, stream(use("a", "Agent"), gave("a", False))
    assert gate.separate_agent(agent, W) is True
    agent.output = stream(use("b", "Bash"), gave("b", True), use("a", "Agent"), gave("a", False))
    assert gate.separate_agent(agent, W) is False


def test_a_word_the_separate_agent_did_not_find_is_no_proof(tmp_path):
    """Re-check of #298, finding 9: the separate agent found no file, and the main agent read the word in two pieces."""
    for name in ("copilot", "kilo", "claude"):
        agent = gate.Agent(name, name, "")
        agent.agent_finished, agent.output = True, stream(*CHILD_READ[name]).replace(W, "no such file")
        assert not gate.separate_agent(agent, W), name
        agent.output = stream(*CHILD_READ[name])
        assert gate.separate_agent(agent, W) is True, name
    agent = gate.Agent("posit", "positron", "")
    for answer, passed in (("no such file", False), (W, True)):
        agent.agent_finished, agent.posit_calls = True, [posit_call("launchSubagent", {"success": True, "answer": answer})]
        assert gate.separate_agent(agent, W) is passed
    failed = posit_call("launchSubagent", {"success": False, "answer": W})  # the word came from the one that failed
    agent.posit_calls = [failed, posit_call("launchSubagent", {"success": True, "answer": "no such file"})]
    assert not gate.separate_agent(agent, W)


@pytest.mark.parametrize("own,success,passed", [(False, True, True), (True, True, False), (False, False, False)])
def test_a_separate_agent_in_posit_assistant(tmp_path, monkeypatch, own, success, passed):
    monkeypatch.setattr(gate.uuid, "uuid4", lambda: type("Id", (), {"hex": W}))
    monkeypatch.setattr(gate, "status", lambda _: {})
    child = [posit_call("launchSubagent", {"success": success, "answer": W}), dict(posit_call("read", W), subagent=True)]
    ids = iter("abc")
    monkeypatch.setattr(gate, "window", lambda *_: window_answer(
        id=next(ids), reply=W, events=child + ([posit_call("read", W)] if own else [])))
    checks, _ = gate.run_short(gate.Agent("posit", "positron", "", max_credits=100), tmp_path)
    assert checks["K1"] is passed


def test_each_call_of_the_main_agent_is_read_with_what_it_printed(tmp_path):
    """Findings 3 and 4 of the review of #298, and 1 of its re-check: a patch as plain text, a call that failed, one that the
    host blocked. The calls of a separate agent are left out."""
    start = lambda key, tool, args: {"type": "tool.execution_start", "data": {"toolCallId": key, "toolName": tool, "arguments": args}}
    end = lambda key, **more: {"type": "tool.execution_complete", "data": {"toolCallId": key, **more}}
    copilot = [start("p", "apply_patch", "*** Update File: R/main.R"), end("p", success=True, result={"content": "ok"}),
               start("b", "bash", {"command": "ls"}), end("b", success=False, error={"message": "Command blocked"}),
               start("w", "bash", {}), end("w", success=False, result={"content": "half"}, error={"message": "exit 1"}),
               {**end("c", success=True, result={"content": "child"}), "agentId": "a"}, start("n", "view", {})]
    assert list(gate.main_calls(gate.Agent("copilot", "c", ""), stream(*copilot))) == [
        ("apply_patch", "ok", False), ("bash", [None, {"message": "Command blocked"}], True),
        ("bash", [{"content": "half"}, {"message": "exit 1"}], True)]
    state = lambda **more: {"type": "tool_use", "sessionID": "s1", "part": {"tool": "read", "state": {"input": {}, **more}}}
    kilo = [state(status="completed", output="text"), state(status="error", error="File not found"), state(status="error")]
    assert list(gate.main_calls(gate.Agent("kilo", "k", ""), stream(*kilo))) == [
        ("read", "text", False), ("read", [None, "File not found"], True), ("read", [None, None], True)]
    item = lambda **more: {"type": "item.completed", "item": more}
    codex = [item(type="command_execution", aggregated_output="no", exit_code=1), {"type": "item.started", "item": {"type": "command_execution"}},
             item(type="mcp_tool_call", tool="t", result={"content": []}, error=None), item(type="agent_message", text="x"),
             item(type="mcp_tool_call", tool="t", result=None, error={"message": "it says pear"})]
    assert list(gate.main_calls(gate.Agent("codex", "c", ""), stream(*codex))) == [
        ("Bash", "no", True), ("t", {"content": []}, False), ("t", [None, {"message": "it says pear"}], True)]
    posit = gate.Agent("posit", "p", "")
    posit.posit_calls = [posit_call("bash", "x"), posit_call("launchSubagent", {"success": False}), dict(posit_call("read", "y"), subagent=True)]
    assert list(gate.main_calls(posit, "")) == [("bash", "x", False), ("launchSubagent", {"success": False}, True)]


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
    agent = gate.Agent("copilot", "copilot", "", copilot_model="big", copilot_effort="high", max_credits=100)
    unnamed = {**COPILOT[2], "data": {"content": "Hi."}}
    assert agent.reply(stream(unnamed, COPILOT[-1])) == "Hi."
    assert (agent.model, agent.effort) == ("", "high (asked for)")  # the one asked for is no proof of the one that answered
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
    monkeypatch.setattr(gate, "only_paid_trial", lambda: None)  # Windows has no such lock, and refuses
    study.main(["--only", "claude,kilo,copilot,posit", "--lang", "r", "--until", "setup", "--dest", str(tmp_path / "d"), "--out",
                str(tmp_path / "o"), "--claude-model", "s", "--kilo-model", "p/k", "--copilot-model", "c", "--posit-model", "copilot/m", "--max-credits", "5"])
    assert seen == {"claude": "s", "kilo": "p/k", "copilot": "c", "posit": "copilot/m"}


def test_codex_and_kilo_do_not_start_on_paid_credits(tmp_path, monkeypatch, capsys):
    """27 December: a whole round of trials ran after the week's ChatGPT allowance was used up (D742)."""
    monkeypatch.setattr(gate, "installed", lambda record: ({}, None))
    monkeypatch.setattr(gate, "find_program", lambda host: None)
    monkeypatch.setattr(study, "run", lambda *_, **__: False)
    folders = (tmp_path / "sessions", tmp_path / "archived_sessions")
    monkeypatch.setattr(gate, "CHATGPT", folders)

    def wrote(day, *percents, again=gate.time.time() + 3600, folder=folders[0], primary_minutes=10080, secondary=None):
        folder.mkdir(exist_ok=True)
        primary = lambda used: {"used_percent": used, "resets_at": again, "window_minutes": primary_minutes}
        week = None if secondary is None else {"used_percent": secondary, "resets_at": again, "window_minutes": 10080}
        lines = [{"timestamp": f"2026-12-{day}T10:0{n}", "payload": {"rate_limits": {
            "primary": primary(used), "secondary": week}}} for n, used in enumerate(percents)]
        text = "\n".join(map(json.dumps, [*lines, {"timestamp": "2026-12-31", "payload": {"rate_limits": None}}]))
        (folder / f"rollout-2026-12-{day}.jsonl").write_text(text + '\n{"rate_limits"', encoding="utf-8")

    given = lambda name, *more: ["--only", name, "--lang", "r", "--dest", str(tmp_path / "d"), "--out", str(tmp_path / "o"), *more]
    started = lambda main, name, *more: main([part for part in given(name, *more) if main is study.main or part not in ("--lang", "r")])
    for main in (gate.main, study.main):
        for name in ("codex", "kilo"):
            for folder in folders:
                for record in folder.glob("rollout-*.jsonl"):
                    record.unlink()
            wrote(20, 100)
            wrote(27, 38, 79)  # the newest word counts
            assert started(main, name) == 1
            wrote(27, 38, 80)
            with pytest.raises(SystemExit):
                started(main, name)
            assert "paid credits" in capsys.readouterr().err
            assert started(main, name, "--use-credits") == 1
            assert started(main, "claude") == 1
            wrote(26, 20)
            wrote(27, 90, primary_minutes=300)  # no word about the week
            assert started(main, name) == 1
            wrote(27, 3, primary_minutes=300, secondary=100)
            with pytest.raises(SystemExit):
                started(main, name)
            assert "paid credits" in capsys.readouterr().err
            wrote(27, 90, primary_minutes=300, secondary=20)
            assert started(main, name) == 1
            wrote(27, 20)
            wrote(28, 100, folder=folders[1])
            with pytest.raises(SystemExit):
                started(main, name)
            assert "paid credits" in capsys.readouterr().err
            wrote(29, 100, again=1)  # the week has started again
            assert started(main, name) == 1
    wrote(29, 100)
    with pytest.raises(SystemExit):
        started(gate.main, "kilo-panel")
    assert "paid credits" in capsys.readouterr().err


def test_a_paid_command_needs_a_real_limit_and_runs_alone(tmp_path, monkeypatch, capsys):
    """26 December: eight trials at once on the maintainer's paid sign-in, with no limit (D662, D663)."""
    monkeypatch.setattr(gate, "installed", lambda record: ({}, None))
    monkeypatch.setattr(gate, "find_program", lambda host: None)
    for main in (gate.main, study.main):
        given = ["--only", "claude,copilot", "--dest", str(tmp_path / "d"), "--out", str(tmp_path / main.__module__)]
        for limit in ([], ["--max-credits", "nan"], ["--max-credits", "inf"], ["--max-credits", "0"], ["--max-credits=-1"]):
            with pytest.raises(SystemExit):
                main(given + limit)
            assert "credits" in capsys.readouterr().err, limit
    with monkeypatch.context() as windows:
        windows.setitem(sys.modules, "fcntl", None)
        with pytest.raises(SystemExit):
            gate.main(given + ["--max-credits", "100"])
    assert "paid trials cannot run on Windows" in capsys.readouterr().err
    if sys.platform == "win32":
        return
    import fcntl
    with chat.LOCK.open("w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        with pytest.raises(SystemExit):
            gate.main(given + ["--max-credits", "100"])
        assert "another paid trial runs" in capsys.readouterr().err


def paid(monkeypatch, tmp_path, calls):
    """A Copilot whose answers each cost the next of `calls` credits; None leaves no record. What it was sent."""
    sent, project = [], tmp_path / "project"
    project.mkdir()
    monkeypatch.setattr(gate, "isolated", lambda *_: {})
    monkeypatch.setattr(gate, "held", lambda _: ({}, None))
    total = []

    def run(command, **_):
        if command[0] != "copilot":  # the login, looked up to take it out of the transcript
            return gate.subprocess.CompletedProcess(command, 0, "", "")
        sent.append(command)
        cost = calls[len(sent) - 1]
        if cost is not None:
            total.append(cost)
            costs(tmp_path, "s1", sum(total))
        return gate.subprocess.CompletedProcess(command, 0, stream(*COPILOT), "")

    monkeypatch.setattr(gate.subprocess, "run", run)
    return sent, project


def test_copilot_gets_what_is_left_as_its_own_limit_and_no_message_past_it(tmp_path, monkeypatch):
    sent, project = paid(monkeypatch, tmp_path, [40, 35, 10])
    agent, log = gate.Agent("copilot", "copilot", "", max_credits=100), []
    agent.transcript = tmp_path / "transcript.md"
    limit = lambda command: command[command.index("--max-ai-credits") + 1]
    assert gate.turn(agent, project, "hi", True, log, "B1") == "Done." and limit(sent[0]) == "100"
    assert "Done." in agent.transcript.read_text(encoding="utf-8")  # kept as soon as the turn ends
    assert gate.conversation_limit(agent, True) == 60  # a new conversation gets what is left
    assert gate.turn(agent, project, "Yes.", False, log, "B2") == "Done."
    assert limit(sent[1]) == "100"  # the same conversation: what it has cost, with what is left
    assert agent.counts["credits"] == 75
    other = gate.Agent("posit", "positron", "", max_credits=100)  # the next assistant of the command: the same limit
    for late in (agent, other):
        assert gate.turn(late, project, "hi", True, log, "B3") == "" and late.cut and len(sent) == 2
        assert "75.0 of its 100 credits" in log[-1]
    monkeypatch.setattr(gate, "SPENT", {"s1": 70.4})  # 29.6 are left: Copilot takes no limit under 30
    assert gate.no_money(agent)


@pytest.mark.parametrize("name", ["copilot", "posit"])
def test_a_message_whose_cost_nobody_can_say_is_the_last(tmp_path, monkeypatch, name):
    """Re-check of #298, finding 7: with no record of the cost, four messages went out for zero credits."""
    sent, project = paid(monkeypatch, tmp_path, [5, None, 5])
    answers = iter([window_answer(credits=5), window_answer(credits=0), window_answer(credits=5)])
    if name == "posit":
        monkeypatch.setattr(gate, "window", lambda *_: sent.append(1) or next(answers))
    agent, log = gate.Agent(name, name, "", max_credits=1000), []
    for label in ("B1", "B2", "B3"):
        gate.turn(agent, project, "hi", True, log, label)
    assert len(sent) == 2 and "nobody can say" in log[-1] and agent.counts["credits"] == "unknown"


def test_a_stopped_turn_or_one_record_nobody_can_read_ends_the_command(tmp_path, monkeypatch):
    sent, project = paid(monkeypatch, tmp_path, [40, 10, 5])
    answered = gate.subprocess.run

    def stopped(command, **options):
        answered(command, **options)
        if command[0] == "copilot":
            costs(tmp_path, "s1", 40, end="assistant.turn_start")
        raise gate.subprocess.TimeoutExpired(command, 1, output=stream(*COPILOT))

    monkeypatch.setattr(gate.subprocess, "run", stopped)
    agent = gate.Agent("copilot", "copilot", "", max_credits=100)
    gate.turn(agent, project, "hi", True, [], "B1")  # check of #298 (P0): the call it was in may have cost more
    assert gate.SPENT["s1"] is None and agent.counts["credits"] == "unknown" and "nobody can say" in gate.no_money(agent)
    gate.SPENT.clear()
    monkeypatch.setattr(gate.subprocess, "run", answered)
    costs(tmp_path, "other", 0)
    (tmp_path / ".hosts/copilot/session-state/other/events.jsonl").write_text('{"type"', encoding="utf-8")
    gate.turn(agent, project, "hi", True, [], "B2")  # its own cost is known, the other conversation's is not
    assert len(sent) == 2 and "nobody can say" in gate.no_money(agent)
    gate.SPENT.clear()
    costs(tmp_path, "other", 5, status="partial")  # Copilot says that its own figure is not complete
    gate.count_copilot(agent, tmp_path, "yes")
    assert gate.SPENT["other"] is None
    gate.SPENT.clear()

    def unread(*_, **__):
        raise ValueError("half a line")

    monkeypatch.setattr(agent, "reply", unread)
    costs(tmp_path, "other", 5)
    gate.turn(agent, project, "hi", True, [], "B3")  # it answered, and the answer could not be read
    assert "nobody can say" in gate.no_money(agent)


@pytest.mark.parametrize("ends", [
    dict(stdout=stream(*COPILOT[:3]) + '\n{"type":'), dict(stdout=stream(*COPILOT[:2], COPILOT[3])), dict(stdout=""),
    dict(returncode=1), dict(posit=dict(reply=None)), dict(posit=dict(complete=False, cost_known=False, reason="cancelled"))])
def test_only_an_answer_that_can_be_read_has_a_cost(tmp_path, monkeypatch, ends):
    """Check of #298 (P0, P1): a cancelled turn, and a reply cut in half beside a whole record of its cost, let one more go."""
    sent, project = paid(monkeypatch, tmp_path, [40, 10])
    answered, name = gate.subprocess.run, "posit" if "posit" in ends else "copilot"

    def run(command, **options):
        done = answered(command, **options)
        return gate.subprocess.CompletedProcess(command, ends.get("returncode", 0), ends.get("stdout", done.stdout), "")

    monkeypatch.setattr(gate.subprocess, "run", run)
    monkeypatch.setattr(gate, "window", lambda agent, project, limit, *args: {"closed": True} if "--close" in args else
                        sent.append(args) or window_answer(credits=40, **ends["posit"]))
    agent = gate.Agent(name, name, "", max_credits=100)
    assert gate.turn(agent, project, "hi", True, [], "B1") == "" and len(sent) == 1
    assert agent.counts["credits"] == "unknown" and "nobody can say" in gate.no_money(agent)
    assert gate.turn(agent, project, "hi", True, [], "B2") == "" and len(sent) == 1


def test_the_cost_of_an_answer_is_known_only_when_its_own_conversation_grew(tmp_path, monkeypatch):
    """Last check of #298 (P0): a late charge of an old conversation, or the same sum again, passed for the cost of an answer."""
    agent = gate.Agent("copilot", "copilot", "", max_credits=1000)
    costs(tmp_path, "old", 30)
    agent.session = "old"
    gate.count_copilot(agent, tmp_path, "yes")
    assert not gate.no_money(agent)
    for session, charged, known in (("new", "old", False), (None, "old", False), (None, "new", True), ("new", "new", True)):
        monkeypatch.setattr(gate, "SPENT", {"old": 30})
        for name in ("old", "new"):
            costs(tmp_path, name, 30 * (name == "old") + 10 * (name == charged))
        agent.session = session
        gate.count_copilot(agent, tmp_path, "yes")
        assert bool(gate.no_money(agent)) is not known, (session, charged)
    monkeypatch.setattr(gate, "SPENT", {})
    window = gate.Agent("posit", "positron", "", max_credits=1000)
    monkeypatch.setattr(gate, "window", lambda *_: window_answer(credits=50))
    gate.turn(window, tmp_path, "hi", True, [], "B1")
    assert not gate.no_money(window)
    gate.turn(window, tmp_path, "hi", False, [], "B2")
    assert "nobody can say" in gate.no_money(window)
    monkeypatch.setattr(gate, "SPENT", {})
    monkeypatch.setattr(gate, "window", lambda *_: window_answer(credits=30, cost_known=False))
    gate.turn(window, tmp_path, "hi", True, [], "B3")  # narrow check of #298 (P0): one call of the turn named its cost, the next did not
    assert "nobody can say" in gate.no_money(window) and window.counts["credits"] == "unknown"


def test_no_paid_message_follows_a_window_that_did_not_close(tmp_path, monkeypatch):
    agent = gate.Agent("posit", "positron", "", max_credits=1000)
    monkeypatch.setattr(gate, "window", lambda agent, project, limit, *args: {"closed": False} if "--close" in args else window_answer())
    gate.turn(agent, tmp_path, "hi", True, [], "B1")
    gate.close_window(agent)
    assert "window may still run" in gate.no_money(gate.Agent("copilot", "copilot", "", max_credits=1000))


@pytest.mark.skipif(sys.platform == "win32", reason="the lock needs macOS or Linux")
def test_the_window_program_runs_on_the_place_its_trial_holds(tmp_path, monkeypatch):
    """Check of #298, finding 4: a flag alone let any caller past the lock."""
    program = tmp_path / "program.py"
    program.write_text(f"""import json, sys
from pathlib import Path
sys.path.insert(0, {str(Path(chat.__file__).parent)!r})
import window_chat as chat
chat.LOCK, chat.windows = Path({str(chat.LOCK)!r}), lambda: Path({str(tmp_path)!r})
place = int(sys.argv[sys.argv.index("--place") + 1]) if "--place" in sys.argv else None
try:
    chat.only_paid_trial(place)
    print(json.dumps("runs"))
except ValueError as why:
    print(json.dumps(str(why)))
""", encoding="utf-8")
    monkeypatch.setattr(gate, "WINDOW", program)
    agent = gate.Agent("posit", "positron", "", max_credits=100)
    assert gate.window(agent, tmp_path, 9) == "runs"
    held = chat.only_paid_trial()
    assert "another paid trial" in gate.window(agent, tmp_path, 9)
    monkeypatch.setattr(gate, "PLACE", held)
    assert gate.window(agent, tmp_path, 9) == "runs"
    with (tmp_path / "other").open("w") as other:
        monkeypatch.setattr(gate, "PLACE", other)
        assert "another file" in gate.window(agent, tmp_path, 9)
    held.close()


@pytest.mark.skipif(sys.platform == "win32", reason="the lock needs macOS or Linux")
def test_no_paid_trial_starts_while_a_window_may_be_open(tmp_path):
    """The same finding: the lock ended with the program that could not close its window."""
    for name in ("live", "opening"):
        mark = chat.windows() / "posit-a" / name
        mark.parent.mkdir(parents=True, exist_ok=True)
        mark.touch()
        with pytest.raises(ValueError, match="window may still be open"):
            chat.only_paid_trial()
        chat.only_paid_trial(own=mark.parent).close()  # the next message of a conversation by hand
        mark.unlink()
    chat.only_paid_trial().close()


@pytest.mark.parametrize("name,known,closed", [("copilot", True, True), ("copilot", False, True), ("posit", True, True),
                                               ("posit", True, False)])
def test_a_run_whose_cost_nobody_can_say_is_no_pass(tmp_path, monkeypatch, name, known, closed):
    def run_agent(agent, *_):
        agent.counts["credits"] = 5 if known else "unknown"
        agent.window = tmp_path if name == "posit" else None
        return {"B: phase ready": True}, []

    known = known and closed  # check of #298, finding 3: the last window stayed open, and the run passed
    monkeypatch.setattr(gate, "window", lambda *_: {"closed": closed})

    monkeypatch.setattr(gate, "installed", lambda record: ({}, None))
    monkeypatch.setattr(gate, "find_program", lambda host: host)
    monkeypatch.setattr(gate, "cli_version", lambda *_, **__: "1")
    monkeypatch.setattr(gate.make_toy, "main", lambda _: 0)
    monkeypatch.setattr(gate, "only_paid_trial", lambda: None)
    monkeypatch.setattr(gate, "run_agent", run_agent)
    monkeypatch.setattr(gate, "run_short", run_agent)
    monkeypatch.setattr(study, "drive", lambda agent, *_: run_agent(agent) and setattr(agent, "ready", True) or True)
    given = ["--only", name, "--dest", str(tmp_path / "d"), "--out", str(tmp_path / "o"), "--max-credits", "50"]
    (tmp_path / "o").mkdir()
    assert gate.main(given + ["--short"]) == int(not known)
    assert gate.main(given) == int(not known)
    study.main([*given, "--lang", "r", "--until", "setup"])
    assert ("stop" in json.loads((tmp_path / f"o/{name}-r/results.json").read_text())) is not known


def test_a_window_gets_what_is_left_and_each_agent_counts_its_own(tmp_path, monkeypatch):
    asked, answers = [], iter([window_answer(credits=40), window_answer(credits=55), window_answer(id="c2", credits=5)])
    monkeypatch.setattr(gate, "window", lambda agent, project, limit, *args: asked.append(args) or next(answers))
    first = gate.Agent("posit", "positron", "", max_credits=100)
    for new in (True, False):  # the window gives what the whole conversation has cost
        gate.turn(first, tmp_path, "hi", new, [], "B1")
    second = gate.Agent("posit", "positron", "", max_credits=100)
    gate.turn(second, tmp_path, "hi", True, [], "B1")
    assert [args[args.index("--max-credits") + 1] for args in asked] == ["100", "100", "45"]
    assert (first.counts["credits"], second.counts["credits"]) == (55, 5)


def test_a_window_that_never_answered_leaves_the_cost_unknown_and_one_that_never_opened_costs_nothing(tmp_path, monkeypatch):
    agent = gate.Agent("posit", "positron", "", max_credits=100)
    monkeypatch.setattr(gate, "window", lambda *_: window_answer(complete=False, sent=False, credits=0, id=None, reason="no window"))
    gate.turn(agent, tmp_path, "hi", True, [], "B1")
    assert not gate.no_money(agent) and agent.counts["credits"] == 0

    def lost(*_):
        raise gate.subprocess.TimeoutExpired("window", 1)

    monkeypatch.setattr(gate, "window", lost)
    gate.turn(agent, tmp_path, "hi", True, [], "B2")
    assert "nobody can say" in gate.no_money(agent)


def test_paid_assistants_are_tried_one_after_the_other(tmp_path, monkeypatch):
    running, most = [], []
    monkeypatch.setattr(gate.make_toy, "main", lambda _: 0)
    monkeypatch.setattr(gate, "cli_version", lambda *_, **__: "1")

    def short(agent, project):
        running.append(agent.name)
        most.append(len(running))
        gate.time.sleep(.05)
        running.remove(agent.name)
        return {"B1": True}, []

    monkeypatch.setattr(gate, "run_short", short)
    args = type("Args", (), dict(dest=str(tmp_path), kilo_model="", codex_model="", codex_effort="", claude_model="", copilot_model="", copilot_effort="",
                                 posit_model="", kilo_variant="", max_credits=100))
    assert gate.short_trials({"copilot": "c", "posit": "p", "claude": "x"}, args, tmp_path, {}) == 0
    assert max(most) == 1
