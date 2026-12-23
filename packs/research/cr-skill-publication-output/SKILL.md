---
name: cr-skill-publication-output
description: "Publication-quality output for economics research. Covers R packages modelsummary/fixest::etable for regression tables, kableExtra for LaTeX tables, ggplot2+wbplot for paper figures, font/size conventions for journal submission, figure-caption discipline (self-contained), and table-note discipline (variable definitions in notes)."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-publication-output/SKILL.md"
---

# Publication Output for Economics Research

Reference skill for producing publication-quality tables, figures, and output
files for economics papers. Load for Tables/Figures task types and when
reviewing output code. Follow the research workflow's data rule. Use only
the researcher's approved sample, weights, methods, uncertainty and cutoffs.
Reconcile every displayed number with the checked run. Examples illustrate
separate plans. Supply verified source and sample notes before publication.
Run from the project root with the authorized output folders in Section 7.

---

## 1. Regression Tables

### `modelsummary` — Preferred for Multi-Model Tables

Here the approved fits are unweighted on prepared complete inputs. Verify
within-worker variation in education, retained samples and effective clusters.
If weights are required use the approved weighted fits. Supply `star_key`,
the researcher's named vector of p-value cutoffs (`*`, `**`, `***`), or
`FALSE` for none.

```r
library(modelsummary)
library(fixest)
library(ivreg)

# Basic multi-model table
models <- list(
  "OLS"    = lm(log_wage ~ education + experience, data = df),
  "IV"     = ivreg(log_wage ~ education | proximity, data = df),
  "FE"     = feols(log_wage ~ education | worker_id, data = df)
)

modelsummary(
  models,
  stars    = star_key,
  gof_map  = c("nobs", "r.squared", "adj.r.squared"),
  coef_map = c("education" = "Years of education",
               "experience" = "Work experience (years)"),
  vcov     = list("HC1", "HC1", ~worker_id),  # one per model; the default is not robust
  notes    = "Standard errors in parentheses. OLS and IV: heteroskedasticity-robust
              (HC1). FE: clustered by worker.",
  output   = "c-research/manuscripts/tables/table-2-wage-regressions.tex"
)
```

**Key options**:
- `coef_map` — rename and reorder coefficients (only listed coefficients appear)
- `gof_map` — control which goodness-of-fit statistics appear
- `stars` — check each symbol against the approved unrounded p-value and
  printed key. An exporter can recompute tests with other degrees of freedom.
  With `vcov = ~cluster`, `modelsummary` tests an `lm` with n minus k degrees of
  freedom and a `feols` with clusters minus 1, so few clusters give an `lm` too
  many stars. Fit each clustered linear regression with `feols`, which gives the
  same coefficients. Never change the model for the table: a logit stays a logit
- `fmt` — control decimal places: `fmt = "%.3f"` for three decimals
- `vcov` — set the standard errors of each model, one entry per model, such as
  `vcov = list("HC1", ~cluster_var)`, and say the same in `notes`. Without it each
  model keeps its own default, which for `lm` and `ivreg` is not robust

### `fixest::etable` — Preferred for `feols` Output

```r
library(fixest)

m1 <- feols(log_wage ~ education | worker_id, vcov = ~worker_id, data = df)
m2 <- feols(log_wage ~ education + experience | worker_id + year,
            vcov = ~worker_id, data = df)
m3 <- feols(log_wage ~ education + experience | worker_id + year,
            vcov = ~industry, data = df)

etable(
  m1, m2, m3,
  tex      = TRUE,
  file     = "c-research/manuscripts/tables/table-3-fe-regressions.tex",
  digits   = 3,
  signif.code = if (isFALSE(star_key)) NA else sort(star_key),
  headers  = c("Worker FE", "+ Experience and year FE", "Industry clustering"),
  notes    = "Log hourly wage. All columns include worker fixed effects.
              Columns 2 and 3 include year fixed effects. Standard errors
              in parentheses cluster by worker in 1 and 2, by industry in 3."
)
```

**Checks for `etable`**:
- Check which fit statistics are displayed and request others explicitly
- Keep the fitted variance settings. A table-wide override can change them
- `keep` / `drop` arguments filter coefficients without renaming
- Check `m2$collin.var` before a header promises a control. Experience that rises
  by one each year is collinear with worker and year effects, and `feols` drops it

