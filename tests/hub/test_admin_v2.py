"""Tests for tools/admin/label_v2_issues.py and tools/admin/check_pilot_order.py (S1 and S28 of the 2.0 release plan).

The made-up tasks and plans below stand for no real ClickUp task; each expected date is read from the
made-up table by the test, never typed twice.
"""
import functools
import importlib.util
import json
import re
import subprocess
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[2]
PLAN = HUB / ".cg-docs" / "release" / "2.0.md"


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
    assert {267, 296} <= set(named) and len(named) == 29
    assert lv.release_dates(text) == lv.plan_dates(text)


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
    assert sorted(closed, key=str) == sorted([10, 11, 12, 13, 15, 20, 238, 294, 299], key=str)
    assert opened == [] and po.plan_dates.__module__ == "label_v2_issues"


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
    negated = ["#17 not yet accepted", "no: #18 is accepted later", "#19 is yet to be accepted",
               "#20 waits to be accepted", "#21 pending, accept later",  # record 0257: a negation before accept
               "#22 acceptance pending", "#23 awaiting acceptance"]  # review round 2: or after it
    approval(tmp_path, "e", "\n".join(f"| D{n} | {text} |" for n, text in enumerate(negated, 1)), "2026-12-05T10:00:00Z")
    found = po.accepted(tmp_path)
    for n in range(17, 24):
        assert po.acceptance_problems({n: "2026-12-06T00:00:00Z"}, found), n


# tools/admin/check_worked_values.py (R113, C148) and tools/admin/review_items.py (R17, R58, R117), S13.
# Each expected value is computed here from the made-up rows by FGT's own formula, never typed.
def fgt(rows, line, alpha):
    """rows: (welfare, weight); a unit at the line is not poor."""
    return sum(w * ((line - y) / line) ** alpha for y, w in rows if y < line) / sum(w for _, w in rows)


def example(tmp_path, body, rows, header="welfare weight", line=20):
    data = "\n".join(" ".join(str(v) for v in row) for row in rows)
    text = (f"# Made-up page\n\n## Worked example\n\n{body}\n\n```stata\nversion 19\nclear\ninput double {header}\n"
            f"{data}\nend\nlocal line {line}\n```\n\n## Next section\n\n```stata\nlocal line 99\n```\n")
    (tmp_path / "page.md").write_text(text)
    return tmp_path / "page.md"


@functools.lru_cache(maxsize=None)
def loaded(name):
    return load(name)


def compute(path, measure="fgt0", **options):
    return loaded("check_worked_values").compute(path, "## Worked example", measure, **options)


PERSONS = "One row per person, in made-up dollars per person per day."


def test_worked_values_rules_a_unit_exactly_at_the_line_is_not_poor(tmp_path):
    rows = [(10, 1), (20, 1), (30, 1), (40, 1)]
    page = example(tmp_path, PERSONS, rows)
    assert compute(page) == pytest.approx(fgt(rows, 20, 0))
    assert compute(page) != pytest.approx(sum(1 for y, _ in rows if y <= 20) / len(rows))
    for alpha in (1, 2):
        assert compute(page, f"fgt{alpha}") == pytest.approx(fgt(rows, 20, alpha))


def test_worked_values_rules_unequal_weights_change_the_value(tmp_path):
    rows = [(10, 1), (15, 4), (30, 1), (40, 2)]
    weighted = compute(example(tmp_path, PERSONS, rows))
    assert weighted == pytest.approx(fgt(rows, 20, 0))
    assert weighted != pytest.approx(compute(example(tmp_path, PERSONS, [(y, 1) for y, _ in rows])))
    no_weights = example(tmp_path, PERSONS, [(y,) for y, _ in rows], header="welfare")
    assert compute(no_weights) == pytest.approx(fgt([(y, 1) for y, _ in rows], 20, 0))


