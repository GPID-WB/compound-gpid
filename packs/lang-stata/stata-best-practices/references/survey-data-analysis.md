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

### Common Design Patterns

```stata
* Simple random sample with weights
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

### FPC with Population Totals

```stata
generate fpc1 = pop_size_stratum
svyset psu [pweight = weight], strata(stratum) fpc(fpc1)
```

### FPC with Sampling Rates

`fpc()` takes the sampling rate directly (a number between 0 and 1), or the population size; give it by stratum.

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

The `svy:` prefix adapts standard commands for survey data.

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
svy: tabulate race region, pearson      // Chi-squared test
svy: tabulate race, ci deff             // CI and design effects
```

### Regression

```stata
svy: regress income education experience age
svy: regress income i.race i.region education
svy: regress income c.education##i.gender

svy: logistic employed education experience
svy: logit employed education experience, or   // Odds ratios
svy: probit employed education experience
svy: mlogit occupation education experience
svy: ologit health_status income education age
svy: poisson num_visits age chronic_conditions
svy: nbreg num_visits age chronic_conditions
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

```stata
* With indicator variable
assert !missing(gender)
generate byte female = (gender == 2)
svy, subpop(female): mean income

* Complex conditions
svy, subpop(if age >= 18 & age <= 30): mean income

* Subpopulation regression
svy, subpop(if employed == 1): regress income education experience

* Compare slopes for groups coded 1 and 2 in one model
assert inlist(gender, 1, 2)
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

### Margins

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
predict yhat
predict resid, residuals
predict se_pred, stdp

svy: logistic employed education experience
predict pr_employed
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

Many surveys provide replicate weights:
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
* n_eff = n / Deff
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
* Stratified by region/urban, two-stage (EAs then households);
* the household stage counts because the EA stage has an FPC
svyset ea [pweight = finalwgt], strata(stratum) fpc(fpc_ea) singleunit(scaled) ///
       || household

svydescribe

* Analysis
assert inlist(child_u5, 0, 1) & inlist(female, 0, 1) & age < .
svy, subpop(child_u5): proportion vaccinated
svy, subpop(if age >= 18 & female): mean bmi, over(region)
svy, subpop(if age >= 15 & female): logistic anemia age i.region i.urban
margins region
marginsplot
estat effects
```

### Panel Survey with BRR Weights

```stata
svyset [pweight = finalwgt], vce(brr) brrweight(brr_1-brr_80)

svy, subpop(if wave == 3): mean income
svy: mean income, over(wave)
```

### Dual-Frame Survey (Landline + Cell)

```stata
* Each frame represents all dual users. Give each half the overlap.
* Here frame samples are independent and PSU codes are unique across strata.
assert inlist(dual_user, 0, 1) & !missing(frame, stratum, psu, base_wgt)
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
Listwise deletion in `svy` commands can silently shrink the realized subpopulation when covariates have missing values. You may think you are estimating on the full sample, but missingness in any variable drops those observations without warning.
```stata
* Check missingness before estimation
misstable summarize income education experience age

* Compare N in output to expected subpopulation size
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
svyset                                    // Design is correct
codebook psu stratum sampwgt              // All variables present
assert sampwgt > 0 & !missing(sampwgt, psu, stratum)   // Weights positive
svydescribe, single                       // No singleton PSUs
svy: mean outcome
estat effects                             // Design effects reasonable
```