### `stargazer` — Legacy Only

Use only when maintaining existing code. For new tables, prefer `modelsummary`
or `etable`.

### Standards for All Regression Tables

- State what is in parentheses. If reporting standard errors, give the method
- Include significance stars only if agreed. Check the test and key for each column
- Always report N (number of observations)
- Report any clustering level and small-sample adjustment by column
- Column headers should label what varies (estimator, specification, sample)
- Do not omit control variables without explaining why

---

## 2. LaTeX Tables — `kableExtra`

### Descriptive Statistics Table

Here the approved target uses positive sampling weights and observed values
per variable. The SD describes the distribution with denominator sum of weights.
A frequency-weighted sample SD answers a different question. For an agreed
unweighted description use unit weights and the agreed SD denominator.
Use a common sample first if the plan requires one.

```r
describe <- function(x, w) {
  stopifnot(is.numeric(x), is.numeric(w), length(w) == length(x),
            all(is.finite(w)), all(w > 0), is.finite(sum(w)))
  keep <- !is.na(x)
  stopifnot(any(keep), all(is.finite(x[keep])))
  x <- x[keep]
  w <- w[keep]
  mu <- weighted.mean(x, w)
  data.frame(Mean = mu, SD = sqrt(weighted.mean((x - mu)^2, w)),
             Min = min(x), Max = max(x), N = length(x),
             Missing = sum(!keep), WeightSum = sum(w))
}
vars <- c("log_wage", "education", "experience", "age")
desc_stats <- do.call(rbind, lapply(vars, function(v) {
  data.frame(Variable = v, describe(df[[v]], df[["weight"]]))
}))
desc_note <- paste("Employed workers aged 25–60. Natural log hourly wage.",
                   "Education, experience and age in years. Sampling weight",
                   "applied to observed values per variable. N counts rows.",
                   "SD uses the sum of included weights as denominator.")
```

```r
library(kableExtra)
kbl(desc_stats, format = "latex", booktabs = TRUE, digits = 2,
    caption = "Descriptive Statistics", label = "desc-stats") |>
  kable_styling(latex_options = "hold_position") |>
  add_footnote(desc_note, notation = "none") |>
  save_kable("c-research/manuscripts/tables/table-1-descriptives.tex")
```

### Balance Table

Supply the checked eight-row `balance_df` in the order below and a
`balance_note` naming the actual contrast, sample, weights, SE method
and test. This example shows p-values without stars.

```r
kbl(
  balance_df,
  format   = "latex",
  booktabs = TRUE,
  digits   = 3,
  col.names = c("Variable", "Control Mean", "Treated Mean",
                "Difference", "SE", "p-value"),
  caption  = "Balance Table: Baseline Characteristics",
  label    = "balance"  # kableExtra adds the prefix tab:
) |>
  kable_styling() |>
  pack_rows("Demographics", 1, 4) |>
  pack_rows("Labor market", 5, 8) |>
  add_footnote(balance_note, notation = "none") |>
  save_kable("c-research/manuscripts/tables/appendix-balance-table.tex")
```

### `gt` — HTML-First Output

Use `gt` when the primary output is HTML (slides, web reports). For journal
submission, prefer `kableExtra` (LaTeX-native).

```r
library(gt)

desc_stats |>
  gt() |>
  tab_header(title = "Descriptive Statistics") |>
  fmt_number(columns = c(Mean, SD), decimals = 2) |>
  tab_source_note(desc_note)
```

---

## 3. Figures — ggplot2 + wbplot

### World Bank Style (wbplot)

For papers and reports destined for World Bank publication:

