# Graphs in Stata

These examples use car mileage (`mpg`) and weight in pounds. Domestic cars have `foreign == 0` and imports have `foreign == 1`.

## Scatter plots

Label points only when the labels will remain legible.

```stata
twoway scatter mpg weight

// Marker customization
twoway scatter mpg weight, ///
    msymbol(square) msize(medium) mcolor(blue)

twoway scatter mpg weight, mlabel(make) mlabposition(3) mlabsize(vsmall)
```

## Lines

Use a line only when adjacent points have a meaningful order. Resolve ties in weight before connecting points.

```stata
twoway line mpg weight, sort
twoway connected mpg weight, sort     // Lines + markers
```

## Fits and group labels

```stata
// Scatter with linear fit and CI
twoway (scatter mpg weight) (lfitci mpg weight)

// Groups with different markers
twoway (scatter mpg weight if foreign==0, msymbol(circle) mcolor(blue)) ///
       (scatter mpg weight if foreign==1, msymbol(triangle) mcolor(red)), ///
       legend(label(1 "Domestic") label(2 "Foreign"))

// Scatter + linear + quadratic fit
twoway (scatter mpg weight) (lfit mpg weight) (qfit mpg weight)
```

## Plot an interval

Start with one estimate (`yhat`) and its lower and upper limits at each distinct value of `x`.

```stata
isid x
twoway (rarea lower upper x, sort fcolor(gray%20)) (line yhat x, sort)
twoway rcap lower upper x
```

## Plot functions

```stata
twoway function y=normalden(x), range(-4 4)

twoway (function y=x, range(-5 5)) ///
       (function y=x^2, range(-5 5))
```

## Group means

Separate bars keep the units comparable. Label each bar with its mean.

```stata
graph hbar (mean) mpg, over(foreign) over(rep78) ///
    blabel(bar, format(%4.1f))
```

## Box plots

The second plot hides outside points. It keeps the same observations in the calculation.

```stata
graph box mpg, over(foreign)
graph box mpg, over(foreign) noout
```

## Histograms

The first two plots use different vertical scales. The last shows the percentage at each repair rating.

```stata
histogram mpg, frequency bin(10)
histogram mpg, percent bin(10)
histogram rep78, discrete percent addlabel xlabel(1(1)5)
```

## Titles and units

```stata
twoway scatter mpg weight, ///
    title("Main Title", size(medium)) ///
    subtitle("Subtitle") ///
    note("Note at bottom") ///
    xtitle("Weight (pounds)") ///
    ytitle("Mileage (mpg)")
```

## Axes

Tick labels do not restrict the sample. Use an `if` condition to restrict it.

```stata
twoway scatter mpg weight, ///
    xscale(range(1500 5000)) yscale(range(10 40)) ///
    xlabel(2000(1000)5000, format(%9.0fc)) ///
    ylabel(10(5)40, angle(0))

// Log scale, reverse axis
twoway scatter mpg weight, xscale(log) yscale(reverse)
```

## Combine panels

Keep the same mileage scale. Weight and length need separate horizontal scales.

```stata
twoway scatter mpg weight, name(g1, replace) nodraw
twoway scatter mpg length, name(g2, replace) nodraw
graph combine g1 g2, rows(1) ycommon title("Mileage by weight and length")
```

## Export the current graph

Use separate file names for the two resolutions. The second PNG would otherwise overwrite the first.

```stata
graph export figure.pdf, replace
graph export figure.png, width(3000) replace
graph export figure_web.png, width(800) replace
graph save figure.gph, replace
```

## Predicted mileage by origin

Choose a weight range supported by both groups. The interaction allows a separate slope for each group.

```stata
regress mpg c.weight##i.foreign
margins foreign, at(weight=(2000(250)3000))
marginsplot, xdimension(weight) recast(line) recastci(rarea)
```

## Compare a common fit with separate fits

Both panels use the same weight grid.

```stata
quietly regress mpg weight
margins, at(weight=(2000(250)3000))
marginsplot, name(m1, replace) nodraw

quietly regress mpg c.weight##i.foreign
margins foreign, at(weight=(2000(250)3000))
marginsplot, xdimension(weight) name(m2, replace) nodraw

graph combine m1 m2, ycommon
```

For graph styles see `packages/graph-schemes.md`.
