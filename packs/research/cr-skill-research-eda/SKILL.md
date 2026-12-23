---
name: cr-skill-research-eda
description: "Research-framed exploratory data analysis for economics research. Covers targeted distributional checks, conditional moment plots, descriptive statistics in R using collapse (fmean/fsd/fmedian with w argument), missingness patterns, outlier analysis, sample restriction documentation, subgroup analysis, and EDA anti-patterns. Loaded for EDA and Specification Analysis tasks."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-research-eda/SKILL.md"
---

# Research-Framed EDA

Reference skill for exploratory data analysis in economics research. EDA is
not a free-form exercise — each check should be motivated by a hypothesis,
model assumption, or identification concern. Document what you looked for,
what you found, and what it implies for modeling.

Before looking at data, including column names or rows in logs and notebooks,
check the recorded rule or decision for this file and coding agent. If absent,
leave it closed and use the guide's data stop. Verifiers never open data files.
At intent check whether the sources cover the target population and period.
At plan explain how sample, weights, missing data, thresholds and diagnostics
change the answer. Use only the researcher's choices. If a check fails, follow
the research workflow's failed-check rule. Examples illustrate possible plans.

## 1. Research-Framed EDA Philosophy

**Principle**: Each table or plot should answer a question about coverage,
description, a model or identification. A pattern alone cannot establish cause.

Before running any EDA, write down:
1. What hypothesis, coverage issue or descriptive question is at stake?
2. Which patterns would be consistent with the assumptions?
3. Which patterns would be inconsistent?
4. Which responses does the plan allow?

Store EDA outputs in `c-research/eda/YYYY-MM-DD-[topic].md` with
the question-result-action structure above.

**EDA roadmap** for a typical structural model:
1. Sample restrictions and missingness (Sections 7 and 5)
2. Distributional checks of key variables (Section 2)
3. Conditional moment plots for key relationships (Section 3)
4. Weighted descriptive statistics (Section 4)
5. Outlier analysis (Section 6)
6. Subgroup analysis for heterogeneity (Section 8)

---

## 2. Targeted Distributional Checks

Here `df` is a data.table. The example plan uses positive sampling weights
and observed values per display. Count exclusions first. Missing or invalid
weights stop this example. Use the agreed bins and density bandwidth.
A model for conditional errors need not imply normal marginal wages.

```r
library(data.table)
library(collapse)
library(ggplot2)

check_weights <- function(w, n) {
  stopifnot(n > 0, is.numeric(w), length(w) == n, all(is.finite(w)),
            all(w > 0), is.finite(sum(w)))
}
check_weights(df$weight, nrow(df))
message(sum(is.na(df$log_wage)), " missing wages")
wages <- df[!is.na(log_wage)]
stopifnot(nrow(wages) > 1, all(is.finite(wages$log_wage)))
ggplot(wages, aes(x = log_wage, weight = weight)) +
  geom_histogram(aes(y = after_stat(density)), bins = wage_bins, alpha = 0.7) +
  geom_density(bw = wage_bw, linewidth = 1) +
  labs(title = "Weighted distribution of log wages")

fquantile(wages$log_wage, probs = c(0.25, 0.50, 0.75), w = wages$weight)
```

**For discrete variables**:
```r
tabulate_var <- function(x, w) {
  check_weights(w, length(x))
  keep <- !is.na(x)
  message(sum(!keep), " missing categories")
  stopifnot(any(keep))
  totals <- tapply(w[keep], x[keep], sum, default = 0)
  totals / sum(w[keep])
}
props <- tabulate_var(df$region, df$weight)
```

**Anti-patterns**:
- Omitting the plan's weights from a population plot
- Summary statistics without noting N and the weight variable used

---

## 3. Conditional Moment Plots

**When to use**: Explore the shape of the conditional mean. Here the plan
compares two weighted curves without controls. The plots show no survey
confidence bands. An adjusted curve would answer a different question.

```r
message(sum(is.na(wages$education)), " more rows missing education")
plot_df <- wages[!is.na(education)]
stopifnot(nrow(plot_df) > 0, all(is.finite(plot_df$education)))
ggplot(plot_df, aes(x = education, y = log_wage, weight = weight)) +
  geom_smooth(method = "loess", formula = y ~ x, span = planned_span, se = FALSE) +
  geom_smooth(method = "lm", formula = y ~ x, se = FALSE, linetype = "dashed") +
  labs(title = "Mean log wage by education",
       subtitle = "Weighted smooth and weighted linear fit (dashed)")
```

**Interpretation**: Even with a linear population mean, sampling noise can
separate the curves. Check support and uncertainty before drawing conclusions.
Splines can allow the slope to vary. A log transform changes the scale.

---

## 4. Weighted Descriptive Statistics

**When to use**: Survey or administrative data with sampling weights.
Check the target and the researcher's weighting rule. A sample summary and
a population estimate can differ. Report the row count and sum of weights
separately for every cell. Neither measures the precision of a complex survey.