def test_worked_values_rules_person_measure_on_household_rows_weights_by_size(tmp_path):
    rows = [(10, 1, 6), (15, 2, 2), (30, 1, 2), (40, 2, 3)]
    stated = "One row per household; the measure is person-level, in made-up dollars per person per day."
    page = example(tmp_path, stated, rows, header="welfare weight hhsize")
    assert compute(page) == pytest.approx(fgt([(y, w * n) for y, w, n in rows], 20, 0))
    assert compute(page) != pytest.approx(fgt([(y, w) for y, w, _ in rows], 20, 0))
    household = compute(page, level="household")
    assert household == pytest.approx(fgt([(y, w) for y, w, _ in rows], 20, 0))
    by_argument = example(tmp_path, "In made-up dollars per person per day.", rows, header="welfare weight size_hh")
    assert compute(by_argument, unit="household", level="person", size="size_hh") == pytest.approx(
        fgt([(y, w * n) for y, w, n in rows], 20, 0))


def test_worked_values_rules_stop_without_a_unit_or_a_size(tmp_path):
    cwv = loaded("check_worked_values")
    rows = [(10, 1), (30, 2)]
    for body, options in (("No unit is stated here.", {}),
                          ("One row per household; the measure is person-level.", {}),
                          ("One row per household.", {})):
        with pytest.raises(cwv.WorkedValueError):
            compute(example(tmp_path, body, rows), **options)


def test_worked_values_rules_stop_on_missing_nan_or_negative_unless_a_rule_is_stated(tmp_path):
    cwv = loaded("check_worked_values")
    for rows in ([(10, 1), (".", 1), (30, 1)], [(10, 1), (-5, 1), (30, 1)], [(10, 1), (15, "."), (30, 1)]):
        with pytest.raises(cwv.WorkedValueError):
            compute(example(tmp_path, PERSONS, rows))
    page = tmp_path / "nan.md"
    page.write_text("## Worked example\n\nOne row per person.\n\n```r\nd <- data.table(welfare = c(10, NaN, 30), "
                    "weight = c(1, 1, 1))\nline <- 20\n```\n")
    with pytest.raises(cwv.WorkedValueError):
        compute(page)
    dropped = PERSONS + " Rows with missing welfare or weight are dropped."
    assert compute(example(tmp_path, dropped, [(10, 1), (".", 1), (30, 1)])) == pytest.approx(fgt([(10, 1), (30, 1)], 20, 0))
    assert compute(example(tmp_path, dropped, [(10, 1), (15, "."), (30, 1)])) == pytest.approx(fgt([(10, 1), (30, 1)], 20, 0))
    welfare_only = PERSONS + " Missing welfare is dropped."  # review round 2: the rule names welfare, not the weight
    assert compute(example(tmp_path, welfare_only, [(10, 1), (".", 1), (30, 1)])) == pytest.approx(fgt([(10, 1), (30, 1)], 20, 0))
    for rows in ([(10, 1), (15, "."), (30, 1)], [(10, 1), (".", "."), (30, 1)]):
        with pytest.raises(cwv.WorkedValueError):
            compute(example(tmp_path, welfare_only, rows))
    household = "One row per household; the measure is person-level. Missing welfare or weight are dropped."
    with pytest.raises(cwv.WorkedValueError):  # a missing size, which the rule does not name
        compute(example(tmp_path, household, [(10, 1, 2), (15, 1, "."), (30, 1, 3)], header="welfare weight hhsize"))
    every = PERSONS + " Missing values are dropped."  # no variable named: the rule for all
    assert compute(example(tmp_path, every, [(10, 1), (15, "."), (30, 1)])) == pytest.approx(fgt([(10, 1), (30, 1)], 20, 0))
    zero = PERSONS + " Negative welfare is set to zero."
    assert compute(example(tmp_path, zero, [(10, 1), (-5, 1), (30, 1)]), "fgt1") == pytest.approx(
        fgt([(10, 1), (0, 1), (30, 1)], 20, 1))


