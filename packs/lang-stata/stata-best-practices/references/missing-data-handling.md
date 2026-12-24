# Missing data in Stata

## Missing value representation

Numeric missing values sort above every observed number. There is one plain missing value (`.`) and 26 extended codes (`.a` through `.z`). An empty string is missing too. Decide whether an unknown age should leave the indicator missing or exclude the person from a count.

```stata
generate byte over50 = age > 50 if !missing(age)
count if age > 50 & age < .
```

Assign codes only when the questionnaire distinguishes reasons. Check that the flags are complete and mutually exclusive. In multiple imputation Stata treats extended codes as hard missing values and leaves them alone. Recode refusals to plain missing if the analysis calls for imputing them. Keep the original reasons.

```stata
assert inlist(refused_wage,0,1) & inlist(dont_know_wage,0,1) & inlist(not_applicable,0,1)
assert refused_wage + dont_know_wage + not_applicable <= 1
replace wage = .r if refused_wage == 1
replace wage = .d if dont_know_wage == 1
replace wage = .n if not_applicable == 1
count if wage == .r
```

## Missing data patterns and diagnostics

```stata
misstable summarize
misstable summarize wage age grade hours

misstable patterns
misstable patterns wage age grade hours, frequency

misstable nested wage age grade hours
```

```stata
egen nmiss = rowmiss(wage age grade hours)
tabulate nmiss
```

## Types of missingness

When data are missing completely at random, the chance of missingness does not depend on the values. Missing at random allows dependence on observed values. Once those are held fixed, the chance cannot also depend on the unobserved values. If it does, examine sensitivity to that dependence.

An association with observed predictors can challenge the first assumption. This regression cannot establish the second.

```stata
generate wage_miss = missing(wage)

tabstat age grade hours, by(wage_miss) statistics(mean sd n)
ttest age, by(wage_miss)

logit wage_miss age grade i.race married, nolog
```

```stata
pwcorr wage age grade hours, obs
* Caution: different N per pair, can produce non-positive-definite matrices
```

## Multiple imputation framework

Multiple imputation (MI) makes several completed versions of the data. Start each workflow with the original file. Register the variables that need fills as imputed. Use `mi convert` to change storage format. `mi extract` leaves the MI data behind, so preserve them first.

```stata
mi set mlong
mi register imputed wage
mi register regular age grade hours race married
mi describe
mi varying
```

## Imputation methods

The next two examples are alternatives after that declaration. They assume complete predictors. The counts and seeds illustrate the commands. Include the outcome and predictors relevant to missingness when building a model for an incomplete covariate.

```stata
mi impute regress wage age grade hours i.race i.married, add(20) rseed(12345) noisily
```

Predictive mean matching (PMM) draws observed values from donors with similar predictions. Specify how many donors to consider with `knn()`. Check whether donors cover the range of predictions for the missing cases.

```stata
mi impute pmm wage age grade hours i.race i.married, ///
    add(20) rseed(12345) knn(5)
```

For other incomplete variables, register the named outcome first in a fresh copy. The following examples cover a bounded score, binary status, ordered schooling, unordered categories and counts. Check the model and the support of each outcome.

```stata
mi impute truncreg score age, ll(0) ul(100) add(20) rseed(12345)
```

```stata
mi impute logit married age grade wage i.race, add(20) rseed(12345) augment
* augment adds weighted observations to address perfect prediction
```

```stata
mi impute ologit educ_level age wage hours i.race, add(20) rseed(12345) augment
```

```stata
mi impute mlogit race age grade wage i.married, add(20) rseed(12345) augment
```

```stata
mi impute poisson nchildren age married wage, add(20) rseed(12345)
```

## Analyzing imputed data

After imputing wage, compare m=0 (original) with completed versions. A single version cannot reflect uncertainty across imputations.

```stata
mi estimate, noisily: regress wage age grade hours   // Show each imputation
mi xeq 0: regress wage age grade      // Run on original data (m=0)
mi xeq 1/5: regress wage age grade    // Run on imputations 1-5
mi xeq: summarize wage age grade      // Run on all
```

```stata
preserve
mi extract 1, clear
summarize wage
restore
mi describe
```

## Combining results across imputations

`mi estimate` pools the coefficients. Its variance adds the average variance within completed files to the variance between estimates multiplied by (1 + 1/M), where M is the number of imputations. Inspect the variance components and simulation error. Increase M if that error matters for the comparison.

```stata
mi estimate, vartable: regress wage age grade hours i.race
mi test age grade
mi test 2.race 3.race
mi estimate, mcerror: regress wage age grade hours i.race
```

