---
derived-from: "own work"
---

# Reading Stata files

Keep the original `.dta`. Check what a row represents against the survey
manual. This test file has one row per household. Compare row counts, key
uniqueness, codes, missing counts by reason and date ranges with Stata
before estimating. Use made-up rows to test conversions.

Stata has ordinary missing `.` and extended missings `.a` through `.z`.
They can distinguish refusal from ineligibility. In Stata they sort above
finite numbers, so even a positive-value test can keep them. Preserve the
reason separately, convert the measurement to a numeric column with nulls
and run `stop_on_missing` before any estimate. A tag in an object column
can pass a plain missing-value check.

## Three reads of the same test file

The test uses four costs in order, a Stata float holding 0.1, then `.a`,
`.z` and `.`. Code 1 means North. The daily dates are 0, 1, `.a` and `.` in
Stata format `%td`. The monthly date is March 2020, stored as 722 in
`%tm`. The first note holds 3,000 plain text characters. Use the reader that keeps the
information needed for the work.

```python
import pandas as pd
import polars_readstat as prs
import pyreadstat

audit = pd.read_stata(path, convert_categoricals=False, convert_missing=True,
                      preserve_dtypes=True, convert_dates=False)
assert audit["day"].map(str).tolist()[2:] == [".a", "."]
assert audit["cost"].map(str).tolist()[1:] == [".a", ".z", "."]
assert audit["code"].iloc[0] == 1

raw, meta = pyreadstat.read_dta(path, user_missing=True, apply_value_formats=False,
                               disable_datetime_conversion=True, output_format="polars")
assert raw["day"].to_list()[2:] == ["a", None]
assert meta.original_variable_types["month"] == "%tm"
assert raw["month"][0] == 722
month = pd.Period("1960-01", freq="M") + int(raw["month"][0])
assert str(month) == "2020-03"
assert meta.variable_value_labels["code"][1] == "North"
assert raw["cost"].to_list()[1:] == ["a", "z", None]

data = prs.read_readstat(
    path, preserve_order=True, informative_nulls=prs.InformativeNullOpts(use_value_labels=False)
).select("code", "cost", "cost_null", "day", "day_null", "note")
assert data["cost_null"].to_list() == [None, ".a", ".z", None]
assert data["cost"].null_count() == 3 and not data["cost"].is_nan().any()
assert data["day_null"].to_list()[2:] == [".a", None]
assert data["day"].to_list()[2:] == [None, None]
assert str(data["day"][0]) == "1960-01-01"
assert len(data["note"][0]) == len(raw["note"][0]) == 3000
```

- [pandas](https://pandas.pydata.org/docs/reference/api/pandas.read_stata.html)
  3.1 normally turns labelled codes into categories and all missing codes
  into NaN. Here the tags survive as StataMissingValue objects. A column
  containing them becomes object even with type preservation. With
  `convert_missing=True`, automatic date conversion failed even for
  ordinary missing in a daily date. Keep raw numbers for this audit.
- [pyreadstat](https://pyreadstat.readthedocs.io/en/latest/) 1.3.9 keeps
  the code book separately. Without `user_missing` it loses the distinction
  between tags. With it, inspect `meta.missing_user_values` and the mixed
  column before converting. With polars output and tags kept, automatic
  date conversion handled ordinary missing but failed on `.a`. Disable
  conversion to keep the number and its format. Join on codes, not labels.
- [polars-readstat](https://pypi.org/project/polars-readstat/) 0.27.2 normally
  loses the tags. Here both missing daily dates become null, and the
  extra column keeps `.a`. **Discard period dates from this reader.** This
  version silently reads `%tm`, `%tq`, `%tw`, `%th` and `%ty` as days.
  It read March 2020 as 23 December 1961 and year 2020 as 13 July 1965.
  Read these columns with pandas or use pyreadstat's raw numbers with
  `meta.original_variable_types` as above. Match rows on a verified key.
  Select columns after reading. The reader's `columns=` option lost
  the extra tag columns in this test. Ordinary missing has no tag. Check the numeric column too. Keep the code
  book separately since a plain frame does not carry the label map.

## Check storage against display

- A Stata float holds 0.1 as about 0.10000000149. Stata's `float(0.1)`
  reproduces the stored precision. Widening to double cannot restore digits.
  Check the stored type before comparing against a line. Follow the plan
  for rounding. Never round identifiers to force a match.
- Check the [format](https://www.stata.com/manuals/dformat.pdf) before converting.
  `%td` counts days and `%tc` counts milliseconds from 1960. Monthly dates
  count months. Check known dates and the unit. With pandas,
  `convert_dates=False` keeps the numbers for inspection. `%tC` also counts
  leap seconds. In a test, polars-readstat and pyreadstat read a `%tC` time
  of 2020 as 27 seconds late. Convert it with `cofC()` in Stata first.
- `strL` can hold long text or binary content. In this test polars-readstat
  0.27.2 kept the text in format 118 but returned empty strings in format
  119, which [Stata/MP](https://www.stata.com/manuals/dsave.pdf) writes above
  32,767 variables and `pyreadstat.write_dta` 1.3.9 writes by default.
  Compare lengths with pyreadstat or pandas before using the text.
  Check encoding and handle binary content separately in Stata.
