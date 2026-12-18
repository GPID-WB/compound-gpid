"""Check the current release plan against public GitHub and checked-in evidence.

  --dependencies   C3/C92: check the Depends on line on #243.
  --ready          C72 readiness before invitations and the first start comment.
  (no arguments)  C72: run the same checks as of the first Pilot started comment.
  --acceptances    C138: check each closed release issue under the rule in effect when it closed.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from label_v2_issues import PLAN, REPO, ROOT, plan_dates, release_dates

sys.path.insert(0, str(ROOT / "packs" / "core" / "cg" / "scripts"))
import cg

sys.path.insert(0, str(ROOT / "spike" / "gate"))
import run_cli_gate as gate

PILOT = 243
TRIAL = 238
PILOT_SLICES = {f"S{n}" for n in (*range(2, 17), *range(28, 37))} - {"S6"}
BODY_SLICES = PILOT_SLICES - {"S2", "S3", "S4", "S5"}
S1_CREATED_SLICES = {"S14", "S15", "S16", "S19", "S23"}
MAINTAINER_SLICES = {"S6", "S17", "S27"}
D294 = datetime(2026, 12, 15, 21, 50, 51, tzinfo=timezone.utc)  # First recorded in 4838b6ed.
GITHUB = f"https://github.com/{REPO}"
ISSUE_COMMENT = rf"{GITHUB}/issues/(\d+)#issuecomment-(\d+)"
WORK_REPORT = r"\.cg-docs/work-reports/[\w.-]+\.md"
TRIAL_RESULT = r"\.cg-docs/gate-m1/[\w.-]+/results\.json"
TRUSTED_ASSOCIATIONS = {"OWNER", "MEMBER", "COLLABORATOR"}


def timestamp(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.astimezone(timezone.utc) if parsed.tzinfo else None
    except (AttributeError, ValueError):
        return None


def calendar_date(value):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def gh(*args):
    return json.loads(subprocess.run(["gh", *args, "--repo", REPO], capture_output=True, text=True,
                                     check=True, encoding="utf-8").stdout)


def api(endpoint, projection, *args):
    return json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/{endpoint}", *args,
                                      "--jq", projection], capture_output=True, text=True,
                                     check=True, encoding="utf-8").stdout)


def comments(number):
    output = subprocess.run(["gh", "api", f"repos/{REPO}/issues/{number}/comments", "--paginate",
                             "--jq", ".[]|{id,node_id,body,created_at,updated_at,author_association}"],
                            capture_output=True, text=True, check=True, encoding="utf-8").stdout
    return [json.loads(line) for line in output.splitlines() if line]


def first_start(comments):
    starts = [timestamp(c.get("created_at")) for c in comments
              if c.get("body", "").lstrip().startswith("Pilot started")]
    return min(starts) if starts and all(starts) else None


def prerequisites(text):
    """Earlier issues to close, and the issues S1 opened whose creation must precede the pilot."""
    closed = list(plan_dates(text, PILOT_SLICES))
    opened = list(plan_dates(text, S1_CREATED_SLICES))
    return closed, opened


def dependency_problems(body, text):
    lines = re.findall(r"^\s*(?:\*\*)?Depends on\b[^\n]*", body, re.M | re.I)
    numbers = set(int(n) for n in re.findall(r"#(\d+)\b", " ".join(lines)))
    numbers.update(int(n) for n in re.findall(rf"{GITHUB}/issues/(\d+)\b", " ".join(lines)))
    required = set(plan_dates(text, BODY_SLICES))
    allowed = set(plan_dates(text, PILOT_SLICES))
    if lines and required <= numbers <= allowed:
        return []
    return [f"#{PILOT}: Depends on must name the current issue dependencies "
            f"(missing {sorted(required - numbers)}, unexpected {sorted(numbers - allowed)})"]


def problems(start, issues, closed, opened):
    cutoff = start if isinstance(start, datetime) else timestamp(start)
    if cutoff is None:
        return [f'no dated comment on #{PILOT} starts with "Pilot started"']
    out = []
    for key in closed:
        issue = issues.get(key, {})
        at = timestamp(issue.get("closedAt"))
        if issue.get("state") != "CLOSED" or not at or at >= cutoff:
            out.append(f"#{key}: must be closed before {cutoff.isoformat()}")
    for key in opened:
        at = timestamp(issues.get(key, {}).get("createdAt"))
        if not at or at >= cutoff:
            out.append(f"#{key}: must be created before {cutoff.isoformat()}")
    return out


def fields(section):
    rows = re.findall(r"^- ([^:\n]+):[ \t]*([^\n]+)", section, re.M)
    return dict(rows) if len(rows) == len(dict(rows)) else {}


def before_date(day, exact, cutoff):
    local = cutoff.astimezone(ZoneInfo("America/New_York"))
    if exact:
        at = timestamp(exact)
        return bool(at and at < cutoff and day == at.astimezone(local.tzinfo).date())
    return bool(day and day < local.date())


def privacy_problems(start, root):
    cutoff = start if isinstance(start, datetime) else timestamp(start)
    if not cutoff:
        return []
    sections = [cg.section(path.read_text(encoding="utf-8"), "## Privacy office")
                for path in (root / ".cg-docs" / "work-reports").glob("*.md")]
    responses = [fields(section) for section in sections if section]
    if len(responses) == 1:
        response = responses[0]
        answered = calendar_date(response.get("Date"))
        if before_date(answered, response.get("Answered at"), cutoff) and privacy_cleared(response, answered, cutoff):
            return []
    return ["the dated privacy response and any completed conditions must be recorded before the pilot"]


def privacy_cleared(response, answered, cutoff):
    office, answer, conditions = [response.get(key, "").strip() for key in ("Office", "Answer", "Conditions")]
    if any(not value or value.startswith("<") for value in (office, answer, conditions)):
        return False
    if re.search(r"\b(?:do not proceed|cannot proceed|may not|not cleared|not approved|not permitted|pending|denied|rejected)\b", answer, re.I):
        return False
    if conditions.lower() == "none":
        return bool(re.search(r"\b(?:may (?:proceed|go ahead|start)|can (?:proceed|go ahead|start)|"
                              r"no (?:assessment|conditions?) (?:is |are )?(?:needed|required))\b", answer, re.I)
                    and not re.search(r"\b(?:if|unless|until|subject to|after)\b", answer, re.I))
    met = calendar_date(response.get("Conditions met on"))
    if not met or met < answered or not before_date(met, response.get("Conditions met at"), cutoff):
        return False
    report = pinned_text(response.get("Evidence", ""), WORK_REPORT)
    proof = fields(report)
    return (proof.get("Conditions") == conditions and proof.get("Conditions met on") == met.isoformat()
            and proof.get("Conditions met at") == response.get("Conditions met at")
            and re.search(r"\b(?:cleared|approved|permitted|may proceed)\b", proof.get("Outcome", ""), re.I)
            and not re.search(r"\b(?:not|never|pending|denied|failed|unless|until)\b", proof["Outcome"], re.I))


def pinned_ref(url, pattern):
    return re.fullmatch(rf"{GITHUB}/blob/([0-9a-f]{{40}})/({pattern})(?:#L([1-9]\d*))?", url)


@lru_cache(maxsize=None)
def git_file(sha, path):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{sha}:{path}"],
                          encoding="utf-8", capture_output=True, check=True).stdout


def pinned_text(url, pattern):
    """Read local Git's immutable copy. For an anchor, keep its surrounding report section."""
    match = pinned_ref(url, pattern)
    if not match:
        return ""
    sha, path, anchor = match.groups()
    body = git_file(sha, path)
    if not anchor:
        return body if pattern == TRIAL_RESULT else ""
    lines = body.splitlines()
    at = int(anchor) - 1
    if at >= len(lines) or not lines[at].strip():
        return ""
    heading = lambda line: re.match(r"^#{2,6} ", line)
    start = next((i for i in range(at, -1, -1) if heading(lines[i])), 0)
    end = next((i for i in range(at + 1, len(lines)) if heading(lines[i])), len(lines))
    # Some original anchors point to the final question, directly above the dated reply.
    if lines[at].startswith(("Do you confirm", "The one question:")) and end < len(lines):
        end = next((i for i in range(end + 1, len(lines)) if heading(lines[i])), len(lines))
    return "\n".join(lines[start:end])


