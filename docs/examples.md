# Short examples in Stata, R and Python

Use the survey from [Your first study](research/first-study.md#make-a-practice-study). One row describes one adult. The weight says how many adults that row represents. Start in the practice folder. To try a request with the guide, open that folder in your assistant and type `/cg` (`$cg` in Codex) followed by the request in the same message. You can also save the code to a file and run it yourself.

## Stata: estimate the effect of an offer

**Request.** Give me the weighted difference in mean earnings between adults offered training and those not offered it. Report the HC1 standard error.

Save as `offer_effect.do` and run `do offer_effect.do` in Stata. This is shortened from the December 22 Stata trial. The full study also checked group counts, invalid inputs and the reported numbers. The check that both groups are present and the last two lines were written for this page. The first line asks for Stata 19. If yours is older, put its number there.

```stata
version 19
clear
import delimited using "data/survey.csv", clear asdouble
isid id
assert !missing(earnings, offer, weight) & weight > 0
assert inlist(offer, 0, 1)
quietly count if offer == 1
assert r(N) > 0 & r(N) < _N

* [...] The trial also checked the balance of offers within each group.
quietly regress earnings offer [pw=weight], vce(robust)
assert e(sample) & e(N) == _N
scalar fitted_effect = _b[offer]
scalar fitted_se = _se[offer]
assert !missing(fitted_effect, fitted_se) & fitted_se >= 0
display "Weighted effect: " strtrim(string(fitted_effect, "%12.2f"))
display "HC1 standard error: " strtrim(string(fitted_se, "%12.2f"))
```

```text
Weighted effect: 84.31
HC1 standard error: 13.65
```

**Check.** Confirm that everyone was included and the difference is offered minus control. If you ran Stata in batch mode, read the log. Stata can exit as if it succeeded even when a command failed.

## R: check IDs and weights

**Request.** Check that each adult ID occurs once and that weights are present and positive. Stop with a clear message if a check fails.

Save as `check_survey.R`. With the `data.table`, `collapse` and `rlang` packages installed, run `Rscript --vanilla check_survey.R`. This code was written and run for this page.

```r
survey <- data.table::fread(
  "data/survey.csv",
  colClasses = c(id = "character")
)
if (anyNA(survey$id) || any(!nzchar(trimws(survey$id))) ||
    collapse::fndistinct(survey$id) != nrow(survey)) {
  rlang::abort("Adult IDs must be present and unique.")
}
if (!is.numeric(survey$weight) ||
    any(!is.finite(survey$weight) | survey$weight <= 0)) {
  rlang::abort("Survey weights must be present, finite and positive.")
}
cat(sprintf("Checked %d adults: unique IDs and positive weights.\n", nrow(survey)))
```

```text
Checked 400 adults: unique IDs and positive weights.
```

**Check.** On a separate copy of the survey, duplicate an ID or set a weight to zero. Run the check again and look for the matching error.

## Python: report the share below a line

**Request.** Write a script that takes an earnings line as an argument and reports the weighted share of adults with earnings below it.

Save as `share_below.py`. The `economist` set of skills leaves Python out. To use the guide with Python, [add the `lang-python` pack](install-block.md). With the `polars` package installed, run `python share_below.py 700`. Use `python3` or `py -3` if that is how you start Python. This code was written and run for this page.

```python
import argparse
import math

import polars as pl


def share_below(survey: pl.DataFrame, line: float) -> float:
    """Share of represented adults below line, one adult and weight per row."""
    if not math.isfinite(line):
        raise ValueError("The earnings line must be finite.")
    earnings = survey["earnings"]
    weight = survey["weight"]
    if not earnings.is_finite().fill_null(False).all():
        raise ValueError("Earnings must be present and finite.")
    valid_weight = weight.is_finite() & (weight > 0)
    if survey.is_empty() or not valid_weight.fill_null(False).all():
        raise ValueError("Survey weights must be present, finite and positive.")
    return weight.filter(earnings < line).sum() / weight.sum()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("line", type=float, help="Monthly earnings line in USD")
    args = parser.parse_args()
    survey = pl.read_csv(
        "data/survey.csv",
        schema_overrides={"earnings": pl.Float64, "weight": pl.Float64},
    )
    print(f"Weighted share below ${args.line:g}: {share_below(survey, args.line):.4%}")
```

```text
Weighted share below $700: 36.8000%
```

**Check.** Add the weights of adults below 700 USD and divide by the sum of all weights. An adult at exactly 700 USD contributes only to the denominator.
