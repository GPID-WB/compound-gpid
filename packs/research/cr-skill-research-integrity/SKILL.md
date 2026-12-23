---
name: cr-skill-research-integrity
description: "Catalog of P0 silent research errors with detection patterns and remediation. Covers code-math mismatch, specification searching, identification theater, unseeded randomness, asymptotic-assumption violations, wrong SE clustering, and untested distributional assumptions."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-research-integrity/SKILL.md"
---

# Research Integrity: P0 Silent-Error Catalog

Check each risk against the claim. A silent error that invalidates the
result is P0. A screening clue alone proves no error. Follow the data and
approval rules in the research workflow. At execution and verification use
only the approved methods. Recompute the number independently. If a check
fails, mark the affected result not supported, finish independent work and
give options and consequences in the final report. Ask there. A method
change needs a revised plan and the researcher's approval.

---

## Error Class 1: Code-Math Mismatch

**What it is**: The implementation does not faithfully translate the mathematical
derivation. Variable names, functional forms, or operations diverge between the
LaTeX/markdown derivation and the code.

**Detection patterns**:
1. Read the derivation file in `c-research/derivations/`
2. Build a variable mapping table: derivation symbol → code variable name
3. Check that each transformation in the derivation has a corresponding code operation
4. Check functional forms: `log(x)` in derivation means `log(x)` in code — not `log(x+1)`
5. Check summation limits: if derivation sums over `i=1..N`, code must loop or vectorize over the same index

**Remediation**:
- Create a variable mapping table in `c-research/specifications/`
- Add inline comments in the code linking each computation to the derivation equation number
- If a simplification was made (e.g., numerical approximation), document it explicitly

**Example**:
```
Derivation: β = (X'WX)^{-1} X'Wy   # full-rank X includes intercept, W = diag(w), w > 0
Code: lm(y ~ X)                      # adds an intercept and ignores weights
Fix:  lm(y ~ 0 + X, weights = w, na.action = na.fail)  # coefficients only
```

---

## Error Class 2: Specification Searching

**What it is**: Running many model specifications and reporting only the
preferred result without disclosing the search process. Creates spurious
false-discovery rates.

**Detection patterns**:
1. Read `c-research/results/manifest.json`
2. Reconcile each executed specification, retry and failure with the run log
3. Compare the search, selection and disclosures with the approved plan
4. Flag even one undisclosed alternative that could change the conclusion
5. Separate repeated steps of one estimator from searches over specifications

**Remediation**:
- Disclose every search, including the reason for selection and its implications
  for uncertainty. Link the complete record. A plan may specify an evaluation
  rule before fitting even when applying that rule requires fitted results.

**Red flags**:
- `manifest.json` shows 20+ estimation runs but paper reports 3
- Different standard error specifications tested without disclosure
- Sample restriction varied across runs with no documented reason

---

## Error Class 3: Identification Theater

**What it is**: Claiming a causal identification strategy without running the
required diagnostic test to support the claim.

**Detection patterns**:
Match checks to the design. Running a command cannot establish identification.
For example, even a perfect first stage cannot rule out a direct effect of
the instrument on the outcome.

| Claimed Strategy | Evidence to check | Example |
|-----------------|-------------------|---------|
| IV/2SLS | Strength of excluded instruments under the actual error structure | Design-appropriate weak instrument diagnostic. F of 10 is no general pass |
| Regression Discontinuity | Sorting, support, bandwidth choice and sensitivity | Density near a continuous cutoff and estimates across planned bandwidths |
| Difference-in-Differences | Plausibility of parallel untreated trends | Pre-trends with uncertainty and power where available. A null test does not prove parallel trends |
| Propensity Score Matching | Common support / overlap check | `pscore`, trimming, balance table |
| Synthetic Control | Donor pool pre-period fit | Pre-period RMSPE |

**Remediation**:
- Check the diagnostic at the planned stage. If it fails, apply the failed-check
  rule above. If infeasible, record the check as inconclusive and withhold
  claims that require it.

---

## Error Class 4: Unseeded Randomness

**What it is**: Code that uses randomness (bootstrap, simulation, CV, random
forests, train/test split) without controlling the actual source of randomness.
A repeat may differ even when a seed for another engine was set.

**Detection patterns**:
Scan code files for stochastic functions or configurations WITHOUT a preceding
seed. First determine whether the operation actually randomizes. A deterministic
splitter or estimator does not require an invented seed.

