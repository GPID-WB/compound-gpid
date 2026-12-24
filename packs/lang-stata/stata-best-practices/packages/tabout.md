# Cross-tabulations with tabout

These examples use the project copy of `tabout` (tested with 2.0.8). Run each block separately in a working folder. Inspect the output as well as the log. A file extension alone does not select an output format.

## Text and LaTeX

Use `style(tex)` to write LaTeX rows. Check the rows before including them in a table. For an Excel workbook use `putexcel` or `collect export` in `references/tables-reporting.md`.

```stata
tabout foreign rep78 using counts.txt, c(freq row col) f(0 1 1) ///
    clab(N Row% Col%) replace
tabout foreign rep78 using counts.tex, c(freq row col) f(0 1 1) ///
    style(tex) replace
```

## A single categorical variable

Compare the counts with the printed frequency table. Exclude missing origin codes from both.

```stata
tabulate foreign
tabout foreign if !missing(foreign) using origin.txt, ///
    c(freq col) f(0 1) clab(N Percent) replace
```

## Three denominators

For a cell containing 12 cars, a row total of 60 gives 20 percent. A column total of 24 gives 50 percent. A table total of 120 gives 10 percent.

```stata
tabout foreign rep78 using twoway.txt, ///
    c(freq row col cell) f(0 1 1 1) ///
    clab(N Row% Col% Cell%) ///
    replace
```

## Test of independence

For independent observations, compare the Pearson test with `tabulate foreign rep78, chi2`. The null is that origin and repair rating are independent.

```stata
* Row and column totals with chi-square test
tabout foreign rep78 using twoway.txt, ///
    c(freq row) f(0 1) ///
    clab(N Row%) ///
    ptotal(both) ///
    stats(chi2) ///
    replace
```

## Summary by origin

Compare the means and standard deviations with `tabstat`. The standard deviation measures dispersion among cars.

```stata
tabstat price, by(foreign) statistics(mean sd)
tabout foreign using price_summary.txt, sum ///
    c(mean price sd price) f(2 2) clab(Mean SD) replace
```

## Append panels

Start the file again on every run. Only the later panels use `append`.

```stata
tabout foreign using panels.txt, c(freq col) f(0 1) clab(N Percent) replace
tabout rep78 using panels.txt, c(freq col) f(0 1) clab(N Percent) append
tabout foreign using panels.txt, sum c(mean price sd price) ///
    f(2 2) clab(Mean_price SD_price) append
```

## Survey tables

Use the survey’s actual design. Here `psu` identifies sampling units within strata and `finalwgt` is the sampling weight. The first file reports row percentages and their standard errors in percentage points. The second reports mean blood pressure and its standard error in the original units. Compare the latter with the full-sample survey command below.

```stata
svyset psu [pweight=finalwgt], strata(strata)
tabout sex race using survey.txt, c(row se) f(1 1) svy percent replace
tabout sex race using pressure.txt, sum c(mean bpsystol se) ///
    f(2 2) clab(Mean SE) svy replace
svy: mean bpsystol, over(sex race)
```

## Show the effect of missing ratings

Use separate files so the complete-case table cannot overwrite the table with a missing category.

```stata
* Include missing values as a category
tabout foreign rep78 using with_missing.txt, ///
    c(freq row) f(0 1) mi replace

* Or explicitly exclude
tabout foreign rep78 if !missing(foreign, rep78) using complete.txt, ///
    c(freq row) f(0 1) replace
```

## A fixed reporting date

Use the date of the data release as an input.

```stata
* The date is an input, not read from the clock, so a rerun gives the same labels
local as_of "2026-12-04"
local clab "N_as_of_`as_of' Percent"
tabout foreign using dynamic.txt, ///
    c(freq col) f(0 1) clab(`clab') replace
```
