---
name: cr-skill-identification-strategies
description: "Identification strategies for causal inference in economics research. Covers IV/2SLS, RDD, DiD, event studies, synthetic control, matching/IPW, and strategy selection guidance. Each strategy includes when it is applicable, required diagnostics (P0 if missing), R code patterns, and anti-patterns."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-identification-strategies/SKILL.md"
---

# Identification Strategies

Reference skill for causal identification in economics research. Used alongside
`cr-skill-research-integrity` (Error Class 3 = P0 detection triggers) — that
skill flags when required diagnostics are absent; this skill provides the full
diagnostic protocols.

The identification lens uses this guidance to audit the strategy named in the
plan or derivation. Diagnostics expose threats and do not establish assumptions.
Explain each option and its target. The researcher chooses the design, checks,
sample, weights and inference in the plan. Examples assume unweighted data
and independent units unless specified. Adapt to sampling, assignment and
dependence, including few or crossed clusters, before fitting. Record every
attempt and seed. If a check fails, keep the check, mark the affected result
unsupported and finish independent work. Give options and consequences in
the final report and ask there. A change needs a newly approved plan.

---

## 1. Instrumental Variables (IV / 2SLS)

**When applicable**: Endogenous regressor $X$ (Cov(X, ε) ≠ 0); one or more
excluded instruments $Z$ that are relevant, exogenous and affect $Y$ only through $X$ given the controls.

**Required diagnostics (P0 if applicable and missing)**:

| Diagnostic | Test | What to report |
|-----------|------|-------------|
| First-stage relevance | A strength diagnostic on the excluded instruments that fits the errors, such as the effective F of Montiel Olea and Pflueger for one endogenous regressor or the Kleibergen–Paap statistic for several | F < 10 is a warning only in simple single-endogenous-regressor settings, never a pass rule |
| Weak instrument test | Diagnostic and uncertainty procedure appropriate to the design | Match the statistic, critical values and inference to the number of endogenous regressors and the error design |
| Overidentification (if overidentified) | Design-appropriate Sargan or Hansen test | Report the statistic and p-value |
| Endogeneity test | Design-compatible test where justified | State its assumptions, including strength |

```r
# R — conventional diagnostics for independent homoskedastic errors
library(AER)
iv_fit <- ivreg(y ~ x + controls | z1 + z2 + controls, data = df)
summary(iv_fit, diagnostics = TRUE)  # includes Weak Instruments, Wu-Hausman, Sargan

# Separate fixed-effects example with many independent clusters
library(fixest)
iv_feols <- feols(y ~ controls | fe1 | x ~ z1 + z2, data = df, cluster = ~cluster_var)
summary(iv_feols, stage = 1, vcov = ~cluster_var)
# The "F-test (1st stage)" printed above ignores the clusters, although its
# heading says "Clustered". Report this joint test of the instruments instead:
wald(iv_feols$iv_first_stage$x, keep = "^(z1|z2)$", vcov = ~cluster_var)
# A conventional Sargan test does not become cluster-robust either.
```

```stata
* Conventional example for independent homoskedastic errors
ivregress 2sls y controls (x = z1 z2)
estat firststage
estat overid                      // only when overidentified
estat endogenous

* With clustered errors, fit again: the numbers above are not cluster-robust
ivregress 2sls y controls (x = z1 z2), vce(cluster cluster_var)
estat firststage
estat endogenous                  // estat overid is not available here
```

With weak instruments the usual normal interval can mislead. Discuss
design-valid alternatives such as inverting an Anderson–Rubin test, which
can give an unbounded set. An overidentification test cannot prove validity.

**LATE vs. ATE**: For a binary instrument and binary treatment under relevance, independence, exclusion and
monotonicity, IV identifies the local average treatment effect for compliers. Document the complier sub-population and discuss external
validity.

