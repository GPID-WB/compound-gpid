"""Show or change a version 1 project roadmap without contacting a tracker."""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import unicodedata
from contextlib import contextmanager
from pathlib import Path, PureWindowsPath
from urllib.parse import urlsplit

VERSION = "compound-gpid-roadmap-v1"
STATES = ("idea", "planned", "active", "done")
REPO = r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate key {key!r}")
        obj[key] = value
    return obj


class InvalidNumber(str):
    """Keep the spelling until the containing key or list index is known."""


def number(text):
    try:
        value = float(text) if any(c in text for c in ".eE") else int(text)
        if json.dumps(value, allow_nan=False) == text:
            return value
    except ValueError:
        pass
    return InvalidNumber(text)


def check_numbers(value, place="roadmap"):
    if isinstance(value, InvalidNumber):
        raise ValueError(f"invalid number at {place}: {value} would change when saved")
    if isinstance(value, dict):
        for key, item in value.items():
            check_numbers(item, f"{place}.{key}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            check_numbers(item, f"{place}[{i}]")


def check_repo(block, place):
    require(isinstance(block, dict), f"invalid {place}")
    if block.get("repo") is not None:
        require(isinstance(block["repo"], str) and re.fullmatch(REPO, block["repo"]), f"invalid {place}.repo")


def check(data):
    require(isinstance(data, dict) and data.get("schemaVersion") == VERSION, "unknown schemaVersion")
    settings = data.get("githubIssues")
    if settings is None:
        settings = {}
    check_repo(settings, "githubIssues")
    for key in ("enabled", "autoCreate"):
        require(settings.get(key) is None or isinstance(settings[key], bool), f"invalid githubIssues.{key}")
    ids = {"milestones": set(), "features": set()}

    def items(parent, key, where, states):
        seen = ids[key]
        require(isinstance(parent.get(key), list), f"{where}{key} must be a list")
        for i, item in enumerate(parent[key]):
            place = f"{where}{key}[{i}]"
            require(isinstance(item, dict), f"{place} must be an object")
            for field in ("id", "title", "objective") if key == "milestones" else ("id", "title"):
                require(isinstance(item.get(field), str) and item[field].strip(), f"missing {place}.{field}")
            name = item["id"]
            require(re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", name), f"invalid {place}.id")
            require(name not in seen, f"duplicate id {name} at {place}")
            seen.add(name)
            require(item.get("status") in states, f"unknown {place}.status")
            yield item, place

    for m, path in items(data, "milestones", "", ("planned", "in-progress", "done")):
        for f, place in items(m, "features", path + ".", STATES):
            require(f.get("plan") is None or isinstance(f["plan"], str), f"invalid {place}.plan")
            if f.get("github") is not None:
                g = f["github"]
                check_repo(g, place + ".github")
                if g.get("createdAt") is not None:
                    require(isinstance(g["createdAt"], str) and re.fullmatch(
                        r"\d{4}-\d{2}-\d{2}", g["createdAt"]), f"invalid {place}.github.createdAt")
                if g.get("issueNumber") is not None:
                    n = g["issueNumber"]
                    require(type(n) is int and n > 0, f"invalid {place}.github.issueNumber")
                if g.get("issueUrl") is not None:
                    require(isinstance(g["issueUrl"], str) and re.fullmatch(
                        rf"https://github\.com/{REPO}/issues/[1-9][0-9]*", g["issueUrl"]),
                        f"invalid {place}.github.issueUrl")
    return ids["milestones"] | ids["features"]


def cascade(milestones, saved=False):
    notices = []
    for m in milestones:
        old = m["status"]
        states = {f["status"] for f in m["features"]}
        if states == {"done"}:
            m["status"] = "done"
        elif states & {"active", "done"}:
            m["status"] = "in-progress"
        else:
            m["status"] = "planned"
        if old != m["status"]:
            action = "changed" if saved else "out of date"
            notices.append(f"{m['id']}: {action}, {old} -> {m['status']} from its features")
    return notices


def find(items, name):
    for item in items:
        if item["id"] == name:
            return item
    raise ValueError(f"no such id: {name}")


def add(args, milestones, seen):
    if args.feature is None:
        require(args.description is None, "--description needs --feature")
        title, group = args.milestone, milestones
        fields = dict(objective=args.objective, status="planned", features=[])
    else:
        title, group = args.feature, find(milestones, args.milestone)["features"]
        fields = dict(status="idea", plan=None)
        if args.description is not None:
            fields["description"] = args.description
    for item in group:
        require(item["title"].strip().casefold() != title.strip().casefold(),
                f"already added as {item['id']}")
    folded = "".join(c for c in unicodedata.normalize("NFD", title.lower()) if not unicodedata.combining(c))
    base = re.sub("[^a-z0-9]+", "-", folded).strip("-") or "item"
    name, number = base, 2
    while name in seen:
        name = f"{base}-{number}"
        number += 1
    group.append(dict(id=name, title=title, **fields))
    return name


def issue(feature, value, default_repo, notices):
    error = "expected an issue URL or owner/repo#number"
    match = re.fullmatch(rf"({REPO})#([1-9][0-9]*)", value)
    if not match:
        require(not re.search(r"[\s\\\x00-\x1f]", value), error)
        url = urlsplit(value)
        require(url.scheme in ("https", "http") and url.hostname and not url.username
                and url.port != 0 and url.path.strip("/") and "@" not in url.netloc, error)
        if ":" not in url.hostname:
            for label in url.hostname.rstrip(".").split("."):
                require(re.fullmatch(r"[^\W_](?:[\w-]*[^\W_])?", label), error)
        if url.hostname.rstrip(".") not in ("github.com", "www.github.com"):
            if feature.get("issue") and feature["issue"] != value:
                notices.append(f"Replaced issue {feature['issue']}")
            feature["issue"] = value
            return
        match = re.fullmatch(rf"https://(?:www\.)?github\.com/({REPO})/issues/([1-9][0-9]*)", value)
        require(match, error)
    repo, number = match.groups()
    if feature.get("github") is None:
        feature["github"] = {}
    github = feature["github"]
    url = f"https://github.com/{repo}/issues/{number}"
    old_url, old_number = github.get("issueUrl"), github.get("issueNumber")
    old_repo = github.get("repo") or default_repo
    if ((old_url and old_url != url) or (old_number and old_number != int(number))
            or (old_repo and old_repo != repo and old_number)):
        old = old_url or f"{old_repo or ''}#{old_number}"
        notices.append(f"Replaced issue {old}")
        github.pop("createdAt", None)
    if repo != default_repo or "repo" in github:
        github["repo"] = repo
    github.update(issueNumber=int(number), issueUrl=url)


def change(args, data, seen, notices):
    milestones = data["milestones"]
    if args.command == "add":
        return add(args, milestones, seen)
    f = find((f for m in milestones for f in m["features"]), args.id)
    if args.command == "link":
        if args.plan is not None:
            path = Path(args.plan.replace("\\", "/"))
            root = args.project.resolve()
            require(not PureWindowsPath(args.plan).anchor and ".." not in path.parts
                    and (root / path).resolve().is_relative_to(root) and (root / path).is_file(),
                    "expected an existing plan inside the project")
            if f.get("plan") and f["plan"] != path.as_posix():
                notices.append(f"Replaced plan {f['plan']}")
            f["plan"] = path.as_posix()
            if f["status"] == "idea":
                f["status"] = "planned"
        else:
            issue(f, args.issue, (data.get("githubIssues") or {}).get("repo"), notices)
    else:
        if args.command == "start" and f["status"] == "done":
            notices.append(f"{f['id']}: was done, now active")
        f["status"] = "active" if args.command == "start" else "done"
    return f["id"]


def view(args, milestones):
    if args.milestone is not None:
        milestones = [find(milestones, args.milestone)]
    if args.id is not None:
        find((f for m in milestones for f in m["features"]), args.id)
    print("# Roadmap")
    for m in milestones:
        features = [f for f in m["features"] if (args.id is None or f["id"] == args.id)
                    and (not args.status or f["status"] == args.status)]
        if not features and (args.id or args.status):
            continue
        print(f"\n## {m['title']} (`{m['id']}`, {m['status']})\n\n{m['objective']}\n")
        for f in features:
            print(f"- **{f['title']}** (`{f['id']}`, {f['status']})")
            for text in (f.get("description"), f.get("plan"), (f.get("github") or {}).get("issueUrl"), f.get("issue")):
                if text:
                    print(f"  - {text}")


def encode(data):
    return (json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode("utf-8")


def open_lock(path):
    if os.name != "nt":
        return os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    # Open the link itself on Windows, never its target.
    import ctypes
    import msvcrt
    from ctypes import wintypes
    create = ctypes.WinDLL("kernel32", use_last_error=True).CreateFileW
    create.restype = wintypes.HANDLE
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    handle = create(str(path), 0xC0000000, 3, None, 4, 0x00200000, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    return msvcrt.open_osfhandle(handle, os.O_RDWR)


@contextmanager
def writer(project):
    key = os.path.normcase(str(project.resolve()))
    user = os.getuid() if hasattr(os, "getuid") else ""
    digest = hashlib.sha256(os.fsencode(key)).hexdigest()
    path = Path(tempfile.gettempdir()) / f"cg-roadmap-{user}-{digest}.lock"
    with os.fdopen(open_lock(path), "r+b") as lock:
        require(not path.is_symlink(), "refusing a link for the roadmap lock")
        deadline = time.monotonic() + 5
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except (BlockingIOError, PermissionError):
                require(time.monotonic() < deadline, "another command is saving the roadmap. Try again.")
                time.sleep(0.05)
        yield


def read(path):
    require(not path.is_symlink(), "refusing a link")
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def replace(path, content, original):
    out = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    tmp = Path(out.name)
    try:
        with out:
            out.write(content)
        if original is None:
            mask = os.umask(0)
            os.umask(mask)
            mode = 0o666 & ~mask
        else:
            mode = path.stat().st_mode & 0o7777
            require(mode & 0o222 and os.access(path, os.W_OK), "file is read-only")
        os.chmod(tmp, mode)
        require(read(path) == original, "file changed while saving. Check it and try again.")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def run(args):
    if args.command == "view":
        return process(args)
    with writer(args.project):
        process(args)


def process(args):
    path = args.project / "roadmap.json"
    raw = read(path)
    if raw is None:
        require(args.command == "add" and args.feature is None, "file missing; add a milestone first")
        data = dict(schemaVersion=VERSION, milestones=[])
    else:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique,
                          parse_constant=InvalidNumber, parse_float=number, parse_int=number)
        check_numbers(data)
    seen = check(data)
    if args.command == "view":
        for notice in cascade(data["milestones"]):
            print(notice)
        view(args, data["milestones"])
        return
    before = encode(data)
    notices = []
    name = change(args, data, seen, notices)
    check(data)
    if before == encode(data):
        print(f"{name}: no change", *cascade(data["milestones"]), sep="\n")
        return
    notices.extend(cascade(data["milestones"], saved=True))
    replace(path, encode(data), raw)
    if raw is not None and before != raw:
        print("Also changed the file layout to two spaces and LF line ends.")
    print(f"{name}: saved", *notices, sep="\n")


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("add", "link", "start", "done", "view"):
        sub = commands.add_parser(command)
        sub.add_argument("--project", type=Path, required=True)
        if command == "add":
            sub.add_argument("--milestone", required=True)
            group = sub.add_mutually_exclusive_group(required=True)
            group.add_argument("--objective")
            group.add_argument("--feature")
            sub.add_argument("--description")
        elif command == "view":
            sub.add_argument("id", nargs="?")
            sub.add_argument("--milestone")
            sub.add_argument("--status", choices=STATES)
        else:
            sub.add_argument("id")
            if command == "link":
                group = sub.add_mutually_exclusive_group(required=True)
                group.add_argument("--plan")
                group.add_argument("--issue")
    return parser.parse_args()


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors=stream.errors)
    try:
        run(arguments())
    except (ValueError, OSError, RecursionError) as error:
        sys.exit(f"roadmap.json: {error}")
