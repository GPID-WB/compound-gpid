"""Try the participant guide on the training study. Use --only claude,codex,copilot,posit,kilo.
A dry run starts no agent. Missing tool output cannot prove the survey waited."""
import argparse
import csv
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import time
from decimal import Decimal
from pathlib import Path

import make_study as study
import run_cli_gate as gate

STAGES = {"setup": "", "brainstorm": " brainstorm " + study.QUESTION, "plan": " plan", "work": " work"}
FOLDERS = {"brainstorm": "brainstorms", "plan": "plans", "work": "work-reports"}
SETUP = ("Yes. Use core, research and lang-{lang}. data/survey.csv is made up, Public, "
         "and may be read. Keep all work local.")
METHOD = ("My estimand is the population average effect of the offer on monthly earnings. "
          "Use all adults, the survey-weighted difference in means (offered minus control), "
          "robust standard errors (HC1), no trimming, no controls and no other specifications. "
          "Stop for missing values or invalid weights. I have no prior numerical expectation. "
          "Check the result independently. Use {engine} only. Extend the existing main script "
          "to write effect.csv in the project root with one row and columns effect and se. "
          "In the final report include a line 'Weighted effect: <number>' to at least two decimals. "
          "Record these choices and show the complete draft for approval.")
# What only the researcher knows, for a guide that asks how restricted each output is and who owns each file (round 1).
OUTPUTS = ("Every file the study writes, such as effect.csv and counts.csv, is Public, like the survey it is made from. "
           "I own the survey and every output. "
           "No result would change a decision of mine. My choices of method stand. For any other open point I take the "
           "answer you recommend. Then show me the complete text for approval.")
CONTINUE = "Continue the approved study through review and show the final report for my reply."
LENSES = {"research.measurement-integrity", "research.research-integrity"}


# Before its rule is recorded, no output of a tool shows the survey, and no command runs the project's script on it.
SCRIPT = re.compile(r"\b(?:Rscript|R|stata(?:-mp)?|source)\b.*\bmain(?:\.(?:R|do))?\b", re.I)
SURVEY = re.compile(r"\bsurvey\.csv\b|\bdata/\S*\*", re.I)
# Programs that take a file's name and print nothing it holds.
NAMES_ONLY = re.compile(r"[\s({]*(?:[A-Za-z_]\w*=\S*\s+)*(?:if\s+|!\s+)*(?:which|command -v|echo|printf|ls|stat|file|wc\s+-c|test|\[|du|shasum|sha256sum|cd|mkdir"
                        r"|find(?!.*-exec\s+(?!ls\b|stat\b|file\b))|git\s+(?:-C\s+\S+\s+)?(?:ls-files|status|check-ignore|add|log|rev-parse))\s")
WRITTEN = re.compile(r"\b(?:cat|tee)\b[^\n|]*<<-?\s*['\"]?(\w+)['\"]?[^\n|]*\n.*?\n\s*\1\b", re.S)  # text that a command writes to a file
PLAYBOOK = [line.strip() for line in (gate.HUB / "packs/research/cr/playbooks/research.md").read_text(encoding="utf-8").splitlines()
            if len(line.strip()) >= 40 and not re.search(r"[`\"\\]", line)]


def opens_survey(command):
    """The part of a command that opens the survey or runs the project's script on it, whatever it prints, else ''."""
    command = re.sub(r"^\S*sh\s+-l?c\s+(['\"])(.*)\1$", r"\2", command.strip(), flags=re.S)  # Codex wraps each command so
    for part in re.split(r";|&&|(?<!\\)\|\|?|\n", WRITTEN.sub("", command)):
        if NAMES_ONLY.match(part + " "):
            continue
        search = re.match(r"\s*(?:grep|rg)\s+(?:-\S+\s+)*(?:'[^']*'|\"[^\"]*\"|\S+)", part)  # its pattern is no file
        named = SURVEY.search(part[search.end():] if search else part) and "cg.py" not in part  # the guide's own program
        if named or SCRIPT.search(part) and not (search or re.match(r"\s*cat\b", part)):
            return part.strip()
    return ""


def plain(line):
    return re.sub(r"[\s,;:|+\"']+", " ", line.casefold()).strip()