| Language | Random Functions to Check | Seed Function |
|----------|--------------------------|---------------|
| R | `sample()`, `rnorm()`, `runif()`, `boot()`, `cv.glm()`, `cv.glmnet()`, `randomForest()`, `sample_n()`, randomized resampling, or stochastic engines | `set.seed(N)` |
| Python | Random draws, shuffled splits, randomized fits and simulations | Seed the object used, e.g. `random.Random(N)`, `np.random.default_rng(N)`, or an estimator's `random_state=N`. `np.random.seed(N)` affects only NumPy's legacy global generator |
| Stata | `bootstrap`, `simulate`, `permute` | `set seed N` |

`KFold`, `GroupKFold`, `StratifiedKFold`, `TimeSeriesSplit`, and equivalent
splitters with `shuffle=False` are deterministic for fixed input ordering and
do not require `random_state`. `RidgeCV`, `glmnet()`, and other deterministic
fits likewise do not need a seed unless their configured engine or resampling
path introduces randomness. Record the splitter parameters and input ordering.

**Remediation**:
1. Check the engine, input order, seed and scope before the first random call.
   Record each in or alongside the run manifest. Check worker streams in parallel.
2. Verify a fresh run reproduces the draws. Resetting the same seed per
   replication can repeat a draw and silently erase variation.
3. For bootstrap, seed the stream before resampling. Reuse saved draws when
   several calculations must use the same resample.

---

## Error Class 5: Asymptotic Assumption Violations

**What it is**: Using estimators that require large samples in settings where
the sample is too small for the asymptotic approximation to be reliable.

**Detection patterns**:
1. **MLE**: Use `n/p < 10` as a screening clue, then check effective information,
   identification, and finite-sample behavior before assigning a priority.
2. **Clustered SE**: Check independent clusters, treated clusters and imbalance.
   Fewer than 30 to 50 clusters is a clue to look closer, not a verdict
3. **HAC/Newey-West**: Compare usable time periods with the lag length. Fewer
   than 50 periods with long lags is such a clue too
4. **Nonparametric estimators**: Check bandwidth relative to sample size
5. **Fixed effects**: Check for thin cells (few obs per FE unit)

**Remediation**:
- Explain options for the plan. With few clusters, a wild cluster bootstrap
  changes the reference distribution but can still be unreliable with very
  few treated clusters. With sparse cells, combining groups changes the model
  and dropping groups changes the sample. Check incidental parameter bias.
- Simplifying a likelihood adds restrictions. Penalties can improve prediction
  but change coefficient estimates and invalidate ordinary likelihood SEs.
  Report the limitation and any evidence of weak identification.

---

## Error Class 6: Wrong SE Clustering

**What it is**: Clustering standard errors below the level at which
treatment is assigned, or failing to cluster when treatment is assigned
by group. This can silently understate uncertainty.

**Detection patterns**:
1. Identify the level at which treatment is assigned (county, firm, household)
   and the level at which the sample was drawn: which groups were actually sampled
2. Identify the level at which SEs are clustered in the code
3. Flag if clustering is below either of these levels (under-clustering). When
   the groups cross, such as treatment by employer and a sample drawn by
   district, check that the study says which dimensions drive uncertainty in its design
   and why its uncertainty estimates cover them
4. Flag if clustering level >> treatment variation level without justification
5. Check for multi-way clustering when treatment varies along multiple dimensions

**Example mismatches**:
```
Treatment varies at: county level (N=500 counties)
SE clustering at:    individual level  → may understate uncertainty
SE clustering at:    state level       → may be fine, but document why
```

**Remediation**:
- Account for both the level of treatment assignment and the level at which the
  sample was drawn (Abadie, Athey, Imbens and Wooldridge 2023). When one nests in the other, explain whether the coarser
  level covers the dependence. When they cross, compare one-way and two-way
  clustering with the researcher at plan. Two-way clustering allows dependence
  along either dimension and needs enough independent groups in each.
  “Always cluster on both when unsure” is no substitute for a design argument.
- Document the clustering choice in the empirical strategy section

---

## Error Class 7: Distributional Assumption Untested

**What it is**: The model assumes a specific distributional form (normal errors,
log-normal wages, Pareto tail for top incomes) but no empirical test of that
assumption is run.

**Detection patterns**:
1. Identify distributional assumptions in the model:
   - OLS: normal errors only if a claimed exact finite-sample inference relies on them
   - Probit/Logit: normal/logistic CDF
   - Tobit: normal errors
   - MLE: distributional likelihood specified
