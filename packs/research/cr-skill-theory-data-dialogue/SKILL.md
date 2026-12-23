---
name: cr-skill-theory-data-dialogue
description: "Theory-data dialogue for structural economics research. Covers distributional assumption tests, conditional moment checks, support analysis, reduced-form regressions before structural estimation, exclusion restriction validation, monotonicity tests, balance tests, and the documentation trail in c-research/specifications/. Loaded for Specification Analysis and Theory/Modeling tasks."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-theory-data-dialogue/SKILL.md"
---

# Theory-Data Dialogue

Reference skill for aligning structural model assumptions with the data.
The core principle: **before estimating structural parameters, verify that
the testable implications are consistent with the evidence.** A passing
check cannot establish an assumption. The researcher chooses assumptions,
checks and responses in the plan. Use the approved sample, weights and
variance throughout. Examples assume independent unweighted observations
unless stated. Record every attempt and seed. On failure, finish independent
work, mark the affected result unsupported, explain options and consequences
and ask in the final report. **A method change requires a newly approved plan.**

Store all specification checks in `c-research/specifications/` with
dated file names and the `status: draft | reviewed | final` frontmatter field.

---

## 1. Theory-Data Dialogue Pattern

**The dialogue loop** (run before structural estimation):

```
1. State assumption: "Errors ε_i ~ N(0, σ²)"
2. Derive testable implication: "Residuals should be approximately normal"
3. Test with data: "Q-Q plot and a preplanned test calibrated for fitted residuals"
4. Evaluate: "p = 0.003, below the planned level of 0.01"
5. Report: "Normal model unsupported. Student t allows heavier tails, skew-normal allows asymmetry."
6. Document: Write up in c-research/specifications/
```

Every maintained assumption that is testable must go through this loop.
Assumptions that are not directly testable must be justified economically.

**Specification file template** (`c-research/specifications/`):

```yaml
---
title: "Distributional Assumption Check — Normal Wage Errors"
model: "Normal wage equation"
assumption: "ε_i ~ N(0, σ²)"
date: YYYY-MM-DD
status: "draft"
outcome: "rejected | supported | inconclusive"
action-taken: "Affected result unsupported. Alternatives pending researcher decision."
code-file: "spec-checks/distributional-checks.R"
---
```

---

## 2. Distributional Tests

**When to use**: Before imposing parametric assumptions on error terms,
residuals, or unobservables.

```r
# R — normality tests on residuals
fit <- lm(y ~ x, data = df, na.action = na.fail)
residuals_fit <- residuals(fit)

# Shapiro-Wilk and Jarque-Bera as exploratory diagnostics on fitted residuals
if (length(residuals_fit) %in% 3:5000 && sd(residuals_fit) > 0) {
  shapiro.test(residuals_fit)
} else message("Shapiro-Wilk unavailable for this size or variation")

# Jarque-Bera (skewness + kurtosis)
library(moments)
jarque.test(residuals_fit)

# Q-Q plot (always include graphically)
qqnorm(residuals_fit); qqline(residuals_fit)

```

```stata
regress y x
predict resid if e(sample), residuals
qnorm resid                              // Q-Q plot
sktest resid                             // skewness-kurtosis test
```

**For planned exploratory alternatives** (a marginal fit to residuals cannot validate the conditional model):
```r
# Fit t-distribution to residuals
library(MASS)
fitdistr(residuals_fit, densfun = "t")  # estimate df parameter

# For positive, uncensored durations, fit the model to durations themselves.
# Censoring calls for a model that accounts for censoring indicators.
fitdistrplus::fitdist(duration, "exp")
```

Residuals inherit dependence and unequal leverage from the fitted model.
For a formal goodness-of-fit claim, calibrate the check under the fitted
design, for example by simulation and refitting under the null. A standard
Kolmogorov-Smirnov reference does not apply after estimating the comparison
distribution on the same observations. Report the sample, statistic,
calibration and what the failed check leaves unsupported.

---

## 3. Conditional Moment Checks

**When to use**: Verify that conditional expectations implied by the model
hold in the data (key for GMM validity and model specification).

```r
# OLS residuals are orthogonal to included columns by construction.
# Example under iid normal homoskedastic errors, same complete rows:
fit <- lm(y ~ x1 + x2, data = df, na.action = na.fail)
expanded <- update(fit, . ~ . + I(x1^2) + I(x2^2) + x1:x2)
anova(fit, expanded)  # test the added terms, not all of E[error | X] = 0
lmtest::resettest(fit, power = 2:3, type = "fitted")
```