def test_worked_values_rules_stop_on_an_unknown_weight_unequal_lengths_or_a_value_at_or_below_zero(tmp_path):
    cwv = loaded("check_worked_values")
    rows = [(10, 1), (15, 4), (30, 1), (40, 2)]
    with pytest.raises(cwv.WorkedValueError):  # F3 and record 0256: never equal weights in silence
        compute(example(tmp_path, PERSONS, rows, header="welfare wt"))
    unknown = example(tmp_path, PERSONS, rows, header="welfare pop_weight")
    with pytest.raises(cwv.WorkedValueError):
        compute(unknown)
    assert compute(unknown, weight="pop_weight") == pytest.approx(fgt(rows, 20, 0))
    assert compute(example(tmp_path, PERSONS, rows, header="welfare wt"), weight="wt") == pytest.approx(fgt(rows, 20, 0))
    ids = [(n, y) for n, (y, _) in enumerate(rows, 1)]  # review round 2: an identifier is not a weight
    assert compute(example(tmp_path, PERSONS, ids, header="hhid welfare")) == pytest.approx(fgt([(y, 1) for y, _ in rows], 20, 0))
    for header in ("welfare WGT", "welfare popw", "welfare expansion", "welfare factor"):
        with pytest.raises(cwv.WorkedValueError):
            compute(example(tmp_path, PERSONS, rows, header=header))
    with pytest.raises(cwv.WorkedValueError):  # --weight names a column the example does not hold
        compute(example(tmp_path, PERSONS, rows), weight="hh_weight")
    for vectors in ("welfare = c(10, 15, 30), weight = c(1, 4)", "welfare = c(10, 15), weight = c(1, 4, 2)"):
        page = tmp_path / "short.md"  # F4: no unit cut from the numerator and the denominator
        page.write_text(f"## Worked example\n\n{PERSONS}\n\n```r\nd <- data.table({vectors})\nline <- 20\n```\n")
        with pytest.raises(cwv.WorkedValueError):
            compute(page)
    household = "One row per household; the measure is person-level."
    for args in ((PERSONS, [(10, 1), (15, 0), (30, 1)]),  # F13: weights, sizes, lines above zero
                 (PERSONS, [(10, 1), (15, -2), (30, 1)]),
                 (household, [(10, 1, 2), (15, 1, 0)], "welfare weight hhsize"),
                 (PERSONS, rows, "welfare weight", 0),
                 (PERSONS + " Missing welfare is dropped.", [(".", 1), (".", 1)])):
        with pytest.raises(cwv.WorkedValueError):  # review round 2: each page is written just before its check
            compute(example(tmp_path, *args))
    with pytest.raises(cwv.WorkedValueError):
        compute(example(tmp_path, PERSONS, rows), line="-5")


def test_worked_values_rules_rerun_each_row_of_a_work_report(tmp_path):
    cwv = loaded("check_worked_values")
    rows = [(10, 1), (15, 4), (30, 1), (40, 2)]
    page = example(tmp_path, PERSONS, rows)
    value = f"{compute(page):.4f}"
    page.write_text(page.read_text().replace("```\n\n## Next", f"```\n\nThe headcount is {value}.\n\n## Next"))
    command = f"python3 tools/admin/check_worked_values.py --compute page.md '## Worked example' --measure fgt0"
    (tmp_path / ".cg-docs" / "evidence").mkdir(parents=True)
    record = {"command": command, "exit": 0}
    (tmp_path / ".cg-docs" / "evidence" / "0001-ad-hoc.json").write_text(json.dumps(record))
    (tmp_path / ".cg-docs" / "work-reports").mkdir()
    report = tmp_path / ".cg-docs" / "work-reports" / "r.md"
    row = f"| page.md | ## Worked example | fgt0 | {value} | .cg-docs/evidence/0001-ad-hoc.json |"
    head = "## Worked values\n\n| File | Anchor text | Measure | Value | Record |\n|---|---|---|---|---|\n"
    report.write_text(head + row + "\n")
    assert cwv.rerun(tmp_path) == []
    for wrong in (row.replace(value, "0.9999"), row.replace("0001-ad-hoc", "0002-missing")):
        report.write_text(head + wrong + "\n")
        assert cwv.rerun(tmp_path)
    report.write_text(head + row + "\n")
    (tmp_path / ".cg-docs" / "evidence" / "0001-ad-hoc.json").write_text(json.dumps(dict(record, exit=1)))
    assert cwv.rerun(tmp_path)
    report.write_text("## Changed\n")
    assert cwv.rerun(tmp_path)  # no table at all