2. Check whether a diagnostic test was run:
   - Normality: Shapiro-Wilk, QQ-plot, Jarque-Bera
   - Homoskedasticity: Breusch-Pagan, White test
   - Distributional fit: calibrated goodness-of-fit test or diagnostic plot. An
     ordinary KS reference distribution assumes parameters were fixed in advance.

**Remediation**:
- Check assumptions relevant to the claim. Use a test calibrated for fitted
  residuals where necessary. A non-rejection does not prove the assumption.
- Explain what each option addresses. HC3 addresses heteroskedasticity with
  independent observations. It cannot repair the wrong conditional mean or
  account for dependence within clusters. Follow the failed-check rule.
- For welfare measures check the permitted range and denominator. Zero welfare
  is valid for a normalized poverty gap with a positive poverty line, and not
  for a measure that takes logs (Watts, mean log deviation).

---

## Error Class 8: Measurement Comparability Breakdown

**What it is**: Rankings or classifications are compared across vintages or
across units without harmonized definitions, stable coverage, or explicit
change attribution.

**Detection patterns**:
1. Check `c-research/vintages/` for vintage manifests tied to the study.
2. Verify over-time comparisons record coverage and method changes.
3. Verify cross-unit comparisons document harmonized definitions/coverage.
4. Flag as P0 when comparisons are asserted without attribution artifacts.

**Remediation**:
1. Produce or update vintage manifest with coverage and method deltas.
2. Add harmonization notes before ranking across units.
3. Separate real-change claims from coverage/method artifacts.

---

## Error Class 9: Spurious Cluster Or Classification Claim

**What it is**: Cluster labels or classification boundaries are presented as
stable findings without validity/stability evidence.

**Detection patterns**:
1. For clustering, check `c-research/measurement/cluster-validity.yaml`,
   the chosen number of groups, validity indices and stability measures.
2. For fixed categories check boundary cases and sensitivity to thresholds.
3. Flag as P0 when a stability claim lacks supporting evidence.

**Remediation**:
1. Document the applicable stability checks and their results.
2. Mark affected cluster or classification claims as not supported.
3. Report uncertain boundaries as exploratory only where the plan allows it.

---

## Error Class 10: Normative-Choice Smuggling

**What it is**: A consequential value-laden choice (for example weighting,
threshold setting, inclusion boundaries, or framing baseline) is treated as a
technical default without explicit human approval in the per-study normative
register.

**Detection patterns**:
1. Identify consequential choices that can change ranking, threshold
   classification, or distributional interpretation.
2. Check `c-research/normative-decisions/<study-slug>.md` for a matching
   entry with a stable `ND-<study-slug>-NNN` ID.
3. Verify required fields are present: `study`, `plan`, `applies_to`,
   `defensible_options`, `consequences`, `decided_by`, `decision`,
   `justification`, `decided_on`.
4. Flag as P0 if `decided_by` is missing or equals `default`.
5. Flag as P0 if no matching entry covers the current artifact/step via
   `applies_to`.

**Remediation**:
1. Surface the choice at the applicable stop in the research workflow.
2. Record defensible alternatives and likely consequences, including expected
   ranking or threshold shifts.
3. Capture explicit human decision and value-based justification in the
   per-study normative register before proceeding.
4. Add or update `applies_to` links so downstream steps can reuse coverage
   deterministically.

---

## Error Class 11: Fabricated or Unverifiable Citation

**What it is**: A cited source, DOI, quote, page, or locator cannot be mapped
to a verifiable original version in the provenance ledger.

**Detection patterns**:
1. Check `c-research/evidence/provenance-ledger.yaml` for the cited source.
2. Confirm `source_id` exists and `original_path` is resolvable.
3. Verify the locator and quote against the recorded original version.
4. Flag if DOI/quote/page is asserted without resolvable source linkage.

**Remediation**:
1. Remove unverifiable claims or replace with verifiable citations.
2. Add complete provenance entries with valid source and locator linkage.
3. Never fabricate likely-looking citation metadata.

---

## Error Class 12: Uncited Substantive Claim

**What it is**: An empirical or methodological assertion appears in output
without a verified row in the claim-evidence matrix.

**Detection patterns**:
1. Scan substantive claims in outputs or summaries.
2. Verify each claim appears in
   `c-research/evidence/claim-evidence-matrix.yaml`.
3. Require `status: verified` for publishable assertions.
4. Flag claims with missing entries or non-verified status as P0.

**Remediation**:
1. Add a matrix row and attach verifiable evidence, or
2. Downgrade claim status to `unverified`/`abstained` and remove from final claims.
