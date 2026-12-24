# Tables and reports in Stata

These examples use one row per car. The variable `foreign` is 0 for domestic cars and 1 for imports. Run each example separately. Use a working folder where replacing the named outputs is safe.

## Counts and means

The count is the number of prices observed in each cell. It can differ from the number of cars.

```stata
* Cross-tabulation with multiple cell statistics
table foreign rep78, ///
    statistic(mean price) ///
    statistic(sd price) ///
    statistic(count price) ///
    nformat(%9.2f mean sd) ///
    sformat("(%s)" sd)
```

## Export one table in several formats

Build the table once. Export the current collection before another table changes it.

```stata
table foreign, ///
    statistic(mean price) ///
    statistic(sd price) ///
    nformat(%9.2f) ///
    name(mytable) replace

collect export "table1.xlsx", replace
collect export "table1.docx", replace
collect export "table1.pdf", replace
```

## Percent of the whole table

Frequency counts cars even if price is missing. A car with no repair rating is left out of the table and of the percentages, which use the whole table as their denominator.

```stata
* frequency, percent, mean, median, sd, min, max all work:
table foreign rep78, ///
    statistic(frequency) ///
    statistic(percent) ///
    statistic(mean price) ///
    statistic(median price) ///
    statistic(min price) ///
    statistic(max price) ///
    nformat(%9.2f mean median) ///
    nformat(%9.0f min max)
```

## Summary statistics in LaTeX and Word

Use the project copy of `estout` for this and the next two examples. The dot after `esttab` selects the current results even when `eststo` still holds an earlier model.

```stata
* Installed once, interactively, into repado (see stata-shared): estout

* Summary statistics with estpost
estpost summarize price mpg weight length, detail

* Export to LaTeX
esttab . using "summary.tex", ///
    cells("mean sd min max count") ///
    nomtitle nonumber ///
    replace

* Export to Word (RTF)
esttab . using "summary.rtf", ///
    cells("mean(fmt(2)) sd(fmt(2)) min max count") ///
    nomtitle nonumber ///
    replace
```

## Difference in means

With both groups present, the difference is domestic minus imported. The default two-sample test assumes equal variances.

```stata
estpost ttest price mpg weight length, by(foreign)

esttab . using "comparison.tex", ///
    cells("mu_1(fmt(2)) mu_2(fmt(2)) b(fmt(2) star)") ///
    label nomtitle nonumber ///
    replace
```

## Average marginal effects

The option `post` makes the marginal effects available to the exporter. Store the logit fit first if it will be needed again.

```stata
logit foreign price mpg weight
margins, dydx(*) post
estimates store margins1

esttab margins1 using "margins.tex", ///
    b(%9.4f) se(%9.4f) ///
    nostar ///
    label booktabs ///
    title("Table 3: Average Marginal Effects") ///
    replace
```

## Excel summary

Save the results together before writing cells. Parentheses tell Stata to evaluate an expression.

```stata
putexcel set "summary_stats.xlsx", replace
putexcel A1 = "Variable" B1 = "N" C1 = "Mean" D1 = "SD" E1 = "Min" F1 = "Max"
local row = 2
foreach var of varlist price mpg weight length {
    quietly summarize `var'
    putexcel A`row' = "`var'" B`row' = (r(N)) C`row' = (r(mean)) ///
        D`row' = (r(sd)) E`row' = (r(min)) F`row' = (r(max))
    local ++row
}
putexcel C2:F5, nformat(number_d2)
```

## Regression estimates in Excel

Save the displayed results before running another command. The row names identify estimates, standard errors and tests.

```stata
regress price mpg weight foreign
matrix results = r(table)
putexcel set "regression_results.xlsx", replace
putexcel A1 = matrix(results), names
```

## Correlation matrix

The sheet holds the variable names beside and above the numbers.

```stata
correlate price mpg weight
matrix C = r(C)

putexcel set "correlation.xlsx", replace
putexcel A2 = matrix(C), names
putexcel B3:D5, nformat(number_d3)
```

## Several sheets in one workbook

Use `replace` only for the first sheet.

```stata
* The sheet is chosen by putexcel set; a cell assignment takes no sheet()
putexcel set "multi_sheet.xlsx", sheet("Summary") replace
putexcel A1 = "Summary Statistics"

* Additional sheets require modify
putexcel set "multi_sheet.xlsx", sheet("Regression") modify
putexcel A1 = "Regression Results"
putexcel set "multi_sheet.xlsx", sheet("Correlations") modify
putexcel A1 = "Correlation Matrix"
```

## Regression table in Word

Run the regression with its output visible so that Stata has a table to insert.

```stata
putdocx begin
regress price mpg weight foreign

* etable auto-generates a formatted regression table
putdocx table regtbl = etable

putdocx save "regression_report.docx", replace
```

## Figure in Word

```stata
putdocx begin
scatter price mpg
graph export "scatter.png", replace

putdocx paragraph
putdocx image "scatter.png", width(5) height(3.5)

putdocx save "visual_report.docx", replace
```

## PDF summary

The first row labels both columns.

```stata
putpdf begin
putpdf table tbl1 = (5, 2), border(all)
putpdf table tbl1(1,1) = ("Variable")
putpdf table tbl1(1,2) = ("Mean")
local row = 2
foreach var of varlist price mpg weight length {
    quietly summarize `var'
    putpdf table tbl1(`row',1) = ("`var'")
    putpdf table tbl1(`row',2) = (r(mean)), nformat(%9.2f)
    local ++row
}
putpdf save "analysis.pdf", replace
```

## Reusable Word report

Each summary uses the observations available for that variable. The correlations use rows complete on every variable.

```stata
capture program drop generate_report
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define generate_report
    syntax varlist using/

    putdocx begin

    putdocx paragraph, style(Title)
    putdocx text ("Automated Analysis Report")

    putdocx paragraph, style(Heading1)
    putdocx text ("1. Descriptive Statistics")
    quietly tabstat `varlist', statistics(n mean sd min max) save
    matrix S = r(StatTotal)'
    putdocx table tbl1 = matrix(S), rownames colnames nformat(%9.2f) border(all)

    putdocx paragraph, style(Heading1)
    putdocx text ("2. Correlation Matrix")
    quietly correlate `varlist'
    matrix C = r(C)
    putdocx table tbl2 = matrix(C), rownames colnames nformat(%9.3f) border(all)

    putdocx save "`using'", replace
    display "Report saved to: `using'"
end

* Usage
generate_report price mpg weight using "auto_report.docx"
```

## One Word report per group

Check the group codes before assigning file names.

```stata
assert inlist(foreign, 0, 1)
levelsof foreign, local(groups)

foreach group in `groups' {
    preserve
    keep if foreign == `group'

    if `group' == 0 local gname "Domestic"
    else local gname "Foreign"

    putdocx begin
    putdocx paragraph, style(Title)
    putdocx text ("`gname' Cars Analysis")

    quietly tabstat price mpg weight length, statistics(n mean sd min max) save
    matrix S = r(StatTotal)'
    putdocx table tbl = matrix(S), rownames colnames nformat(%9.2f) border(all)

    regress price mpg weight                 // etable needs a displayed estimation table
    putdocx table regtbl = etable

    putdocx save "report_`gname'.docx", replace
    restore
}
```

For side-by-side regressions see `packages/estout.md`. For survey tables see `packages/tabout.md`.