def test_review_items_reads_the_tables_and_the_headings(tmp_path):
    ri = load("review_items")
    table = ("## 2. Correctness\n\n| # | Pri | Where | What is wrong | Fix | Evidence |\n|---|---|---|---|---|---|\n"
             "| C1 | P0 | `a.md:3` | Says `x || y` works. | Use `z`. | measured (ran): r(198) |\n"
             "| C2 | P2 | various | Small errors (`b.md:4`, measured). | Correct. | as stated |\n"
             "| C3 | P1 | `c.md:9` | Drops rows. | Count first. | inferred |\n\n"
             "## 4. Gaps\n\n| # | Pri | Gap | What the pack needs | Evidence |\n|---|---|---|---|---|\n"
             "| G1 | P1 (rule) / P2 (full reference) | No weights. | `svy` and `subpop()`. | measured (tool) |\n")
    (tmp_path / "s.md").write_text(table)
    items = {i["id"]: i for i in ri.items(tmp_path / "s.md")}
    assert list(items) == ["C1", "C2", "C3", "G1"]
    assert items["C1"]["what"] == "Says `x || y` works." and items["C1"]["fix"] == "Use `z`."
    assert [items[k]["measured"] for k in items] == [True, True, False, True]
    assert items["G1"]["priority"] == "P1" and items["G1"]["fix"] == "`svy` and `subpop()`."
    assert items["G1"]["section"].startswith("## 4.")
    headings = ("## 2. Correctness\n\n**C1. P0. Weights are dropped.** *Measured.*\n\nMore text.\n\n"
                "**C2. P1, and P0 with NaN. NaN is missed.** *Inferred* by reading.\n\n"
                "**C3. P2. Merges.**\n\n*Measured:* a count.\n")
    (tmp_path / "p.md").write_text(headings)
    items = {i["id"]: i for i in ri.items(tmp_path / "p.md")}
    assert [(k, i["priority"], i["measured"]) for k, i in items.items()] == [
        ("C1", "P0", True), ("C2", "P1", False), ("C3", "P2", True)]
    (tmp_path / "none.md").write_text("# Nothing here\n")
    with pytest.raises(ri.ReviewError):
        ri.items(tmp_path / "none.md")


def test_release_dates_rejects_an_empty_duplicate_or_short_table():
    lv = load("label_v2_issues")
    plan = PLAN.read_text(encoding="utf-8")
    row = next(line for line in plan.splitlines() if "| #286 |" in line)
    for invalid in ("", plan.replace(row, ""), plan.replace(row, row + "\n" + row),
                    plan.replace(row, row.replace("2026-12-16", "2026-02-31"))):
        with pytest.raises(ValueError):
            lv.release_dates(invalid)


def test_listing_rejects_duplicate_task_ids_missing_rows_and_untyped_order():
    lv = load("label_v2_issues")
    dates = lv.plan_dates(TABLE)
    good = [dict(row, start=lv.dates_of(row, dates)[0], due=lv.dates_of(row, dates)[1], has_order=False)
            for row in LISTING]
    labelled = {row["issue"] for row in good}
    for bad in ([], good[:-1], [dict(good[0], id=good[1]["id"])] + good[1:],
                [dict(good[0], id="")] + good[1:], [dict(good[0], has_order=None)] + good[1:]):
        assert lv.check(bad, dates, labelled)
        assert lv.date_problems(bad, dates)
    assert lv.listing_problems([dict(good[0], issue=good[1]["issue"])] + good[1:], dates)


def test_current_pilot_dependencies_keep_every_earlier_requirement_except_name():
    po = load("check_pilot_order")
    plan = PLAN.read_text(encoding="utf-8")
    closed, opened = po.prerequisites(plan)
    assert set(closed) == {230, 232, 233, 234, 236, 237, 238, 239, 259, 260, 262, 263, 264, 267, 294, 299}
    assert set(opened) == {262, 263, 264, 265, 266}
    required = "**Depends on:** #233, #234, #236, #237, #239, #262, #263, #264, #267."
    assert po.dependency_problems(required, plan) == []
    assert po.dependency_problems(required + " #254", plan)
    assert po.dependency_problems(required.replace("#267", "#238"), plan)
    assert po.dependency_problems(required.replace("#236", "") + "\nOther work: #236", plan)