> **PPP vintage consistency**: When instruments or controls include income or
> welfare aggregates, ensure all series use the same documented PPP vintage.
> Unadjusted changes of price basis can distort comparisons.
> Document the vintage in the data section of the plan.

**Anti-patterns**:
- Using F-statistic on all first-stage regressors (should be F on excluded instruments only)
- Reporting IV without first-stage results
- Claiming exogeneity of instrument without economic argument
- Ignoring heterogeneous treatment effects (the complier average need not equal the population average)

**References**: Stock & Watson (2020); Andrews, Stock & Sun (2019);
Imbens & Angrist (1994) Econometrica

---

## 2. Regression Discontinuity Design (RDD)

**When applicable**: At a known cutoff $c$ of a score $R$, assignment
changes discontinuously. For continuity-based identification justify smooth
potential outcome means, no competing jump and no sorting that breaks
comparability. Record the treated side and the rule at equality. The examples
put $R=c$ on the right and use right minus left. When the treated side is at
or below the cutoff, as in a programme for the poor, that reverses the sign
of the effect: run them on `-r` with the cutoff `-c` instead, which also puts
ties on the treated side. Check actual assignment,
ties, rounding and distinct values on both sides inside each bandwidth.
For sparse or discrete support, a continuous density test and local limits
may be unjustified. Explain what support and assumptions allow instead.

**Required diagnostics (P0 if applicable and missing, with the sensitivity exception below)**:

| Diagnostic | Test | What to report |
|-----------|------|-------------|
| Sorting | Density continuity where applicable, otherwise a design-specific check | Report method, evidence and limits. A jump alone cannot establish manipulation |
| Predetermined covariates | Estimate local jumps | Report estimates with uncertainty, not just plots |
| Placebo cutoffs | Keep windows clear of the real cutoff | Examine apparent jumps and power |
| Bandwidth selection | Explain the approved selector and bias treatment, e.g. MSE-targeted `rdrobust` with robust bias-corrected intervals | Report both sides' bandwidths and counts. Alternatives, such as half and double, are sensitivity checks: missing ones are P1, not P0, when bias-corrected intervals are reported |
| Polynomial order | Compare supported orders, e.g. linear and quadratic | Report planned comparisons and limits |

```r
# R — rdrobust, sharp design: crossing the cutoff sets treatment
library(rdrobust)
rdd_fit <- rdrobust(y, r, c = cutoff)
summary(rdd_fit)             # estimates, bandwidth, SE

# Local polynomial density test (distinct from McCrary's estimator)
library(rddensity)
rdd_density <- rddensity(r, c = cutoff)
summary(rdd_density)

# Covariate balance
summary(rdrobust(x1, r, c = cutoff))
```

