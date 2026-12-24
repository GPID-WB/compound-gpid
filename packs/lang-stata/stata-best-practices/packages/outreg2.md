# Regression tables with outreg2

Use a private working copy of the project packages for these examples. The tested `outreg2` writes a preferences file beside the package. It can also create a text file alongside the requested output. Check for changes before sharing the package folder.

## Build a table one model at a time

The first command replaces the table. Each later command adds a column. Compare the observation counts before interpreting changes in the estimates.

```stata
* First regression - create new table with replace
regress price mpg
outreg2 using myresults.doc, replace

* Subsequent regressions - append to same table
regress price mpg weight
outreg2 using myresults.doc, append

regress price mpg weight foreign
outreg2 using myresults.doc, append
```

## Choose an output format

In the tested version the Word file contains Rich Text Format and the Excel file contains XML, a text format that describes the spreadsheet. A `.csv` extension alone also produced XML. For comma-separated output use the CSV example in `estout.md`.

```stata
regress price mpg weight foreign
outreg2 using model.doc, replace
outreg2 using workbook.xls, replace excel
outreg2 using estimates.tex, replace tex
```

## Report a mean for the estimation sample

Save the mean before calling the exporter. Use the same rows for the model and the mean.

```stata
regress price mpg weight
quietly summarize price if e(sample), meanonly
local mean_price = r(mean)
outreg2 using summary_fit.doc, replace ///
    addstat(Mean price, `mean_price', Adjusted R-squared, e(r2_a))
```

## Label panel models

The first model removes person effects. The second also includes year indicators. The labels must agree with the fitted models.

```stata
xtset idcode year
xtreg ln_wage age ttl_exp tenure, fe
outreg2 using panel_models.doc, replace addtext(Person effects, Yes, Year effects, No)
xtreg ln_wage age ttl_exp tenure i.year, fe
outreg2 using panel_models.doc, append addtext(Person effects, Yes, Year effects, Yes)
```

## Report probability changes

Choose a meaningful price threshold for the study. The example uses 2600 and assumes observations on both sides. Keep unknown prices missing. The last column reports average changes in probability, including a discrete change for the binary origin indicator.

```stata
generate byte expensive = price > 2600 if !missing(price)
logit expensive mpg weight i.foreign
outreg2 using binary.tex, replace tex dec(4) ctitle(Logit)
margins, dydx(*) post
outreg2 using binary.tex, append tex dec(4) ctitle(Average marginal effects)
```

## Export saved estimates

Restore the intended fit before writing each column.

```stata
regress price mpg weight
estimates store model1
regress price mpg weight foreign
estimates store model2

estimates restore model1
outreg2 using from_stored.doc, replace
estimates restore model2
outreg2 using from_stored.doc, append
```

## Robust standard errors

Fit the model with the required variance estimator before describing it in the table.

```stata
regress price mpg weight foreign, vce(robust)
outreg2 using robust.tex, replace tex dec(3) se noaster
```