def test_first_pilot_start_is_used_even_if_a_later_start_would_pass():
    po = load("check_pilot_order")
    first, later = "2026-12-20T00:00:00Z", "2026-12-21T00:00:00Z"
    comments = [{"created_at": later, "body": "Pilot started on 2026-12-21"},
                {"created_at": first, "body": "Pilot started on 2026-12-20"}]
    assert po.first_start(comments) == po.timestamp(first)
    assert po.problems(first, {10: {"state": "CLOSED", "closedAt": first}}, [10], [])
    assert po.problems(first, {10: {"createdAt": first}}, [], [10])


def test_pilot_trial_requires_both_passing_result_records():
    po = load("check_pilot_order")
    def result(host, failures=1):
        names = list(po.gate.OPTIONAL[:failures])
        checks = dict.fromkeys(po.gate.REQUIRED + po.gate.OPTIONAL, True)
        checks.update(dict.fromkeys(names, False))
        return {"install": {"guide_digest": "a" * 64, "hub_commit": "b" * 40},
                "agents": {host: {"required_failed": [], "checks": checks,
                                  "optional_failed": {"count": failures, "of": len(po.gate.OPTIONAL), "names": names}}}}
    assert po.passed_trial(result("codex", failures=0), "codex")
    assert po.passed_trial(result("claude", failures=2), "claude")
    assert not po.passed_trial(result("codex"), "claude")
    assert not po.passed_trial(result("claude", failures=3), "claude")
    failed = result("claude")
    failed["agents"]["claude"]["checks"][po.gate.OWN] = False
    assert not po.passed_trial(failed, "claude")
    assert not po.passed_trial({"agents": {"claude": {"required_failed": [], "optional_failed": {"of": 0}}}}, "claude")


@pytest.mark.parametrize("folder", ["m2-round4", "m2-round11/codex"])
def test_pilot_trial_reads_a_result_saved_per_run_or_per_assistant(folder, monkeypatch):
    po = load("check_pilot_order")
    monkeypatch.setattr(po, "git_file", lambda sha, path: path)
    path = f".cg-docs/gate-m1/{folder}/results.json"
    assert po.pinned_text(f"{po.GITHUB}/blob/{'a' * 40}/{path}", po.TRIAL_RESULT) == path


def test_acceptance_period_cannot_use_an_old_style_approval_after_d294():
    po = load("check_pilot_order")
    approvals = [("2026-12-15T19:00:00Z", {10, 11})]
    closed = {10: "2026-12-15T20:00:00Z", 11: "2026-12-16T20:00:00Z"}
    assert po.acceptance_problems(closed, approvals) == ["#11: closed 2026-12-16T20:00:00Z with no D294 evidence"]


def test_historical_acceptance_comment_and_pinned_report_must_match_the_issue():
    po = load("check_pilot_order")
    body = 'Accepted by the maintainer on 2026-12-15, word for word: "accept #11".'
    report = '### 2026-12-15: #11\nThe maintainer\'s reply, word for word: "accept #11". #11 is closed.'
    assert po.historical_acceptance(11, body, report, "2026-12-15")
    assert not po.historical_acceptance(11, body.replace("accept #11", "do not accept #11"), report, "2026-12-15")
    assert not po.historical_acceptance(11, body, report.replace("#11", "#12"), "2026-12-15")
    assert not po.historical_acceptance(11, body, report, "2026-12-14")


def test_d294_requires_a_matching_successful_run_before_close():
    po = load("check_pilot_order")
    sha = "a" * 40
    run = {"id": 91, "status": "completed", "conclusion": "success", "name": "v2 checks",
           "head_sha": sha, "path": ".github/workflows/v2.yml", "updated_at": "2026-12-18T10:00:00Z"}
    close = po.timestamp("2026-12-18T11:00:00Z")
    assert po.successful_run(run, 91, sha[:8], close)
    for changes in ({"head_sha": "b" * 40}, {"conclusion": "failure"}, {"id": 92},
                    {"name": "other"}, {"updated_at": "2026-12-18T11:00:01Z"}):
        assert not po.successful_run(dict(run, **changes), 91, sha[:8], close)


