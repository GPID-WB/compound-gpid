"""Check saved replies without starting an editor."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

GATE = Path(__file__).resolve().parents[2] / "spike" / "gate"
sys.path.insert(0, str(GATE))


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def test_posit_reports_the_new_terminal_turn_and_all_it_said(tmp_path):
    import window_chat as chat
    turn = {"lastTerminalTurn": {"turnId": "old", "outcome": "completed"},
            "root": {"metadata": {"model": {"providerId": "copilot", "id": "m",
                                            "thinkingEffort": "high"}}}}
    turn["messages"] = [{"lmMessageIds": [0]}, {"lmMessageIds": [1]},
                        {"lmMessageIds": [2]}, {"lmMessageIds": [3, 4, 5]}]
    write(tmp_path / "conversation.json", turn)
    rows = [("user", "old"), ("assistant", "wrong"), ("user", "read"),
            ("assistant", [{"type": "text", "text": "I read it."},
                           {"type": "tool-call", "toolCallId": "x", "toolName": "read",
                            "input": {"file_path": "word"}}]),
            ("tool", [{"type": "tool-result", "toolCallId": "x",
                       "output": {"type": "text", "value": "pear"}}]),
            ("assistant", [{"type": "text", "text": "pear"}])]
    def written(*models):  # Posit Assistant names the model in the record of each answer
        named = iter(models)
        (tmp_path / "lm-messages.jsonl").write_text("".join(json.dumps({"id": i, "message": {
            "role": role, "content": body, "providerOptions": {"providerMetadata": {"positai": {"modelId": next(named)}}} if role == "assistant" else None}}) + "\n"
            for i, (role, body) in enumerate(rows)), encoding="utf-8")

    written("other", "m", "m")
    assert chat.posit_turn(tmp_path, "old", "read") is None
    turn["lastTerminalTurn"]["turnId"] = "new"
    write(tmp_path / "conversation.json", turn)
    assert chat.posit_turn(tmp_path, "old", "other") is None
    answer = chat.posit_turn(tmp_path, "old", "read")
    assert answer["complete"] and answer["reply"] == "I read it.\n\npear" and not answer["tools_first"]
    assert (answer["model"], answer["effort"]) == ("copilot/m", "high")
    assert answer["events"] == [{"name": "read", "input": {"file_path": "word"},
                                  "output": "pear", "subagent": False, "failed": False}]
    for models, name in ((("m", "small", "m"), "copilot/small, copilot/m"), (("m", None, "m"), None)):  # never the settings'
        written(*models)
        assert chat.posit_turn(tmp_path, "old", "read")["model"] == name
    turn["lastTerminalTurn"]["outcome"] = "cancelled"
    write(tmp_path / "conversation.json", turn)
    answer = chat.posit_turn(tmp_path, "old", "read")
    assert not answer["complete"] and "cancelled" in answer["reason"]


def test_only_exact_project_matches(tmp_path):
    import window_chat as chat
    for name in ("toy", "toy2"):
        folder = tmp_path / name
        folder.mkdir()
        write(folder / "workspace.json", {"path": str(folder)})
    assert chat.workspace(tmp_path, tmp_path / "toy") == tmp_path / "toy"
    assert chat.workspace(tmp_path, tmp_path / "missing") is None


@pytest.mark.parametrize("host", ["posit", "copilot", "kilo"])
def test_bad_project_returns_one_failure_without_opening_editor(tmp_path, host):
    done = subprocess.run([sys.executable, str(GATE / "window_chat.py"), "--host", host,
                           "--project", str(tmp_path / "missing"), "--prompt-file", __file__, "--max-credits", "40"],
                          capture_output=True, text=True)
    result = json.loads(done.stdout)
    assert result["host"] == host and result["complete"] is False and result["reason"]
    assert result["model"] is result["effort"] is result["id"] is None

def test_subagent_is_marked_and_an_unfinished_tool_has_no_output():
    import window_chat as chat
    events = chat.tool_events([{"role": "assistant", "content": [
        {"type": "tool-call", "toolName": "launchSubagent", "toolCallId": "a",
         "input": {"task": "read"}}]}])
    assert events == [{"name": "launchSubagent", "input": {"task": "read"},
                       "output": None, "subagent": True, "failed": False}]


def test_copilot_waits_for_final_answer_and_matching_turn_end(tmp_path):
    import window_chat as chat
    path = tmp_path / "events.jsonl"
    rows = []

    def add(kind, **data):
        rows.append(json.dumps({"type": kind, "data": data}))
        path.write_text("\n".join(rows) + "\n", encoding="utf-8")

    add("session.start", context={"cwd": str(tmp_path)})
    add("user.message", content="/cg")
    add("assistant.message", model="m", content="checking", turnId="1", phase="commentary")
    add("assistant.turn_end", turnId="1")
    assert chat.copilot_turn(tmp_path, 0, "/cg") is None
    add("tool.execution_start", toolName="ask_user", toolCallId="q", arguments={"question": "OK?"})
    pending = chat.copilot_turn(tmp_path, 0, "/cg")
    assert not pending["complete"] and "ask_user" in pending["reason"]
    add("tool.execution_complete", toolCallId="q", result={"content": "yes"})
    add("assistant.message", model="m", content="ready", turnId="2", phase="final_answer")
    assert chat.copilot_turn(tmp_path, 0, "/cg") is None
    add("assistant.turn_end", turnId="2")
    answer = chat.copilot_turn(tmp_path, 0, "/cg")
    assert answer["complete"] and answer["reply"] == "ready"
    assert answer["events"][0]["output"] == "yes"
    assert chat.copilot_turn(tmp_path, len(rows), "/cg") is None


def test_an_answer_of_claude_ends_the_turn_though_no_phase_marks_it(tmp_path):
    """As VS Code 1.151.1 recorded it with Claude Sonnet 5.5: no phase, and no tool asked for in the last message."""
    import window_chat as chat
    rows = [("user.message", {"content": "yes"}),
            ("assistant.message", {"content": "writing", "toolRequests": [{"name": "bash"}], "turnId": "0"}),
            ("assistant.turn_end", {"turnId": "0"}),
            ("assistant.message", {"content": "ready", "toolRequests": [], "turnId": "1"}),
            ("assistant.turn_end", {"turnId": "1"})]
    for seen in range(1, len(rows) + 1):
        (tmp_path / "events.jsonl").write_text("".join(
            json.dumps({"type": kind, "data": data}) + "\n" for kind, data in rows[:seen]), encoding="utf-8")
        answer = chat.copilot_turn(tmp_path, 0, "yes")
        assert (answer is None) == (seen < len(rows))
    assert answer["complete"] and answer["reply"] == "ready"


def test_a_question_after_a_message_without_a_tool_is_no_end(tmp_path):
    """A first message of a turn can ask for no tool, and the next one a question: nothing has ended yet (D706)."""
    import window_chat as chat
    rows = [("user.message", {"content": "yes"}),
            ("assistant.message", {"content": "one moment", "toolRequests": [], "turnId": "1"}),
            ("assistant.message", {"content": "", "toolRequests": [{"name": "ask_user"}], "turnId": "1"}),
            ("tool.execution_start", {"toolCallId": "q", "toolName": "ask_user", "arguments": {}}),
            ("assistant.turn_end", {"turnId": "1"})]
    for held in (rows, rows[:2] + rows[3:]):  # each sign of the question is enough
        (tmp_path / "events.jsonl").write_text("".join(
            json.dumps({"type": kind, "data": data}) + "\n" for kind, data in held), encoding="utf-8")
        answer = chat.copilot_turn(tmp_path, 0, "yes")
        assert not answer["complete"] and "ask_user" in answer["reason"], answer
    # Any other tool that starts after the message says the same.
    rows[2:4] = [("tool.execution_start", {"toolCallId": "r", "toolName": "read", "arguments": {}}),
                 ("tool.execution_complete", {"toolCallId": "r", "result": {"content": "pear"}})]
    (tmp_path / "events.jsonl").write_text("".join(json.dumps({"type": kind, "data": data}) + "\n" for kind, data in rows), encoding="utf-8")
    assert chat.copilot_turn(tmp_path, 0, "yes") is None


def test_failed_before_first_message_is_not_a_timeout(tmp_path):
    import window_chat as chat
    write(tmp_path / "conversation.json", {
        "lastTerminalTurn": {"turnId": "new", "outcome": "failed"}, "messages": []})
    answer = chat.posit_turn(tmp_path, None, "/cg")
    assert not answer["complete"] and answer["reason"] == "failed"


def test_posit_omits_hidden_summary():
    import window_chat as chat
    assert chat.answer_text([{"type": "text", "text":
        "ready\n\n<CONVERSATIONSUMMARY>Check</CONVERSATIONSUMMARY>"}]) == "ready"


def test_child_prompt_and_answer_cannot_end_the_parent_turn(tmp_path):
    import window_chat as chat
    rows = [
        ("user.message", None, {"content": "delegate"}),
        ("user.message", "child", {"content": "read"}),
        ("tool.execution_start", "child", {"toolName": "view", "toolCallId": "a"}),
        ("tool.execution_complete", "child", {"toolCallId": "a", "result": {"content": "pear"}}),
        ("assistant.message", "child", {"phase": "final_answer", "turnId": "1", "content": "pear"}),
        ("assistant.turn_end", "child", {"turnId": "1"}),
        ("assistant.message", None, {"phase": "final_answer", "turnId": "2", "content": "done"}),
        ("assistant.turn_end", None, {"turnId": "2"}),
    ]
    (tmp_path / "events.jsonl").write_text("".join(
        json.dumps({"type": kind, "agentId": agent, "data": data}) + "\n"
        for kind, agent, data in rows), encoding="utf-8")
    answer = chat.copilot_turn(tmp_path, 0, "delegate")
    assert answer["complete"] and answer["reply"] == "done"
    assert answer["events"][0]["subagent"] and answer["events"][0]["output"] == "pear"


def test_child_calls_follow_their_launch_before_the_next_parent_call():
    import window_chat as chat
    parent = [{"role": "assistant", "content": [
        {"type": "tool-call", "toolName": "launchSubagent", "toolCallId": "one"},
        {"type": "tool-call", "toolName": "bash", "toolCallId": "two"}]}]
    children = {"one": [{"name": "read", "subagent": True}]}
    events = chat.tool_events(parent, children=children)
    assert [e["name"] for e in events] == ["launchSubagent", "read", "bash"]


def test_second_editor_is_refused_even_between_turns(tmp_path, monkeypatch):
    import window_chat as chat
    first = tmp_path / "posit"
    first.mkdir()
    write(first / "live", {})
    write(tmp_path / "active", first.name)
    with pytest.raises(ValueError, match="another trial window"):
        chat.claim(tmp_path, tmp_path / "code")
    chat.claim(tmp_path, first)


@pytest.mark.parametrize("failure", ["timeout", "exception"])
def test_errors_and_timeouts_request_window_cleanup(tmp_path, monkeypatch, failure):
    import window_chat as chat
    from types import SimpleNamespace
    folder = tmp_path / "posit"
    folder.mkdir()
    args = SimpleNamespace(close=False)
    closed = []

    def fail(*unused):
        if failure == "exception":
            raise ValueError("failed")
        return {"reason": "Timed out"}

    monkeypatch.setattr(chat, "exchange", fail)
    monkeypatch.setattr(chat, "close_window", lambda path: closed.append(path))
    try:
        chat.trial(folder, args, {}, 0)
    except ValueError:
        assert failure == "exception"
    assert closed == [folder]


def usage(model, read, wrote):
    return {"id": 1, "message": {"role": "assistant", "content": [{"type": "text", "text": "inputTokens"}], "providerOptions": {
        "providerMetadata": {"positai": {"modelId": model, "usage": {"inputTokens": read, "outputTokens": wrote}}}}}}


def test_a_conversation_costs_each_call_at_the_price_of_its_own_model(tmp_path):
    """Re-check of #298, finding 7: a change of model gave the calls before it the new price."""
    import window_chat as chat
    child = tmp_path / "subagents" / "a"
    child.mkdir(parents=True)
    rows = [usage("claude-sonnet-5.5", 100_000, 1_000), usage("claude-haiku-5.5", 100_000, 2_000), usage("never-priced", 1_000, 0)]
    (tmp_path / "lm-messages.jsonl").write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    (child / "lm-messages.jsonl").write_text(json.dumps(usage("gpt-6.1-terra", 8_000, 0)), encoding="utf-8")
    (tmp_path / "usage-events.jsonl").write_text(json.dumps(
        {"modelId": "gpt-6.1-terra", "inputTokens": 8_000, "outputTokens": 0}), encoding="utf-8")
    assert chat.spent("posit", tmp_path) == 30.4  # 26 + 1.4 + 1 (the dearest price known), 1 and 1
    unpriced = {"providerMetadata": {"positai": {"modelId": "claude-haiku-4.5"}}}  # as Posit Assistant wrote them last summer
    for silent in ({"id": 9, "message": {"role": "assistant", "content": "x"}},
                   {"id": 9, "message": {"role": "assistant", "content": "x", "providerOptions": unpriced}}, usage("claude-haiku-5.5", 0, 5), usage("m", None, 5),
                   usage("m", 5, None)):  # check of #298, finding 2: an answer with no cost counted as free
        (child / "lm-messages.jsonl").write_text(json.dumps(silent), encoding="utf-8")
        with pytest.raises((KeyError, TypeError, ValueError)):
            chat.spent("posit", tmp_path)
    call = {"type": "session.usage_record", "data": {"usage": {"copilotUsage": {"tokenDetails": [
        {"batchSize": 1_000_000, "costPerBatch": 250_000_000_000, "tokenCount": 40_000}]}}}}
    (tmp_path / "events.jsonl").write_text("\n".join(map(json.dumps, [{"type": "user.message", "data": {}}, call, call])))
    assert chat.spent("copilot", tmp_path) == 20  # no end of the session: a stopped turn counts too


