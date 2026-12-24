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
`.z` and `.`. Code 1 means North. Day zero is 1 January 1960. The first
note holds 3,000 plain text characters. Use the reader that keeps the
information needed for the work.

```python
import pandas as pd
import polars_readstat as prs
import pyreadstat

audit = pd.read_stata(path, convert_categoricals=False, convert_missing=True, preserve_dtypes=True)
assert audit["cost"].map(str).tolist()[1:] == [".a", ".z", "."]
assert audit["code"].iloc[0] == 1

raw, meta = pyreadstat.read_dta(path, user_missing=True, apply_value_formats=False, output_format="polars")
assert meta.variable_value_labels["code"][1] == "North"
assert raw["cost"].to_list()[1:] == ["a", "z", None]

data = prs.read_readstat(path, preserve_order=True,
                         informative_nulls=prs.InformativeNullOpts(use_value_labels=False))
assert data["cost_null"].to_list() == [None, ".a", ".z", None]
assert data["cost"].null_count() == 3 and not data["cost"].is_nan().any()
assert str(data["day"][0]) == "1960-01-01"
assert len(data["note"][0]) == 3000
```

- [pandas](https://pandas.pydata.org/docs/reference/api/pandas.read_stata.html)
  3.1 normally turns labelled codes into categories and all missing codes
  into NaN. Here the tags survive as StataMissingValue objects. A column
  containing them becomes object even with type preservation.
- [pyreadstat](https://pyreadstat.readthedocs.io/en/latest/) 1.3.9 keeps
  the code book separately. Without `user_missing` it loses the distinction
  between tags. With it, inspect `meta.missing_user_values` and the mixed
  column before converting. A value label is display text. Join on codes.
- [polars-readstat](https://pypi.org/project/polars-readstat/) 0.27.2 normally
  loses the tags. Here the extra column distinguishes extended tags.
  Ordinary missing has no tag. Check the numeric column too. Keep the code
  book separately since a plain frame does not carry the label map.

## Check storage against display

- A Stata float holds 0.1 as about 0.10000000149. Stata's `float(0.1)`
  reproduces the stored precision. Widening to double cannot restore digits.
  Check the stored type before comparing against a line. Follow the plan
  for rounding. Never round identifiers to force a match.
- Check the [format](https://www.stata.com/manuals/dformat.pdf) before converting.
  `%td` counts days and `%tc` counts milliseconds from 1960. Monthly dates
  count months. Check known dates and the unit. With pandas,
  `convert_dates=False` keeps the numbers for inspection.
- `strL` can hold long text or binary content. All three reads preserved
  the test text. Verify lengths, encoding and empty strings. Treat binary
  content separately in Stata before transfer. Text success proves nothing
  about binary round trips.
