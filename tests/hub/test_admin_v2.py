"""Tests for tools/admin/label_v2_issues.py and tools/admin/check_pilot_order.py (S1 of the 2.0 release plan).

The made-up tasks and plans below stand for no real ClickUp task; each expected date is read from the
made-up table by the test, never typed twice.
"""
import importlib.util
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
    lv = load("label_v2_issues")
    dates = lv.plan_dates(PLAN.read_text(encoding="utf-8"))
    assert len(dates) == 24
    assert dates[239] == ("2026-12-09", "2026-12-14")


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


def test_check_dates_fails_on_a_kept_order_or_a_moved_date():
    lv = load("label_v2_issues")
    dates = lv.plan_dates(TABLE)
    good = [dict(t, start=lv.dates_of(t, dates)[0], due=lv.dates_of(t, dates)[1], has_order=False) for t in LISTING]
    assert lv.date_problems(good, dates) == []
    assert lv.date_problems([dict(good[0], has_order=True)] + good[1:], dates)
    assert lv.date_problems([dict(good[0], due="2027-01-01")] + good[1:], dates)


def test_pilot_order_fails_while_a_prerequisite_closes_after_the_start():
    po = load("check_pilot_order")
    start = "2026-12-16T12:00:00Z"
    issues = {n: {"state": "CLOSED", "closedAt": "2026-12-10T00:00:00Z", "createdAt": "2026-12-01T00:00:00Z"}
              for n in po.KEYS}
    assert po.problems(start, issues) == []
    late = {**issues, po.KEYS[0]: {"state": "CLOSED", "closedAt": "2026-12-20T00:00:00Z",
                                       "createdAt": "2026-12-01T00:00:00Z"}}
    assert po.problems(start, late)
    still_open = {**issues, po.KEYS[1]: {"state": "OPEN", "closedAt": None, "createdAt": "2026-12-01T00:00:00Z"}}
    assert po.problems(start, still_open)
    assert po.problems(None, issues)  # no comment starts the pilot