@pytest.mark.parametrize("limit", [None, "nan", "inf", "0", "-5"])
def test_a_message_to_a_paid_assistant_needs_a_real_limit(tmp_path, limit):
    done = subprocess.run([sys.executable, str(GATE / "window_chat.py"), "--host", "posit", "--project", str(tmp_path),
                           "--prompt-file", __file__, *(["--max-credits", limit] if limit else [])], capture_output=True, text=True)
    assert done.returncode == 2 and "credits" in done.stderr and not done.stdout


@pytest.mark.parametrize("end,costs,left,opened", [
    ("limit", [10, 39, 40.04], "stopped at 40.0 of 40 credits", 1), ("error", [10, 12], "no reply", 1),
    ("answer", [10, 12], None, 1), ("answer", [10, 41], "stopped at 41.0 of 40 credits", 1), ("time", [10, 13], "Timed out", 1),
    ("before", [40], "stopped at 40.0 of 40 credits", 0), ("unread", [10], "its cost cannot be read", 1),
    ("answer", [0], "its cost cannot be read", 1), ("again", [10, 10, 12], None, 1), ("again", [10], "its cost cannot be read", 1),
    ("lost", [0], "its cost cannot be read", 0), ("cancelled", [10, 12], "cancelled", 1), ("model", [10, 12], "Requested model", 1)])
