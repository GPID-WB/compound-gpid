# Survey Data Analysis in Stata

## Table of Contents
1. [Survey Design Declaration (svyset)](#survey-design-declaration-svyset)
2. [Survey Weights](#survey-weights)
3. [Stratification and Clustering](#stratification-and-clustering)
4. [Finite Population Corrections](#finite-population-corrections)
5. [Survey Estimation Commands](#survey-estimation-commands)
6. [Subpopulation Analysis](#subpopulation-analysis)
7. [Survey Postestimation](#survey-postestimation)
8. [Linearization vs Replicate Weights](#linearization-vs-replicate-weights)
9. [Design Effects and Effective Sample Size](#design-effects-and-effective-sample-size)
10. [Complex Survey Design Examples](#complex-survey-design-examples)
11. [Best Practices and Common Pitfalls](#best-practices-and-common-pitfalls)

---

## Survey Design Declaration (svyset)

A primary sampling unit (PSU) is the first unit drawn, such as a village. A finite population correction (FPC) accounts for sampling without replacement from a limited population.

Each declaration is an alternative. Start from one row per sampled unit of analysis. Use the weight for that unit. For example, a household weight on one row per household estimates household means. To estimate a person mean of a household characteristic on those rows, multiply that weight by household size.

### Common Design Patterns

```stata
* Independent draws with sampling weights
svyset [pweight = sampwgt]

* Single-stage cluster sample
svyset psu [pweight = sampwgt], strata(stratum)

* Two-stage design: the second stage counts only with a first-stage FPC
svyset psu [pweight = sampwgt], strata(stratum) fpc(fpc_psu) || ssu

* Three-stage design: each later stage needs an FPC at the stage above it
svyset psu [pweight = sampwgt], strata(stratum) fpc(fpc_psu) || ssu, fpc(fpc_ssu) || tsu
```

Without an FPC at the first stage, Stata treats the PSUs as drawn with replacement and ignores every later stage: the variance is the same with or without `|| ssu`, so the line suggests a design that is not used. Declare later stages only when you have the FPC of each stage above them.

### Inspect the declaration

```stata
svyset psuid [pweight = finalwgt], strata(stratid)

svyset          // Display current settings
svydescribe     // Detailed description of design
svydescribe, single  // Check for singleton PSUs
```

---

## Survey Weights

### Weight Types

```stata
* Sampling weight = inverse of selection probability
assert inrange(prob_selection, 0, 1) & prob_selection > 0
generate double sampwgt = 1 / prob_selection

* Final weight = base weight x non-response adj x post-stratification adj
generate double finalwgt = basewgt * nonresp_adj * poststrat_adj

* For a sample with no clustering or stratification
svyset [pweight = finalwgt]
```

### Weight Diagnostics

```stata
summarize sampwgt, detail
histogram sampwgt
tabstat sampwgt, by(stratum) statistics(mean sd min max cv)

* Check for problems
count if sampwgt <= 0
count if missing(sampwgt)
```

### Weight Trimming

Capping large weights reduces their sum and can change means and totals. If totals must match population counts, recalibrate the adjusted weights to the required totals before using them.

```stata
summarize sampwgt, detail
local cap = r(p99)

generate double wgt_trimmed = sampwgt
replace wgt_trimmed = `cap' if sampwgt > `cap' & !missing(sampwgt)
```

---

## Stratification and Clustering

### Stratification

```stata
* Simple stratified design
svyset [pweight = sampwgt], strata(region)

* With clustering
svyset psu [pweight = sampwgt], strata(region)

* Multiple stratification variables -- create combined variable
assert !missing(region, urbanicity)
egen stratum_id = group(region urbanicity)
svyset psu [pweight = sampwgt], strata(stratum_id)
```

### Clustering

```stata
* Single-stage clustering
svyset school_id [pweight = student_wgt]

* Multi-stage: Villages -> Households (a region is a stratum, not a PSU)
svyset village [pweight = hhwgt], strata(region) fpc(fpc_village) || household

* Three-stage: Districts -> Villages -> Households
svyset district [pweight = hhwgt], strata(province) fpc(fpc_district) ///
       || village, fpc(fpc_village) || household
```

The second and third stages count only when the stage above has an FPC (see the note under Common Design Patterns).

### Singleton and Certainty PSUs

```stata
* Check for singleton PSUs
svydescribe, single

* Options for handling singletons:
svyset psuid [pweight = finalwgt], strata(stratid) singleunit(scaled)
* Options: missing (the default: standard errors are missing), certainty,
* scaled, centered
```

The default is `singleunit(missing)`, which leaves the standard errors missing. `certainty` adds no variance from those strata at that stage. Use it only for units selected with certainty. Follow the design documentation and report the choice.

---

## Finite Population Corrections

Use the survey design to decide whether a finite population correction (FPC) is needed.

### FPC with population counts

For sampling without replacement, count units at the stage being corrected. In a first-stage draw of villages, use all villages in the stratum. For the next draw of households, use all households in each sampled village.

```stata
generate double fpc1 = psu_total
svyset psu [pweight = weight], strata(stratum) fpc(fpc1)
```

### FPC with Sampling Rates

`fpc()` takes the sampling rate directly (a number between 0 and 1), or the number of PSUs in the stratum for this first-stage correction.

```stata
* The rate of each stratum: PSUs sampled / PSUs in the stratum
generate double sampling_rate = psu_sampled / psu_total
svyset psu [pweight = weight], strata(stratum) fpc(sampling_rate)
```

### Multi-Stage FPC

```stata
svyset district [pweight = hhwgt], strata(province) fpc(fpc_district) ///
       || village, fpc(fpc_village) ///
       || household
```

---

## Survey Estimation Commands

Here each row is a person and the weight represents people. These examples assume complete analysis variables and a declared design. The ratio divides weighted totals. It differs from a mean of individual ratios.

### Descriptive Statistics

```stata
svy: mean income                        // Overall mean
svy: mean income, over(region)          // Means by group

svy: proportion race                    // Proportions
svy: proportion race, over(region)

svy: ratio (income/assets)              // Ratios
svy: total income                       // Population totals
svy: total income, over(region)
```

### Tabulation

```stata
svy: tabulate race                      // One-way
svy: tabulate race region               // Two-way
svy: tabulate race region, row col cell // With proportions
svy: tabulate race region, pearson      // Read the design-adjusted test
svy: tabulate race, ci deff             // CI and design effects
```

### Regression

```stata
svy: regress income education experience age

svy: logistic employed education experience
```

---

## Subpopulation Analysis

### Critical: Use subpop(), Not if

```stata
* WRONG -- drops observations from variance estimation
svy: mean income if gender == 1

* RIGHT -- keeps full design information
svy, subpop(if gender == 1): mean income
```

The `if` qualifier drops observations before variance calculation, which can change standard errors. `subpop()` retains the full design.

### Usage Patterns

Here gender codes 1 and 2 identify the two groups. The last fit returns to the full population. Its interaction tests whether the two education slopes differ.

```stata
* With indicator variable
assert inlist(gender, 1, 2)
generate byte female = (gender == 2)
svy, subpop(female): mean income

* Complex conditions
svy, subpop(if age >= 18 & age <= 30): mean income

* Subpopulation regression
svy, subpop(if employed == 1): regress income education experience

* Compare both groups in one model
svy: regress income ib1.gender##c.education
test 2.gender#c.education
```

### over() vs subpop()

```stata
* over() -- estimates for each group simultaneously
svy: mean income, over(region)

* subpop() -- restricts to one subgroup
svy, subpop(if region == 1): mean income

* Combine both
svy, subpop(if age >= 65 & age < .): mean income, over(gender)
```

---

## Survey Postestimation

The following fits use the full population. For a domain, give `margins` its own `subpop()` as in the two-stage example below. A test uses the fitted coefficients. Restrict individual predictions to the intended group explicitly.

### Margins

The usual standard errors treat the observed covariate values as fixed. Add `vce(unconditional)` to count the uncertainty in them too.

```stata
svy: regress bpsystol age i.race i.sex
margins race
margins, at(age=(30 40 50 60 70))
margins, dydx(age race)
margins race, atmeans
marginsplot, noci
```

### Contrasts and Pairwise

```stata
svy: regress income i.education i.region
contrast education
contrast ar.education              // Adjacent categories
contrast r.education               // Reference category
pwcompare education, mcompare(bonferroni)
```

### Tests and Linear Combinations

```stata
svy: regress income education experience age i.race
test 2.race 3.race 4.race
test education = experience
lincom education + 2*experience
lincom 2.race - 3.race
```

### Predictions

```stata
svy: regress income education experience age
predict double yhat if e(sample), xb
predict double resid if e(sample), residuals
predict double se_pred if e(sample), stdp  // Uncertainty in the fitted mean

svy: logistic employed education experience
predict double pr_employed if e(sample), pr
```

---

## Linearization vs Replicate Weights

### Linearization (Default)

```stata
svyset psu [pweight = sampwgt], strata(stratum) vce(linearized)
* Or simply:
svyset psu [pweight = sampwgt], strata(stratum)
```

### Replicate Weight Methods

#### BRR (Balanced Repeated Replication)
With two PSUs per stratum and no replicate weights, give Stata a suitable sign pattern with `hadamard()`. See `help svy brr`. With supplied weights, use the declaration below and follow the survey's instructions for scaling.

#### Jackknife
```stata
svyset psu [pweight = sampwgt], strata(stratum) vce(jackknife)
```

#### Bootstrap
Survey bootstrap needs bootstrap replicate weights, declared with `bsrweight()`; with PSUs and strata alone, `svy` cannot draw the replicates. `bsn()` is not the number of replications: it states how many bootstrap samples each mean-weight variable averages (the default is 1).
```stata
svyset [pweight = finalwgt], vce(bootstrap) bsrweight(rep_wgt1-rep_wgt200)
```

### Using Pre-Computed Replicate Weights

The declarations below illustrate different sets of weights. Use the survey's scaling and centering rules. For modified BRR, specify the supplied `fay()` factor. For jackknife weights, check `multiplier()` inside `jkrweight()`. Add `mse` when deviations must be taken from the full estimate. Check that each variable range contains only the intended replicate weights.
```stata
* BRR replicate weights
svyset [pweight = finalwgt], vce(brr) brrweight(rep_wgt1-rep_wgt80)

* Jackknife replicate weights
svyset [pweight = finalwgt], vce(jackknife) jkrweight(rep_wgt1-rep_wgt80)

* Bootstrap replicate weights
svyset [pweight = finalwgt], vce(bootstrap) bsrweight(rep_wgt1-rep_wgt200)
```

## Design Effects and Effective Sample Size

### Computing Design Effects

```stata
svy: mean income
estat effects

* Deff compares the design variance with the variance under simple random sampling.
```

### Effective Sample Size

```stata
* Approximate effective sample size for this mean, using the unweighted row count
* Example: if Deff=1.5 and n=1000, n_eff = 667

svy: mean bpsystol
local n = e(N)
estat effects
matrix D = r(deff)                        // DEFF of each estimate, from estat effects
display "Effective N = " `n' / D[1,1]
```

### Design Effects by Subgroup

```stata
forvalues r = 1/4 {
    svy, subpop(if race == `r'): mean bpsystol
    estat effects
}
```

### Adjusting Sample Size Calculations

```stata
* SRS sample size
power onemean 120, sd(15) diff(5)

* Adjust for complex design
scalar n_needed = ceil(r(N) * 1.5)   // Illustrative design effect, before cluster rounding
display "Sample size needed: " n_needed
```

---

## Complex Survey Design Examples

### DHS-Style Multi-Stage Survey

```stata
* One person per row. Draw areas within strata, then households within areas.
* fpc_ea counts all areas in the stratum. Use the final person weight.
svyset ea [pweight = finalwgt], strata(stratum) fpc(fpc_ea) ///
       || household

svydescribe

* Analysis
assert inlist(child_u5, 0, 1) & inlist(female, 0, 1) & age < .
svy, subpop(child_u5): proportion vaccinated
svy, subpop(if age >= 18 & female): mean bmi, over(region)
generate byte women15 = age >= 15 & female == 1
svy, subpop(women15): logistic anemia age i.region i.urban
margins region, subpop(women15)
marginsplot
estat effects
```

### Panel Survey with BRR Weights

Each row is a person-wave. Use weights for the population of each wave and matching replicate weights that account for repeated people.

```stata
svyset [pweight = finalwgt], vce(brr) brrweight(brr_1-brr_80)

svy, subpop(if wave == 3): mean income
svy: mean income, over(wave)
```

### Dual-Frame Survey (Landline + Cell)

```stata
* Each frame represents all dual users. Give each half the overlap.
* Each record represents a person sampled through one of two independent frames.
assert inlist(dual_user, 0, 1) & !missing(frame, stratum, psu, base_wgt) & base_wgt > 0
generate double composite_wgt = base_wgt * cond(dual_user, 0.5, 1)
egen frame_stratum = group(frame stratum)
svyset psu [pweight = composite_wgt], strata(frame_stratum)
svy: proportion internet_use
```

---

## Best Practices and Common Pitfalls

### Critical Pitfalls

1. Restrict a domain with `subpop()`. Dropping rows can remove whole PSUs.
2. A regression with just sampling weights ignores the declared strata and clusters.
3. Check the PSU in `svyset`. A weight alone does not identify clusters.
4. Frequency weights count copies of a row. Use sampling weights for the survey.

**5. Missing values silently alter the subpopulation:**
Missing values in model variables can shrink the estimation sample. For a domain, compare the reported subpopulation observation count with the expected number of sampled rows. The population size is a weighted estimate.
```stata
* Check missingness before estimation
misstable summarize income education experience age

* Full sample here. Compare observations with the expected row count.
svy: regress income education experience age
```

**6. Set the variance method for the survey.** A model option like `svy: regress y x, vce(robust)` fails. Set the default in `svyset`, or use a survey prefix such as `svy jackknife:`.

**7. Misusing replicate weights:**
```stata
* Use the full weight for the estimate and all replicate weights for its variance
svyset [pweight = finalwgt], vce(brr) brrweight(brr_*)
svy: mean income
```

### Validation Checklist

```stata
svyset                                    // Inspect the declaration
codebook psu stratum sampwgt              // All variables present
assert sampwgt > 0 & !missing(sampwgt, psu, stratum)   // Weights positive
svydescribe, single                       // Inspect singleton strata
svy: mean outcome
estat effects                             // Inspect design effects
```
