"""C72 of the 2.0 release plan: the pilot (#243) started only after S1 to S16 were done.

Fails when no comment on #243 starts with "Pilot started", when an issue of S2 to S16 is open or closed after
that comment, or when an issue S1 opens was created after it. Reads GitHub with `gh`; writes nothing.
"""
import json
import subprocess
import sys

REPO = "GPID-WB/compound-gpid"
PILOT = 243
NUMBERS = [260, 259, 230, 232, 254, 233, 234, 236, 237, 239]  # S2 to S13
CLOSED_TITLES = ["v2 lang-r without method numbers", "v2 one-page start",  # S14 to S16
                 "v2 test install on a World Bank Windows machine"]
OPENED_TITLES = CLOSED_TITLES + ["v2 3.1b: lang-python pack, written for efficiency",  # every issue S1 opens
                                 "v2 methodology pass: no pack picks a method for the user"]
KEYS = NUMBERS + OPENED_TITLES


def gh(*args):
    return json.loads(subprocess.run(["gh", *args, "--repo", REPO], capture_output=True, text=True,
                                     check=True).stdout)


def problems(start, issues):
    """`start` is the time of the comment that starts the pilot; `issues` maps each key to state and times."""
    if start is None:
        return [f'no comment on #{PILOT} starts with "Pilot started"']
    out = [f"{k}: not found" for k in KEYS if k not in issues]
    for key in NUMBERS + CLOSED_TITLES:
        i = issues.get(key)
        if i and (i["state"] != "CLOSED" or not i["closedAt"] or i["closedAt"] > start):
            out.append(f"{key}: {'open' if i['state'] != 'CLOSED' else 'closed ' + i['closedAt']}, pilot started {start}")
    out += [f"{k}: created {issues[k]['createdAt']}, after the pilot started {start}"
            for k in OPENED_TITLES if k in issues and issues[k]["createdAt"] > start]
    return out


def main():
    comments = gh("issue", "view", str(PILOT), "--json", "comments")["comments"]
    start = min((c["createdAt"] for c in comments if c["body"].lstrip().startswith("Pilot started")), default=None)
    fields = ["--json", "number,title,state,closedAt,createdAt"]
    issues = {n: gh("issue", "view", str(n), *fields) for n in NUMBERS}
    for title in OPENED_TITLES:
        found = [i for i in gh("issue", "list", "--state", "all", "--search", f"{title} in:title", *fields)
                 if i["title"] == title]
        if len(found) == 1:
            issues[title] = found[0]
    out = problems(start, issues)
    print("\n".join(out) or "ok")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
