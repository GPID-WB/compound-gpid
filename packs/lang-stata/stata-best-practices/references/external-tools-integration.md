# Stata and external tools

Run these examples in a working folder where it is safe to replace the named files. Use simulated or approved data. Check what a tool writes to disk and to the log.

## Check the Python connection

Run this first in a Stata session with Python configured. It reports the interpreter version without printing a local path.

```stata
python: import sys; print(sys.version_info[:3])
```

## Check a calculation in both languages

Use the same nonmissing rows for both means. Stata numeric missing values can reach Python as large numbers. The indicator below keeps them out. The example needs at least one observed price.

```stata
tempvar observed
generate byte `observed' = !missing(price)
quietly summarize price if `observed', meanonly
assert r(N) > 0
scalar stata_mean = r(mean)
python:
from sfi import Data, Macro, Scalar
from statistics import mean
rows = Data.get("price", selectvar=Macro.getLocal("observed"))
Scalar.setValue("python_mean", mean(rows))
end
assert reldif(python_mean, stata_mean) < 1e-10
```

## Regression results for LaTeX

Use the project copy of `estout`. The document needs the `booktabs` package. Check the note below the table against the statistic requested.

```stata
regress price mpg weight
estimates store base
regress price mpg weight foreign
estimates store extended
esttab base extended using "regression_results.tex", ///
    replace label booktabs se(3) nostar ///
    mtitles("Base" "With origin") stats(N r2)
```

## Excel output

The parentheses evaluate the saved results.

```stata
* Create new Excel file
putexcel set "results.xlsx", replace

* Write values
putexcel A1 = "Analysis Results"
putexcel A2 = "Variable" B2 = "Mean" C2 = "SD"

summarize price
putexcel A3 = "Price" B3 = (r(mean)) C3 = (r(sd))
```

## Covariance matrix

Check the diagonal against the variances. For complete rows these are the squared sample standard deviations.

```stata
correlate price mpg weight length, covariance
matrix C = r(C)
putexcel set "covariance.xlsx", replace
putexcel A1 = matrix(C), names
```

## Range in Excel

Subtract the smallest observed price from the largest. Write the values as numbers.

```stata
quietly summarize price
matrix limits = (r(min), r(max), r(max)-r(min))
matrix colnames limits = Minimum Maximum Range
putexcel set "limits.xlsx", replace
putexcel A1 = matrix(limits), colnames
```

## Summary and regression on separate sheets

Use `tabstat, save` to obtain a matrix. The transpose puts one variable on each row.

```stata
quietly tabstat price mpg weight length, statistics(n mean sd) save
matrix stats = r(StatTotal)'
putexcel set "complete_report.xlsx", sheet("Summary") replace
putexcel A1 = matrix(stats), names
regress price mpg weight foreign
matrix coef = r(table)
putexcel set "complete_report.xlsx", sheet("Regression") modify
putexcel A1 = matrix(coef), names
```

## Shell commands

The shell runs commands outside Stata. This example uses the macOS or Unix shell and a fixed file name. Check the output inside Stata before using it.

```stata
shell echo ready > tool_check.txt
file open check using "tool_check.txt", read
file read check line
file close check
assert "`line'" == "ready"
```

## Write a Markdown table

This creates a plain text table without a separate document converter.

```stata
file open report using "summary.md", write replace
file write report "| Variable | N | Mean |" _n "|---|---:|---:|" _n
foreach var of varlist price mpg weight {
    quietly summarize `var'
    file write report "| `var' | " (r(N)) " | " %9.2f (r(mean)) " |" _n
}
file close report
```

## Other tools

For R, first check which bridge the project uses and read its installed help. A command written for `rcall` needs that package. For database connections and downloads, follow the project’s access rules and keep credentials out of code and logs.

For Git, inspect the changed files and review them before recording the change. Keep this step outside the analysis so a rerun cannot create a commit. For Stata packages see `packages/package-management.md`.
