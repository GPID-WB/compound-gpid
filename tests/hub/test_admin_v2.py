"""Tests for tools/admin/label_v2_issues.py and tools/admin/check_pilot_order.py (S1 and S28 of the 2.0 release plan).

The made-up tasks and plans below stand for no real ClickUp task; each expected date is read from the
made-up table by the test, never typed twice.
"""
import importlib.util
import json
import re
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[2]
PLAN = HUB / ".cg-docs" / "plans" / "2026-11-30-release-compound-gpid-2-0.md"


def load(name):
    spec = importlib.util.spec_from_file_location(name, HUB / "tools" / "admin" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TABLE = """## Estimated dates

| Slice | Issue | Start | Due |
|---|---|---|---|
| S1 | none | 2026-12-01 | 2026-12-01 |
| S2 | #10 | 2026-12-01 | 2026-12-02 |
| S3 | #10 | 2026-12-03 | 2026-12-05 |
| S4 | #11, #12 | 2026-12-04 | 2026-12-06 |
| S5 | #13, #15 | 2026-12-04 | 2026-12-06 |
| S6 | `v2 a title, with a comma` | 2026-12-07 | 2026-12-08 |

## Open questions
"""


def task(tid, issue, title=None, order=False):
    return {"id": tid, "title": title or f"task {issue}", "issue": issue,
            "start": "2026-11-01", "due": "2026-11-02", "has_order": order}


LISTING = [task("a", 10, order=True), task("b", 11), task("c", 12), task("d", 13, order=True), task("f", 15, order=True),
           task("e", 14, title="v2 a title, with a comma")]


def calls_for(module, listing=LISTING, text=TABLE):
    return module.payload(listing, module.plan_dates(text), "America/New_York")


def test_payload_from_plan_dates_gives_earliest_start_and_latest_due():
    lv = load("label_v2_issues")
    dates = lv.plan_dates(TABLE)
    assert dates[10] == ("2026-12-01", "2026-12-05")
    assert dates["v2 a title, with a comma"] == ("2026-12-07", "2026-12-08")
    single = {c["task_id"]: c for c in calls_for(lv) if c["call"] == "clickup_update_task"}
    assert single["a"]["start_date"] == "2026-12-01" and single["a"]["due_date"] == "2026-12-05"
    assert single["e"]["start_date"] == "2026-12-07"


def test_payload_from_plan_dates_one_call_per_task_and_order_cleared():
    lv = load("label_v2_issues")
    calls = calls_for(lv)
    seen = [t for c in calls for t in (c.get("task_ids") or [c.get("task_id")])]
    assert sorted(seen) == sorted(t["id"] for t in LISTING)  # every task, once
    for c in calls:  # no call sets an order: the only custom field ever sent is the order, emptied
        assert c.get("custom_fields", [{"id": lv.ORDER_FIELD, "value": ""}]) == [{"id": lv.ORDER_FIELD, "value": ""}]
    cleared = {c["task_id"] for c in calls if c.get("custom_fields")}
    assert cleared == {t["id"] for t in LISTING if t["has_order"]}


def test_payload_from_plan_dates_bulk_only_for_a_whole_change_shared_by_several_tasks():
    lv = load("label_v2_issues")
    bulk = [c for c in calls_for(lv) if c["call"] == "update_many"]
    # b and c share their dates and hold no order; d and f share them too but hold one, so each goes alone.
    assert len(bulk) == 1 and sorted(bulk[0]["task_ids"]) == ["b", "c"]
    assert all(len(c["task_ids"]) > 1 for c in bulk)


def test_payload_from_plan_dates_refuses_a_task_the_table_does_not_name():
    lv = load("label_v2_issues")
    with pytest.raises(SystemExit):
        calls_for(lv, LISTING + [task("z", 99)])


def test_payload_from_plan_dates_reads_the_real_plan():
    """Each issue the real table names, by number or by title, with the earliest start and latest due of its rows."""
    lv = load("label_v2_issues")
    text = PLAN.read_text(encoding="utf-8")
    named = {}
    for issue, start, due in re.findall(r"^\| S\d+ \| (.+?) \| (\S+) \| (\S+) \|$", text.split("## Estimated dates")[1], re.M):
        for key in re.findall(r"`([^`]+)`", issue) or [int(n) for n in re.findall(r"#(\d+)", issue)]:
            named.setdefault(key, []).append((start, due))
    assert lv.plan_dates(text) == {k: (min(s for s, _ in v), max(d for _, d in v)) for k, v in named.items()}
    assert 267 in named


def raw_task(tid, issue, start_ms="1796634000000", order=None):
    fields = [] if order is None else [{"field_id": "de9439ef-a589-4723-97cd-6127763135ef", "value": order}]
    return {"id": tid, "name": f"made-up {tid}", "tags": ["v2.0"], "start_date": start_ms,
            "due_date": start_ms, "fields": fields,
            "text": f"GitHub issue: https://github.com/GPID-WB/compound-gpid/issues/{issue} (open)"}


def test_import_keeps_only_the_listed_fields(monkeypatch):
    lv = load("label_v2_issues")
    monkeypatch.setattr(lv, "github_links", lambda n: f"<!-- clickup-skills:t{n} -->")
    rows = lv.import_raw({"tasks": [raw_task("t5", 5, order=3), raw_task("t6", 6)]}, "America/New_York")
    assert all(set(r) == lv.FIELDS for r in rows)
    assert rows[0]["start"] == "2026-12-07" and rows[0]["has_order"] and not rows[1]["has_order"]


def test_import_refuses_an_id_that_github_does_not_link(monkeypatch):
    lv = load("label_v2_issues")
    monkeypatch.setattr(lv, "github_links", lambda n: "ClickUp: https://app.clickup.com/t/other")
    with pytest.raises(SystemExit):
        lv.import_raw({"tasks": [raw_task("t5", 5)]}, "America/New_York")


def test_import_keeps_a_task_with_no_dates_and_payload_gives_it_the_plans(monkeypatch):
    lv = load("label_v2_issues")
    monkeypatch.setattr(lv, "github_links", lambda n: f"<!-- clickup-skills:t{n} -->")
    rows = lv.import_raw({"tasks": [dict(raw_task("t10", 10), start_date=None, due_date=None)]}, "America/New_York")
    assert (rows[0]["start"], rows[0]["due"]) == (None, None)
    [call] = lv.payload(rows, lv.plan_dates(TABLE), "America/New_York")
    assert (call["start_date"], call["due_date"]) == lv.plan_dates(TABLE)[10]


def test_check_dates_fails_on_a_kept_order_or_a_moved_date():
    lv = load("label_v2_issues")
    dates = lv.plan_dates(TABLE)
    good = [dict(t, start=lv.dates_of(t, dates)[0], due=lv.dates_of(t, dates)[1], has_order=False) for t in LISTING]
    assert lv.date_problems(good, dates) == []
    assert lv.date_problems([dict(good[0], has_order=True)] + good[1:], dates)
    assert lv.date_problems([dict(good[0], due="2027-01-01")] + good[1:], dates)
    assert lv.date_problems([dict(good[0], start=None, due=None)] + good[1:], dates)


def test_pilot_order_fails_while_a_prerequisite_closes_after_the_start():
    po = load("check_pilot_order")
    closed, opened = po.prerequisites(TABLE)
    start = "2026-12-16T12:00:00Z"
    issues = {k: {"state": "CLOSED", "closedAt": "2026-12-10T00:00:00Z", "createdAt": "2026-12-01T00:00:00Z"}
              for k in closed + opened}
    assert po.problems(start, issues, closed, opened) == []
    late = {**issues, closed[0]: {"state": "CLOSED", "closedAt": "2026-12-20T00:00:00Z",
                                  "createdAt": "2026-12-01T00:00:00Z"}}
    assert po.problems(start, late, closed, opened)
    still_open = {**issues, closed[1]: {"state": "OPEN", "closedAt": None, "createdAt": "2026-12-01T00:00:00Z"}}
    assert po.problems(start, still_open, closed, opened)
    assert po.problems(None, issues, closed, opened)  # no comment starts the pilot


PILOT_TABLE = TABLE.replace("| S6 |", "| S17 | #99 | 2026-12-09 | 2026-12-09 |\n| S28 | #20 | 2026-12-01 | 2026-12-01 |\n| S6 |")


def test_issues_from_plan_table_give_the_pilots_prerequisites():
    po = load("check_pilot_order")
    closed, opened = po.prerequisites(PILOT_TABLE)
    assert sorted(closed, key=str) == sorted([10, 11, 12, 13, 15, 20, "v2 a title, with a comma"], key=str)
    assert opened == ["v2 a title, with a comma"] and po.plan_dates.__module__ == "label_v2_issues"


def test_issues_from_plan_table_are_the_ones_check_holds_the_listing_to():
    lv = load("label_v2_issues")
    dates = lv.plan_dates(TABLE)
    assert lv.check(LISTING, dates, {10, 11, 12, 13, 14, 15}) == []
    assert lv.check([task("a", 10, order=True)], dates, {10})  # the table names more issues than the listing
    assert lv.check(LISTING + [task("z", 99)], dates, {10, 11, 12, 13, 14, 15, 99})  # one the table does not name
    assert lv.check(LISTING, dates, {10, 11, 12, 13, 14})  # #15 lacks the label
    assert lv.check([dict(LISTING[0], start=None)] + LISTING[1:], dates, {10, 11, 12, 13, 14, 15}) == []


def test_issues_from_plan_table_no_count_or_list_is_typed():
    for name in ("label_v2_issues", "check_pilot_order"):
        source = (HUB / "tools" / "admin" / f"{name}.py").read_text(encoding="utf-8")
        assert not re.search(r"^(COUNT|NUMBERS)\b|\[\s*\d{3},", source, re.M), name


def approval(root, name, decisions, time, digest=None, confirms=True):
    po = load("check_pilot_order")
    report = f".cg-docs/work-reports/{name}.md"
    (root / report).parent.mkdir(parents=True, exist_ok=True)
    (root / ".cg-docs" / "approvals").mkdir(parents=True, exist_ok=True)
    (root / report).write_text(f"---\ntype: work-report\n---\n## Decisions\n\n{decisions}\n\n## Changed\n")
    record = {"artifact": report, "hash": digest or po.cg.text_hash(decisions), "time": time,
              "kind": "final-reply", "confirms": confirms}
    (root / ".cg-docs" / "approvals" / f"{name}.1.json").write_text(json.dumps(record))


def test_acceptances_need_an_earlier_record_of_a_list_that_names_the_issue(tmp_path):
    po = load("check_pilot_order")
    approval(tmp_path, "a", "| D1 | accept #10, #11 |\n| D2 | drop F3, which names #12 |", "2026-12-05T10:00:00Z")
    approval(tmp_path, "b", "| D1 | accept #13 |", "2026-12-05T10:00:00Z", digest="sha256:" + "0" * 64)
    found = po.accepted(tmp_path)
    assert po.acceptance_problems({10: "2026-12-06T00:00:00Z", 11: "2026-12-06T00:00:00Z"}, found) == []
    assert po.acceptance_problems({10: "2026-12-04T00:00:00Z"}, found)  # closed before the reply
    assert po.acceptance_problems({12: "2026-12-06T00:00:00Z"}, found)  # named, but not accepted
    assert po.acceptance_problems({13: "2026-12-06T00:00:00Z"}, found)  # the list changed after the reply
    approval(tmp_path, "c", "| D1 | accept #14 |\n| D2 | not accepted: #15 |", "2026-12-05T10:00:00Z", confirms=False)
    approval(tmp_path, "d", "| D1 | not accepted: #16 |", "2026-12-05T10:00:00Z")
    found = po.accepted(tmp_path)
    assert po.acceptance_problems({14: "2026-12-06T00:00:00Z"}, found)  # a reply that changes, confirming nothing
    assert po.acceptance_problems({16: "2026-12-06T00:00:00Z"}, found)  # a line that does not accept