```r
# Observed wages as in Section 2. Use these quantile conventions only if planned.
wages[, .(N = .N, WeightSum = sum(weight),
          Mean = fmean(log_wage, w = weight),
          Median = fmedian(log_wage, w = weight),
          P90 = fnth(log_wage, n = 0.9, w = weight))]
# Example descriptive spread with denominator sum(w), invariant to rescaling
mu <- fmean(wages$log_wage, w = wages$weight)
sqrt(fmean((wages$log_wage - mu)^2, w = wages$weight))

# Mean by region and gender. This plan requires complete group labels.
stopifnot(!anyNA(wages$region), !anyNA(wages$gender))
wages[, .(N = .N, WeightSum = sum(weight), Mean = fmean(log_wage, w = weight)),
      by = .(region, gender)]
```

`collapse::fsd` treats weights as frequencies. Its sample denominator
`sum(w) - 1` can vanish with normalized weights. Check the agreed definition
of spread. With missing observations set the sample explicitly, since the
session's `na.rm` setting can change results.

> **Design-based SEs**: A weighted mean alone leaves uncertainty unspecified.
> For example, with the approved stratified design, complete inputs and unique
> primary sampling unit identifiers across strata, use the full survey design.
> For a domain, subset the design after declaring it.
> ```r
> library(survey)
> design <- svydesign(ids = ~psu, strata = ~strata, weights = ~weight, data = df)
> svymean(~log_wage, design)
> ```

**Stata**:
```stata
svyset psu [pw=weight], strata(strata) vce(linearized)
svy: mean log_wage
svy: mean log_wage, over(region)
svy: tabulate region gender, pearson
```

---

## 5. Missingness Patterns

**When to use**: Before any analysis, understand the missing data structure.
Missing at random (MAR) vs. missing not at random (MNAR) has major
implications for identification.

```r
# Unweighted sample audit, including missing weights
stopifnot(nrow(df) > 0)
miss_summary <- sapply(df, function(x) {
  c(n_miss = sum(is.na(x)), pct_miss = 100 * mean(is.na(x)))
})
t(miss_summary)

# Sample association only. Here the agreed predictors are fully observed.
miss_model <- lm(is.na(log_wage) ~ education + age + female + factor(region),
                 data = df, na.action = na.fail)
coef(miss_model)
```

An association with observed predictors is compatible with MAR. This check
cannot tell whether nonresponse also depends on the unseen wage (MNAR).
A null result cannot establish random missingness. For each relevant variable
document missing codes, structural skips, possible reasons, assumptions and
the approved response. Complete cases can change the population represented.
Imputation depends on the model for missing values. Report planned sensitivity
checks, including for small but concentrated gaps.

---

## 6. Outlier Analysis

**When to use**: Identify influential observations that may distort estimation.
Do not drop outliers silently — document each decision.

```r
# Sample influence only, for a planned unweighted OLS fit
# Use na.action = na.exclude so residuals align with original rows
# (including rows with NA in response that were excluded from fitting)
fit <- lm(log_wage ~ education + age + female, data = df,
          na.action = na.exclude)
plot(fit, which = c(4, 5))  # Cook's distance + leverage-residual plot

# Standardized residuals (flag > 3 or < -3)
# na.exclude pads residuals for dropped rows, keeping row alignment with df
df[, std_resid := rstandard(fit)]
message(nrow(df[!is.na(std_resid) & abs(std_resid) > 3]),
        " observations with |std_resid| > 3")

# Example plan for poverty gaps: nonnegative welfare and a positive line.
# Zero welfare gives a normalized gap of 1. Negative welfare can exceed it.
# Measures that take logs (Watts, mean log deviation) need positive welfare:
# R returns infinity at zero and Stata drops the row. Agree on zeros at plan.
# For a conventional relative Gini also check for a positive weighted mean.
stopifnot("welfare" %in% names(df), all(is.finite(df$welfare)),
          all(df$welfare >= 0), length(poverty_line) == 1,
          is.finite(poverty_line), poverty_line > 0)

# Weighted boxplot of key variables
# Base boxplot ignores weights; compute weighted quartiles explicitly
# Use the same rows, with both wage and weight, for every statistic below
check_weights(df$weight, nrow(df))
keep <- !is.na(df$log_wage)
message(sum(!keep), " missing wages left out of the boxplot")
x <- df$log_wage[keep]
stopifnot(length(x) > 1, all(is.finite(x)))
wq <- fquantile(x, probs = c(0.25, 0.50, 0.75), w = df$weight[keep])
iqr_w <- wq[3] - wq[1]
lower_fence <- wq[1] - 1.5 * iqr_w
upper_fence <- wq[3] + 1.5 * iqr_w
is_out <- x < lower_fence | x > upper_fence
message(sum(is_out), " weighted-boxplot outliers")
stopifnot(any(!is_out))
# Draw the box from the weighted statistics; boxplot() would compute unweighted ones
# Interpolation can put a quartile beyond the last non-outlying observation.
# End the whisker at the box edge on that side.
whiskers <- range(c(wq, x[!is_out]))
bxp(list(stats = matrix(c(whiskers[1], wq, whiskers[2])), n = length(x),
         out = x[is_out], group = rep(1, sum(is_out)), names = ""),
    main = "Log Wage — Outliers")

# Report each decision. Dropping or capping changes the distribution.
# Compare with the full sample if this sensitivity check was planned.
```

