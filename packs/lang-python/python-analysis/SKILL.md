---
name: python-analysis
description: "Python patterns for analytical work on survey data: reading files with their types, cleaning, merges that count unmatched rows, reshaping, weighted estimates that stop on missing values, and the choice of a package (polars, numpy, plotnine, pydantic, httpx). polars by default, with the pandas forms for the pandas setting."
metadata:
  derived-from: "GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/skills/cg-skill-python-best-practices/workflows/polars-patterns.md"
---

# Python Analytical Practices

Reference skill for analytical Python work: survey files, welfare, weights and estimates. The base rules of `python-shared` hold in every example here (what one row is, missing values that stop an estimate, seeds and order); read it first.

## Which File to Read

| Work | `polars` (the default) | `pandas` (the setting) |
|---|---|---|
| Reading, cleaning, merges, reshaping, estimates | [polars Patterns](workflows/polars-patterns.md) | [pandas Forms](references/pandas-reference.md) |
| Looking up one expression | [polars Quick Reference](references/polars-reference.md) | [pandas Forms](references/pandas-reference.md) |
| Choosing a package: polars or numpy, plotnine or seaborn, httpx | [Package Decisions](references/package-decisions.md) | [Package Decisions](references/package-decisions.md) |
| Survey totals, poverty, inequality and standard errors | [Survey estimates](workflows/survey-estimates.md) | [Survey estimates](workflows/survey-estimates.md) |
| Reading Stata files | [Stata files](workflows/stata-files.md) | [Stata files](workflows/stata-files.md) |
| Weighted regression and clustered errors | [Econometrics](workflows/econometrics.md) | [Econometrics](workflows/econometrics.md) |