```r
library(ggplot2)
library(wbplot)

# One checked percentage per region and year. Supply verified labels, such as
poverty_axis <- paste0("Poverty rate (%, ", line_label, " a day, ", ppp_year, " PPP)")
poverty_caption <- paste0("Source: ", source_label, ". Sample: ", sample_label, ".")
p <- ggplot(df, aes(x = year, y = poverty_rate, color = region, linetype = region)) +
  geom_line(linewidth = 0.8) +
  geom_point(size = 2, shape = 16) +  # the theme's own shape is always filled in blue
  scale_color_wb_d() +
  scale_linetype_discrete(labels = toupper) +  # as the line above, so the legends merge
  theme_wb(chartType = "line", addYAxisTitle = TRUE) +  # it hides the unit otherwise
  labs(
    title   = "Poverty Rate Trends by Region",
    x       = "Year",
    y       = poverty_axis,
    color   = NULL, linetype = NULL,
    caption = poverty_caption
  )

ggsave("c-research/manuscripts/figures/figure-1-poverty-trends.pdf",
       plot = p, width = 6.5, height = 4, units = "in")
ggsave("c-research/manuscripts/figures/figure-1-poverty-trends.png",
       plot = p, width = 6.5, height = 4, units = "in", dpi = 300)
```

### Common Plot Types

**Event study / Coefficient plot**:
```r
library(ggplot2)

# Columns: term, position, estimate, conf.low, conf.high. Without the next line
# text terms plot in alphabetical order, so period 10 comes before period 2.
coef_df$term <- factor(coef_df$term, unique(coef_df$term[order(coef_df$position)]))
interval_label <- paste0("Estimate (", 100 * conf_level, "% confidence interval)")
coef_df |>
  ggplot(aes(x = term, y = estimate, ymin = conf.low, ymax = conf.high)) +
  geom_hline(yintercept = 0, linetype = "dashed", color = "grey50") +
  geom_errorbar(width = 0.2, color = "grey30") +  # theme_wb() would draw it in white
  geom_point(size = 2.5) +
  coord_flip() +  # leave out for an event study, where time runs left to right
  theme_wb() +  # "scatter" needs numbers on both axes and undoes coord_flip()
  labs(x = NULL, y = interval_label)
```

**Distribution overlay**:
```r
# Approved positive sampling weights, complete cases and fixed bandwidth
ggplot(df, aes(x = log_wage, fill = group, linetype = group, weight = weight)) +
  geom_density(alpha = 0.4, bw = wage_bw, color = "grey30") +
  scale_fill_wb_d() +
  scale_linetype_discrete(labels = toupper) +
  theme_wb(chartType = "scatter") +  # "line" hides the title of the x axis
  labs(x = "Log hourly wage", y = "Weighted density", fill = NULL, linetype = NULL)
```

**Binned scatter (non-parametric relationship)**:
```r
# bin_results holds one row per bin: education, mean_log_wage, lower, upper.
# Compute them with the plan's bins, controls, weights and errors, for example
# with binsreg::binsreg(), which returns the points and intervals it draws.
ggplot(bin_results, aes(x = education, y = mean_log_wage)) +
  geom_errorbar(aes(ymin = lower, ymax = upper), width = 0.2) +
  geom_point() +
  labs(x = "Years of education", y = interval_label)
```

---

## 4. Font and Size Conventions

### Journal Submission Standards

| Element | Size | Format |
|---------|------|--------|
| Figure body text | 10–11pt | Match surrounding text |
| Axis labels | 9–10pt | Sans-serif acceptable |
| Legend text | 8–10pt | Same font as axis labels |
| Title (if included) | 11–12pt | Bold discouraged |

### Output Formats

- **Primary**: PDF (vector) when accepted by the venue
- **Secondary**: PNG at 300 DPI — for slide decks and working papers
- **Never**: JPEG for plots with text or thin lines

### Color Considerations

- Verify every figure is legible in **grayscale** (many journals print in black and white)
- Test the chosen palette at the final print size
- Never rely on color alone to distinguish categories — add shape or linetype

### `ggsave()` Standard Dimensions

| Format | Width | Height | Note |
|--------|-------|--------|------|
| Full-width figure | 6.5 in | 4.5 in | Spans two columns |
| Half-page / narrow | 3.25 in | 3.0 in | One column |
| Presentation slide | 8 in | 4.5 in | 16:9 ratio |

Always specify `units = "in"` explicitly. Never rely on `ggsave()` defaults.

---

## 5. Figure-Caption Discipline

> **Figure caption checks in the academic writing lens**
> - Caption missing the data source → flag
> - Caption not self-contained (requires body text to understand) → flag
> - Caption missing required elements (what is plotted, sample, key takeaway) → flag
> - `ggsave()` called without explicit `width`, `height`, `units` → flag

