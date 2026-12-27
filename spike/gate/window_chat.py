"""Run one turn in a disposable macOS trial folder. See window-driver/README.md."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

POSIT = Path.home() / ".posit/assistant/workspaces"
COPILOT = Path.home() / ".copilot/session-state"
PAID = ("copilot", "posit")  # these bill each token to the maintainer (D662)
# Credits for a million tokens on the GitHub Copilot sign-in, a US cent each: read new, written. Grok's are those of a
# conversation above 200,000 tokens.
PRICES = {"claude-sonnet-5.5": (250, 1000), "claude-haiku-5.5": (13, 50), "gpt-6.1-terra": (125, 500),
          "gpt-6.3-astra": (1000, 4000), "gemini-4-neon": (300, 1500), "gemini-4-carbon": (400, 2000),
          "gemini-4-hydrogen": (150, 750), "grok-4.7": (400, 1200), "mai-code-2": (50, 250), "mai-code-2-flash": (5, 25)}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]


def workspace(root, project):
    for file in root.glob("*/workspace.json"):
        try:
            if read(file).get("path") == str(project):
                return file.parent
        except (OSError, ValueError):
            continue


def event(name, args, child=False):
    return dict(name=name, input=args, output=None, failed=False,
                subagent=child or name in ("launchSubagent", "task", "runSubagent"))


def tool_events(messages, child=False, children=None):
    """Each tool call in order. The calls of a separate agent follow the call that started it."""
    calls = {}
    for msg in messages:
        for part in msg.get("content", []):
            if not isinstance(part, dict):
                continue
            key = part.get("toolCallId")
            if part["type"] == "tool-call":
                calls[key] = event(part.get("toolName"), part.get("input"), child)
            elif part["type"] == "tool-result" and key in calls:
                out = part.get("output")
                calls[key]["output"] = out.get("value", out) if isinstance(out, dict) else out
                calls[key]["failed"] = isinstance(out, dict) and str(out.get("type")).startswith("error")
    ordered = []
    for key, call in calls.items():
        ordered.append(call)
        ordered.extend((children or {}).get(key, []))
    return ordered


def messages(folder, nodes):
    by_id = {r["id"]: r["message"] for r in lines(folder / "lm-messages.jsonl")}
    return [by_id[i] for node in nodes for i in node["lmMessageIds"]]


LOCK = Path(tempfile.gettempdir()) / "cg-paid-trial.lock"


def only_paid_trial(place=None, own=None):
    """Hold the one place for a paid trial on this machine (D674), until the program ends. A trial script hands the place
    it holds to this program as an open file: locking that file again works for it alone. No place is given while a trial
    window may still be open, except to go on in that window (`own`)."""
    try:
        import fcntl
    except ImportError:  # Windows
        raise ValueError("paid trials cannot run on Windows: nothing there keeps a second one from starting")
    held = LOCK.open("w") if place is None else os.fdopen(place, "w", closefd=False)
    if not os.path.samestat(os.fstat(held.fileno()), LOCK.stat()):
        raise ValueError("--place names another file than the lock of the paid trials")
    try:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise ValueError("another paid trial runs on this machine: wait until it ends")
    for mark in [file for name in ("live", "opening") for file in windows().glob(f"*/{name}")] if place is None else []:
        if mark.parent != own:
            raise ValueError(f"a trial window may still be open: close it, and delete {mark} if it stays")
    return held


def windows():
    """Where the trial windows leave a sign that they are open."""
    return Path(tempfile.gettempdir()) / f"trial-windows-{getattr(os, 'getuid', int)()}"  # Windows has no such number


def window_folder(args):
    key = hashlib.sha256(str(args.project).encode()).hexdigest()
    return windows() / f"{'posit' if args.host == 'posit' else 'code'}-{key}"


def credit_limit(text):
    value = float(text)
    if not 0 < value < math.inf:  # nan is refused here too
        raise argparse.ArgumentTypeError("a number of credits above zero")
    return value


def spent(host, folder):
    """The credits a conversation has cost so far, its separate agents and a turn that was stopped included. Copilot
    records the price of each call. Posit Assistant counts the tokens of each call, and not which of them the model had
    read before, so all count as new: the most the conversation can have cost. An error when a call names no cost."""
    def cost(value, model=None):
        if isinstance(value, list):
            return sum(cost(part, model) for part in value)
        if not isinstance(value, dict):
            return 0
        model = value.get("modelId", model)
        if "costPerBatch" in value:
            return value["costPerBatch"] * value["tokenCount"] / value["batchSize"] / 1e9
        if "inputTokens" in value:
            if not value["inputTokens"]:
                raise ValueError("a call that read nothing")
            new, written = PRICES.get(model, max(PRICES.values()))
            return (value["inputTokens"] * new + value["outputTokens"] * written) / 1e6
        return sum(cost(part, model) for part in value.values())

    if host == "copilot":
        records = [row["data"]["usage"]["copilotUsage"]["tokenDetails"] for row in lines(folder / "events.jsonl")
                   if row["type"] == "session.usage_record"]
    else:
        told = [row["message"]["providerOptions"]["providerMetadata"]["positai"] for file in folder.rglob("lm-messages.jsonl")
                for row in lines(file) if row["message"]["role"] == "assistant"]
        records = [{"modelId": call.get("modelId"), "usage": call["usage"]} for call in told]
        records += [row for file in folder.rglob("usage-events.jsonl") for row in lines(file)]
    return cost(records)


def answer_text(body):
    """What the person sees of one message."""
    text = body if isinstance(body, str) else "".join(
        p["text"] for p in body if p["type"] == "text")
    return re.sub(r"<CONVERSATIONSUMMARY>.*?</CONVERSATIONSUMMARY>", "", text,
                  flags=re.S).strip() or None


def posit_turn(folder, previous, prompt):
    record = read(folder / "conversation.json")
    end = record.get("lastTerminalTurn") or {}
    if not end.get("turnId") or end["turnId"] == previous:
        return None
    nodes = [n for n in record["messages"] if n.get("isActive", True)]
    if not nodes and end.get("outcome") != "completed":
        return dict(complete=False, reason=end.get("outcome") or "No turn outcome")
    if len(nodes) < 2:
        return None
    rows = messages(folder, nodes[-2:])
    if rows[0]["role"] != "user" or rows[0]["content"] != prompt:
        return None
    model = record["root"]["metadata"].get("model") or {}  # the settings; which model answered is in each answer's record
    named = [(((row.get("providerOptions") or {}).get("providerMetadata") or {}).get("positai") or {}).get("modelId")
             for row in rows[1:] if row["role"] == "assistant"]
    name = None
    if named and all(named):
        name = ", ".join((model["providerId"] + "/" if model.get("providerId") else "") + one for one in dict.fromkeys(named))
    calls = tool_events(rows)
    if any(c["subagent"] for c in calls):
        ui = lines(folder / "ui-messages.jsonl")
        body = next((r["content"] for r in reversed(ui) if r["nodeId"] == nodes[-1]["id"]), [])
        children = {}
        links = re.findall(r'<SUBAGENT ID="([a-f0-9-]+)"[^>]*? CALL="([^"]+)"', "".join(body))
        for key, call in dict.fromkeys(links):
            child = folder / "subagents" / key
            tree = read(child / "conversation.json")
            children[call] = tool_events(messages(child, tree["messages"]), True)
        calls = tool_events(rows, children=children)
    said = [row["content"] for row in rows[1:] if row["role"] == "assistant"]
    # The whole turn, as the person reads it: a text can stand before the last tool call.
    reply = "\n\n".join(filter(None, map(answer_text, said))) or None
    if not said or not answer_text(said[-1]):
        reply = None  # it ended on a tool call, or on nothing: no answer
    # The parts in the order the person sees them: True for a tool call, False for a text.
    parts = [part["type"] == "tool-call" for body in said for part in ([{"type": "text", "text": body}] if isinstance(body, str) else body)
             if part["type"] == "tool-call" or part["type"] == "text" and answer_text([part])]
    ok = end.get("outcome") == "completed"
    return dict(complete=ok, reason=None if ok else end.get("outcome") or "No turn outcome", tools_first=parts[:1] == [True],
                reply=reply, events=calls, model=name, effort=model.get("thinkingEffort"))


def copilot_turn(folder, previous, prompt):
    rows = lines(folder / "events.jsonl")[previous:]
    start = next((i for i, r in enumerate(rows) if r["type"] == "user.message"
                  and not r.get("agentId")), None)
    if start is None or rows[start]["data"]["content"] != prompt:
        return None
    calls = {}
    answer = dict(complete=False, reply=None, model=None, effort=None, events=[])
    final = None
    pending = set()
    for row in rows[start + 1:]:
        kind, data = row["type"], row["data"]
        if row.get("agentId") and kind not in ("tool.execution_start", "tool.execution_complete"):
            continue
        key = data.get("toolCallId")
        if kind == "assistant.message":
            answer["model"] = data.get("model")
            answer["effort"] = data.get("reasoningEffort")
            # GPT models mark their last message. Claude's carry no mark: there it is the one that asks for no tool.
            if data.get("phase") == "final_answer" or "phase" not in data and data.get("toolRequests") == [] and data.get("content"):
                final = data.get("turnId")
                answer["reply"] = data.get("content")
            elif data.get("toolRequests"):  # it went on after all
                final = answer["reply"] = None
        elif kind == "tool.execution_start":
            call = event(data.get("toolName"), data.get("arguments"), bool(row.get("agentId")))
            calls[key] = call
            answer["events"].append(call)
            if not row.get("agentId"):  # it went on after all
                final = answer["reply"] = None
            if call["name"] == "ask_user":
                pending.add(key)
        elif kind == "tool.execution_complete" and key in calls:
            pending.discard(key)
            calls[key]["output"] = (data.get("result") or {}).get("content")
        elif kind == "assistant.turn_end" and final and data.get("turnId") == final and not pending:
            return dict(answer, complete=True)
        elif kind in ("abort", "session.error", "session.shutdown", "user.message"):
            return dict(answer, reason=kind)
    if pending:
        return dict(answer, reason="ask_user pending. Send the answer with --id to continue")


def sessions(host, project):
    if host == "posit":
        root = workspace(POSIT, project)
        if root:
            for file in root.glob("*/conversation.json"):
                end = read(file).get("lastTerminalTurn") or {}
                yield file.parent, end.get("turnId")
    elif host == "copilot":
        for file in COPILOT.glob("*/events.jsonl"):
            try:
                with file.open(encoding="utf-8") as stream:
                    first = json.loads(stream.readline())
                    if first["data"].get("context", {}).get("cwd") == str(project):
                        yield file.parent, 1 + sum(1 for _ in stream)
            except (ValueError, OSError, KeyError):
                continue


def live(folder):
    marker = folder / "live"
    return marker.exists() and time.time() - marker.stat().st_mtime < 3


def open_window(folder, args):
    if live(folder):
        return
    if (folder / "live").exists() or (folder / "opening").exists():
        raise ValueError("Trial window is not responding")
    (folder / "close").unlink(missing_ok=True)
    for name in ("package.json", "index.js"):
        shutil.copyfile(Path(__file__).with_name("window-driver") / name, folder / name)
    (folder / "project").write_text(str(args.project), encoding="utf-8")
    app = "Positron" if args.host == "posit" else "Visual Studio Code"
    binary = Path("/Applications") / (app + ".app") / "Contents/Resources/app/bin/code"
    options = [] if args.host == "posit" else ["--disable-workspace-trust"]
    if args.host == "posit":
        # 1.16.1 ranks Sonnet 5.5 first on a new Copilot account. An explicit
        # workspace default wins over both the focused and remembered model.
        provider, model = (args.model or "copilot/claude-sonnet-5.5").split("/", 1)
        settings = {"assistant.defaultModel.provider": provider,
                    "assistant.defaultModel.id": model}
        settings["assistant.defaultModel.thinkingEffort"] = args.effort or "medium"
        config = args.project / ".vscode" / "settings.json"
        if config.parent.is_symlink() or config.is_symlink():
            raise ValueError("Expected local trial settings")
        config.parent.mkdir(exist_ok=True)
        if not config.exists():
            with config.open("x", encoding="utf-8") as stream:
                json.dump(settings, stream)
            with (args.project / ".git/info/exclude").open("a", encoding="utf-8") as stream:
                stream.write("/.vscode/settings.json\n")  # the trial's own file, no change of the project
        elif read(config) != settings:
            raise ValueError("Existing workspace settings differ from the trial settings")
    opening = folder / "opening"
    opening.touch()
    try:
        subprocess.Popen([binary, "--new-window", *options, f"--extensionDevelopmentPath={folder}",
                          args.project], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         env={k: v for k, v in os.environ.items() if k != "OPENROUTER_API_KEY"})
    except OSError:
        opening.unlink(missing_ok=True)
        raise


def claim(root, folder):
    active = root / "active"
    if active.exists() and read(active) != folder.name:
        other = root / read(active)
        if (other / "live").exists() or (other / "opening").exists():
            raise ValueError("Close another trial window before starting this project")
    active.write_text(json.dumps(folder.name), encoding="utf-8")


def close_window(folder):
    # A separate signal also reaches a busy driver or one still starting up.
    (folder / "close").touch()
    deadline = time.monotonic() + 12
    while (folder / "live").exists() or (folder / "opening").exists():
        if time.monotonic() >= deadline:
            raise ValueError("Window close not confirmed. Check the trial window")
        time.sleep(.2)


def trial(folder, args, result, deadline):
    keep = False
    try:
        if args.close:
            return dict(closed=True)
        answer = exchange(folder, args, result, deadline)
        # A question is an open trial. The caller sends its answer with --id.
        keep = answer.get("complete") or str(answer.get("reason")).startswith("ask_user pending")
        return answer
    finally:
        if not keep:
            close_window(folder)


def run(args, result, deadline):
    if not args.project.is_dir() or not (args.project / ".git").exists():
        raise ValueError("Expected a disposable Git project")
    import fcntl
    root, folder = windows(), window_folder(args)
    root.mkdir(mode=0o700, exist_ok=True)
    folder.mkdir(mode=0o700, exist_ok=True)
    with (root / "lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        claim(root, folder)
        return trial(folder, args, result, deadline)


def exchange(folder, args, result, deadline):
    command = folder / "command"
    response = folder / "response"
    current = folder / "current"
    if not args.prompt_file:
        raise ValueError("Missing --prompt-file")
    prompt = args.prompt_file.read_text(encoding="utf-8").strip()
    if not prompt:
        raise ValueError("Empty prompt")
    before = dict(sessions(args.host, args.project))
    target = next((p for p in before if p.name == args.id), None)
    if args.id and not target:
        raise ValueError("Conversation does not belong to this project")
    if args.id and args.host == "copilot" and (
            not live(folder) or not current.exists() or read(current) != args.id):
        raise ValueError("Copilot can only continue the active trial conversation")
    if args.effort and args.host != "posit":
        raise ValueError("This window has no verified effort control")
    if args.model and not re.fullmatch(r"[^/]+/[^/]+", args.model):
        raise ValueError("Expected PROVIDER/ID")
    if args.host == "posit" and not args.id:
        args.model = args.model or "copilot/claude-sonnet-5.5"
        args.effort = args.effort or "medium"
    command.unlink(missing_ok=True)
    response.unlink(missing_ok=True)
    sent, look, blind, first = False, 0, 0, 0

    def over(looks=1):
        """Read what the conversation has cost: before the message, every five seconds, and at each end of the turn, there
        for up to ten seconds until the turn has a cost of its own. Why the turn must stop, else None: the limit, or no
        cost that can be read, at an end or for a minute."""
        nonlocal blind
        if args.host not in PAID:
            return None
        for n in range(looks):
            try:  # two new conversations: nobody can say which cost belongs to the answer
                path, = [target] if target else [p for p, _ in sessions(args.host, args.project) if p not in before]
                result.update(id=path.name, credits=spent(args.host, path))
                blind = 0
            except (OSError, ValueError, KeyError, TypeError):  # no record yet, or it is being written
                blind += 1
            if result["credits"] >= args.max_credits:
                return dict(complete=False, reason=f"stopped at {result['credits']:.1f} of {args.max_credits:g} credits")
            if looks == 1 and blind < 12 or not blind and result["credits"] > first:
                return None
            time.sleep(.5)
        return dict(complete=False, reason="stopped: its cost cannot be read")

    if target and args.host in PAID:  # no message to a conversation whose cost so far is not known, or is at the limit
        stop = over(20)
        if stop:
            return stop
        first = result["credits"]
    open_window(folder, args)
    while time.monotonic() < deadline:
        time.sleep(.4)
        if sent and time.monotonic() > look:  # a turn can go on for an hour
            look = time.monotonic() + 5
            stop = over()
            if stop:
                return stop
        if not sent:
            if not live(folder):
                continue
            state = read(folder / "live")
            if not state.get(args.host) and state["trusted"]:
                continue
            result.update(app_version=state["app_version"], extension_version=state[args.host])
            if (not args.id and args.host == "posit"
                    and args.model.startswith("copilot/") and state["trusted"]):
                if not state.get("offered"):
                    continue
                if args.model.split("/", 1)[1] not in state["offered"]:
                    return dict(reason="Copilot model unavailable")
            temp = folder / "pending"
            temp.write_text(json.dumps(dict(host=args.host, prompt=prompt, id=args.id,
                                            idle=args.timeout, model=args.model, effort=args.effort)),
                            encoding="utf-8")
            temp.replace(command)
            sent = result["sent"] = True
        if not response.exists():
            continue
        if read(response).get("unsent"):  # the editor refused before it called the chat
            result["sent"] = False
            return read(response)
        if read(response).get("reason"):
            stop = over(20)
            return dict(read(response), **({"reason": f"{read(response)['reason']}; {stop['reason']}"} if stop else {}))
        try:
            candidates = [target] if target else [p for p, _ in sessions(args.host, args.project)
                                                   if p not in before]
            for path in candidates:
                parse = posit_turn if args.host == "posit" else copilot_turn
                answer = parse(path, before.get(path, 0), prompt)
                if answer:
                    ended = answer["complete"]  # the editor says so: a turn that was cancelled may still be in a call that costs
                    result["id"] = path.name
                    current.write_text(json.dumps(path.name), encoding="utf-8")
                    if (answer["complete"] and args.model and
                            answer["model"] not in (args.model, args.model.split("/", 1)[1])):
                        answer.update(complete=False, reason="Requested model not confirmed")
                    if answer["complete"] and args.effort and answer["effort"] != args.effort:
                        answer.update(complete=False, reason="Requested effort not confirmed")
                    answer.update(over(20) or {})
                    result["cost_known"] = ended and not blind and result["id"] == path.name and result["credits"] > first
                    return answer
        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            continue  # The editor may still be appending the turn.
    command.unlink(missing_ok=True)
    return sent and over(20) or dict(reason="Timed out waiting for the window or a terminal turn")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True, choices=["posit", "copilot", "kilo"])
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--id")
    parser.add_argument("--model")
    parser.add_argument("--effort")
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--prompt-file", type=Path)
    parser.add_argument("--close", action="store_true")
    parser.add_argument("--max-credits", type=credit_limit, help="the most the whole conversation may cost")
    parser.add_argument("--place", type=int, help="the open lock file of the trial script that calls this")
    args = parser.parse_args()
    if args.host in PAID and not args.close and not args.max_credits:
        parser.error("Copilot and Posit Assistant are paid by use: name the most the conversation may cost with --max-credits")
    args.project = args.project.resolve()
    start = time.monotonic()
    result = dict(host=args.host, app_version=None, extension_version=None, model=None,
                  effort=None, id=None, complete=False, reply=None, events=None, sent=False, credits=0, cost_known=False)
    try:
        own = window_folder(args) if args.id else None  # a new conversation starts in no window that is still open
        place = only_paid_trial(args.place, own) if args.host in PAID and not args.close else None
        result.update(run(args, result, start + args.timeout))
        del place
    except (OSError, ValueError, KeyError, ImportError) as exc:
        result["reason"] = str(exc) if type(exc) is ValueError else type(exc).__name__
    result["seconds"] = round(time.monotonic() - start, 2)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