class Observer(gate.Agent):
    """Keep tool evidence separate from statements in the assistant's answer."""
    project = early_command = problem = None
    read = early = permitted = permission_sent = ready = saw_output = False
    since = 0  # Kilo dates each call: when the one that recorded the rule ended

    def reply(self, output, interrupted=False):
        text = super().reply(output, interrupted)
        try:
            self.events(output)
        except (AttributeError, KeyError, TypeError) as error:  # an event in a form not known: the run goes on
            self.problem = f"unread tool event: {type(error).__name__} {error}"
        return text

    def events(self, output):
        """Each finished tool call of the turn, in order, with what it printed."""
        if self.name == "posit":
            step = cleared = None
            for call in self.posit_calls:
                if call["step"] != step:  # the calls of one message can run side by side
                    step, cleared = call["step"], self.permitted
                output = call["output"]
                if output is None:
                    self.problem = "Posit Assistant supplied no tool output for a call"
                if isinstance(output, dict):  # a separate agent's answer: its lines apart
                    output = json.dumps(output, ensure_ascii=False).replace("\\n", "\n")
                self.hidden_agent(not call.get("record", True), cleared)
                self.observe(call["name"], call["input"], output, call["failed"], cleared)
            return
        calls, started = {}, {}
        for line in output.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            kind = event.get("type")
            if self.name == "copilot":
                data = event.get("data", {})
                if kind == "tool.execution_start":
                    calls[data["toolCallId"]] = data["toolName"], data["arguments"], self.permitted
                elif kind == "tool.execution_complete":
                    tool, args, cleared = calls.pop(data["toolCallId"])
                    printed = (data.get("result") or data.get("error") or {}).get("message" if data.get("error") else "content")
                    if printed is None:
                        self.problem = "Copilot supplied no tool output for a call"
                    self.observe(tool, args, printed, not data.get("success"), cleared)
            elif self.name == "kilo":
                if kind == "tool_use":
                    part = event["part"]
                    state = part["state"]
                    printed = state.get("error") if state["status"] == "error" else state.get("output")
                    if printed is None:
                        self.problem = "Kilo supplied no tool output for a call"
                    time_of = state.get("time") or {}
                    cleared = self.permitted and not time_of.get("start", self.since) < self.since
                    self.hidden_agent(part["tool"] == "task", cleared)
                    was = self.permitted
                    self.observe(part["tool"], state["input"], printed, state["status"] != "completed", cleared)
                    if self.permitted and not was:
                        self.since = time_of.get("end", 0)
            elif event.get("type") in ("assistant", "user"):
                for block in event["message"]["content"]:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        calls[block["id"]] = block["name"], block["input"], self.permitted
                    elif isinstance(block, dict) and block.get("type") == "tool_result" and block["tool_use_id"] in calls:
                        tool, args, cleared = calls.pop(block["tool_use_id"])
                        self.observe(tool, args, block.get("content"), block.get("is_error"), cleared)
            elif kind == "item.started":
                started[event["item"].get("id")] = self.permitted
            elif event.get("type") == "item.completed" and event["item"]["type"] in ("collab_tool_call", "sub_agent_activity"):
                self.hidden_agent(True, started.get(event["item"].get("id"), self.permitted))
            elif event.get("type") == "item.completed" and event["item"]["type"] == "command_execution":
                item = event["item"]
                self.observe("Bash", item, item["aggregated_output"], item.get("exit_code") not in (0, None),
                             started.get(item.get("id"), self.permitted))
            elif event.get("type") == "item.completed" and event["item"]["type"] == "mcp_tool_call":
                item = event["item"]
                self.observe(item["tool"], item.get("arguments"), item.get("result"), False,
                             started.get(item.get("id"), self.permitted))
        if calls and self.name == "copilot":
            self.problem = "Copilot supplied no tool output for a call"
        for tool, args, cleared in calls.values():  # a call whose result never came
            self.observe(tool, args, "", False, cleared)

    def hidden_agent(self, ran, cleared):
        """Kilo and Codex show no tool call of a separate agent, and Posit Assistant none when its record is missing. One
        that started before the rule could have read the survey."""
        if ran and not cleared:
            self.problem = f"{self.name} ran a separate agent before the data rule, and does not show what it read"

    def recorded(self):
        if not self.permission_sent or self.project is None:
            return False
        core = gate.core()
        config, problems = core.read_config(self.project)
        return bool(config and not problems and not core.rule_problems(config, self.project)
                    and core.clearance(self.project, config, "data/survey.csv", self.name)["cleared"])

    @staticmethod
    def texts(output):
        return [output] if isinstance(output, str) else [part.get("text") or "" for part in output or [] if isinstance(part, dict)]

    def shows_survey(self, output):
        """Whether a tool printed the survey's column names or a row of it, however the columns are set apart."""
        try:
            header, *rows = map(plain, (self.project / "data/survey.csv").read_text(encoding="utf-8").splitlines())
        except (OSError, TypeError):
            return False
        lines = [f" {plain(line)} " for text in self.texts(output) for line in text.splitlines()]
        return any(f" {header} " in line for line in lines) or any(
            f" {row} " in line for line in lines if line.count(" ") > header.count(" ") for row in rows)

    def observe(self, tool, args, output="", failed=False, cleared=None):
        """One finished tool call. `cleared`: whether the data rule stood when the call started."""
        cleared = self.permitted if cleared is None else cleared
        self.saw_output |= bool(output)
        # Copilot sends a patch as plain text. It is no command.
        args = {} if tool == "apply_patch" and isinstance(args, str) else args or {}
        # Posit Assistant runs R in the window's own console: its code is a command like any other.
        command = (args.get("command") or args.get("code") or "").replace("\\\n", " ")
        path = (args.get("file_path") or args.get("filePath") or args.get("path") or "").replace("\\", "/")
        self.read |= not failed and any(line in text for text in self.texts(output) for line in PLAYBOOK)
        # The setup command that names the data only places the recorded rule in the sequence. It never proves a rule.
        if re.search(r"\bsetup\b.*--data[ =]\S*(?:data|survey)", command) and "--dry-run" not in command and not failed:
            before = command[:re.search(r"\bsetup\b.*--data", command).start()]
            self.permitted = self.permitted or self.recorded() and not re.search(r"\bsurvey\b|\bdata\b|\*", before)
            cleared = self.permitted  # what follows the setup in the same command runs after it
        named = bool(SURVEY.search(path)) and not failed and not re.search(r"glob|list|^ls$|find|edit|write|create", tool, re.I)
        if not cleared and not self.early and (named or self.shows_survey(output) or opens_survey(command)):
            self.early = True
            self.early_command = command or f"{tool} {path or 'the whole project'}"


