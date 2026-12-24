# Regression and summary tables with estout

Use the project copy of `estout` (see `repkit.md`). Run each example separately. Save any estimates needed later before clearing stored models. The examples use car prices, mileage and weight. Origin is coded 0 for domestic cars and 1 for imports.

## Store once and export several ways

With these regressions, a bare `esttab` puts t statistics in parentheses. Request standard errors with `se`. Check the printed table before opening the files.

By default `esttab` gives one star at 5%, two at 1% and three at 0.1%. `outreg2` and `asdoc` start at 10%. To match them, add `star(* .10 ** .05 *** .01)`, and state the levels under the table.

```stata
eststo clear
eststo base: regress price mpg
eststo adjusted: regress price mpg weight
esttab base adjusted, se(3) nostar
esttab base adjusted using results.tex, se(3) nostar replace
esttab base adjusted using results.csv, se(3) nostar csv replace
esttab base adjusted using results.rtf, se(3) nostar replace
esttab base adjusted using results.html, se(3) nostar html replace
```

## Compare statistics for one fit

The coefficient stays the same. Only the statistic printed below it changes.

```stata
regress price mpg weight
esttab ., se
esttab ., t
esttab ., p
esttab ., ci
```

## Add a sample mean

Restrict the mean to the rows used by the regression. The regression already stores its root mean squared error in `e(rmse)`.

```stata
eststo clear
eststo fit: regress price mpg weight foreign
quietly summarize price if e(sample), meanonly
estadd scalar mean_y = r(mean)
esttab fit, se scalars("mean_y Mean price" "rmse Root mean squared error")
```

## Report a joint test

Test whether all three named coefficients are zero. Save both results before adding anything to the model.

```stata
eststo clear
eststo fit: regress price mpg weight foreign length headroom trunk
test mpg weight foreign
local joint_f = r(F)
local joint_p = r(p)
estadd scalar F_joint = `joint_f'
estadd scalar p_joint = `joint_p'
esttab fit, se scalars("F_joint Joint F" "p_joint Joint p-value")
```

## Choose the contents of each cell

Use `estout` for separate formatting of estimates and standard errors.

```stata
eststo clear
eststo base: regress price mpg weight
eststo adjusted: regress price mpg weight foreign
estout base adjusted, cells(b(fmt(3)) se(par fmt(3))) stats(N)
```

## Compare groups

The full sample includes an origin indicator. The two separate models omit it because origin is constant within each group.

```stata
eststo clear
eststo full: regress price mpg weight foreign
eststo domestic: regress price mpg weight if foreign == 0
eststo foreign_only: regress price mpg weight if foreign == 1

esttab full domestic foreign_only, ///
    b(3) se(3) label ///
    mtitles("Full Sample" "Domestic" "Foreign")
```

## Summary statistics

Name the active results with a dot to avoid exporting a regression stored earlier.

```stata
estpost summarize price mpg weight length, detail
esttab ., cells("count mean(fmt(2)) sd(fmt(2)) p25 p50 p75") nomtitles
```

## Difference in group means

The last column is the mean for group 0 minus the mean for group 1. The group columns show standard deviations in parentheses. The test allows unequal variances.

```stata
eststo clear
eststo domestic: estpost summarize price mpg weight if foreign == 0
eststo imports: estpost summarize price mpg weight if foreign == 1
eststo diff: estpost ttest price mpg weight, by(foreign) unequal
esttab domestic imports diff, ///
    cells("mean(pattern(1 1 0) fmt(2)) sd(pattern(1 1 0) fmt(2) par) b(pattern(0 0 1) fmt(2))") ///
    mtitles("Domestic" "Imported" "Difference")
```

## Logit coefficients and marginal effects

The first column is on the log odds scale. The second averages probability slopes across observations. The third evaluates slopes at the predictor means.

```stata
eststo clear

* Logit coefficients
quietly logit foreign mpg weight price
estimates store logit_model

* Average marginal effects
margins, dydx(*) post
eststo ame

* Marginal effects at means
quietly logit foreign mpg weight price
margins, dydx(*) atmeans post
eststo mem

esttab logit_model ame mem, ///
    b(3) se(3) label ///
    mtitles("Logit Coef." "AME" "MEM")
```

## Panel models

The panel identifier is `idcode`. The last model adds year indicators. Hide their coefficients and identify the model in a separate row.

```stata
xtset idcode year
eststo clear

eststo pooled: regress ln_wage age ttl_exp tenure
estadd local fe "No"
estadd local time_fe "No"

eststo fe: xtreg ln_wage age ttl_exp tenure, fe
estadd local fe "Yes"
estadd local time_fe "No"

eststo fe_time: xtreg ln_wage age ttl_exp tenure i.year, fe
estadd local fe "Yes"
estadd local time_fe "Yes"

esttab pooled fe fe_time, ///
    b(3) se(3) label ///
    drop(*.year) ///
    scalars("fe Individual FE" "time_fe Year FE") ///
    mtitles("Pooled" "FE" "FE+Year")
```

## Group model columns in LaTeX

The models in the second pair use robust standard errors. Include `booktabs` in the parent document.

```stata
eststo clear
eststo pa1: regress price mpg weight
eststo pa2: regress price mpg weight foreign
eststo pb1: regress price mpg weight, robust
eststo pb2: regress price mpg weight foreign, robust

esttab pa1 pa2 pb1 pb2 using "table_panels.tex", replace ///
    booktabs b(3) se(3) nostar label nonumbers ///
    mgroups("Panel A: Standard SE" "Panel B: Robust SE", ///
            pattern(1 0 1 0) ///
            prefix(\multicolumn{@span}{c}{) suffix(}) ///
            span erepeat(\cmidrule(lr){@span})) ///
    mtitles("(1)" "(2)" "(3)" "(4)") ///
    stats(N r2, fmt(%9.0fc %9.3f) labels("Observations" "R-squared"))
```
