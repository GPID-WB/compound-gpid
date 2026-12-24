# Descriptive Statistics in Stata

## summarize

- Default output: N, mean, SD, min, max
- `detail`: Adds selected percentiles, skewness, kurtosis, smallest/largest values
- `meanonly`: Suppress display; keep the count, sum, mean and limits but skip the variance
- `format`: Use variable's display format

```stata
summarize price mpg weight
summarize price, detail
summarize price if foreign == 1
summarize price [aweight=weight]
```

### Stored results

Save results before the next summary replaces them. With several variables the stored numbers describe only the last one.

```stata
summarize price, detail
local median = r(p50)
summarize mpg, meanonly
return list
display "Median price = " `median'
```

## tabstat

Flexible tables of summary statistics.

### Examples
```stata
tabstat price mpg weight, statistics(mean sd min max) columns(statistics)
tabstat price mpg, by(foreign) statistics(mean sd median)

tabstat price mpg weight length, ///
    statistics(n mean sd min p25 p50 p75 max) ///
    columns(statistics) format(%9.2f)

tabstat income education age, by(region) statistics(mean median sd) nototal

// Save results to matrices
tabstat price mpg, by(foreign) statistics(mean sd) save
matrix list r(Stat1)
```

---

## tabulate

### One-Way Tables

```stata
tabulate foreign              // Frequency, percent, cumulative
tabulate occupation, sort     // Sorted by frequency
tabulate region, generate(reg)  // Creates dummy variables one per region in sorted order
```

### Two-Way Tables (Cross-tabulation)

```stata
tabulate foreign rep78, row col          // Row and column percentages
tabulate foreign rep78, chi2             // Chi-squared test
tabulate foreign rep78, all              // All association measures
tabulate foreign rep78, expected         // Expected frequencies
```

---

## table

More flexible multi-dimensional tables. This is the syntax of Stata 17 and later; the old `contents()` option stops with an error since Stata 17. See [tables-reporting.md](tables-reporting.md) for `collect`.

```stata
table foreign rep78, statistic(mean price)
table foreign, statistic(frequency) statistic(mean price) statistic(sd price)
table region, statistic(count income) statistic(mean income) statistic(sd income) ///
    statistic(median income) nformat(%9.2f)
table foreign, statistic(p25 price) statistic(p50 price) statistic(p75 price)
table education region, statistic(frequency)
```

---

## correlate / pwcorr

### correlate
```stata
correlate price mpg weight length
correlate price mpg weight, covariance    // Covariance matrix
correlate price mpg weight, means         // Include means and SDs
```

### pwcorr (pairwise, with significance tests)
```stata
pwcorr price mpg weight length, sig             // With p-values
pwcorr price mpg weight length, star(<significance_level>)      // Star significant
pwcorr price mpg weight length, obs             // Show N per pair
pwcorr price mpg weight length, print(0.5)      // Show pairs with p <= 0.5
pwcorr price mpg weight, sig star(<significance_level>) bonferroni  // Multiple testing adjustment
```

Key difference: `correlate` uses casewise deletion; `pwcorr` uses pairwise deletion by default.

---

## codebook

```stata
codebook, compact      // Quick overview: type, nonmissing count, unique values
codebook, problems     // Look for data and label problems
codebook income, mv    // Missing value codes
```

---

## inspect

Compact summary with distribution info, integer vs non-integer counts, negative/zero/positive breakdown.

```stata
inspect price
inspect price if foreign == 1
```

---

## count

```stata
count                                      // All observations
count if foreign == 1
count if missing(price)
count if !missing(price)

// Use stored result
count if mpg > 30 & mpg < .
if r(N) > 0 {
    summarize price if mpg > 30 & mpg < .
}
```

---

## Calculating Specific Statistics

### Means
```stata
summarize price, meanonly
display r(mean)
scalar price_mean = r(mean)

// By groups
tabstat price, by(foreign) statistics(mean)

// Weighted
summarize price [aweight=weight]
```

### Median and Percentiles
```stata
summarize price, detail
display r(p50)               // Median
display r(p75) - r(p25)     // IQR

tabstat price, statistics(p10 p25 p50 p75 p90)

// Custom percentiles
_pctile price, percentiles(10 25 50 75 90 95 99)
display r(r1)                // 10th percentile

centile price, centile(10 25 50 75 90)

// Create percentile variables
egen pct25 = pctile(price), p(25)
```

### Other Statistics
```stata
summarize price
display r(sd)      // Standard deviation
display r(Var)     // Variance
display r(sum)     // Sum
display r(max) - r(min)  // Range

tabstat price, statistics(cv)            // Coefficient of variation
summarize price, detail
display r(skewness)                      // Skewness
display r(kurtosis)                      // Kurtosis
```

---

## Practical Summary Table Examples

```stata
// Comprehensive summary
tabstat price mpg weight length, ///
    statistics(n mean sd min max) columns(statistics) format(%9.2f)

// By groups
tabstat price mpg weight, by(foreign) statistics(n mean sd median) format(%9.2f)

// Cross-tabulation with statistics
table foreign rep78, statistic(count price) statistic(mean price) statistic(sd price) nformat(%9.2f)

// Save to matrix for export
tabstat price mpg weight, statistics(mean sd min max) columns(statistics) save
matrix summary = r(StatTotal)
matrix list summary
```

## Weight Types

Frequency weights count copies of each observation. Analytic weights can reflect the precision of group means.

Survey data need sampling weights. Use `svy: mean income` after `svyset`, or `mean income [pw=weight]`; `summarize` does not take `pweight`, and an `aweight` gives no standard error that reflects how the sample was drawn.

## Choosing the Right Command

| Need | Command |
|------|---------|
| Quick basic stats | `summarize` |
| Flexible tables with custom stats | `tabstat` |
| Frequency distributions, cross-tabs | `tabulate` |
| Multi-dimensional tables | `table` |
| Data structure overview | `codebook, compact` |
| Data quality check | `inspect` or `codebook, problems` |
| Correlations with tests | `pwcorr` |
