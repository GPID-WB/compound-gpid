"""Tests for tools/check_method_values.py (C70, R51) and its allow-list.

The made-up forms are built at run time from the script's own list of lines
and years, so this file's text holds no poverty line and no PPP year (C34).
"""
import importlib.util
import json
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
SCRIPT = HUB / "tools" / "check_method_values.py"
ALLOWED = HUB / "tools" / "method_values_allowed.json"


def load():
    spec = importlib.util.spec_from_file_location("check_method_values", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(*args):
    done = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, cwd=HUB)
    return done.returncode, done.stdout + done.stderr


def written(cents):
    """Each way a value is written as a number: 40.00, 40.0, 40; 12.50, 12.5; 12.25."""
    value = Decimal(cents) / 100
    forms = {f"{value:.2f}", f"{value:.1f}", f"{value:.0f}"}
    return sorted(form for form in forms if Decimal(form) == value)


def two_decimal(cents):
    return f"{Decimal(cents) / 100:.2f}"


CONTEXT = ["costs ${n} each", "about {n} a day", "{n} per day", "LINE = {n}", "line = {n}", "povline = {n}",
           "pline <- {n}", "threshold == {n}", "z = {n}", "local z {n}", "local povline {n}", "global pline {n}",
           "scalar z = {n}", "poverty_line: {n}", '{"threshold": {n}}', "f(x, line={n})", "apoverty w, line({n})",
           "if {n} > line", "welfare < {n}", "d$welfare[i] < {n}", "income <= {n}", "consumption >= {n}",
           "is_poor == {n}", "if {n} > welfare",
           'pl.col("welfare") < {n}', 'df["welfare"] < {n}', "LINE: float = {n}", "poverty_lines <- c(1, {n})",
           "poverty_lines = [1, {n}]"]  # records 0254 and 0255
PPP = ["{y} PPP", "PPP {y}", "{y}-PPP", "PPP{y}", "PPPs of {y}", "ppp_year == {y}", "ppp_year({y})",
       "ppp_version = {y}", "in {y} ppp dollars"]


def flagged(out, path):
    return {int(n) for n in re.findall(rf"^{re.escape(str(path))}:(\d+):", out, re.M)}


def test_each_written_form_of_a_line_and_a_ppp_year_is_found(tmp_path):
    cg = load()
    lines = [f"a value of {two_decimal(c)} here." for c in cg.LINES_CENTS]
    lines += [form.replace("{n}", n) for c in cg.LINES_CENTS for n in written(c) for form in CONTEXT]
    lines += [form.replace("{y}", str(y)) for y in cg.YEARS for form in PPP]
    made_up = tmp_path / "made_up.txt"
    made_up.write_text("\n".join(lines) + "\n")
    code, out = run(made_up)
    missed = [lines[n - 1] for n in range(1, len(lines) + 1) if n not in flagged(out, made_up)]
    assert code == 1 and not missed, missed[:20]


def test_a_file_that_holds_none_passes_graph_lines_included(tmp_path):
    cg = load()
    lines = ["version 19", "clear", "set obs 5", "generate x = _n"]
    for c in cg.LINES_CENTS:
        lines += [f"twoway scatter y x, xline({two_decimal(c)}) yline({two_decimal(c)})",
                  f"ratio {two_decimal(c)}5 and 1{two_decimal(c)}"]
        lines += [form.replace("{n}", n) for n in written(c) if n != two_decimal(c)
                  for form in ("x < {n}", "weight = {n}", "set obs {n}")]
        lines += [form.replace("{n}", n) for n in written(c) for form in ("xline({n})", "yline({n}, lpattern(dash))")]
    lines += [f"in {y} the survey" for y in cg.YEARS] + [f"PPP {min(cg.YEARS) - 1}", f"PPP {max(cg.YEARS) + 1}"]
    clean = tmp_path / "clean.do"
    clean.write_text("\n".join(lines) + "\n")
    code, out = run(clean)
    assert code == 0, out


def test_data_files_are_never_read(tmp_path):
    cg = load()
    for suffix in cg.DATA_SUFFIXES:
        (tmp_path / f"survey{suffix}").write_text(f"welfare,{two_decimal(cg.LINES_CENTS[0])}\n")
    code, out = run(tmp_path)
    assert code == 0, out


def test_a_path_that_does_not_exist_exits_2(tmp_path):
    assert run(tmp_path / "missing")[0] == 2


def test_the_allow_list_skips_only_the_place_it_names(tmp_path):
    value = two_decimal(load().LINES_CENTS[1])
    listed, other = tmp_path / "listed.do", tmp_path / "other.do"
    listed.write_text(f"generate tax = price * {value} // in tax\nlocal line = {value} // in tax\n")
    other.write_text(f"generate tax = price * {value} // in tax\n")
    allowed = tmp_path / "allowed.json"
    allowed.write_text(json.dumps([{"path": str(listed), "text": "in tax", "reason": "a made-up tax rate"}]))
    code, out = run("--allowed", allowed, listed, other)
    assert code == 1 and flagged(out, listed) == {2} and flagged(out, other) == {1}, out
    allowed.write_text(json.dumps([{"path": str(listed), "text": "in tax", "reason": " "}]))
    assert run("--allowed", allowed, listed)[0] == 2


def test_each_listed_place_exists_and_has_its_reason():
    for entry in json.loads(ALLOWED.read_text(encoding="utf-8")):
        assert set(entry) == {"path", "text", "reason"} and entry["reason"].strip(), entry
        assert entry["text"] in (HUB / entry["path"]).read_text(encoding="utf-8"), entry


def hidden_lines(cg, entries, base):
    """Each listed place whose line the script reads as a line by context or as a PPP year."""
    hidden = []
    for entry in entries:
        for number, line in enumerate((base / entry["path"]).read_text(encoding="utf-8").splitlines(), 1):
            if entry["text"] in line and any(kind != "two-decimal" for kind, _ in cg.find(line)):
                hidden.append(f"{entry['path']}:{number}: {line.strip()}")
    return hidden


def test_allow_list_hides_no_line(tmp_path):
    cg = load()
    assert hidden_lines(cg, json.loads(ALLOWED.read_text(encoding="utf-8")), HUB) == []
    value = two_decimal(cg.LINES_CENTS[0])
    (tmp_path / "x.do").write_text(f"local povline {value} // in tax\nlocal rate {value} // in tax\n")
    entries = [{"path": "x.do", "text": "in tax", "reason": "a made-up tax rate"}]
    assert hidden_lines(cg, entries, tmp_path) == [f"x.do:1: local povline {value} // in tax"]