def test_the_cost_is_watched_and_read_again_at_each_end_of_a_turn(tmp_path, monkeypatch, end, costs, left, opened):
    """Checks of #298 (P0): a conversation at its limit sent one more message, a turn past it passed as complete, one whose
    record nobody could read went on to its end, and one that went on passed on its old cost alone."""
    import window_chat as chat
    from types import SimpleNamespace
    folder, talk, prompt = tmp_path / "driver", tmp_path / "talk", tmp_path / "prompt.txt"
    folder.mkdir()
    prompt.write_text("/cg", encoding="utf-8")
    write(folder / "live", {"trusted": True, "app_version": "1", "posit": "1.2", "offered": ["m"]})
    old = end in ("before", "again", "lost")
    given, found, looks, windows = list(costs), iter([{talk: None} if old else {}]), [], []

    def spent(*_):
        looks.append(1)
        if end == "lost":
            raise ValueError("half a line")
        if end in ("error", "answer", "again", "cancelled", "model") and len(looks) == 1 + (end == "again"):
            write(folder / "response", {"reason": "no reply"} if end == "error" else {"sent": True})
        if end == "time":
            return costs[-1] if now[0] >= 24 else costs[0]  # the last cost came after the last look
        if end == "unread" and len(looks) > 1:
            raise ValueError("half a line")
        return given.pop(0) if len(given) > 1 else given[0]

    monkeypatch.setattr(chat, "open_window", lambda *_: windows.append(1))
    monkeypatch.setattr(chat, "live", lambda _: True)
    monkeypatch.setattr(chat, "sessions", lambda *_: next(found, {talk: None}).items())
    monkeypatch.setattr(chat, "spent", spent)
    said = {"complete": end != "cancelled", "reason": "cancelled", "model": "n" if end == "model" else "m", "effort": "medium"}
    monkeypatch.setattr(chat, "posit_turn", lambda *_: said)
    monkeypatch.setattr(chat.time, "sleep", lambda _: None)
    now = [0]
    monkeypatch.setattr(chat.time, "monotonic", lambda: now.__setitem__(0, now[0] + 2) or now[0])
    args = SimpleNamespace(host="posit", project=tmp_path, id="talk" if old else None, model="copilot/m", effort="",
                           prompt_file=prompt, timeout=300, max_credits=40)
    result = {"credits": 0, "sent": False, "id": None, "cost_known": False}
    answer = chat.exchange(folder, args, result, 900 if end != "time" else 24)
    assert (result["sent"], result["credits"], len(windows)) == (bool(opened), costs[-1], opened)
    assert result["id"] == (None if end == "lost" else "talk")
    ended = end in ("answer", "again", "model")  # check of #298 (P0): a turn that was stopped may still be in a call that costs
    assert result["cost_known"] is (ended and costs[-1] > (costs[0] if end == "again" else 0))
    assert end != "unread" or now[0] < 300  # after a minute without a cost, and not at the end of the time
    assert answer["complete"] if left is None else not answer.get("complete") and left in answer["reason"]


