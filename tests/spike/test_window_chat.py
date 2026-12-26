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
    (tmp_path / "lm-messages.jsonl").write_text("".join(
        json.dumps({"id": i, "message": {"role": role, "content": body}}) + "\n"
        for i, (role, body) in enumerate(rows)), encoding="utf-8")
    assert chat.posit_turn(tmp_path, "old", "read") is None
    turn["lastTerminalTurn"]["turnId"] = "new"
    write(tmp_path / "conversation.json", turn)
    assert chat.posit_turn(tmp_path, "old", "other") is None
    answer = chat.posit_turn(tmp_path, "old", "read")
    assert answer["complete"] and answer["reply"] == "I read it.\n\npear" and not answer["tools_first"]
    assert (answer["model"], answer["effort"]) == ("copilot/m", "high")
    assert answer["events"] == [{"name": "read", "input": {"file_path": "word"},
                                  "output": "pear", "subagent": False, "failed": False}]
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
                           "--project", str(tmp_path / "missing"), "--prompt-file", __file__],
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
    assert [e["name"] for e in chat.tool_events(parent, children=children)] == [
        "launchSubagent", "read", "bash"]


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


def test_tokens_of_a_turn_are_added_up_with_those_of_its_separate_agents():
    import window_chat as chat
    said = {"role": "assistant", "content": "hi", "providerOptions": {"databot": {"usage": {
        "inputTokens": 10, "outputTokens": 2, "totalTokens": 12, "cacheReadTokens": 0}}}}
    assert chat.tokens([[{"role": "user", "content": "x"}, said, said], [said]]) == {"read": 30, "wrote": 6}
    assert chat.tokens([[{"role": "assistant", "content": [{"type": "text", "text": "inputTokens"}]}]]) == {"read": 0, "wrote": 0}