def passed_trial(result, host):
    install = result.get("install", {})
    if not re.fullmatch(r"[0-9a-f]{64}", install.get("guide_digest", "")) or not re.fullmatch(
            r"[0-9a-f]{40}", install.get("hub_commit", "")):
        return False
    agent = result.get("agents", {}).get(host, {})
    checks = agent.get("checks", {})
    optional = agent.get("optional_failed", {})
    if not checks or any(type(value) is not bool for value in checks.values()) or agent.get("required_failed") != []:
        return False
    # The approval check for R runs only if the trial needs a separate review turn.
    expected = set(gate.REQUIRED + gate.OPTIONAL)
    if set(checks) not in (expected, expected - {f"R: {gate.SHOWN}"}):
        return False
    required, failed, total, stops = gate.verdict(checks)
    return (not stops and not required and type(optional.get("count")) is int
            and optional == {"count": len(failed), "of": total, "names": failed})


def trial_problems(cutoff, activity):
    # The trial must pass before the pilot. Closing #238 also requires independent review.
    summaries = [(timestamp(c["created_at"]), body) for c in activity
                 if (body := comment_at(c, cutoff)).startswith("Trial result:")
                 and timestamp(c["created_at"]) < cutoff]
    if summaries:
        body = max(summaries)[1]
        links = fields(body)
        if body.splitlines()[0] == "Trial result: passed" and all(
            passed_trial(cg.json_object(pinned_text(links.get(label, ""), TRIAL_RESULT)), host)
            for label, host in (("Codex", "codex"), ("Claude Code", "claude"))
        ):
            return []
    return [f"#{TRIAL}: no dated passing result for both trial runs before the pilot"]


