# Reference

A pack groups skills, the instructions for a kind of work. A lens tells a reviewer what to check.

## core (1.99.0.9000)

The core pack: the guide, the playbooks, the principles and the tooling. Everyone installs it.

### Commands

Type `/cg` to start or `/cg help` for suggestions. In Codex use `$cg`.
- `/cg brainstorm` — Answer questions and agree on the goal before any change.
- `/cg compound` — Save a lesson from a verified fix so the mistake is easier to catch next time.
- `/cg plan` — Agree on the steps, checks and expected results before work starts.
- `/cg <your request>` — Ask for one small change and a check of the result.
- `/cg review` — Request a separate review of completed work.
- `/cg setup` — Choose project settings and data rules before the guide writes them.
- `/cg status` — See what is complete, what needs a decision and what to type next.
- `/cg understand` — Ask how a result was obtained or why a decision was made.
- `/cg work` — Carry out the approved plan, run the review and bring back a final report with one question.

### Skills

- `cg` — The Compound GPID guide. Use only when the human types `/cg`, `$cg` or an installed track alias, or asks for Compound GPID or its guide by name. It reads where the project's work stands and opens the playbook for the next step. Not for an ordinary request to write, fix, analyze or explain something.

### Review lenses

- `adversary` — Try to break the result with a case the tests missed.
- `claims` — Check that evidence supports each claim.
- `contract` — Compare the work with the agreed goal and limits.
- `determinism` — Check whether the same inputs and steps give the same outputs.
- `domain-lenses` — Check units, joins, weights and which observations enter the analysis.
- `governance` — Check whether data use follows the recorded permissions.
- `language` — Check that the work uses the project’s agreed meanings for words.
- `lesson` — Check whether a recorded lesson would prevent the same mistake.
- `ownership` — Find choices the human still needs to make or explain.
- `record` — Check that the record explains what changed and why.
- `simplicity` — Look for changes the task did not need.
- `verification` — Check that the tests prove what the plan requires.

## lang-python (1.99.0.9000)

Python skills: polars by default and pandas as a setting, base rules, analysis, testing with pytest, and APIs.

### Skills

- `python-analysis` — Python patterns for analytical work on survey data: reading files with their types, cleaning, merges that count unmatched rows, reshaping, weighted estimates that stop on missing values, and the choice of a package (polars, numpy, plotnine, pydantic, httpx). polars by default, with the pandas forms for the pandas setting.
- `python-shared` — Read first for any Python work: before writing, reviewing or debugging .py or .ipynb code. Gives the pack's data frame setting (polars by default, pandas as a setting), which Python skill to load for analysis, tests or APIs, the base rules every script follows (missing values, weights, seeds, logging, no data rows printed), and the uv commands that run and check a project.
- `python-technical` — Python patterns for technical work: FastAPI and pydantic APIs, httpx clients that stop on an error page, logging with the standard logging module in packages and scripts and loguru in applications, custom exceptions, profiling, and project setup with uv, pyproject.toml and a committed uv.lock.
- `python-testing` — Python testing with pytest: test layout, fixtures, parametrize and tmp_path, checks of polars frames, estimates compared through pytest.approx with a worked example, tests that expect an error on a missing weight or a duplicate key, API tests with httpx, and mocks. Load alongside python-analysis for estimates and python-technical for APIs.

## lang-r (1.99.0.9000)

R skills: base style, collapse, data.table, tidyverse, analytical work, packages and pipelines, testthat, and World Bank charts.

### Skills