### Self-Contained Captions

Every caption must stand alone — a reader who sees only the figure + caption
must understand it without reading the body text.

**Required elements**:
1. What is plotted (dependent variable, X axis, unit)
2. Sample (population, period, restrictions)
3. Key takeaway, source, weights and uncertainty where relevant

**Template**:
> "Figure N. [Descriptive title]. [What is plotted, with units]. [Sample and
> period]. [One sentence stating the key takeaway]. [Data source.]"

**Illustrative example (invented numbers and finding)**:
> "Figure 1. Poverty trends by region, 2000–2020. Each line plots the annual
> headcount poverty rate (%) using <poverty_line> in <ppp_year> PPP dollars per person per day.
> Sample: 45 countries with comparable welfare surveys in every year.
> All regions show declining poverty, with Sub-Saharan Africa converging toward
> East Asian levels after 2010. Source: [verified source and version]."

### Anti-Patterns

| Anti-pattern | Fix |
|-------------|-----|
| "Poverty rates by region." | Add sample, period, and key takeaway |
| "See text for details." | All relevant details belong in the caption |
| Caption longer than the figure is tall | Trim to essential information |
| Referring to colors without showing a legend | Add a legend or identify in caption |

---

## 6. Table-Note Discipline

> **Table note checks in the academic writing lens**
> - Standard errors without their method → flag
> - Stars without a matching significance key → flag
> - Variable not defined in notes → flag
> - Sample definition absent from notes → flag
> - Fixed effects not disclosed in notes (if applicable) → flag

### Required Table Notes

Every regression table must include notes that define:
1. **Variables**: full name and unit for every variable in the table
2. **Sample**: how observations were selected
3. **SE type**: "Robust standard errors in parentheses" / "Standard errors
   clustered by [unit] in parentheses"
4. **Significance levels** if shown, with the actual cutoffs and inequalities
5. **Fixed effects** (if any): "All specifications include worker × year FE"

### Formatting Notes in LaTeX

Use `notes` in `modelsummary` and `add_footnote` in `kableExtra`.
Keep the original model and variance arguments when adding notes.

```r
# Add these arguments to the modelsummary call above
# notes = checked_notes, stars = star_key

# For a kableExtra table already built from checked results
checked_table |> add_footnote(checked_notes, notation = "none")
```

### Short Descriptive Statistics Tables

For descriptive statistics tables, notes should state:
- Sample definition
- Source of data
- Any transformations applied (e.g., "log-transformed")
- Whether sample weights were used

---

## 7. Output File Management

### Directory Convention

Use the authorized study paths. These examples start at the project root.
Create the needed subfolders there before exporting. Set the folder once, as
`out <- "c-research/manuscripts"`, and build each path from it with `file.path()`.
In a replication archive the same line reads `out <- "output"`.

```
c-research/manuscripts/
├── tables/
│   ├── table-1-descriptives.tex
│   ├── table-2-main-results.tex
│   └── appendix-table-a1-robustness.tex
└── figures/
    ├── figure-1-poverty-trends.pdf
    ├── figure-1-poverty-trends.png
    └── figure-2-event-study.pdf
```

### Filename Convention

- Use **descriptive, self-documenting** names: `table-2-main-regressions.tex`
  not `tab2.tex` or `table_final_v3.tex`
- Use hyphens, not underscores or spaces
- Number matches the paper: `table-1`, `figure-3`, `appendix-table-a2`

### Deterministic Output

Reproduce the same results, labels and layout on each run. A file can carry
a creation time, so compare its content as well as any file digest.
- Never rely on system locale for number formatting — use `fmt` arguments
- Save with explicit dimensions, not device defaults
- Record package versions in the lockfile. Track outputs only as the plan and
  data rules allow. Check the actual numbers and labels on a fresh run

### `ggsave()` Anti-Patterns

```r
# ❌ Relies on active graphics device size
ggsave("figure-1.pdf")

# ✅ Explicit dimensions and format
ggsave("c-research/manuscripts/figures/figure-1-main.pdf",
       plot = p, width = 6.5, height = 4, units = "in")
```
