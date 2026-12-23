---
name: cr-skill-measurement
description: "Measurement and classification methodology for economics research. Load for composite indicators, ranking/classification thresholds, clustering, sensitivity to index design, and comparability across populations and years. Grounded in OECD/JRC, Alkire-Foster, and cluster-validity standards."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-measurement/SKILL.md"
---

# CR Measurement And Classification

The researcher chooses the measure, population, sample, weights, cutoffs,
missing-data rule and uncertainty in the plan. Explain what each option
changes. If a check fails, retain it, mark the affected result unsupported,
finish independent work and ask in the final report with alternatives and
consequences. A change requires approval of a revised plan.

### Population measures

- Verify what each survey weight represents. With one row per household
  and common household welfare, its expansion weight counts households.
  For a share of people multiply it by the number of eligible members, and
  never multiply a person weight by size again. Two households with equal
  weights, one poor with 9 members and one not poor with 1, give a poverty
  rate of 0.9 among people and 0.5 among households. Say which one it is.
- For a weighted share use `sum(w * indicator) / sum(w)` on the same eligible
  sample, with finite weights, none negative, a positive total and explicit
  missingness. Calibration can produce negative weights, and with them a share
  can pass 1 with no error. Report how many there are and ask how to treat them.
  A population total needs expansion weights on the correct scale.
  Use the sampling design for uncertainty, including strata, clusters and
  domain membership. Rescaling weights preserves shares but changes totals.
- Check welfare units, prices, period and the rule at equality. For a strict
  cutoff at a positive poverty line `z` the headcount averages `1[y < z]`.
  The normalized gap averages `max(0, (z-y)/z)` over everyone, including nonpoor zeros.
  It passes 1 for negative welfare, so state how those rows are treated.
- For the weighted empirical Gini with nonnegative welfare and weights and a
  positive weighted mean, sum `w_i w_j abs(y_i - y_j)` over all ordered pairs and divide by
  `2 sum(w) sum(w*y)`. Record any correction, scale and treatment of negatives.

## 1. Composite Indicators (OECD/JRC)

Use OECD/JRC Handbook guidance for composite indicator construction:
- Define the concept and indicator set before computation.
- Document normalization choice and why it is appropriate.
- Document weighting scheme: equal, expert/budget-allocation, or data-driven.
- Document aggregation and compensability. Check positivity for log-based geometric means, especially after scaling.
- Run sensitivity analysis on weighting, normalization, and aggregation.

Required disclosure:
- Indicator inclusion and exclusions.
- Weight source and rationale.
- Aggregation and normalization rationale.

## 2. Multidimensional Measurement (Alkire-Foster)

For deprivation-style classification:
- Define deprivation cutoffs per indicator.
- Separate dimension weights from population weights. With nonnegative
  dimension weights summing to one, the deprivation score is the weighted sum of
  deprivation indicators. The Alkire–Foster rule counts a unit as poor
  when its score is **at least** `k`, with `0 < k <= 1`.
- Report the population share poor, each censored headcount (share both
  poor and deprived in that indicator), and subgroup decomposition.
  The adjusted headcount is the population mean of scores set to zero
  for nonpoor units. It equals the dimension-weighted sum of censored shares.
- Treat indicator and weight choices as normative decisions that must be logged.

## 3. Clustering And Cluster Validity

Cluster assignments are claims and require validation evidence.

Named validity sources:
- Silhouette width (Rousseeuw, 1987).
- Gap statistic (Tibshirani, Walther, and Hastie, 2001).
- Bootstrap/resampling stability (Hennig, 2007).

Minimum checks:
- Report chosen `k` and candidate alternatives.
- Report at least one internal index (silhouette or gap).
- Report stability under resampling.

## 4. Thresholding And Classification

- Justify cutoff values explicitly.
- Check boundary sensitivity near thresholds.
- Flag units whose class changes under plausible threshold variation.

## 5. Comparability Rules (P0)

Comparability is blocking when claims depend on cross-unit or over-time ranking.

Over-time comparability:
- Stable definition across vintages.
- Stable coverage or explicit adjustment.
- Stable method or explicit method-change attribution.

Across-unit comparability:
- Harmonized definitions and coverage before ranking.
- Unit-specific methodology deviations must be disclosed.

## 6. Artifact Contracts (Produced in Work and read in Review)

The work produces these records. The measurement lens audits them.
Use only the records applicable to the claim. Values below are examples.

Path: `c-research/measurement/weighting-sensitivity.yaml`
Schema contract:
```yaml
baseline:
  weighting: "equal"
  normalization: "zscore"
  aggregation: "linear"
scenarios:
  - id: "scenario-1"
    weighting: "expert"
    normalization: "positive ratio to reference"
    aggregation: "geometric"
    rank_correlation_vs_baseline: 0.91
    max_rank_shift: 6
```

Path: `c-research/measurement/cluster-validity.yaml`
Schema contract:
```yaml
selected_k: 4
candidates: [3, 4, 5]
indices:
  silhouette: 0.42
  gap_statistic: 0.31
stability:
  method: "bootstrap"
  cluster_jaccard:
    c1: 0.78
    c2: 0.74
    c3: 0.69
    c4: 0.72
```

Path: `c-research/vintages/<study-slug>-vintage-manifest.yaml`
Schema contract:
```yaml
study: "example-study"
vintage: "2026Q3"
coverage_changes:
  added_units: []
  removed_units: []
harmonization:
  definition_changes: []
  imputation_changes: []
method_changes: []
change_attribution:
  real_change_claim_supported: false
  notes: "Ranking shift primarily due to coverage expansion"
```

## 7. Verification

During work, compute the measure independently a second way. For example,
compare the weighted share with an explicit count on a tiny expanded
population. During review, trace definitions and reported values to the
records and code. Follow the shared verifier's data and run limits.

## 8. Anti-Patterns

- Claiming ranking robustness without a weighting sensitivity artifact.
- Reporting cluster labels without validity/stability evidence.
- Comparing vintages without coverage/method attribution.
- Treating threshold choice as purely technical and undocumented.
