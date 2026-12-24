# Bootstrap and Simulation Methods in Stata

## Bootstrap Command

### Basic Usage

```stata
version 19
set seed 20261204
assert !missing(mpg, weight, foreign, price, length)
bootstrap meanMPG=r(mean): summarize mpg
bootstrap r(p50), reps(1000): summarize mpg, detail
bootstrap: regress mpg weight foreign       // All coefficients from e(b)
bootstrap f=e(F): regress mpg weight foreign

// Quantile regression (resample independent rows)
bootstrap, reps(200): qreg price weight length foreign
```

### Common Options

- `reps(#)` -- replications (choose enough draws for the desired precision)
- `seed(#)` -- random number seed
- `saving(filename)` -- save bootstrap results to dataset
- `cluster(varname)` -- block bootstrap for panel data
- `idcluster(newvar)` -- unique ID for selected clusters
- `nodots`, `nowarn`

### Custom Bootstrap Programs

```stata
version 19
program define topQuartileMean, rclass
    tempvar quartile
    xtile `quartile' = mpg, nq(4)
    summarize weight if `quartile' == 4
    return scalar tqm = r(mean)
end

set seed 20261204
bootstrap tqm=r(tqm), reps(500): topQuartileMean
```

A custom program can return a scalar with `return scalar`. Use a temporary variable so a failed draw leaves no new column. Resolve missing inputs before resampling.

### Panel Data Bootstrap

Draw whole people. A person drawn twice needs a separate panel identifier for each copy. Here each person has one row per year. The temporary declaration also applies to the original sample, before resampling.

```stata
version 19
set seed 20261204
preserve
isid idcode year
clonevar newid = idcode
xtset newid year
bootstrap, cluster(idcode) idcluster(newid) reps(200): xtreg y x1 x2, fe
restore
```

## Data in memory

The simulation examples replace the current data. Save any work first.
The replication counts illustrate the mechanics. Check whether estimates and interval endpoints are stable across independent runs.

## Simulate Command

```stata
version 19
set seed 98765

program define simreg, rclass
    drop _all
    set obs 200
    generate x = rnormal(0, 1)
    generate y = 2 + 3*x + rnormal(0, 2)   // SD=2, so errors ~ N(0, 4)
    regress y x
    return scalar b1 = _b[x]
    return scalar se1 = _se[x]
end

simulate b1=r(b1) se1=r(se1), reps(1000): simreg
summarize b1 se1
```

### Using postfile for Complex Simulations

```stata
version 19
set seed 20261204
local significance_level = <significance_level>   // Set the nominal level for your study
postfile buffer beta se reject using simresults, replace

forvalues i = 1/2000 {
    quietly {
        drop _all
        set obs 100
        generate x = rnormal(0, 1)
        generate y = 2 + 3*x + rnormal(0, 1.5)
        regress y x
        test x = 3
        post buffer (_b[x]) (_se[x]) ((r(p) < `significance_level'))
    }
}

postclose buffer
use simresults, clear
summarize
mean reject                     // Compare with the chosen nominal level under the true null
```

---

## Permute Command

Shuffle the treatment labels only if the assignment design allows it. With groups 0 and 1 the difference below is the treated mean minus the control mean.

```stata
version 19
set seed 1234
permute treatment diff=(r(mu_2)-r(mu_1)), reps(1000): ///
    ttest outcome, by(treatment)

```

**Options:** `left`/`right` for one-sided p-values, `strata(varname)` for within-strata permutation.

---

## Monte Carlo: Heteroskedasticity Example

```stata
version 19
set seed 54321

program define sim_hetero, rclass
    syntax, n(integer) significance_level(real) [beta1(real 3)]
    drop _all
    set obs `n'
    generate x = runiform(0, 10)
    generate y = 2 + `beta1'*x + rnormal(0, x)
    quietly regress y x
    return scalar b1 = _b[x]
    return scalar se1 = _se[x]
    quietly test x = `beta1'
    return scalar reject = (r(p) < `significance_level')
    local critical_value = invttail(e(df_r), `significance_level'/2)
    local ci_lower = _b[x] - `critical_value'*_se[x]
    local ci_upper = _b[x] + `critical_value'*_se[x]
    return scalar cover = (`ci_lower' <= `beta1' & `beta1' <= `ci_upper')
end

* Set the nominal significance level for your study
simulate b1=r(b1) se1=r(se1) reject=r(reject) cover=r(cover), ///
    reps(2000): sim_hetero, n(100) significance_level(<significance_level>)

summarize
mean reject                     // Compare rejection rate with the chosen nominal level
mean cover                      // Compare coverage with one minus that level
egen sd_b1 = sd(b1)
egen mean_se1 = mean(se1)
display "SD of b1: " sd_b1[1] "   mean SE: " mean_se1[1]   // Compare actual SD to mean SE
```

### Power Analysis via Simulation

```stata
version 19
set seed 999

program define sim_power, rclass
    syntax, n(integer) delta(real) significance_level(real)
    drop _all
    set obs `n'
    generate group = (_n > `n'/2)
    generate y = group*`delta' + rnormal(0, 1)
    quietly ttest y, by(group)
    return scalar reject = (r(p) < `significance_level')
end

local significance_level = <significance_level>   // Set the nominal level for your study
postfile power delta power using powerresults, replace
foreach d of numlist 0(0.2)1.0 {
    quietly simulate reject=r(reject), reps(1000): ///
        sim_power, n(100) delta(`d') significance_level(`significance_level')
    quietly mean reject
    matrix b = e(b)
    post power (`d') (b[1,1])
}
postclose power

use powerresults, clear
twoway line power delta, yline(<target_power>, lpattern(dash)) ///
    title("Power vs Effect Size") ytitle("Power")
```

---

## Random Number Seeds

Set a seed once before the first draw. Resetting it inside a loop can repeat the same draw.

## Bootstrap Confidence Intervals

```stata
bootstrap, reps(2000) seed(54321): regress price mpg weight
estat bootstrap, all
```

### Saving and Analyzing Bootstrap Distribution

```stata
version 19
set seed 20261204
assert !missing(price)
bootstrap median=r(p50), reps(2000) saving(bootdist, replace): ///
    summarize price, detail

use bootdist, clear
histogram median, normal
centile median, centile(2.5 97.5)   // Manual percentile CI
```

---

## Bootstrap SEs for Complex Statistics

```stata
version 19
set seed 20261204

// Median
assert !missing(price)
bootstrap median=r(p50), reps(2000): summarize price, detail

// IQR
program define iqr, rclass
    summarize price, detail
    return scalar iqr = r(p75) - r(p25)
end
bootstrap iqr=r(iqr), reps(1000): iqr

// Ratio of means
assert !missing(price, mpg)
program define ratio_means, rclass
    summarize price
    local mp = r(mean)
    summarize mpg
    return scalar ratio = `mp' / r(mean)
end
bootstrap ratio=r(ratio), reps(2000): ratio_means

// Cluster-robust bootstrap
bootstrap, cluster(idcode) idcluster(newid) reps(400): ///
    regress ln_wage age ttl_exp tenure
```

---

### Related Commands

- `estat bootstrap` -- display bootstrap CI types
- `bstat` -- report bootstrap results from saved dataset
- `jackknife` -- alternative resampling method
- `vce(bootstrap)` -- bootstrap variance for many built-in commands