**For panel data**:
```r
# Counts for review against the study rules, not proof of miscoding
stopifnot(min_wage_threshold > 0, is.finite(minimum_employment_age))
df[!is.na(log_wage) & log_wage < log(min_wage_threshold), .N]
df[!is.na(age) & age < minimum_employment_age & employed == 1, .N]
```

> **PPP vintage consistency**: When welfare or income variables involve cross-country
> comparisons, ensure all series use the same PPP vintage (<ppp_year>). Mixing
> vintages invalidates poverty headcounts and international comparisons. Document
> the vintage in the data section of the plan.

---

## 7. Sample Restriction Documentation

**When to use**: Before any estimation, document every sample restriction.
Each restriction should have an economic or data-quality justification.

```markdown
## Sample Restrictions — Wage Analysis (made-up counts)

| Step | Restriction | N Dropped | N Remaining | Justification |
|------|------------|-----------|-------------|---------------|
| 1 | Full PUMS sample | — | 2,845,231 | — |
| 2 | Age 25–55 | 1,102,445 | 1,742,786 | Prime-age workers; avoid schooling/retirement |
| 3 | Employed, not self-employed | 487,221 | 1,255,565 | Wage equation for wage workers only |
| 4 | Non-missing wage, education, age | 44,321 | 1,211,244 | Planned complete cases. Report selection risk |
| 5 | Wage > min wage | 12,885 | 1,198,359 | Study targets workers above the threshold |
| **Final** | — | — | **1,198,359** | |
```

Keep the code for each sample restriction with the project analysis scripts.
This is a project convention for preprocessing code, not a license to store
raw or derived datasets in `c-research/`; research outputs remain under their
artifact-type directory and data inputs remain outside that workspace.
Never apply restrictions silently in the middle of analysis code.

```r
# Guard: verify no restriction produces an empty dataset
stopifnot("Sample restriction produced empty dataset" = nrow(df) > 0)
```

---

## 8. Subgroup Analysis

**When to use**: Investigate heterogeneity in key relationships across
theoretically-motivated subgroups.

```r
library(collapse)

# Descriptive wage associations, with complete group labels and covariates
stopifnot(!anyNA(wages$educ_group), !anyNA(wages$female),
          !anyNA(wages$education), !anyNA(wages$age))
wages[, .(N = .N, WeightSum = sum(weight), Mean = fmean(log_wage, w = weight)),
      by = .(educ_group, female)]

# Separate slopes allow the age coefficient to differ too.
wages[, {
  fit <- lm(log_wage ~ education + age, data = .SD, weights = weight,
            na.action = na.fail, singular.ok = FALSE)
  .(slope = unname(coef(fit)["education"]))
}, by = female]

# To say that the slopes differ, test the difference, with the plan's weights
# and errors. Read the row education:female (female is 0 or 1).
fixest::feols(log_wage ~ (education + age) * female, data = wages,
              weights = ~weight, vcov = ~cluster_id)
```

```stata
regress log_wage (c.education c.age)##i.female [pweight=weight], vce(cluster cluster_id)
* The difference is the row 1.female#c.education
```

**Documentation**: State the hypothesis motivating each subgroup analysis.
Distinguish confirmatory subgroups (pre-specified) from exploratory ones
(discovered in EDA). Report the search and the plan's treatment of multiple
comparisons. Comparing significance across groups does not test a difference.

---

## 9. Anti-Patterns

| Anti-Pattern | Why It's Wrong | Fix |
|-------------|----------------|-----|
| Unweighted statistics for a survey population estimate | May misrepresent the target population | Use the weights for that population, for example `fmean(x, w = weight)` |
| EDA without research question | Fishing expedition | State question before each plot |
| Dropping outliers without documentation | Silent data manipulation | Document + sensitivity check |
| Inferring MAR from a missingness regression | Unseen outcomes remain unknown | Explain assumptions and sensitivity |
| Looking only at marginal distributions | Can miss joint structure | Check relevant conditional patterns |
| Hidden sample restrictions | Others cannot recover the sample | Record each filter and count |
| Exploratory subgroups presented as confirmatory | False discovery risk | Label the search and its limits |
| Summary statistics without N | Reader cannot assess coverage | Report row counts and weight sums |