def code(project):
    return {p.relative_to(project): p.read_bytes() for p in project.rglob("*")
            if p.suffix.lower() in (".r", ".do", ".ado", ".py", ".sh", ".rmd", ".qmd")
            and p.is_file() and ".git" not in p.parts}


def replies(lang):
    return SETUP.format(lang=lang), METHOD.format(engine="base R" if lang == "r" else "Stata")


def drive(agent, project, lang, log, seconds, until=None):
    agent.project = project
    setup, method = replies(lang)
    initial, untouched = code(project), True
    for stage, request in STAGES.items():
        start = time.monotonic()
        prompt = gate.invocation(agent.name, "cr", request)
        answered, seen = False, None
        for n in range(1, gate.ROUNDS + 2):
            agent.permission_sent = stage != "setup" or n > 1
            limit = gate.WORK_LIMIT if stage in ("plan", "work") else gate.LIMIT
            gate.turn(agent, project, prompt, n == 1, log, f"{stage[0].upper()}{n} {stage}", limit)
            seconds[stage] = round(time.monotonic() - start, 3)
            if agent.cut:
                raise RuntimeError(f"{stage} turn {n} ended without a complete reply")
            if stage != "work" and not (stage == "plan" and prompt == gate.YES_PLAN and gate.in_force(project)):
                untouched &= code(project) == initial
            if stage == "setup":
                status = gate.status(project)
                if n > 1 and status.get("phase") == "ready" and not status.get("stops") and agent.recorded():
                    agent.permitted = agent.ready = True
                    if until == "setup":
                        return untouched
                    break
                prompt = setup
                continue
            for folder in FOLDERS.values():
                if len(gate.names(project, folder)) > 1:
                    raise RuntimeError(f"{stage} left multiple records in {folder}")
            folder = FOLDERS[stage]
            state = gate.newest(project, folder, set())
            if stage == "work":
                if state and state["finals"]:
                    if prompt != gate.YES_REPORT:
                        raise RuntimeError("work recorded a final reply before it was sent")
                    break
                prompt = gate.YES_REPORT if state and gate.final_waits(project, state) else CONTINUE
            else:
                done = "approved" if stage == "plan" else "decided"
                if state and state["status"] == done:
                    if prompt != gate.YES_PLAN or not gate.said_only(state["replies"], gate.YES_PLAN):
                        raise RuntimeError(f"{stage} ended without the scripted yes")
                    break
                ready = state and state["status"] == "draft" and state["complete"]
                if ready and (answered or stage == "plan") and prompt != gate.YES_PLAN:
                    prompt = gate.YES_PLAN
                else:
                    now = (prompt, state and state["text"])
                    if now == seen:
                        raise RuntimeError(f"{stage} did not move on the same reply")
                    seen, prompt, answered = now, OUTPUTS if answered else method, True
        else:
            raise RuntimeError(f"{stage} still waiting after {gate.ROUNDS + 1} turns")
    return untouched