### Predictions and margins

Loading a file from `mi estimate, saving()` with `estimates use` can return just the first fit. For margins, use the community command `mimrgns` from SSC after `mi estimate`. It combines results from the separate fits. For predictions, pass the saved fits to `mi predictnl`.

```stata
mi estimate: regress wage age grade hours i.race
mimrgns, dydx(age) predict(xb)
mimrgns race, predict(xb)
mimrgns, at(age=(20(5)60)) predict(xb)

* mi predict and mi predictnl read the results saved by mi estimate, saving()
mi estimate, saving(miest_wage, replace): regress wage age grade
mi predictnl wage_pred = predict() using miest_wage

mi estimate, saving(miest_emp, replace): logit employed age wage
mi predictnl p_emp = predict(pr) using miest_emp
```

## Sensitivity analysis

Compare the same regression in the original complete cases and after imputation. Use `post` to make the pooled results available to the table. A difference alone cannot tell which missingness assumption holds.

```stata
mi estimate, post: regress wage age grade hours
estimates store pooled
preserve
mi extract 0, clear
regress wage age grade hours
estimates store complete_case
estimates table complete_case pooled, b se
restore
```

### If missing wages are lower than predicted

This separate example replaces the data in memory. Two completed files give means of 12 and 13. Lower only the fills by two units in each file. Half the wages were missing, so the pooled mean falls by one. In a study, justify a range of shifts and apply each to fresh copies of all completed files.

```stata
clear
input wage fill1 fill2
10 10 10
14 14 14
 . 10 12
 . 14 16
end
generate byte absent = missing(wage)
mi import wide, imputed(wage = fill1 fill2) clear
mi convert mlong, clear
mi estimate, post: mean wage
assert abs(_b[wage] - 12.5) < 1e-8
mi xeq 1/2: replace wage = wage - 2 if absent
mi estimate, post: mean wage
assert abs(_b[wage] - 11.5) < 1e-8
```

## Maximum likelihood approaches

Start from the original data. For a joint normal model with missing observations, `method(mlmv)` fits by full information maximum likelihood under the missing-at-random assumption. Check convergence and which observations contributed.

```stata
sem (wage <- age grade hours), method(mlmv)
assert e(converged)
count if e(sample)
```

## Complete case analysis

A small missing fraction alone cannot justify dropping observations. Compare observed characteristics and inspect the actual regression sample.

```stata
regress wage age grade hours
generate byte complete = e(sample)
tabstat age grade hours, by(complete) statistics(mean sd n) nototal
```

## Practical workflows

### Chained equations and derived values

Start with incomplete wage, hours, tenure and grade. These models assume continuous grade and nonnegative tenure. Use a dry run to inspect each equation. Build derived variables within each completed file. A history of the draws can reveal drift, but a stable plot cannot establish model validity.

```stata
mi set mlong
mi register imputed wage hours tenure grade
mi register regular age race married
local equations (pmm, knn(5)) wage hours (truncreg, ll(0)) tenure (regress) grade
mi impute chained `equations' = age i.race married, dryrun
tempfile draws
mi impute chained `equations' = age i.race married, ///
    add(25) burnin(15) rseed(98765) savetrace(`draws', replace)
mi passive: generate double wage_hrs = wage * hours
preserve
use `draws', clear
isid m iter
xtset m iter
xtline wage_mean if m <= 3, overlay
restore
mi estimate: regress wage grade hours tenure i.race married
```

### Survey data

Here each person has one row. Primary sampling unit (PSU) codes are unique across strata. PSU indicators therefore capture stratum differences too. Check that each group has enough donors and outcome variation. Decide how to model weights given the sampling design.

```stata
assert !missing(age, sex, race, diabetes, psu, strata, finalwgt) & finalwgt > 0
mi set mlong
mi register imputed bpsystol bpdiast hdresult
mi register regular age sex race diabetes psu strata finalwgt
mi impute chained (pmm, knn(3)) bpsystol bpdiast (logit) hdresult ///
    = age sex i.race diabetes i.psu finalwgt, add(20) rseed(123)
mi svyset psu [pweight=finalwgt], strata(strata)
mi estimate: svy: regress bpsystol age sex i.race diabetes
mi estimate: svy, subpop(if sex==1): mean bpsystol
```

### Panel data

Matching across people can flatten a within-person slope because the fills can miss each person's usual hours. Even adding the mean of observed hours can leave bias and cannot help people with no recorded hours.