```stata
* Added terms with errors that allow unequal variance, independent rows
regress y c.x1##c.x2 c.x1#c.x1 c.x2#c.x2, vce(robust)
testparm c.x1#c.x2 c.x1#c.x1 c.x2#c.x2
* estat ovtest assumes equal variance. estat imtest, white tests that
* assumption. Each can reject a correct conditional mean.
```

**Weighted conditional moments** (descriptive survey check):
```r
# df is the approved sample. Fit and group in the same row order.
# Here breaks are distinct, planned boundaries spanning x1.
stopifnot(all(is.finite(df$weight)), all(df$weight > 0),
          length(breaks) >= 2, all(diff(breaks) > 0))
fit_w <- lm(y ~ x1 + x2, data = df, weights = weight, na.action = na.fail)
group <- cut(df$x1, breaks, include.lowest = TRUE)
stopifnot(!anyNA(group), all(table(group) > 0))
collapse::fmean(residuals(fit_w), g = group, w = df$weight)
```

If the groups are population quantiles, verify the weighted boundaries
and tie rule. Report cell support. For inference account for fitting,
estimated boundaries and survey design. Weighted `lm` alone cannot do so.

## 4. Support Analysis

**When to use**: Before structural estimation, verify that the joint support
of the data is compatible with the model. Under complete separation in
binary logit, the likelihood can approach its supremum as coefficients
diverge. A finite fitted probability alone cannot rule this out.

```r
# Diagnose separation in binary logit. Bias reduction can hide it.
separation <- glm(y ~ x, data = df, family = binomial, na.action = na.fail,
                  method = detectseparation::detect_separation)
print(separation)
stopifnot(all(is.finite(coef(separation))))

# Check numeric regressors, missingness and joint rank on the analysis sample
X <- model.matrix(lm(y ~ x1 + x2, data = df, na.action = na.fail))
stopifnot(qr(X)$rank == ncol(X))
summary(X)
```

```stata
inspect y x1 x2
tabulate y, missing
```

**Identification at infinity flag**: If the structural model is identified
only as a covariate approaches the boundary of its support (e.g., Heckman
selection model), flag this explicitly:

```markdown
> **Identification at Infinity Risk**: Identification relies on selection approaching
> one as Z grows. Only X% of observations have Z above its mean plus 2σ.
> Finite-sample estimates may be fragile to this subpopulation.
> Discuss how a planned tail exclusion would change support and the target.
```

---

## 5. Reduced-Form Regressions

**When to use**: Before structural estimation, run flexible reduced-form
regressions to verify that the reduced-form relationships implied by the
structural model are present in the data.

**The reduced-form roadmap**:
1. What does the structural model predict about reduced-form relationships?
2. Test each implication with the approved reduced form and uncertainty calculation
3. If the reduced form contradicts the model, mark the results that rest on
   that prediction unsupported, look for the cause and finish independent work

```r
# Example with exclusion, linear first stage and constant linear effect
library(fixest)
df <- as.data.frame(df)
stopifnot(!anyNA(df[c("y", "x", "z", "controls", "fe")]))
fs <- feols(x ~ z + controls | fe, data = df, vcov = "hetero")
summary(fs)  # inspect direction, uncertainty and design-matched strength
rf <- feols(y ~ z + controls | fe, data = df, vcov = "hetero")
summary(rf)  # population slope = first-stage slope times effect under this model

# Separate descriptive conditional fit. Conditioning on endogenous x
# does not estimate the reduced form or test the exclusion restriction.
library(mgcv)
gam_fit <- gam(y ~ s(x) + s(z), data = df)
plot(gam_fit)  # visual check of functional form
```

**Anti-patterns**:
- Running structural estimation without first verifying reduced-form
  relationships ("black box" structural estimation)
- Reporting structural results as supported when the reduced form contradicts them

---

## 6. Exclusion Restriction Checks

**When to use**: Look for evidence that proposed instruments directly affect
the outcome through channels other than the endogenous variable.

**Falsification tests**:
```r
# Test 1: instrument should not predict outcome in subgroups where it
# cannot affect the endogenous variable
# Example: if Z is a supply-side shock, regress y on Z for consumers unaffected
# by the supply shift
feols(y ~ z + controls | fe, data = subset(df, unaffected_group == 1), vcov = "hetero")
# Should find near-zero coefficient

# Test 2: instrument should not predict pre-treatment outcome
feols(y_pre ~ z + controls | fe, data = df, vcov = "hetero")
# Should find near-zero coefficient

# Test 3: overidentification under independent homoskedastic errors
iv_fit <- feols(y ~ controls | fe | x ~ z1 + z2, data = df)
fitstat(iv_fit, ~sargan)  # Sargan J-test
```

