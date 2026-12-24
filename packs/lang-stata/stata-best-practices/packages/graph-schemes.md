# Graph schemes in Stata

A scheme sets the default appearance of a graph. Use a graph-specific scheme to keep other graphs unchanged. For community schemes and commands, use the project copies described in `repkit.md`.

## Check available schemes

Check the list in the same session that will produce the graphs.

```stata
graph query, schemes
scatter price mpg, scheme(s1mono)
```

## Adjust several graphs with grstyle

Use a fresh session with `grstyle`, `palettes` and `colrspace` available. Clear the temporary style after drawing the graphs.

```stata
grstyle init
grstyle set plain
grstyle set color tableau
scatter price mpg
scatter price weight
grstyle clear
```

## Use plotplain from blindschemes

The axis titles specify the units. Change them if the input units differ.

```stata
scatter price mpg, scheme(plotplain) ///
    ytitle("Price in dollars") xtitle("Miles per gallon")
```

## Use shapes as well as colors

The ratings here run from 1 to 5. An open upper bound such as `rep78 >= 4` also selects missing values in Stata.

```stata
twoway (scatter price mpg if inrange(rep78,1,2), msymbol(O)) ///
       (scatter price mpg if rep78 == 3, msymbol(D)) ///
       (scatter price mpg if inrange(rep78,4,5), msymbol(T)), ///
       scheme(plotplainblind) legend(order(1 "1–2" 2 "3" 3 "4–5"))
```

## Compare schemes on the same data

This example needs `schemepack` for `white_tableau`. Save each graph under its own name.

```stata
foreach style in s1mono white_tableau {
    scatter price mpg, scheme(`style') name(g_`style', replace) nodraw
}
graph combine g_s1mono g_white_tableau, ycommon xcommon
```

## Set colors directly

The three numbers in each color give the red, green and blue components.

```stata
twoway (scatter price mpg if foreign == 0, mcolor("0 114 178") msymbol(O)) ///
       (scatter price mpg if foreign == 1, mcolor("213 94 0") msymbol(T)), ///
       legend(order(1 "Domestic" 2 "Imported"))
```

## Include the plotted sample size

Count only records with both coordinates. Update the condition if the graph has a further restriction.

```stata
quietly count if !missing(price, mpg)
local plotted = r(N)
scatter price mpg, scheme(plotplain) note("Cars plotted: `plotted'")
graph export "figure1.pdf", replace
```

## Restore the previous scheme

For a session-wide change, save the previous setting first. If the graph fails, restore the setting before continuing.

```stata
local savedscheme "`c(scheme)'"
set scheme economist
scatter price mpg
set scheme `savedscheme'
```