```stata
* Stata: keep the local in scope and use only the chosen design line
local cut 0                          // your cutoff value
rdrobust y r, c(`cut') all           // sharp design; use the robust bias-corrected row
rddensity r, c(`cut')                // manipulation test
rdrobust y r, c(`cut') fuzzy(d) all  // fuzzy design: d is the treatment received
```

**Fuzzy RDD**: Use the actual eligibility rule, e.g. $1\{R\ge c\}$.
Report the local jump in receipt and its uncertainty. Assess weak
identification as for IV. A small jump can make ordinary ratio intervals
unreliable even with bias correction. Under continuity, exclusion, a nonzero
first stage and monotonicity, dividing the outcome jump by the signed
treatment jump gives the local complier effect for binary receipt `d`.

```r
rdd_fuzzy <- rdrobust(y, r, c = cutoff, fuzzy = d)  # Stata: last line of the block above
```

**Anti-patterns**:
- Omitting the applicable sorting check (P0)
- Using global polynomial instead of local linear/polynomial (over-fitting bias)
- No bandwidth sensitivity analysis (P1 when bias-corrected intervals are reported)
- Treating a fuzzy design as sharp gives the jump in the outcome at the
  cutoff. To estimate the local treatment effect, divide that jump by the
  jump in treatment probability. A negative first stage reverses the sign of the ratio relative to the outcome jump.
- Not checking for bunching/heaping in running variable

**References**: Lee & Lemieux (2010) JEL; Calonico, Cattaneo & Titiunik (2014) Econometrica

---

## 3. Difference-in-Differences (DiD)

**When applicable**: Compare changes for treated and eligible comparison
groups. Justify parallel untreated trends, no anticipation and stable
composition. The panel examples assume a lasting treatment and no reversals.
Repeated cross-sections need comparable samples and a suitable estimator.

**Required diagnostics (P0 if applicable and missing)**:

| Diagnostic | Test | What to report |
|-----------|------|-------------|
| Pre-trends | Pre-treatment contrasts and joint check when estimable | Give uncertainty and power. One baseline alone cannot test trends |
| Parallel trends | Economic argument and sensitivity to deviations, e.g. Rambachan–Roth (R package `HonestDiD`) | State bounds and conclusions |
| Spillovers/SUTVA | Design discussion | Document interference risks |
| Staggered adoption | Check cohort-time comparisons and aggregation weights | Allow heterogeneous effects, e.g. Callaway–Sant'Anna or Sun–Abraham. Plain TWFE alone is insufficient |

For both examples start with the approved complete panel. Code never treated
as zero and use consecutive positive period numbers, including adoption
dates, on the same scale: monthly data as `year * 12 + month`. Verify
treatment histories against the source. Units treated before the panel starts
have no untreated period, so the plan says whether to leave them out. Units
first treated after it ends are untreated in every period observed: code
them zero if the plan rules out anticipation.
Restrict to eligible units only as approved. Check controls are untreated
and unaffected in each comparison. Later horizons can change cohort mix.

```r
library(did)
library(fixest)
stopifnot("period and first_treated must be numbered periods" =
  is.numeric(df$period) && is.numeric(df$first_treated))
df <- as.data.frame(df)
stopifnot(!anyNA(df[c("id","period","first_treated","y","controls")]),
          !anyDuplicated(df[c("id","period")]), all(df$period > 0),
          all(is.finite(df$period)), all(df$period == floor(df$period)),
          all(diff(sort(unique(df$period))) == 1),
          all(tapply(df$first_treated, df$id, function(g) length(unique(g)) == 1),
              na.rm = TRUE))
periods <- range(df$period)
df_sa <- subset(df, first_treated == 0 | first_treated >= periods[1])
stopifnot("Units treated before the panel starts: leave them out first if the plan says so" =
            nrow(df_sa) == nrow(df),
          "Units first treated in the first period have no untreated period" =
            all(df_sa$first_treated != periods[1]),
          "Units first treated after the last period: code them 0 if the plan agrees" =
            all(df_sa$first_treated <= periods[2]),
          all(df_sa$first_treated %in% c(0, df_sa$period)),
          all(table(factor(df_sa$id)) == length(unique(df_sa$period))),
          any(df_sa$first_treated == 0), any(df_sa$first_treated > 0))
# Example with not-yet-treated controls, no covariates and unit clustering.
# base_period = "universal" measures each lead from the last period before
# treatment, so a steady gap in trends shows as a slope. The default, "varying",
# shows the change from one period to the next, where the same gap looks flat.
set.seed(42)
cs_fit <- att_gt(yname = "y", tname = "period", idname = "id",
                  gname = "first_treated", data = df_sa,
                  control_group = "notyettreated", est_method = "reg",
                  base_period = "universal")
aggte(cs_fit, type = "dynamic")

# Separate Sun-Abraham example with never-treated controls and a covariate.
# sunab treats dates outside the observed periods as never treated.
df_sa$cohort <- ifelse(df_sa$first_treated == 0, periods[2] + 1, df_sa$first_treated)
feols(y ~ sunab(cohort, period) + controls | id + period,
      data = df_sa, cluster = ~id)
```

```stata
* Same period and cohort conventions, never treated coded zero
csdid y, ivar(id) time(period) gvar(first_treated) notyet rseed(42)  // for its bootstrap
estat event
csdid_plot
```

**Anti-patterns**:
- Relying on plain two-way fixed effects alone under staggered timing
  (P0). Already-treated comparisons can give some effects negative weights
- Reporting only the post-treatment average effect without event study
- Pre-trends test that only checks "significance" of individual pre-period
  coefficients (should also test joint significance)
- Ignoring anticipation effects in DiD

**References**: Callaway & Sant'Anna (2021) JoE; Sun & Abraham (2021) JoE;
Rambachan & Roth (2023) ReStud; Baker et al. (2022)

---

## 4. Event Studies

**When applicable**: Sharp change in policy or environment at a known date;
estimate dynamic treatment effects over time relative to event.

**Required diagnostics (P0 if applicable and missing)**:

| Diagnostic | Code Pattern |
|-----------|-------------|
| Define reference | Document an unaffected baseline and any anticipation window |
| Report all pre-event estimates | Full event-study plot with CIs |
| Test pre-event contrasts jointly | Use the design covariance and check rank |
| Cluster for assignment and dependence | Unit clustering only when the design supports it |

```r
# Common adoption date, never-treated controls and many independent units.
# df$treated is a time-invariant 0/1 group flag. Keep controls at every date.
library(fixest)
df$reltime <- df$period - event_time  # one scalar date for everyone
fit <- feols(y ~ i(reltime, treated, ref = -1) + controls | id + period,
             data = df, cluster = ~id)
iplot(fit)
# Here -1 is unaffected. Verify all expected leads survived estimation.
leads <- grep("^reltime::-[0-9]+:treated$", names(coef(fit)), value = TRUE)
stopifnot(length(leads) > 0, length(leads) == length(unique(df$reltime[df$reltime < -1])))
wald(fit, keep = "^reltime::-[0-9]+:treated$", vcov = ~id)
```

**Anti-patterns**:
- Binning event-time endpoints without transparency (affects pre-trend estimates)
- Using period 0 as base period (conflates effect onset with normalization)
- Not showing the full pre-period even when long

---

## 5. Synthetic Control

**When applicable**: Single (or few) treated units; long pre-treatment period;
can construct a weighted average of donor units to match pre-treatment outcomes.

**Required diagnostics (P0 if applicable and missing)**:

| Diagnostic | Test |
|-----------|------|
| Pre-treatment fit | Mean squared pre-treatment gap (MSPE). For placebos compare post/pre MSPE ratios only with informative nonzero denominators |
| In-space placebo | Run synthetic control for all donor units; show distribution of ratios |
| In-time placebo | Run synthetic control ending before actual treatment |
| Covariate predictors | Document which covariates enter the synthetic control matching |

```r
# R — Synth package
library(Synth)
# Treatment starts in 1991 and no donor is exposed in 1975–2000.
dp <- dataprep(
  foo = df, predictors = c("gdp", "trade", "invest"),
  dependent = "outcome", unit.variable = "id",
  time.variable = "year", treatment.identifier = 1,
  controls.identifier = 2:20,
  time.predictors.prior = 1975:1990,
  time.optimize.ssr = 1975:1990,
  time.plot = 1975:2000
)
synth_out <- synth(dp)
path.plot(synth.res = synth_out, dataprep.res = dp)

# In-space placebo: loop over all donor units
```

**Anti-patterns**:
- Poor pre-treatment fit (high MSPE) without comment
- Not running in-space placebos
- Adding donor units until fit is good (cherry-picking)

**References**: Abadie, Diamond & Hainmueller (2010) JASA;
Abadie (2021) JEL

---

## 6. Matching and Inverse Probability Weighting (IPW)

**When applicable**: Selection-on-observables assumption; rich set of covariates
measured before treatment, consistency and overlap for the chosen target.

**Required diagnostics (P0 if applicable and missing)**:

| Diagnostic | Test |
|-----------|------|
| Common support | Overlap plot (propensity score distributions by treatment status) |
| Covariate balance | Absolute standardized mean differences before and after adjustment, against the planned tolerance (0.1 is a common convention, not a rule) |
| Balance table | Report SMDs for all key covariates |
| Trimming rule | Document any trimming of extreme propensity scores |

```r
# R — MatchIt (requires MatchIt >= 4.0; v3 → v4 has breaking API changes)
library(MatchIt)
stopifnot("MatchIt >= 4.0.0 required (v3 -> v4 has breaking API changes)" =
  packageVersion("MatchIt") >= "4.0.0")
m_out <- matchit(treat ~ x1 + x2 + x3, data = df, method = "nearest",
                  distance = "glm", link = "logit", ratio = 1)
summary(m_out, standardize = TRUE)   # balance table
# balance_threshold is the positive tolerance from the plan
cobalt::love.plot(m_out, binary = "std", abs = TRUE, thresholds = c(m = balance_threshold))

# Matched-sample N validation
matched_n <- nrow(match.data(m_out))
message("Matched sample N: ", matched_n, " of ", nrow(df), " original observations")
# Check losses by group and the resulting target against the plan.

# Separate IPW example for the whole population (matching above targets treated units if retained)
library(WeightIt)
w_out <- weightit(treat ~ x1 + x2 + x3, data = df,
                   method = "glm", estimand = "ATE")
summary(w_out)
cobalt::bal.tab(w_out, un = TRUE, binary = "std")
```

```stata
* Matching for the treated
teffects psmatch (y) (treat x1 x2 x3), atet nn(1)
tebalance summarize                      // balance table
```

**Doubly robust option**: Under identification and regularity conditions,
AIPW can be consistent if either nuisance model is correct. Check overlap
and the effect of any propensity bounds on that argument. Example for
binary outcomes, with the bound chosen in the plan.
```r
# AIPW — combines outcome regression + IPW
library(AIPW)
library(SuperLearner)  # AIPW stops without it
set.seed(42)
aipw_fit <- AIPW$new(Y = df$y, A = df$treat,
                      W = df[, c("x1","x2","x3")],
                      Q.SL.library = c("SL.glm", "SL.mean"),
                      g.SL.library = c("SL.glm", "SL.mean"))
aipw_fit$stratified_fit()
aipw_fit$summary(g.bound = planned_bound)
```

**Anti-patterns**:
- Matching without checking common support (extrapolation beyond support)
- Reporting only pre-matching balance
- Comparing match ratios without checking balance and retained target units
- Ignoring extreme weights. Trimming can change the population

---

## 7. Strategy Selection Guide

| Setting | Candidate | Key Assumption |
|---------|---------------------|----------------|
| Known threshold, running variable | RDD | Continuity and a jump in assignment |
| Natural experiment, valid instrument | IV/2SLS | Relevance, exclusion and exogeneity |
| Panel data, staggered treatment | Callaway-Sant'Anna DiD | Parallel trends |
| Single treated unit, long panel | Synthetic Control | Credible untreated path from unaffected donors |
| Rich covariates, no panel | Matching/IPW/AIPW | Unconfoundedness and overlap |
| Time series event | Event study | Credible comparison path and no anticipation |
| Structural model, theory | Structural estimation | Identifying restrictions and valid moments or likelihood |

**Questions for instrument validity**:
1. What mechanism links Z to X after conditioning on controls?
   - Without an argument, validity remains unsupported.
2. What supports exclusion and orthogonality to the error given controls?
   - Without an argument, validity remains unsupported.
3. Does design-appropriate evidence support useful first-stage strength?
   - If weak, explain how robust inference or a new design would change the claim.
