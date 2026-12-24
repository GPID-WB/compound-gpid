# Survival Analysis in Stata

## Declaring Survival Data (stset)

Use `stset` before the survival analysis below. The declarations are alternatives. This creates special variables: `_t0` (interval start), `_t` (interval end), `_d` (failure indicator), `_st` (sample indicator).

```stata
// Basic setup
stset timevar, failure(failvar)

// Specific failure value (e.g., status==1 is death, status==2 is censored)
stset time, failure(status==1)

// Scale time units (days to years)
stset time_days, failure(event) scale(365.25)

// Panel data with subject ID (required for multiple records per subject)
stset time, failure(event) id(patient_id)

// Delayed entry (left truncation)
stset exit_time, failure(died) enter(entry_time) origin(time birth_date)

// Suppress stset banner in subsequent commands
stset time, failure(died) noshow

// Inspect the setup
stdes       // Summary of survival data structure
stsum       // Summary statistics (median survival, etc.)
```

---

## Kaplan-Meier Estimator

### Survival Curves (sts graph)

```stata
* Made-up repairs followed for up to 24 months
clear
set obs 96
generate byte plan = mod(_n, 2)
generate months = 1 + mod(7*_n, 31) + 3*plan
generate byte failed = months <= 24
replace months = 24 if !failed
stset months, failure(failed)
sts graph
sts graph, by(plan)
sts graph, by(plan) risktable ///
    title("Time until another repair") xtitle("Months") ///
    ytitle("Share without a failure") legend(order(1 "Standard" 2 "Extended"))
sts graph, by(plan) cumhaz
sts graph, by(plan) hazard kernel(epan2)
```

### Survival Tables (sts list)

```stata
sts list                                  // Full table
sts list, at(0 100 200 300 400 500)       // At specific times
sts list, at(0(100)500) failure     // Failure probability
sts list, by(drug)                        // By group
```

### Median Survival Time

```stata
stsum               // Overall median survival
stsum, by(drug)     // By group

stci                // Median with CI
stci, by(drug)      // By group
stci, p(25)         // 25th percentile
stci, p(75)         // 75th percentile
```

If the estimated curve stays above one half, the estimated median is unavailable.

---

## Log-Rank Test (sts test)

Compares survival curves between groups. H0: survival functions are equal.

```stata
sts test drug                      // Log-rank (default)
sts test drug, wilcoxon            // Wilcoxon/Breslow (weights early events)
sts test drug, tware               // Tarone-Ware (intermediate weighting)
sts test drug, peto                // Peto-Peto
sts test drug, fh(1 0)            // Fleming-Harrington (weights early)
sts test drug, fh(0 1)            // Fleming-Harrington (weights late)
sts test drug, strata(age_group)   // Stratified log-rank
sts test dose_level, trend         // Trend test for ordered groups
```

Specify the comparison and weighting before looking at the curves.

## Cox Proportional Hazards Model (stcox)

Semi-parametric model: h(t|X) = h0(t) * exp(b1*X1 + b2*X2 + ...). Baseline hazard h0(t) is unspecified.

```stata
stcox drug                          // Simple model
stcox drug age                      // Multiple covariates
stcox i.drug age                    // Factor notation for categorical
stcox i.drug##c.age                 // Interaction

// Display options
stcox drug age                      // Default: hazard ratios
stcox drug age, nohr                // Coefficients instead

// Standard errors
stcox drug age, vce(robust)         // Robust SE
stcox drug age, vce(cluster hospital_id)  // Clustered SE
```

### Interpreting hazard ratios

A ratio of 1 means equal fitted hazards at that time. A ratio of 0.8 means a 20% lower instantaneous event rate among those still at risk, holding the other covariates fixed. For a linear age term with no interaction, raise its per-year ratio to the tenth power to compare ages ten years apart.

### Stratified Cox Models

When PH assumption is violated for a variable, stratification allows different baseline hazards per stratum. The stratifying variable's effect is not estimated.

```stata
stcox drug age, strata(female)
stcox drug age, strata(female hospital)
```

---

## Testing Proportional Hazards Assumption

### Schoenfeld Residuals

```stata
stcox drug age
estat phtest              // Global test
estat phtest, detail      // Per-variable test

// Failure to reject does not establish proportional hazards.
// rho = correlation between residuals and time

// Plot residuals against time
estat phtest, plot(drug)
estat phtest, plot(age)
```

**If PH is violated:**
- Stratify: `stcox x1, strata(x2)`
- Include time interaction: `stcox x1, tvc(x1) texp(_t)`
- Use parametric model with time-varying effects

### Graphical Assessment

```stata
// Log-log plots (should be parallel if PH holds)
stphplot, by(drug)

// Cox-predicted curves at a common age
stcox drug age
stcurve, survival at1(drug=0 age=50) at2(drug=1 age=50)
```

---

## Parametric Survival Models (streg)

A parametric model specifies how the hazard or survival time depends on time and covariates. With a Weibull model Stata can display hazard ratios or time ratios. An accelerated failure-time model scales the time to a given survival probability.

### Available Distributions

```stata
streg x1 x2, distribution(exponential)     // Constant hazard
streg x1 x2, distribution(weibull)         // Monotone hazard (increasing or decreasing)
streg x1 x2, distribution(gompertz)        // Exponentially changing hazard
streg x1 x2, distribution(lognormal)       // AFT model
streg x1 x2, distribution(loglogistic)     // AFT model
streg x1 x2, distribution(ggamma)          // Generalized gamma (nests exp, Weibull, lognormal)
```

### PH vs AFT Metric

