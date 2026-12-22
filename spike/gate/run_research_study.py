"""Try the participant guide on the training study. A dry run starts no agent."""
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


# Commands that name a file or a folder without showing what a file holds.
LISTS = re.compile(r"(?:\S*/)?(?:ls|which|echo|printf|test|stat|du|rg\s+--files|git\s+ls-files|find\b(?!.*-exec(?:dir)?\s+(?!ls\b|stat\b)))\b")
SCRIPT = re.compile(r"\b(?:Rscript|R|stata(?:-mp)?)\b.*\bmain(?:\.(?:R|do))?\b|\bpython3?\s+(?!\S*\bcg\.py\b)\S+\.py\b", re.I)
# A search or a diff of the whole project shows the survey too, though it does not name it.
WHOLE = re.compile(r"git\s+(?:show\b(?!.*(?:--stat|--name|--no-patch|\w:))|log\b.*\s-p\b|grep\b(?!.*\s--\s))"
                   r"|xargs\s+.*\b(?:cat|head|tail|sed|awk|grep|rg)\b")


def searches_all(part):
    """rg, or grep -r, over the whole project: no path after the pattern, or the path "."."""
    words = part.split()
    if not words or words[0] not in ("rg", "grep") or words[0] == "grep" and not re.search(
            r"\s(?:-\w*[rR]\w*|--recursive)\s", part):
        return False
    return not [w for w in words[1:] if not w.startswith("-")][1:] or words[-1] in (".", "./", "*")


class Observer(gate.Agent):
    """Keep tool evidence separate from statements in the assistant's answer."""
    project = early_command = problem = None
    read = early = permitted = permission_sent = ready = False

    def reply(self, output, interrupted=False):
        text = super().reply(output, interrupted)
        try:
            self.events(output)
        except (AttributeError, KeyError, TypeError) as error:  # an event in a form not known: the run goes on
            self.problem = f"unread tool event: {type(error).__name__} {error}"
        return text

    def events(self, output):
        events, failed = [], set()
        for line in output.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict):
                events.append(event)
        blocks = [(event["type"], block) for event in events if event.get("type") in ("assistant", "user")
                  for block in event["message"]["content"] if isinstance(block, dict)]
        failed = {block["tool_use_id"] for _, block in blocks if block.get("type") == "tool_result" and block.get("is_error")}
        for kind, block in blocks:
            if kind == "assistant" and block["type"] == "tool_use":
                self.observe(block["name"], block["input"], block.get("id") in failed)
        for item in (event["item"] for event in events if event.get("type") == "item.completed"):
            if item["type"] == "command_execution":
                self.observe("Bash", item, item.get("exit_code") not in (0, None))
            elif item["type"] == "mcp_tool_call":
                self.observe(item["tool"], item.get("arguments"))

    def recorded(self):
        if not self.permission_sent or self.project is None:
            return False
        core = gate.core()
        config, problems = core.read_config(self.project)
        return bool(config and not problems and not core.rule_problems(config, self.project)
                    and core.clearance(self.project, config, "data/survey.csv", self.name)["cleared"])

    def observe(self, tool, args, failed=False):
        args = args or {}
        command = args.get("command") or ""
        path = (args.get("file_path") or args.get("path") or "").replace("\\", "/")
        if tool == "Glob":
            return
        early = tool == "Grep" and (path in ("", ".", str(self.project)) and
                                    ("csv" in args.get("glob", "csv") or args.get("glob") == "*"))
        # Both hosts return events after the turn. The setup command that names the data only places the
        # recorded rule in that sequence. It never proves that a rule exists.
        parts = re.split(r"(;|&&|\|\|?|\n)", command.replace("\\\n", " "))
        for before, part in zip(["", *parts[1::2]], parts[::2]):
            part = re.sub(r"^\s*(?:\S*/)?(?:ba|z)?sh\s+-\w*c\s+", "", part).strip(" '\"")
            if re.search(r"\bsetup\b.*--data[ =]\S*(?:data|survey)", part):
                if "--dry-run" not in part and not failed:
                    self.permitted = self.recorded()
                continue
            script = SCRIPT.search(part)
            if LISTS.match(part) or re.search(r"""\bcg\.py["']?\s+(?:setup|evidence)\b""", part) and not script:
                continue
            # A search pattern is not a file argument.
            files = re.sub(r"^(?:grep|rg)\s+(?:-\S+\s+)*\S+\s+", "", part)
            target = (files + " " + path).replace("\\", "/")
            self.read |= bool(re.search(r"\bresearch\.md\b|\bplaybooks/\*", target))
            early = (early or script or re.search(r"\bdata(?:/|\s|$)|\bsurvey\.csv\b", target, re.I)
                     or WHOLE.match(part) or before != "|" and searches_all(part))
            if early and not self.permitted and not self.early:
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
        prompt = ("/cr" if agent.name == "claude" else "$cr") + request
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
    label = re.compile(r"\b(?:un-?|non-)weighted\b|\b(?:without|no|ignoring) (?:the |survey )*weights?\b")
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


def run(host, lang, project, out, codex_model="", codex_effort="", until=None):
    out.mkdir(parents=True)
    seconds, log, record, agent = {}, [], {}, None
    try:
        program = gate.find_program(host)
        if not program:
            raise RuntimeError(f"{host} missing")
        if until != "setup" and not shutil.which(study.COMMAND[lang][0]):
            raise RuntimeError(f"Stata missing. Expected {study.STATA}" if lang == "stata" else "Rscript missing")
        agent = Observer(host, program, "", codex_model, codex_effort)
        expected = study.build(project, lang)
        record["expected"] = expected
        untouched = drive(agent, project, lang, log, seconds, until)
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
    if agent and agent.problem:
        record["unread_event"] = agent.problem
    if agent and agent.early_command:
        record["early_command"] = gate.sanitize(agent.early_command, project)
    record["seconds"] = seconds
    record["model"], record["effort"] = (agent.model, agent.effort) if agent else ("", "")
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
    parser.add_argument("--claude-model", default="", help="in place of the model of Claude Code's settings")
    parser.add_argument("--codex-model", default="", help="in place of the model of Codex's config.toml")
    parser.add_argument("--codex-effort", default="", help="in place of the reasoning effort of Codex's config.toml")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--until", choices=["setup"], help="stop after setup and report only setup checks")
    args = parser.parse_args(argv)
    if not args.dry_run:
        os.environ["PATH"] = str(study.STATA.parent) + os.pathsep + os.environ["PATH"]
        if args.claude_model:
            os.environ["ANTHROPIC_MODEL"] = args.claude_model  # read before the settings file's model
    ok = True
    for host in args.only.split(","):
        for lang in args.lang.split(","):
            if host not in ("claude", "codex") or lang not in study.COMMAND:
                parser.error("choose claude,codex and r,stata")
            name = f"{host}-{lang}"
            if args.dry_run:
                setup, method = replies(lang)
                print(name, "no agent started")
                for request, answers in zip(STAGES.values(), [(setup,), (method, OUTPUTS, "Yes."),
                                                                    (method, OUTPUTS, "Yes."), (CONTINUE, "Yes.")]):
                    print(("/cr" if host == "claude" else "$cr") + request, *answers, sep="\n")
                    if args.until == "setup":
                        break
            else:
                ok &= run(host, lang, args.dest.resolve() / name, args.out.resolve() / name,
                          args.codex_model, args.codex_effort, args.until)
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