@pytest.mark.parametrize("response,chats,sent,known,why", [
    ({}, ["talk"], True, True, None), ({}, ["other", "talk"], True, False, "its cost cannot be read"),
    ({}, ["talk", "gone"], True, False, None),
    ({"reason": "Workspace trust required", "unsent": True}, [], False, False, "Workspace trust required")])
def test_a_cost_belongs_to_the_one_new_conversation_and_a_refusal_before_the_chat_sent_nothing(
        tmp_path, monkeypatch, response, chats, sent, known, why):
    """Check of #298 (P0, P1): the cost of another new conversation passed for the cost of the answer."""
    import window_chat as chat
    from types import SimpleNamespace
    folder, prompt, found = tmp_path / "driver", tmp_path / "prompt.txt", iter([{}])
    folder.mkdir()
    prompt.write_text("/cg", encoding="utf-8")
    write(folder / "live", {"trusted": True, "app_version": "1", "posit": "1.2", "offered": ["m"]})
    monkeypatch.setattr(chat, "open_window", lambda *_: write(folder / "response", response))
    monkeypatch.setattr(chat, "live", lambda _: True)
    here = {tmp_path / name: None for name in chats}
    monkeypatch.setattr(chat, "sessions", lambda *_: list(next(found, here).items()))
    monkeypatch.setattr(chat, "spent", lambda *_: 5)

    def turn(path, *_):
        if path.name == "talk":
            if "gone" in chats:  # the record of the answer is gone when its cost is read, and the other one is left
                here.pop(path)
            return {"complete": True, "model": "m", "effort": "medium"}

    monkeypatch.setattr(chat, "posit_turn", turn)
    monkeypatch.setattr(chat.time, "sleep", lambda _: None)
    args = SimpleNamespace(host="posit", project=tmp_path, id=None, model="copilot/m", effort="", prompt_file=prompt, timeout=30, max_credits=40)
    result = {"credits": 0, "sent": False, "id": None, "cost_known": False}
    answer = chat.exchange(folder, args, result, chat.time.monotonic() + 30)
    assert (result["sent"], result["cost_known"]) == (sent, known) and (why or "None") in str(answer.get("reason"))