- `r-analytical` — R patterns for analytical work: haven for Stata migration, fixest for regressions with fixed effects, modelsummary for tables, ggplot2+wbplot for World Bank visualizations, and welfare measurement patterns. Covers domain knowledge for survey analysis, FGT poverty indices, inequality measures, and econometric workflows.
- `r-collapse` — collapse fast statistical computing for R. Load when writing or reviewing grouped/weighted statistics, aggregation, or panel data operations with the collapse package. Covers weighted means, medians and quantiles with fmean/fsum/fmedian/fnth and all Fast Statistical Functions, GRP objects, TRA transformation types, fwithin/fbetween/fscale, flag/fdiff/fgrowth, collap(), fsummarise/fmutate, qsu/descr, and collapse anti-patterns. Dialect-neutral: collapse works on data.table, tibble, and data.frame equally.
- `r-datatable` — data.table patterns for R data manipulation. Load when the project's r-syntax setting is 'data.table-collapse' (the default), or when writing/reviewing R code using DT[i,j,by] syntax, :=, fread/fwrite, joins, reshaping, or any data.table manipulation. Covers filtering, column creation by reference, joins (equi, non-equi, rolling), melt/dcast reshaping, fifelse/fcase, .SD/.SDcols, set()/setkey(), performance patterns, and data.table anti-patterns. Use alongside r-collapse for statistical computing.
- `r-shared` — Read first for any R work: before writing, reviewing or debugging R code in .R, .Rmd or .qmd files. Says which R skills to load for the project's dialect (the r-syntax setting: data.table-collapse or tidyverse) and for the kind of work, and holds the base R rules every dialect shares: assignment and naming style, line length, TRUE/FALSE, and rlang/cli error handling.
- `r-technical` — R patterns for technical work: roxygen2, package development, plumber APIs (with API testing in references/testing-apis.md), Shiny apps, targets pipelines that re-run only what changed, httr2 HTTP clients, and renv/pak environment management.
- `r-testing` — Best practices for testing R code with testthat 3+. Use when writing, reviewing, debugging, or improving tests in .R or .Rmd files -- including test_that(), describe()/it(), expect_*() calls, test fixtures, mocking, and snapshot tests. Covers test structure, core expectations, design principles, test data construction (data.table for data.table-collapse projects, tibble for tidyverse projects), collapse for statistical assertions in both dialects, fixtures, mocking with local_mocked_bindings(), snapshots, and BDD-style testing. Load alongside r-technical for plumber/httr2 API testing and r-analytical for welfare/survey testing patterns.
- `r-tidyverse` — Modern tidyverse patterns for R. Load when the project's r-syntax setting is 'tidyverse', or when writing/reviewing R code using dplyr, tidyr, readr, stringr, or purrr. Covers dplyr 1.2+ patterns (.by grouping, join_by, pick/across/reframe), native pipe |>, pivot_longer/pivot_wider, stringr, readr I/O, and GPID-specific patterns in tidyverse style. Note: even in tidyverse mode, collapse functions (fmean, fsum, etc.) are used for weighted statistics since they work natively on tibbles.
- `r-visualization` — ggplot2 and wbplot visualization patterns for World Bank GPID charts of poverty and inequality. Load when creating or reviewing R plots and visualizations. Covers theme_wb(), WBCOLORS, scale_color_wb_d/scale_fill_wb_d, chart type conventions (line, bar, facet, scatter), ggsave standards, and World Bank style rules. Dialect-neutral: works with both data.table-collapse and tidyverse workflows.

## lang-stata (1.99.0.9000)

Stata skills: the version setting, base rules for do-files, a check that reads the Stata log, a reference by topic and by community package, and testing and reproducibility checks.

### Skills

- `stata-best-practices` — Stata reference by topic and by package, for writing correct .do files; read stata-shared first, for the base rules. Covers universal coding principles (compound quotes, macro expansion traps, stored results, survey subpopulations, clustering), data management, econometrics, causal inference, graphics, Mata programming, reproducibility tools (repkit: repado, reprun, reproot, lint, repscan), and 21 community packages (reghdfe, estout, did, rdrobust, etc.). Covers syntax, options, gotchas, and idiomatic patterns. Load it after stata-shared when writing, reviewing, or debugging Stata code that needs a topic or a package.
- `stata-shared` — Read first for any Stata work: before writing, reviewing or debugging Stata code in .do and .ado files. Gives the pack's version setting (default 19), the first lines every do-file starts with, the base rules every do-file follows (storage types, missing values, merges, sorts and seeds, survey weights, pinned packages, no data rows printed), which Stata skill to load next, and the check that runs a do-file and reads the Stata log, since Stata in batch mode exits 0 on an error.
- `stata-testing` — Testing and reproducibility best practices for Stata. Covers inline assertions (assert, and capture only with a test of _rc), the Stata log check (batch Stata exits 0 on an error), data validation patterns (isid, duplicates, misstable), econometric result verification (reldif, _b[], test), reprun/repkit reproducibility workflows, test scaffolding (foreach loops, preserve/restore), and testing anti-patterns with fixes. Load when writing, reviewing, or debugging assertion blocks, data validation, result verification, test scaffolding, or reproducibility checks in .do/.ado files. Use alongside stata-shared for the base rules and the log check, and stata-best-practices for coding principles and package reference.

## research (1.99.0.9000)

Economics research skills, the `/cr` entry, and review instructions for the research track.

The research playbook is `playbooks/research.md`. Add research methods and checks to the same steps.
Use `/cr` (in Codex, `$cr`) in place of `/cg`.

### Skills