def accepted(root):
    """(time, issues accepted) of each final reply that confirms its work report's decisions list as it reads."""
    out = []
    for path in sorted((root / ".cg-docs" / "approvals").glob("*.json")):
        record = cg.record_at(path)
        report = str(record.get("artifact", ""))
        if not report.startswith(".cg-docs/work-reports/") or not (root / report).is_file():
            continue
        listed = cg.section((root / report).read_text(encoding="utf-8"), "## Decisions")
        confirmed = record.get("kind") == "final-reply" and record.get("confirms") is True
        if confirmed and listed and record.get("hash") == cg.text_hash(listed):
            out.append((str(record.get("time", "")), {
                int(n) for line in listed.splitlines() for n in re.findall(r"#(\d+)", line)
                if re.match(r"(?i)(?!.*(?:\b(?:not?|never|yet to|a?wait\w*|pending)\b|n't)).*\baccept", line)}))
    return out


def comment_at(comment, cutoff):
    """Use the version already posted at the cutoff, including GitHub's one-second ties."""
    created = timestamp(comment.get("created_at"))
    updated = timestamp(comment.get("updated_at"))
    if (comment.get("author_association") not in TRUSTED_ASSOCIATIONS
            or not created or not updated or created > cutoff):
        return ""
    if updated <= cutoff:
        return comment.get("body", "")
    query = """query($id: ID!) {
      node(id: $id) { ... on IssueComment {
        userContentEdits(first: 100) {
          pageInfo { hasNextPage }
          nodes { editedAt diff }
        }
      } }
    }"""
    obj = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}", "-f", f"id={comment['node_id']}"],
                         encoding="utf-8", capture_output=True, check=True)
    edits = json.loads(obj.stdout)["data"]["node"]["userContentEdits"]
    if edits["pageInfo"]["hasNextPage"]:
        return ""
    versions = [(at, node["diff"]) for node in edits["nodes"] if node and node.get("diff")
                and (at := timestamp(node.get("editedAt"))) and created <= at <= cutoff]
    return max(versions, default=(None, ""))[1]