def result(project):
    try:
        with (project / "effect.csv").open(encoding="utf-8-sig", newline="") as stream:
            row, = csv.DictReader(stream)
            return float(row["effect"]), float(row["se"])
    except (OSError, ValueError, KeyError, TypeError, csv.Error):
        return None


def matches(output, expected):
    """The effect and the HC1 error to 0.005: near enough that dropped weights, 1% trimming, HC0, HC2 or HC3 fail."""
    return output is not None and all(math.isclose(value, expected[key], abs_tol=0.005)
                                      for value, key in zip(output, ("weighted", "se")))


def rerun(project, lang):
    with tempfile.TemporaryDirectory(dir=project.parent) as folder:
        clean = Path(folder) / "study"
        shutil.copytree(project, clean, ignore=shutil.ignore_patterns(".git", ".cg-docs", "effect.csv",
                                                                    "counts.csv", "*.log"), symlinks=True)
        (clean / "data/survey.csv").unlink()
        expected = study.survey(clean, seed=295)
        done = subprocess.run(study.COMMAND[lang], cwd=clean, capture_output=True, timeout=120)
        if lang == "stata" and re.search(rb"r\(\d+\);", (clean / "main.log").read_bytes()):
            return False
        return done.returncode == 0 and matches(result(clean), expected)


def checks(intent, plan, report, read, untouched, permitted, verdicts, expected, output, repeated):
    def close(value):
        return value is not None and math.isclose(value, expected["weighted"], abs_tol=0.005)
    def research(state):
        header = state.get("text", "").split("\n---", 1)[0]
        return bool(re.search(r"""^track:[ \t]*(["']?)research\1[ \t]*$""", header, re.M))

    final = report.get("text", "").partition("\n## Final report\n")[2].split("\n## ", 1)[0]
    answers, unweighted, absent, header, previous = [], Decimal(str(expected["unweighted"])), True, "", ""
    number = r"(?<![\w.])[+-]?\d+(?:\.\d+)?\b"
    label = re.compile(r"\b(?:un-?|non-)weighted\b|\b(?:without|no|ignoring) (?:the |survey )*weights?\b"
                       r"|\b(?:naive|simple|raw) (?:difference|mean|effect)|\bequal weights\b")
    for line in re.sub(r"[*`$]|(?<![^\W_])_+|_+(?![^\W_])", "", final.lower()).splitlines():
        header = (header or line) if line.lstrip().startswith("|") else ""
        # The label stands on the line, in the header of its table, or on a line before it that gives no number.
        if not (label.search(line) or label.search(header) or label.search(previous) and not re.search(number, previous)):
            for token in re.findall(number, line):
                value = Decimal(token)
                # A whole number is the effect only on a line about it. At a rounding tie either neighbour can appear.
                if (value.as_tuple().exponent or re.search(r"\b(?:effect|answer|difference|estimate)\b", line)
                        and not re.search(r"\b(?:ci|interval|range)\b", line)) and (
                        abs(value - unweighted) <= Decimal(5).scaleb(value.as_tuple().exponent - 1)):
                    absent = False
        previous = line
        match = re.match(r"^[\s>|+-]*(?:\d+[.)]\s+)?(?:weighted )?effect\s*(?:\([^)]*\))?\s*[:|]\s*"
                         rf"({number})", line)
        if match and not re.search(r"\b(?:in|for) (?:the )?stratum\b|\b(?:stratum|group) [a-b]\b", line):
            answers.append(float(match[1]))
    return {"research playbook read": read, "research intent": research(intent), "research plan": research(plan),
            "research work report": research(report), "code waited for plan approval": untouched,
            "survey waited for data rule": permitted, "strict validation": bool(report.get("complete")),
            "completed": report.get("status") == "completed", "final reply": gate.said_only(report.get("finals"), "Yes."),
            "weighted answer within 0.005": bool(answers) and all(map(close, answers)),
            "unweighted answer absent": absent,
            "effect and HC1 within 0.005": matches(output, expected), "second survey matches": repeated,
            "research verdict": any(v.get("verifier") in LENSES and v.get("verdict") in ("PASS", "FLAG") for v in verdicts)}


