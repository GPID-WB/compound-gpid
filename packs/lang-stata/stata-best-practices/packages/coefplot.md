# Coefficient plots with coefplot

Use the project copy of `coefplot`. By default it uses the active estimates. Name the saved fit explicitly when several models are in memory.

## A first plot

The intercept can dominate the scale. Keep just the terms of interest.

```stata
regress price mpg weight foreign
coefplot, keep(mpg weight) xline(0)
```

## Confidence levels

The two intervals describe uncertainty about the same slope.

```stata
regress price mpg weight foreign
coefplot, keep(mpg) levels(95 90) xline(0) ciopts(recast(rcap))
```

## Compare the same term across models

Use a common sample so that the estimates differ only because of the controls. The plot labels travel with the estimates.

```stata
quietly regress price mpg weight foreign
tempvar sample
generate byte `sample' = e(sample)
estimates store full
quietly regress price mpg if `sample'
estimates store base
quietly regress price mpg weight if `sample'
estimates store adjusted
coefplot (base, label(Mileage)) (adjusted, label(Plus weight)) ///
    (full, label(Plus origin)), keep(mpg) xline(0)
```

## Readable labels

Here the origin coefficient compares imported cars with domestic cars, holding mileage and weight fixed.

```stata
assert inlist(foreign, 0, 1) if !missing(foreign)
regress price mpg weight foreign
coefplot, keep(foreign) coeflabels(foreign = "Imported minus domestic") xline(0)
```

## Hide a set of controls

The regression still includes repair ratings.

```stata
regress price i.rep78 mpg weight foreign
coefplot, drop(_cons *.rep78) xline(0)
```

## Interaction terms

The interaction measures the difference between mileage slopes. The main mileage term gives the slope for group 0.

```stata
regress price c.mpg##ib0.foreign weight
coefplot, keep(mpg 1.foreign#c.mpg) xline(0) ///
    coeflabels(mpg = "Domestic slope" 1.foreign#c.mpg = "Change for imports")
```

## Plot each group’s slope

Use `post` so the active estimates become the two slopes. Without it the plot uses the original regression, including the interaction and intercept.

```stata
regress price c.mpg##ib0.foreign weight
margins, dydx(mpg) over(foreign) post
coefplot, xline(0) coeflabels(0.foreign = "Domestic" 1.foreign = "Imported")
```

## Separate panels

Keep the same specification and axis scale across groups.

```stata
quietly regress price mpg weight if foreign == 0
coefplot, keep(mpg) xline(0) title("Domestic") name(g1, replace) nodraw
quietly regress price mpg weight if foreign == 1
coefplot, keep(mpg) xline(0) title("Imported") name(g2, replace) nodraw
graph combine g1 g2, rows(1) xcommon
```