def acceptance_links(text):
    """Read historic and future evidence pointers from the current amendment."""
    anchors = {}
    for line in text.splitlines():
        match = re.match(rf"^\| \[#(\d+)\]\(({ISSUE_COMMENT})\) ", line)
        if not match:
            continue
        number = int(match[1])
        urls = re.findall(r"\]\((https://[^)]+)\)", line)
        reports = [url for url in urls if pinned_ref(url, WORK_REPORT)]
        runs = re.findall(rf"\[([0-9a-f]{{7,40}}) passed\]\({GITHUB}/actions/runs/(\d+)\)", line)
        if sum("/actions/runs/" in url for url in urls) != len(runs):
            raise ValueError(f"#{number}: run link must name the task's final commit")
        sha, run_id = runs[0] if runs else (None, None)
        if number in anchors or int(match[3]) != number or len(reports) != 1 or len(runs) > 1:
            raise ValueError(f"#{number}: ambiguous or mismatched acceptance evidence in the plan")
        anchors[number] = (int(match[4]), reports[0], int(run_id) if run_id else None, sha)
    return anchors


def historical_acceptance(number, body, report, day):
    """The contemporaneous issue comment and the dated report quote the same maintainer reply."""
    if not re.search(r"\bmaintainer(?:'s reply| on)\b", body, re.I):
        return False
    if re.search(r"\b(?:not (?:yet )?accept\w*|do not accept|reject\w*|pending acceptance)\b", body, re.I):
        return False
    dated = re.search(r"\b(?:on|of) (20\d{2}-\d{2}-\d{2})\b", body.splitlines()[0])
    if dated and dated[1] != day:
        return False
    if day not in report and not re.search(rf"(?m)^\| #{number} \| The maintainer's reply", report):
        return False
    quoted = [reply for reply in re.findall(r'"([^"\n]+)"', body.splitlines()[0])
              if re.search(r"\b(?:yes|accept|confirm all|D\d+ keep)\b", reply, re.I)
              and f'"{reply}"' in report]
    issue = rf"#{number}\b"
    linked = re.search(rf"(?im)^(?!.*\b(?:not accepted|not yet|pending|reject\w*)\b)"
                       rf".*(?:\baccept(?:s|ed)? {issue}|{issue}.*\b(?:accepted|closed)\b|"
                       rf"\| {issue} \| The maintainer's reply).*", report)
    return bool(quoted and linked)


def successful_run(run, run_id, sha, close):
    at = timestamp(run.get("updated_at"))
    return (run.get("id") == run_id and run.get("status") == "completed" and run.get("conclusion") == "success"
            and run.get("name") == "v2 checks" and run.get("path") == ".github/workflows/v2.yml"
            and bool(re.fullmatch(r"[0-9a-f]{40}", run.get("head_sha", "")))
            and run["head_sha"].startswith(sha) and at is not None and at <= close)


NO_MAJOR_FINDINGS = r"\bno P0 (?:and no |or )P1 (?:are )?open\b"
UNRESOLVED = r"\b(?:review pending|review not run|not independent|no independent review|P[01] (?:still open|unresolved))\b"


def reviewed(body, report, number):
    issue = rf"#{number}\b"
    return bool(re.search(rf"(?m)^### .*{issue}", report) and re.search(r"\bD294\b", body)
                and re.search(r"\bfresh (?:independent )?review\b", body, re.I)
                and re.search(NO_MAJOR_FINDINGS, body, re.I) and re.search(NO_MAJOR_FINDINGS, report, re.I)
                and re.search(r"\b(?:fixed|resolved)\b", report, re.I)
                and not re.search(UNRESOLVED, body + "\n" + report, re.I))


def final_review(number, accepted_at):
    """Use the issue's last published review or re-check at the time of the acceptance."""
    reviews = []
    for comment in comments(number):
        created = timestamp(comment.get("created_at"))
        if created is None or created >= accepted_at:
            continue
        body = comment_at(comment, accepted_at)
        if re.match(r"^#{1,4}\s+(?:Fresh (?:independent )?review\b|Review of #|Re-check\b)", body, re.I):
            reviews.append((created, body))
    if not reviews:
        return False
    verdict = max(reviews)[1]
    return bool(re.search(NO_MAJOR_FINDINGS, verdict, re.I)
                and re.search(r"\b(?:fixed|resolved|no findings)\b", verdict, re.I)
                and not re.search(UNRESOLVED, verdict, re.I))


