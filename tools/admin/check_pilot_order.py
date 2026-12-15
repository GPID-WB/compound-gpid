"""C72 and C138 of the 2.0 release plan: the pilot (#243) started only after its prerequisites were done, and each
closed issue labelled `v2.0` was accepted first.

Without arguments (C72), fails when no comment on #243 starts with "Pilot started", when an issue of the rows S2 to S16
and S28 to S36 of the table of Estimated dates is open or closed after that comment, or when an issue the table names
by its title (one S1 opens) was created after it, or when no work report dates the privacy office's answer, under
`## Privacy office`, on or before that comment's day. With --acceptances (C138, R111), fails when a closed issue labelled
`v2.0` has no record of `cg.py approve`, earlier than its close, whose digest holds the decisions list of its work
report as it now reads, with a line of that list that names the issue and accepts it with no negation word (not, no,
yet to, wait, pending, ...). Reads GitHub with `gh`, the plan, and of each record under .cg-docs/approvals/ only its
artifact, time and digest; writes nothing.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from label_v2_issues import PLAN, REPO, ROOT, plan_dates

sys.path.insert(0, str(ROOT / "packs" / "core" / "cg" / "scripts"))
import cg

PILOT = 243
PILOT_SLICES = {f"S{n}" for n in [*range(2, 17), *range(28, 37)]}  # R53: the slices done before the pilot


def gh(*args):
    return json.loads(subprocess.run(["gh", *args, "--repo", REPO], capture_output=True, text=True,
                                     check=True).stdout)


def prerequisites(text):
    """(the issues closed before the pilot, the titles of the issues S1 opens), from the table of Estimated dates."""
    return list(plan_dates(text, PILOT_SLICES)), [k for k in plan_dates(text) if isinstance(k, str)]


def problems(start, issues, closed, opened):
    """`start` is the time of the comment that starts the pilot; `issues` maps each key to state and times."""
    if start is None:
        return [f'no comment on #{PILOT} starts with "Pilot started"']
    out = [f"{k}: not found" for k in dict.fromkeys(closed + opened) if k not in issues]
    for key in closed:
        i = issues.get(key)
        if i and (i["state"] != "CLOSED" or not i["closedAt"] or i["closedAt"] > start):
            out.append(f"{key}: {'open' if i['state'] != 'CLOSED' else 'closed ' + i['closedAt']}, pilot started {start}")
    out += [f"{k}: created {issues[k]['createdAt']}, after the pilot started {start}"
            for k in opened if k in issues and issues[k]["createdAt"] > start]
    return out


def privacy_problems(start, root):
    """R53: a `Date:` line under `## Privacy office` in a work report, on or before the day the pilot started."""
    dates = [d for p in sorted((root / ".cg-docs" / "work-reports").glob("*.md")) for d in re.findall(
        r"(?im)^\W*date:\s*(\d{4}-\d{2}-\d{2})", cg.section(p.read_text(encoding="utf-8"), "## Privacy office"))]
    return [] if start is None or any(d <= start[:10] for d in dates) else [
        f"no work report records the privacy office's answer under ## Privacy office dated before {start}"]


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


def acceptance_problems(closed, found):
    """`closed` maps each closed issue to the time of its close; `found` is what accepted() gives."""
    return [f"#{n}: closed {at} with no earlier recorded acceptance" for n, at in sorted(closed.items())
            if not any(time < at and n in issues for time, issues in found)]


def main(argv=None):
    if argv == ["--acceptances"]:
        closed = {i["number"]: i["closedAt"] for i in gh("issue", "list", "--label", "v2.0", "--state", "closed",
                                                         "--limit", "200", "--json", "number,closedAt")}
        out = acceptance_problems(closed, accepted(ROOT))
        print("\n".join(out) or f"ok: {len(closed)} closed issues labelled v2.0, each accepted first")
        return 1 if out else 0
    if argv:
        print("usage: check_pilot_order.py [--acceptances]")
        return 2
    closed, opened = prerequisites(PLAN.read_text(encoding="utf-8"))
    comments = gh("issue", "view", str(PILOT), "--json", "comments")["comments"]
    start = min((c["createdAt"] for c in comments if c["body"].lstrip().startswith("Pilot started")), default=None)
    fields = ["--json", "number,title,state,closedAt,createdAt"]
    issues = {n: gh("issue", "view", str(n), *fields) for n in closed if isinstance(n, int)}
    for title in dict.fromkeys(k for k in closed + opened if isinstance(k, str)):
        found = [i for i in gh("issue", "list", "--state", "all", "--search", f"{title} in:title", *fields)
                 if i["title"] == title]
        if len(found) == 1:
            issues[title] = found[0]
    out = problems(start, issues, closed, opened) + privacy_problems(start, ROOT)
    print("\n".join(out) or "ok")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