- `cr` — Enter the Compound GPID guide on the research track. Use only when the human types `/cr` or `$cr`.
- `cr-skill-academic-writing` — Academic writing conventions for economics research papers. Covers journal style (AER, JPE, QJE, Econometrica), section structure, abstract writing, equation exposition, notation introduction discipline, citation style, and response-to-referee patterns.
- `cr-skill-evidence-provenance` — Evidence and provenance protocol for research tasks that ingest documents, justify methods, or produce cited claims. Defines analysis/composition split, claim-evidence and provenance schemas, repo-local corpus defaults, and anti-hallucination enforcement.
- `cr-skill-identification-strategies` — Identification strategies for causal inference in economics research. Covers IV/2SLS, RDD, DiD, event studies, synthetic control, matching/IPW, and strategy selection guidance. Each strategy includes when it is applicable, required diagnostics (P0 if missing), R code patterns, and anti-patterns.
- `cr-skill-mathematical-derivation` — LaTeX and mathematical derivation conventions for economics research. Covers notation discipline, numbered equation conventions, FOC derivation patterns, envelope theorem applications, integration by parts in expectation, change of variables, asymptotic expansions, and cross-referencing code variables to math symbols. Loaded for Theory/Modeling and Implementation tasks.
- `cr-skill-measurement` — Measurement and classification methodology for economics research. Load for composite indicators, ranking/classification thresholds, clustering, sensitivity to index design, and comparability across populations and years. Grounded in OECD/JRC, Alkire-Foster, and cluster-validity standards.
- `cr-skill-ml-economics` — Theory-first machine learning for economics research. Use for statistical-learning foundations, high-dimensional methods, sample splitting, leakage prevention, cross validation, model selection, out-of-sample evaluation, causal ML, panel and survey data, economic interpretation, or R/Python implementation.
- `cr-skill-publication-output` — Publication-quality output for economics research. Covers R packages modelsummary/fixest::etable for regression tables, kableExtra for LaTeX tables, ggplot2+wbplot for paper figures, font/size conventions for journal submission, figure-caption discipline (self-contained), and table-note discipline (variable definitions in notes).
- `cr-skill-replication-standards` — AEA/AER replication package standards for journal submission. Covers archive structure, README templates, dependency lockfiles, seed registries, data documentation (codebook + data dictionary), path portability rules, sensitive-data handling, and archive packaging checklists.
- `cr-skill-research-eda` — Research-framed exploratory data analysis for economics research. Covers targeted distributional checks, conditional moment plots, descriptive statistics in R using collapse (fmean/fsd/fmedian with w argument), missingness patterns, outlier analysis, sample restriction documentation, subgroup analysis, and EDA anti-patterns. Loaded for EDA and Specification Analysis tasks.
- `cr-skill-research-integrity` — Catalog of P0 silent research errors with detection patterns and remediation. Covers code-math mismatch, specification searching, identification theater, unseeded randomness, asymptotic-assumption violations, wrong SE clustering, and untested distributional assumptions.
- `cr-skill-research-scoping` — Scoping and normative-choice surfacing for policy-relevant research. Load at the start of research tasks (especially fuzzy or value-laden requests) to produce scoping memos, enumerate bounded decision points, and route consequential normative decisions to a human for explicit approval.
- `cr-skill-research-workflow` — Research workflow for choosing methods by task, checking value-laden decisions, and verifying results before reporting. Covers estimation records, the c-research/ folder layout, and the reasoning trail for each study.
- `cr-skill-structural-econometrics` — Structural econometric methods for economics research. Covers discrete choice (logit, probit, nested logit, mixed logit, BLP), dynamic programming (Rust, Hotz-Miller CCP), simulation-based estimation (MSM, SMM, indirect inference), MLE for structural models, GMM (moment selection, overidentification, Hansen J-test), standard error variants (sandwich, bootstrap, delta method), identification at infinity, exclusion restrictions, and parametric vs semi-parametric trade-offs.
- `cr-skill-symbolic-verification` — Symbolic and numerical verification of mathematical derivations against code implementation. Covers SymPy gradient/Hessian verification, moment condition checks, second-order condition verification, code-derivation mapping audits, and numerical verification harnesses.
- `cr-skill-theory-data-dialogue` — Theory-data dialogue for structural economics research. Covers distributional assumption tests, conditional moment checks, support analysis, reduced-form regressions before structural estimation, exclusion restriction validation, monotonicity tests, balance tests, and the documentation trail in c-research/specifications/. Loaded for Specification Analysis and Theory/Modeling tasks.

### Review lenses

- `academic-writing` — Check that the paper states the question, evidence and limits clearly.
- `econometric-reasoning` — Check whether the estimator and uncertainty measures fit the question.
- `identification-audit` — Test the assumptions behind a causal claim.
- `mathematical-verification` — Check each step of a derivation and its assumptions.
- `measurement-integrity` — Check definitions, units and how variables were constructed.
- `ml-methodology` — Check how the model was trained and tested on separate data.
- `provenance-audit` — Trace evidence back to its source.
- `publication-output` — Compare reported tables and figures with the underlying results.
- `replication-package` — Check whether another researcher can reproduce the results.
- `research-integrity` — Check that the research record discloses changes to the analysis.
- `specification-analysis` — Check how modelling choices affect the findings.

## roadmap (1.99.0.9000)

Show a project's roadmap, add milestones and ideas, link plans and issues, and record progress.

### Skills

- `roadmap` — Use when the human asks to show or change roadmap.json, record an idea under a milestone, list features by status, attach a plan or issue, or mark a feature active or done.