def corroborates(number, close, evidence, *, maintainer=False):
    comment_id, report_url, run_id, plan_sha = evidence
    comment = api(f"issues/comments/{comment_id}",
                  "{id,node_id,issue_url,body,created_at,updated_at,author_association}")
    if comment.get("id") != comment_id or comment.get("issue_url") != f"https://api.github.com/repos/{REPO}/issues/{number}":
        return False
    body = comment_at(comment, close)
    if not body:
        return False
    report = pinned_text(report_url, WORK_REPORT)
    if close < D294 or maintainer:
        day = timestamp(comment["created_at"]).astimezone(ZoneInfo("America/New_York")).date().isoformat()
        return run_id is None and historical_acceptance(number, body, report, day)
    if run_id is None or not reviewed(body, report, number):
        return False
    sha = re.search(rf"v2 checks.*?green on (?:the task's last commit )?\x60([0-9a-f]{{7,40}})\x60"
                    rf".*?{GITHUB}/actions/runs/{run_id}\b", body)
    accepted_at = timestamp(comment["created_at"])
    if not sha or not final_review(number, accepted_at):
        return False
    run = api(f"actions/runs/{run_id}", "{id,head_sha,name,path,status,conclusion,updated_at}")
    return (successful_run(run, run_id, sha[1], min(close, accepted_at))
            and run["head_sha"].startswith(plan_sha))


def acceptance_problems(closed, found, supplemental=None, maintainer_issues=()):
    """The original approvals hold their digest. A supplemental record has to be verified, never just listed."""
    evidence = supplemental or {}
    out = []
    for number, at in sorted(closed.items()):
        close = timestamp(at)
        if not close:
            out.append(f"#{number}: missing closure timestamp")
            continue
        maintainer = number in maintainer_issues
        if (close < D294 or maintainer) and any(
                (when := timestamp(time)) and when < close and number in issues for time, issues in found):
            continue
        if number in evidence and corroborates(number, close, evidence[number], maintainer=maintainer):
            continue
        needed = "recorded maintainer acceptance" if close < D294 or maintainer else "D294 evidence"
        out.append(f"#{number}: closed {at} with no {needed}")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    command = parser.add_mutually_exclusive_group()
    for option in ("--dependencies", "--ready", "--acceptances"):
        command.add_argument(option, action="store_true")
    args = parser.parse_args(argv)
    try:
        text = PLAN.read_text(encoding="utf-8")
        dates = release_dates(text)
        if args.acceptances:
            issues = gh("issue", "list", "--label", "v2.0", "--state", "all", "--limit", "200",
                        "--json", "number,state,stateReason,closedAt")
            if len(issues) != len(dates) or {i["number"] for i in issues} != set(dates):
                raise ValueError("GitHub's v2.0 label does not match the current release plan")
            closed = {i["number"]: i["closedAt"] for i in issues if i["state"] == "CLOSED"}
            out = [f"#{i['number']}: closed without completing the work"
                   for i in issues if i["state"] == "CLOSED" and i["stateReason"] != "COMPLETED"]
            out += acceptance_problems(closed, accepted(ROOT), acceptance_links(text),
                                       plan_dates(text, MAINTAINER_SLICES))
        else:
            out = dependency_problems(gh("issue", "view", str(PILOT), "--json", "body")["body"], text)
            if not args.dependencies:
                pilot_activity = comments(PILOT)
                start = first_start([
                    dict(c, body=comment_at(c, timestamp(c["created_at"])))
                    for c in pilot_activity if timestamp(c.get("created_at"))
                ])
                cutoff = start or (datetime.now(timezone.utc) if args.ready else None)
                closed, opened = prerequisites(text)
                if cutoff is None:
                    out += problems(start, {}, closed, opened)
                else:
                    info = {n: gh("issue", "view", str(n), "--json", "state,stateReason,closedAt,createdAt")
                            for n in dict.fromkeys(closed + opened)}
                    out += problems(cutoff, info, closed, opened)
                    out += privacy_problems(cutoff, ROOT)
                    out += trial_problems(cutoff, comments(TRIAL))
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print(f"check could not verify the evidence: {error}")
        return 1
    print("\n".join(out) or "ok")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