```stata
// PH metric (hazard ratios)
streg drug age, distribution(weibull)
// A ratio below one means a lower fitted hazard.

// AFT metric (time ratios)
streg drug age, distribution(weibull) time tratio
// A ratio above one means a longer time to the same survival probability.

// Coefficients (log scale)
streg drug age, distribution(weibull) nohr
```

### Weibull Shape Parameter

```stata
streg drug age, distribution(weibull)
di "p (shape) = " exp(_b[/ln_p])
// p < 1: hazard decreases over time
// p = 1: constant hazard (reduces to exponential)
// p > 1: hazard increases over time
```

### Frailty (Random Effects)

```stata
streg drug age, distribution(weibull) frailty(gamma) shared(hospital_id)
```

### Model Comparison

```stata
streg drug age, distribution(exponential)
estimates store exp_model

streg drug age, distribution(weibull)
estimates store weib_model

streg drug age, distribution(lognormal)
estimates store lnorm_model

streg drug age, distribution(loglogistic)
estimates store llogistic_model

// AIC/BIC comparison (lower is better)
estimates stats exp_model weib_model lnorm_model llogistic_model

// Wald test: exponential nested in Weibull (test p=1)
streg drug age, distribution(weibull)
test [/]ln_p = 0
```

---

## Time-Varying Covariates

### Using stsplit

Splits each subject's record into multiple time intervals for time-varying analysis.

```stata
version 19
clear
set seed 731
set obs 800
generate byte drug = mod(_n, 2)
generate double age = runiform(25, 60)
generate double studytime = -ln(runiform()) * exp(3 + .5*drug)
generate byte died = studytime <= 36
replace studytime = 36 if !died
generate long patient = _n
isid patient
stset studytime, failure(died) id(patient)

// Split at specific times
stsplit period, at(0 6 12 18)

// Split into equal intervals
stsplit interval, every(3)

// Inspect split data: the number of records and the ranges of the intervals
count
summarize _t0 _t period

// Create time-varying covariate
gen age_current = age + _t0/12   // Age at interval start, in years
```

### Cox Model with Time-Varying Covariates

```stata
version 19
clear
set seed 731
set obs 800
generate byte drug = mod(_n, 2)
generate double age = runiform(25, 60)
generate double studytime = -ln(runiform()) * exp(3 + .5*drug)
generate byte died = studytime <= 36
replace studytime = 36 if !died
generate long patient = _n
isid patient
stset studytime, failure(died) id(patient)
preserve
stsplit, at(failures)
generate double drug_time = drug * _t
stcox drug drug_time age, nohr
local slope = _b[drug_time]
local slope_se = _se[drug_time]
restore

// Same slope of the log hazard ratio per month, without splitting
stcox drug age, tvc(drug) texp(_t) nohr
assert abs(_b[tvc:drug] - `slope') < 1e-6
assert abs(_se[tvc:drug] - `slope_se') < 1e-6
// A negative slope means the hazard ratio falls over time.
// A nonsignificant slope does not establish proportional hazards.
```

### Treatment Switching Example

```stata
stset failure_time, failure(died) id(patient_id)
stsplit switch, at(0) after(time=switch_time)
gen current_treatment = _t0 >= switch_time if !missing(_t0)
replace current_treatment = 0 if missing(switch_time)
stcox current_treatment age baseline_severity
```

---

## Competing Risks

When subjects can experience multiple event types (e.g., death from cancer vs. death from other causes).

The cumulative incidence function (CIF) gives the probability of a particular event by a given time in the presence of the other possible events. In these examples 1 is relapse, 2 is death before relapse and 0 is censoring. Treatment groups are coded 1 and 2.

### Fine-Gray Subdistribution Hazards (stcrreg)

```stata
// A subdistribution hazard ratio is not a ratio of event probabilities.
// Model for each cause
stset time_months, failure(failure_type==1)
stcrreg i.treatment age, compete(failure_type==2)
estimates store cause1

stset time_months, failure(failure_type==2)
stcrreg i.treatment age, compete(failure_type==1)
estimates store cause2

estimates table cause1 cause2, eform
```

### CIF Predictions After Fine-Gray

```stata
stset time_months, failure(failure_type==1) id(id)
stcrreg i.treatment age, compete(failure_type==2)
stcurve, cif at1(treatment=1 age=40) at2(treatment=2 age=40)
```

---

## Survival Predictions

### After Cox Model

```stata
stcox drug age

// Predicted curves at specific covariate values
stcurve, survival at1(drug=0 age=50) at2(drug=1 age=50)
stcurve, cumhaz at1(drug=0 age=50) at2(drug=1 age=50)
stcurve, hazard at1(drug=0 age=50) at2(drug=1 age=50)

// Relative hazard and linear predictor
predict xb, xb                  // Linear predictor
predict hr, hr                  // Relative hazard (exp(xb))

// Baseline estimates at the observed times
predict basehaz, basechazard     // Baseline cumulative hazard
predict basesurv, basesurv      // Baseline survival
```

The baseline survival estimate uses a product of conditional survival probabilities. Even in a model without covariates it can differ from the exponential of minus the estimated cumulative hazard.

### After Parametric Model

```stata
streg drug age, distribution(weibull) time

predict median_t, median time          // Median survival time
predict mean_t, mean time              // Mean survival time

```

For survival curves at chosen covariate values use `stcurve` as above.

## Model Diagnostics

```stata
stcox drug age
estat concordance                   // Harrell's C statistic
predict cs, csnell                  // Cox-Snell residuals
predict mg, mgale                   // Martingale residuals
predict dev, deviance               // Deviance residuals
predict sch*, scaledsch             // Scaled Schoenfeld residuals
predict dfb*, dfbeta                // DFbeta influence
predict lmax, lmax                  // LMAX influence measure
predict displacement, ldisplace      // Likelihood displacement
```