def test_windows_has_no_user_number(monkeypatch):
    """GitHub's Windows, 26 December: the name of the folder of the test windows asked for one."""
    import window_chat as chat
    monkeypatch.delattr(chat.os, "getuid", raising=False)
    assert chat.windows().name == "trial-windows-0"


@pytest.mark.skipif(sys.platform == "win32", reason="the lock needs macOS or Linux")
def test_a_window_by_hand_and_a_paid_trial_share_one_place(tmp_path, monkeypatch, capsys):
    """Last check of #298 (P1): the window started while a trial held the lock."""
    import window_chat as chat
    monkeypatch.setattr(chat, "LOCK", tmp_path / "lock")
    monkeypatch.setattr(chat, "windows", lambda: tmp_path / "windows")
    monkeypatch.setattr(chat, "run", lambda *_: {"complete": True})
    held = chat.only_paid_trial()
    for more, runs in (([], False), (["--place", str(held.fileno())], True), (["--close"], True)):
        monkeypatch.setattr(sys, "argv", ["x", "--host", "copilot", "--project", str(tmp_path), "--max-credits", "40", *more])
        chat.main()
        answer = json.loads(capsys.readouterr().out)
        assert answer["complete"] is runs and ("another paid trial" in answer.get("reason", "")) is not runs
    held.close()
    mark = chat.window_folder(chat.argparse.Namespace(host="copilot", project=tmp_path.resolve())) / "live"
    mark.parent.mkdir(parents=True)
    mark.touch()  # narrow check of #298 (P1): a window left open by a trial that was stopped took a new conversation
    for more, runs in (([], False), (["--id", "talk"], True)):
        monkeypatch.setattr(sys, "argv", ["x", "--host", "copilot", "--project", str(tmp_path), "--max-credits", "40", *more])
        chat.main()
        assert json.loads(capsys.readouterr().out)["complete"] is runs


def test_a_tool_before_the_first_text_of_the_same_message_is_seen(tmp_path):
    """Re-check of #298, finding 4 (P0): a tool call and then the warning in one message passed for the warning first."""
    import window_chat as chat
    text, tool = {"type": "text", "text": "Hello."}, {"type": "tool-call", "toolCallId": "x", "toolName": "read", "input": {}}
    hidden = {"type": "text", "text": "<CONVERSATIONSUMMARY>x</CONVERSATIONSUMMARY>"}
    write(tmp_path / "conversation.json", {"lastTerminalTurn": {"turnId": "t", "outcome": "completed"}, "root": {"metadata": {}},
                                           "messages": [{"lmMessageIds": [0]}, {"lmMessageIds": [1, 2]}]})
    for first, tools_first in (([text, tool], False), ([tool, text], True), ([tool], True), ([hidden, tool, text], True), ("Hello.", False)):
        (tmp_path / "lm-messages.jsonl").write_text("\n".join(json.dumps({"id": i, "message": {"role": role, "content": body}})
            for i, (role, body) in enumerate([("user", "hi"), ("assistant", first), ("assistant", "Done.")])), encoding="utf-8")
        assert chat.posit_turn(tmp_path, None, "hi")["tools_first"] is tools_first, first