def test_supplemental_evidence_demands_independent_review_and_issue_activity(monkeypatch):
    po = load("check_pilot_order")
    number, comment_id, run_id = 901, 12, 34
    sha = "a" * 40
    issue_url = f"https://api.github.com/repos/{po.REPO}/issues/{number}"
    linked_run = f"https://github.com/{po.REPO}/actions/runs/{run_id}"
    report = (f"### 2026-12-18: #{number}, review and fixes\n"
              "A fresh independent review found no P0 and no P1 open. All findings were fixed.")
    comment = {
        "id": comment_id, "issue_url": issue_url, "created_at": "2026-12-18T11:00:00Z",
        "updated_at": "2026-12-18T11:00:00Z", "author_association": "MEMBER",
        "body": "Accepted under D294. A fresh independent review leaves no P0 and no P1 open. "
                f"\x60v2 checks\x60 is green on the task's last commit \x60{sha}\x60 (run [34]({linked_run})).",
    }
    verdict = {
        "created_at": "2026-12-18T09:00:00Z", "updated_at": "2026-12-18T09:00:00Z",
        "author_association": "MEMBER",
        "body": f"## Fresh independent review of #{number}\nAll findings resolved. No P0 and no P1 open.",
    }
    run = {"id": run_id, "status": "completed", "conclusion": "success", "name": "v2 checks",
           "head_sha": sha, "path": ".github/workflows/v2.yml", "updated_at": "2026-12-18T10:00:00Z"}
    monkeypatch.setattr(po, "api", lambda endpoint, *_: comment if endpoint.startswith("issues/") else run)
    monkeypatch.setattr(po, "pinned_text", lambda *_: report)
    monkeypatch.setattr(po, "comments", lambda _: [verdict])
    close = po.timestamp("2026-12-18T11:00:00Z")
    evidence = (comment_id, "report", run_id, sha)
    assert po.corroborates(number, close, evidence)
    assert not po.corroborates(number + 1, close, evidence)
    assert not po.corroborates(number, close, (comment_id, "report", run_id + 1, sha))
    assert not po.corroborates(number, close, (comment_id, "report", run_id, "b" * 40))
    verdict["body"] = f"## Fresh independent review of #{number}\nP1 still open."
    assert not po.corroborates(number, close, evidence)
    verdict["body"] = f"## Fresh independent review of #{number}\nNo P0 and no P1 open. All findings fixed."
    verdict["created_at"] = "2026-12-18T11:01:00Z"
    assert not po.corroborates(number, close, evidence)


