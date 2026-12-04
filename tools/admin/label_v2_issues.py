"""The ClickUp listing of the tag `v2.0`, the GitHub label `v2.0`, and the ClickUp dates (S1 and S28 of the 2.0 release plan).

  --import RAW --tz ZONE   turn a saved connector response into the listing; RAW is a path, never a constant
  --label                  create the label `v2.0` and set it on each listed issue (a GitHub write)
  --check                  C75: the listing holds the issues of the table of Estimated dates, and only its fields,
                           and the labels match it
  --payload --tz ZONE      print the ClickUp calls of R57, built from the listing and the plan's Estimated dates
  --check-dates            C87: a listing imported after the send holds the plan's dates and no order

RAW is the response of the connector's `task.get_many`, projected to the fields used here:
{"tasks": [{"id", "name", "tags", "start_date", "due_date", "fields", "text"}]}, dates in ms since 1970. A task with no start or no due date is kept with null, which --payload fills.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
LISTING = ROOT / ".cg-docs" / "evidence" / "clickup-v2.0-tasks.json"
PLAN = ROOT / ".cg-docs" / "plans" / "2026-11-30-release-compound-gpid-2-0.md"
REPO = "GPID-WB/compound-gpid"
ORDER_FIELD = "de9439ef-a589-4723-97cd-6127763135ef"  # the number field `v2.0 order` of list 901113191434
FIELDS = {"id", "title", "issue", "start", "due", "has_order"}


def stop(message):
    sys.exit(f"refused: {message}")


def gh(*args):
    return subprocess.run(["gh", *args, "--repo", REPO], capture_output=True, text=True, check=True).stdout


def github_links(number):
    """The text and comments of a GitHub issue, where its link to its ClickUp task stands."""
    data = json.loads(gh("issue", "view", str(number), "--json", "body,comments"))
    return "\n".join([data["body"]] + [c["body"] for c in data["comments"]])


def day(ms, zone):
    return datetime.datetime.fromtimestamp(int(ms) / 1000, ZoneInfo(zone)).date().isoformat() if ms else None


def import_raw(raw, zone):
    rows = []
    for t in raw["tasks"]:
        issues = set(re.findall(r"github\.com/GPID-WB/compound-gpid/issues/(\d+)", t["text"] or ""))
        if len(issues) != 1:
            stop(f"task {t['id']} names {len(issues)} GitHub issues, not one")
        issue = int(issues.pop())
        links = github_links(issue)
        if f"clickup-skills:{t['id']} " not in links and f"app.clickup.com/t/{t['id']}" not in links:
            stop(f"GitHub issue #{issue} does not link ClickUp task {t['id']}: a copying mistake, or a missing link")
        order = any(f["field_id"] == ORDER_FIELD and f.get("value") not in (None, "") for f in t["fields"] or [])
        rows.append({"id": t["id"], "title": t["name"], "issue": issue, "start": day(t["start_date"], zone),
                     "due": day(t["due_date"], zone), "has_order": order})
    return sorted(rows, key=lambda r: r["issue"])


def plan_dates(text, slices=None):
    """Each issue of the table of Estimated dates, by number or by title, with its earliest start and latest due;
    of the rows of `slices` alone when given."""
    table = text.split("## Estimated dates", 1)[1].split("\n## ", 1)[0]
    dates = {}
    for line in table.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4 or not re.fullmatch(r"S\d+", cells[0]) or slices is not None and cells[0] not in slices:
            continue
        titles = re.findall(r"`([^`]+)`", cells[1])
        keys = titles + [int(n) for n in re.findall(r"#(\d+)", re.sub(r"`[^`]+`", "", cells[1]))]
        for key in keys:
            start, due = dates.get(key, (cells[2], cells[3]))
            dates[key] = (min(start, cells[2]), max(due, cells[3]))
    return dates


def dates_of(row, dates):
    key = row["issue"] if row["issue"] in dates else row["title"]
    if key not in dates:
        stop(f"the table of Estimated dates names neither #{row['issue']} nor '{row['title']}'")
    return dates[key]


def payload(rows, dates, zone):
    """R57: one call per task; one `update_many` only for a whole change that several tasks share."""
    groups = {}
    for row in rows:
        groups.setdefault(dates_of(row, dates) + (row["has_order"],), []).append(row["id"])
    calls = []
    for (start, due, order), ids in sorted(groups.items()):
        if len(ids) > 1 and not order:
            ms = [int(datetime.datetime.fromisoformat(d + "T09:00").replace(tzinfo=ZoneInfo(zone)).timestamp()
                      * 1000) for d in (start, due)]
            calls.append({"call": "update_many", "task_ids": sorted(ids), "start_date": ms[0],
                          "start_date_time": False, "due_date": ms[1], "due_date_time": False})
            continue
        for tid in sorted(ids):
            call = {"call": "clickup_update_task", "task_id": tid, "start_date": start, "due_date": due}
            if order:
                call["custom_fields"] = [{"id": ORDER_FIELD, "value": ""}]
            calls.append(call)
    return calls


def date_problems(rows, dates):
    out = [f"#{r['issue']}: ClickUp holds {r['start']} to {r['due']}, the plan {s} to {d}"
           for r in rows for s, d in [dates_of(r, dates)] if (r["start"], r["due"]) != (s, d)]
    return out + [f"#{r['issue']}: ClickUp still holds a value of `v2.0 order`" for r in rows if r["has_order"]]


def check(rows, dates, labelled):
    """C75: one task for each issue the table of Estimated dates names, by number or by title; `labelled` is the
    set of issues that carry the label."""
    keys = [r.get("issue") if r.get("issue") in dates else r.get("title") for r in rows]
    out = [f"{k}: in the table of Estimated dates, not in the listing" for k in dates if k not in keys]
    out += [f"#{r.get('issue')}: in the listing, not in the table of Estimated dates" for r, k in zip(rows, keys)
            if k not in dates]
    out += [f"the listing holds {len(rows)} tasks for {len(dates)} issues"] * (not out and len(rows) != len(dates))
    out += [f"task {r.get('id')} holds fields other than {sorted(FIELDS)}" for r in rows if set(r) != FIELDS]
    listed = {r.get("issue") for r in rows}
    out += [f"#{n} lacks the label v2.0" for n in sorted(listed - labelled)]
    return out + [f"#{n} carries the label v2.0 and is not in the listing" for n in sorted(labelled - listed)]


def read_listing():
    if not LISTING.is_file():
        sys.exit(f"missing: {LISTING.relative_to(ROOT)}")
    return json.loads(LISTING.read_text(encoding="utf-8"))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--import", dest="raw", metavar="RAW")
    for flag in ("--label", "--check", "--payload", "--check-dates"):
        mode.add_argument(flag, action="store_true")
    p.add_argument("--tz", help="the ClickUp account's time zone, such as America/New_York")
    a = p.parse_args(argv)
    if (a.raw or a.payload) and not a.tz:
        p.error("--import and --payload need --tz")
    if a.raw:
        rows = import_raw(json.loads(Path(a.raw).read_text(encoding="utf-8")), a.tz)
        LISTING.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {len(rows)} tasks to {LISTING.relative_to(ROOT)}")
        return 0
    rows, dates = read_listing(), plan_dates(PLAN.read_text(encoding="utf-8"))
    if a.payload:
        print(json.dumps(payload(rows, dates, a.tz), indent=1))
        return 0
    if a.label:
        if "v2.0" not in gh("label", "list", "--search", "v2.0", "--json", "name"):
            gh("label", "create", "v2.0", "--description", "In the scope of the 2.0 release", "--color", "0E8A16")
        for r in rows:
            gh("issue", "edit", str(r["issue"]), "--add-label", "v2.0")
        print(f"labelled {len(rows)} issues")
        return 0
    if a.check:
        labelled = {i["number"] for i in json.loads(gh("issue", "list", "--label", "v2.0", "--state", "all",
                                                        "--limit", "200", "--json", "number"))}
    out = check(rows, dates, labelled) if a.check else date_problems(rows, dates)
    print("\n".join(out) or "ok")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