**Documentation requirement**: Provide the economic argument for why each
instrument satisfies exclusion and exogeneity. Justify pre-existing
subgroups, timing and conditional comparisons. Report power. An exactly
identified model has no surplus restrictions to test. A rejection with
extra instruments need not isolate the faulty one. Use the dated path in Section 9.

---

## 7. Monotonicity Checks (IV)

**When to use**: With a binary instrument oriented toward greater take-up,
monotonicity is `D_i(1) >= D_i(0)` for **each unit**. Also justify independence,
exclusion and relevance for the complier interpretation. A reversed orientation
reverses the inequality. Aggregate rates cannot rule out defiers.

```r
# Descriptive implication for randomized binary z within prespecified groups
library(dplyr)
df <- as.data.frame(df)
stopifnot(!anyNA(df[c("z","treat","subgroup")]), all(df$z %in% 0:1),
          all(df$treat %in% 0:1), all(table(df$subgroup, factor(df$z, 0:1)) > 0))
df |>
  group_by(subgroup, z) |>
  summarise(n = n(), p_treat = mean(treat), .groups = "drop")
```

Assess contrary subgroup differences with design-based uncertainty and
allow for multiple comparisons. A sample reversal alone cannot prove defiers.
With an ordered instrument of more than two values, compare mean take-up at
each value in turn: monotonicity implies that it never falls.

---

## 8. Balance Tests

Check baseline covariates under the actual design. For matching or weighting,
compare before and after adjustment with the analysis weights. Covariate
balance cannot establish parallel trends. Under randomization chance imbalance
is possible. Nonrejection cannot establish balance.

```r
# Unadjusted comparison only. Check absolute differences against the plan.
library(tableone)
CreateTableOne(vars = covariates, strata = "treat", data = df,
               test = FALSE) |>
  print(smd = TRUE)
```

```r
# Joint check: draw the assignment again by the rule the study used. Here each
# unit was assigned alone with probability p_treat. With a fixed number treated,
# strata or clusters, put that draw in place of rbinom().
stopifnot(!anyNA(df[c("treat", "x1", "x2", "x3", "x4")]))
covariate_matrix <- model.matrix(~ x1 + x2 + x3 + x4, data = df)
joint_r2 <- function(assigned) {  # share of the assignment the covariates explain
  if (length(unique(assigned)) == 1) return(0)
  left <- lm.fit(covariate_matrix, assigned)$residuals
  1 - sum(left^2) / sum((assigned - mean(assigned))^2)
}
set.seed(seed)
draws <- replicate(2000, joint_r2(rbinom(nrow(df), 1, p_treat)))
p_value <- (1 + sum(draws >= joint_r2(df$treat) - 1e-12)) / (1 + length(draws))
```

```stata
* Unclustered example using ietoolkit
iebaltab x1 x2 x3 x4, grpvar(treat) vce(robust) savetex(balance-table.tex)
```

---

## 9. Documentation Trail

All specification checks must be traceable. Structure:

```
c-research/specifications/
  YYYY-MM-DD-[model-name]-distributional-checks.md
  YYYY-MM-DD-[model-name]-instrument-validity.md
  YYYY-MM-DD-[model-name]-reduced-form-regressions.md
  YYYY-MM-DD-[model-name]-support-analysis.md
  YYYY-MM-DD-[model-name]-balance-tests.md
```

Each file should have:
- Assumption stated precisely
- Test run (with code reference)
- Result (test statistic, p-value, sample size)
- Outcome: supported / rejected / inconclusive
- Action taken if rejected

---

## 10. Anti-Patterns

| Anti-Pattern | Why It's Wrong | Fix |
|-------------|----------------|-----|
| Ignoring distributional assumptions | Fit or inference may fail | Check relevant implications with appropriate calibration |
| Checking reduced form after structural estimation | Confirmation bias | Reduced form first, always |
| Documenting only passing tests | Selective reporting (P0) | Report all tests; note failures |
| "Instrument is valid by design" | Exogeneity needs justification | Provide falsification tests + economic argument |
| No support check before estimation | Extrapolation, perfect separation | Check with `inspect`, `summary`, overlap plot |
| Inferring monotonicity from averages | Opposite responses can cancel | Justify individual direction and examine subgroup evidence |
| Balance table in appendix only | Obscures potential imbalance | Always in main text or summary |