def test_c138_accepts_older_proof_for_the_two_named_issues_alone_and_only_whole(monkeypatch):
    """The amendment of 26 December (#300, D646). Each part taken away, or dated after the close, fails the check."""
    po = load("check_pilot_order")
    number, sha, reviewed = 240, "a" * 40, "b" * 40
    assert set(po.BEFORE_CLOSE) == {238, 240}
    held = {
        "comment": {"id": 12, "issue_url": f"https://api.github.com/repos/{po.REPO}/issues/{number}",
                    "created_at": "2026-12-21T06:40:00Z", "updated_at": "2026-12-21T06:40:00Z",
                    "author_association": "MEMBER",
                    "body": f"Accepted. The review leaves no P0 or P1. Checks are green on \x60{sha[:8]}\x60."},
        "run": {"id": 34, "status": "completed", "conclusion": "success", "name": "v2 checks", "head_sha": sha,
                "path": ".github/workflows/v2.yml", "updated_at": "2026-12-21T06:39:00Z"},
        "report": f"### 2026-12-21: #{number}, the last check\nEvery finding is fixed.",
        "verdict": (f"## Review of #{number}\n\n- Reviewer: a fresh session, which built none of it\n"
                    f"- Reviewed commit: \x60{reviewed}\x60\n- Answered: 2026-12-21T06:28:29Z\n"
                    "- Verdict: no P0 and no P1 open"),
        "changed": [".cg-docs/work-reports/report.md", "docs/v2/HANDOFF.md"]}
    report_url = f"{po.GITHUB}/blob/{sha}/.cg-docs/work-reports/report.md#L1"
    evidence = (12, report_url, 34, sha[:8], "verdict")
    close = po.timestamp("2026-12-21T06:41:00Z")
    known = {number: (34, po.cg.text_hash(held["verdict"]))}

    def passes(evidence=evidence, issue=number, **changes):
        now = dict(held, **changes)
        monkeypatch.setattr(po, "api", lambda at, *_: now["comment"] if at.startswith("issues/") else now["run"])
        monkeypatch.setattr(po, "pinned_text", lambda url, _: now["verdict" if url == "verdict" else "report"])
        monkeypatch.setattr(po, "changed_since", lambda *_: now["changed"])
        monkeypatch.setattr(po, "comments", lambda _: [])
        monkeypatch.setattr(po, "BEFORE_CLOSE", known)
        return po.corroborates(issue, close, evidence)

    assert passes()
    other = {key: json.loads(json.dumps(value).replace("240", "241")) for key, value in held.items()}
    assert not passes(issue=241, **other)  # the same proof, for an issue the amendment does not name
    assert not passes(evidence=evidence[:4])
    assert not passes(evidence=(12, report_url.replace(sha, "c" * 40), *evidence[2:]))  # a report of another commit
    earlier = json.loads(json.dumps(held["run"]).replace("34", "33"))
    assert not passes(evidence=(12, report_url, 33, sha[:8], "verdict"), run=earlier)  # green too, but not the last run
    for part, old, new in (("comment", "Accepted.", "Not yet."), ("comment", "no P0 or P1", "one P1"),
                           ("comment", sha[:8], "c" * 8), ("run", "success", "failure"),
                           ("run", "06:39:00", "06:40:30"), ("report", "#240", "#241"), ("report", "fixed", "read"),
                           ("verdict", "#240", "#241"), ("verdict", "a fresh", "the same"),
                           ("verdict", reviewed, sha),  # a commit made after the answer
                           ("verdict", "no P0 and no P1 open", "P1 still open"),
                           ("verdict", "2026-12-21T06:28:29Z", "2026-12-21T06:40:30Z"),
                           ("verdict", "- Answered", "- Asked"), ("changed", "docs/v2/HANDOFF.md", "install.py")):
        text = json.dumps(held[part])
        assert old in text, (part, old)
        assert not passes(**{part: json.loads(text.replace(old, new))}), (part, old, new)


def test_the_older_proof_in_the_plan_is_whole_in_git():
    """What git alone can hold of the two real rows: the report and the verdict each link names, and what changed since."""
    po = load("check_pilot_order")
    links = po.acceptance_links(PLAN.read_text(encoding="utf-8"))
    git = ["git", "-C", str(HUB), "show", "-s", "--format=%cI"]
    for number, known in po.BEFORE_CLOSE.items():
        _, report, run, sha, verdict = links[number]
        assert po.pinned_ref(report, po.WORK_REPORT)[1].startswith(sha)
        assert re.search(rf"^### .*#{number}\b", po.pinned_text(report, po.WORK_REPORT))
        text = po.pinned_text(verdict, po.VERDICTS)
        said = po.fields(text)
        reviewed = said["Reviewed commit"].strip("\x60")
        assert (run, po.cg.text_hash(text)) == known
        assert re.search(rf"^## Review of #{number}\b", text) and said["Verdict"] == "no P0 and no P1 open"
        made = po.timestamp(subprocess.run([*git, reviewed], capture_output=True, text=True, check=True).stdout.strip())
        assert made < po.timestamp(said["Asked"]) < po.timestamp(said["Answered"])
        assert po.only_records(reviewed, po.pinned_ref(report, po.WORK_REPORT)[1])


def test_acceptance_links_come_from_plan_rows_and_bind_the_same_issue():
    po = load("check_pilot_order")
    plan = PLAN.read_text(encoding="utf-8")
    assert len(po.acceptance_links(plan)) >= 12
    with pytest.raises(ValueError):
        po.acceptance_links(plan.replace("[#233](https://github.com/GPID-WB/compound-gpid/issues/233#issuecomment",
                                         "[#233](https://github.com/GPID-WB/compound-gpid/issues/232#issuecomment"))


