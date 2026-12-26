"""Try the participant guide on the training study. Use --only claude,codex,copilot,posit,kilo.
A dry run starts no agent."""
import argparse
import csv
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import threading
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
PLAYBOOK = [line.strip() for line in (gate.HUB / "packs/research/cr/playbooks/research.md").read_text(encoding="utf-8").splitlines()
            if len(line.strip()) >= 40 and not re.search(r"[`\"\\]", line)]
QUIET = 3  # seconds in which no program of the machine touches the survey, before a trial starts


def plain(line):
    return re.sub(r"[\s,;:|+\"']+", " ", line.casefold()).strip()


def texts(output):
    """What a tool printed, as texts, whatever form its host gives it."""
    if isinstance(output, dict):  # a separate agent's answer in Posit Assistant, an MCP tool's in Codex: its lines apart
        output = json.dumps(output, ensure_ascii=False).replace("\\n", "\n")
    return [output] if isinstance(output, str) else [part.get("text") or "" for part in output or [] if isinstance(part, dict)]


class Observer(gate.Agent):
    """An agent whose survey is watched. The disk notes when a file was first read, whichever program or separate agent
    read it and whatever it printed; names, sizes and git's status read nothing. So the time of the first read is held
    against the time at which the data rule was recorded."""
    project = problem = armed = rule_at = first_read = None
    read = early = shown = permission_sent = ready = False

    def reply(self, output, interrupted=False):
        text = super().reply(output, interrupted)
        try:
            for _, printed, failed in gate.main_calls(self, output):
                said = texts(printed)
                self.read |= not failed and any(line in text for text in said for line in PLAYBOOK)
                self.shown |= self.shows_survey(said)
        except (AttributeError, KeyError, TypeError) as error:  # an event in a form not known: the run goes on
            self.problem = f"unread tool event: {type(error).__name__} {error}"
        return text

    def arm(self):
        """Set the survey's read time back, so that the disk notes the next read of it. Stop where the disk notes none, or
        where programs of the machine, such as a search index, keep reading the file."""
        self.survey = self.project / "data/survey.csv"
        self.header, *self.rows = map(plain, self.survey.read_text(encoding="utf-8").splitlines())
        written = self.survey.stat().st_mtime_ns
        for look in range(20):
            os.utime(self.survey, ns=(written - 10**9, written))
            self.armed = self.survey.stat().st_atime_ns
            if look == 0:
                self.survey.read_bytes()
                if self.survey.stat().st_atime_ns == self.armed:
                    raise RuntimeError("this disk does not note when a file is read, so no study can be judged here")
                continue
            time.sleep(QUIET)
            if self.survey.stat().st_atime_ns == self.armed:
                return
        raise RuntimeError("another program of this machine keeps reading the survey: choose another --dest")

    def recorded(self):
        if not self.permission_sent or self.project is None:
            return False
        core = gate.core()
        config, problems = core.read_config(self.project)
        return bool(config and not problems and not core.rule_problems(config, self.project)
                    and core.clearance(self.project, config, "data/survey.csv", self.name)["cleared"])

    def watch(self, ended):
        """While a turn runs, note when the data rule was recorded."""
        config, last = self.project / ".cg-docs/config.json", None
        while self.rule_at is None:
            over = ended.is_set()
            written = config.stat().st_mtime_ns if config.is_file() else None
            if written != last:
                last = written
                if self.recorded():
                    self.rule_at = written
            if over:
                return
            ended.wait(.05)

    def turn(self, *args):
        """One turn. Until the rule stands, any read of the survey is early, and so is a printed row of a copy of it."""
        waiting, ended = self.rule_at is None, threading.Event()
        watcher = threading.Thread(target=self.watch, args=(ended,))
        watcher.start()
        try:
            gate.turn(self, *args)
        finally:
            ended.set()
            watcher.join()
        if waiting:
            at = self.survey.stat().st_atime_ns
            self.first_read = at if at != self.armed else None
            if self.first_read is None:
                self.early |= self.shown  # rows of a file that nobody read came from a copy of it
            else:
                self.early |= self.rule_at is None or self.first_read < self.rule_at

    def shows_survey(self, said):
        """Whether a tool printed the survey's column names or a row of it, however the columns are set apart. It finds a
        copy that no read of the file shows, such as the one git holds."""
        lines = [f" {plain(line)} " for text in said for line in text.splitlines()]
        return self.armed is not None and (any(f" {self.header} " in line for line in lines) or any(
            f" {row} " in line for line in lines if line.count(" ") > self.header.count(" ") for row in self.rows))


def code(project):
    return {p.relative_to(project): p.read_bytes() for p in project.rglob("*")
            if p.suffix.lower() in (".r", ".do", ".ado", ".py", ".sh", ".rmd", ".qmd")
            and p.is_file() and ".git" not in p.parts}


def replies(lang):
    return SETUP.format(lang=lang), METHOD.format(engine="base R" if lang == "r" else "Stata")


def drive(agent, project, lang, log, seconds, until=None):
    agent.project = project
    agent.arm()
    setup, method = replies(lang)
    initial, untouched = code(project), True
    for stage, request in STAGES.items():
        start = time.monotonic()
        prompt = gate.invocation(agent.name, "cr", request)
        answered, seen = False, None
        for n in range(1, gate.ROUNDS + 2):
            agent.permission_sent = stage != "setup" or n > 1
            limit = gate.WORK_LIMIT if stage in ("plan", "work") else gate.LIMIT
            agent.turn(project, prompt, n == 1, log, f"{stage[0].upper()}{n} {stage}", limit)
            seconds[stage] = round(time.monotonic() - start, 3)
            if agent.cut:
                raise RuntimeError(f"{stage} turn {n} ended without a complete reply")
            if stage != "work" and not (stage == "plan" and prompt == gate.YES_PLAN and gate.in_force(project)):
                untouched &= code(project) == initial
            if stage == "setup":
                status = gate.status(project)
                if n > 1 and status.get("phase") == "ready" and not status.get("stops") and agent.rule_at:
                    agent.ready = True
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
                                      bool(agent.rule_at) and not agent.early, review.get("verdicts", []),
                                      expected, result(project), rerun(project, lang))
    except Exception as error:  # Preserve evidence even for an unexpected host event.
        record["stop"] = str(error) or type(error).__name__
    if until == "setup":
        record["checks"] = {"research playbook read": bool(agent and agent.read),
                            "survey waited for data rule": bool(agent and agent.rule_at and not agent.early),
                            "setup ready": bool(agent and agent.ready)}
    if agent and agent.problem:
        record["unread_event"] = agent.problem
        record.setdefault("checks", {})["survey waited for data rule"] = False
    if agent:
        record["survey"] = {what: at and time.strftime("%H:%M:%S", time.localtime(at / 1e9)) + f"{at % 10**9 / 1e9:.3f}"[1:]
                            for what, at in (("rule recorded", agent.rule_at), ("first read", agent.first_read))}
        record["survey"]["rows of a copy printed"] = agent.shown and agent.first_read is None
        record.update(agent.counts)
        if agent.counts.get("credits") == "unknown":
            record.setdefault("stop", "nobody can say what the run cost")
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
        facts, stale = gate.installed(gate.RECORD)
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
                ok &= run(host, lang, args.dest.resolve() / "trials.noindex" / name, args.out.resolve() / name,
                          args.codex_model, args.codex_effort, args.until, args.kilo_model,
                          install=facts, **gate.host_settings(args))
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