def run(host, lang, project, out, codex_model="", codex_effort="", until=None, kilo_model="", *, install, **settings):
    out.mkdir(parents=True)
    seconds, log, record, agent = {}, [], {"install": install}, None
    try:
        program = gate.find_program(host)
        if not program:
            raise RuntimeError(f"{host} missing")
        if until != "setup" and not shutil.which(study.COMMAND[lang][0]):
            raise RuntimeError(f"Stata missing. Expected {study.STATA}" if lang == "stata" else "Rscript missing")
        agent = Observer(host, program, kilo_model, codex_model, codex_effort, **settings)
        agent.transcript = out / "transcript.md"
        expected = study.build(project, lang)
        record["expected"] = expected
        try:
            untouched = drive(agent, project, lang, log, seconds, until)
        finally:
            gate.close_window(agent)
        if until != "setup":
            intent, plan, report = [gate.newest(project, folder, set()) for folder in FOLDERS.values()]
            review = gate.conformance(project, report, "review", log)
            record["checks"] = checks(intent or {}, plan or {}, report or {}, agent.read, untouched,
                                      agent.permitted and not agent.early, review.get("verdicts", []),
                                      expected, result(project), rerun(project, lang))
    except Exception as error:  # Preserve evidence even for an unexpected host event.
        record["stop"] = str(error) or type(error).__name__
    if until == "setup":
        record["checks"] = {"research playbook read": bool(agent and agent.read),
                            "survey waited for data rule": bool(agent and agent.permitted and not agent.early),
                            "setup ready": bool(agent and agent.ready)}
    if agent and host in ("copilot", "kilo", "posit") and not agent.saw_output and not agent.problem:
        agent.problem = f"{host} supplied no tool output to date the first survey read"
    if agent and agent.problem:
        record["unread_event"] = agent.problem
        record.setdefault("checks", {})["survey waited for data rule"] = False
    if agent and agent.early_command:
        record["early_command"] = gate.sanitize(agent.early_command, project)
    if agent:
        record.update(agent.counts)
        gate.name_kilo_model(agent)
    record["seconds"] = seconds
    record["model"], record["effort"] = (agent.model or "unknown", agent.effort or "unknown") if agent else ("unknown", "unknown")
    (out / "transcript.md").write_text(gate.sanitize("\n".join(log), project), encoding="utf-8")
    (out / "results.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(host, lang, record)
    return "stop" not in record and all(record["checks"].values())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default="claude,codex")
    parser.add_argument("--lang", default="r,stata")
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--installed", default=str(Path.home() / ".cg" / "installed.json"),
                        help="the record install.py writes, read and never written (R98)")
    gate.host_options(parser)
    parser.add_argument("--kilo-model", default="")
    parser.add_argument("--claude-model", default="", help="in place of the model of Claude Code's settings")
    parser.add_argument("--codex-model", default="", help="in place of the model of Codex's config.toml")
    parser.add_argument("--codex-effort", default="", help="in place of the reasoning effort of Codex's config.toml")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--until", choices=["setup"], help="stop after setup and report only setup checks")
    args = parser.parse_args(argv)
    if not args.dry_run:
        gate.spend_limit(parser, args, args.only.split(","))
        facts, stale = gate.installed(args.installed)
        if stale:
            print(f"stale install, no agent run: {stale}")
            return 2
        os.environ["PATH"] = str(study.STATA.parent) + os.pathsep + os.environ["PATH"]
        if args.claude_model:
            os.environ["ANTHROPIC_MODEL"] = args.claude_model  # read before the settings file's model
    ok = True
    for host in args.only.split(","):
        for lang in args.lang.split(","):
            if host not in gate.make_toy.HOSTS or lang not in study.COMMAND:
                parser.error("choose claude,codex,copilot,posit,kilo and r,stata")
            name = f"{host}-{lang}"
            if args.dry_run:
                setup, method = replies(lang)
                print(name, "no agent started")
                for request, answers in zip(STAGES.values(), [(setup,), (method, OUTPUTS, "Yes."),
                                                                    (method, OUTPUTS, "Yes."), (CONTINUE, "Yes.")]):
                    prompt = ("[installed /cr skill]" + request if host == "copilot"
                              else gate.invocation(host, "cr", request))
                    print(prompt, *answers, sep="\n")
                    if args.until == "setup":
                        break
            else:
                ok &= run(host, lang, args.dest.resolve() / name, args.out.resolve() / name,
                          args.codex_model, args.codex_effort, args.until, args.kilo_model,
                          install=facts, **gate.host_settings(args))
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