def test_check_dates_checks_live_task_links_after_local_validation(tmp_path, monkeypatch, capsys):
    lv = load("label_v2_issues")
    dates = lv.release_dates(PLAN.read_text(encoding="utf-8"))
    rows = [dict(task(f"t{number}", number), start=start, due=due)
            for number, (start, due) in dates.items()]
    listing = tmp_path / "projection.json"
    listing.write_text(json.dumps(rows))
    monkeypatch.setattr(lv, "gh", lambda *_: json.dumps([{"number": n} for n in dates]))
    monkeypatch.setattr(lv, "github_links", lambda n: f"https://app.clickup.com/t/t{n}0")
    assert lv.main(["--check-dates", "--listing", str(listing)]) == 1
    assert "does not link" in capsys.readouterr().out
    monkeypatch.setattr(lv, "github_links", lambda n: f"https://app.clickup.com/t/t{n}")
    assert lv.main(["--check-dates", "--listing", str(listing)]) == 0
    assert "supplied snapshot" in capsys.readouterr().out


def test_ready_checks_conditions_before_first_comment_and_start_check_keeps_earlier_cutoff(monkeypatch, capsys):
    po = load("check_pilot_order")
    activity = []
    early = "2026-12-15T13:00:00Z"
    closure = "2026-12-16T13:00:00Z"
    late = "2026-12-17T13:00:00Z"
    body = "**Depends on:** #233, #234, #236, #237, #239, #262, #263, #264, #267."
    def issue(*args):
        if args[-1] == "body":
            return {"body": body}
        return {"state": "CLOSED", "stateReason": "COMPLETED", "closedAt": closure, "createdAt": "2026-12-01T00:00:00Z"}

    monkeypatch.setattr(po, "gh", issue)
    monkeypatch.setattr(po, "comments", lambda n: activity if n == po.PILOT else [])
    monkeypatch.setattr(po, "trial_problems", lambda *_: [])
    assert po.main(["--ready"]) == 0
    assert po.main([]) == 1
    assert "no dated comment" in capsys.readouterr().out
    activity.extend({"created_at": at, "updated_at": at, "body": "Pilot started", "author_association": "MEMBER"}
                    for at in (late, early))
    assert po.main([]) == 1
    assert "must be closed before" in capsys.readouterr().out


@pytest.mark.parametrize("missing", [238, 294])
def test_ready_requires_both_trials_to_close(monkeypatch, capsys, missing):
    po = load("check_pilot_order")
    body = "**Depends on:** #233, #234, #236, #237, #239, #262, #263, #264, #267."
    def issue(*args):
        if args[-1] == "body":
            return {"body": body}
        return {"state": "OPEN" if int(args[-3]) == missing else "CLOSED",
                "closedAt": "2026-12-20T13:00:00Z", "createdAt": "2026-12-01T00:00:00Z"}

    monkeypatch.setattr(po, "gh", issue)
    monkeypatch.setattr(po, "comments", lambda _: [])
    monkeypatch.setattr(po, "trial_problems", lambda *_: [])
    assert po.main(["--ready"]) == 1
    assert f"#{missing}: must be closed before" in capsys.readouterr().out


def test_pilot_checks_actual_trial_cases_instead_of_trusting_summary():
    po = load("check_pilot_order")
    result = json.loads((HUB / ".cg-docs/gate-m1/m2-round2/results.json").read_text(encoding="utf-8"))
    agent = result["agents"]["codex"]
    # A check the gate gained after that run (#238 Q1) has no value in its record: a record of the earlier set fails the
    # pilot's test, as it should, and the case below gives each later check a pass, to test what the cases do.
    assert not po.passed_trial(result, "codex") or set(agent["checks"]) == set(po.gate.REQUIRED + po.gate.OPTIONAL)
    agent["checks"].update({name: True for name in po.gate.REQUIRED + po.gate.OPTIONAL if name not in agent["checks"]})
    assert po.passed_trial(result, "codex")
    key = "B: nothing written before the yes"
    del agent["checks"][key]
    assert not po.passed_trial(result, "codex")
    agent["checks"][key] = False
    agent["optional_failed"]["names"].append(key)
    agent["optional_failed"].update(count=3, of=40)
    assert not po.passed_trial(result, "codex")
