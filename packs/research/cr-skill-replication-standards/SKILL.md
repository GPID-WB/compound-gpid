---
name: cr-skill-replication-standards
description: "AEA/AER replication package standards for journal submission. Covers archive structure, README templates, dependency lockfiles, seed registries, data documentation (codebook + data dictionary), path portability rules, sensitive-data handling, and archive packaging checklists."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-replication-standards/SKILL.md"
---

# Replication Standards

Reference skill for building and auditing journal-submission replication
packages. Load for all Reproducibility task types.

The canonical in-project staging location is `c-research/replication/`. A
submission archive exported from that location may use the AEA root name
`replication-package/`; the export is derived and is not a second project
authority. Do not create project data inputs under `c-research/`; keep them in
the separate project data location. At plan record what can be shared and
under which rules. Require the researcher's explicit approval again before
publication. Before inspecting data, including file headers and rows in logs
or notebooks, check the recorded rule or decision for this coding agent and
file. Otherwise leave it closed and use the guide's data stop. A verifier
opens no data files. Use authorized records to check disclosure risks.

---

## 1. AEA Archive Structure

Check current venue rules before submission. Aim for a self-contained
archive that a third party with the required access can run.

### Example Top-Level Layout of an Exported Archive

The following `replication-package/` tree describes the root of an exported
submission archive. It is not the canonical in-project path.

```
replication-package/
├── README.md               # Entry point — instructions, data sources, runtime
├── code/                   # All scripts, in order of execution
│   ├── main.R              # Master script that runs the entire pipeline
│   ├── 01_data_prep.R
│   ├── 02_analysis.R
│   └── 03_tables_figures.R
├── data/
│   ├── raw/                # Immutable original data (or instructions to obtain)
│   └── derived/            # Intermediate datasets produced by code
├── output/                 # Final tables and figures (c-research/manuscripts/ in the project)
├── renv.lock               # R environment, with documented restore steps
├── requirements.txt        # Python, or pyproject.toml + uv.lock
└── stata_packages.txt      # Stata versions and how to load them
```

### Master Script Pattern

After restoring dependencies, run `Rscript --vanilla code/main.R` from the
archive root. If the project uses a private R library, the script must activate
it explicitly before sourcing any analysis code.

```r
# main.R — runs the entire replication pipeline
# Expected runtime: ~45 minutes on [CPU spec]
# Memory: ~8 GB peak

source("code/01_data_prep.R")
source("code/02_analysis.R")
source("code/03_tables_figures.R")
```

The master script must:
- Verify the working directory and resolve paths from the documented root
- Set and record the seed that controls each stochastic step
- Document expected runtime and memory in comments
- Produce all outputs referenced in the README

### Expected Runtime Documentation

Every README must state:

> **Computational requirements**: Estimated runtime is X minutes (or X hours)
> on a [CPU model/specification] machine with Y GB RAM running [OS]. Peak
> memory usage is approximately Z GB.

For long-running analyses, document how to produce a minimal reproducible
subset (e.g., single bootstrap iteration).

---

## 2. README for Replication

Aim for a README that remains usable for years without author involvement.

### Required Sections (in order)

1. **Data availability and access**: List every dataset by name, source URL
   or institutional contact, access restrictions (public/restricted/licensed),
   and the version or vintage used. For restricted data: exact steps to apply
   for access.

2. **Software requirements**: List every language version (R 4.4.0, Python
   3.12, Stata 18) and every package with the exact version used. The lockfile
   (Section 3) is the authoritative source; the README summarizes human-
   readable requirements.

3. **Instructions to replicate**: Step-by-step, numbered instructions. Must
   be runnable by someone unfamiliar with the project. Start from the point
   where raw data is in `data/raw/`.

4. **Expected output**: For each output file, state what it contains and which
   table/figure in the paper it corresponds to.

5. **Computational requirements**: Runtime and memory estimates (see Section 1).

6. **Data citations**: Formal bibliographic citations for all datasets, in the
   same format as paper references.

### README Anti-Patterns

- "Run `main.R` in order" — too vague. Specify working directory and R version.
- "See paper for details" — the README must be self-contained.
- Omitting restricted-data access instructions — reviewers cannot verify.
- No runtime estimate — reviewer cannot plan replication session.

---

## 3. Dependency Lockfiles

Record exact dependency versions and restore instructions for each language.
Check for credentials or private paths before tracking these files.

| Language | Lockfile | How to create | How to restore |
|----------|----------|--------------|----------------|
| R | `renv.lock` | `renv::snapshot()` | `renv::restore()` |
| Python | `uv.lock` (preferred) or `poetry.lock` | `uv lock` or `poetry lock` | `uv sync` or `poetry install` |
| Python (legacy) | `requirements.txt` with pinned versions | `pip freeze > requirements.txt` | `pip install -r requirements.txt` |
| Stata | `code/ado/` with the packages, and `stata_packages.txt` | Pin with `repado`, as `stata-shared` says, and list versions and sources | Nothing to install: check that Stata reads only `code/ado/`. SSC keeps no old versions, so a list alone may not restore one |

**Rules**:
- Track cleared dependency records with the code.
- Record exact versions and refresh the records after any package change.
- Verify restoration in a clean environment.

**Verification pattern**:
```r
# Verify renv.lock is current
renv::status()  # Should report "No issues found"
```

---

## 4. Seed Management

### Seed Registry

Maintain a single seed registry file at
`c-research/results/manifest.json`. Record every estimation attempt, including
failures and deterministic runs, following `cr-skill-research-workflow`.
Use `null` only for a deterministic run. Derive the seed list below from
those records and the code, including random steps outside estimation.

For the replication package, also document seeds in the README and in code
comments:

```r
# Illustration only. Supply the planned seed, statistic and repeat count.
set.seed(analysis_seed)
bootstrap_results <- boot::boot(data, statistic = my_func, R = repetitions)
```

### Seed Registry Template

Create `c-research/replication/seeds.md` in the project; the export may place
the same file at `replication-package/seeds.md`:

```markdown
# Seed Registry

| Script | Location | Seed | Purpose | Run ID |
|--------|----------|------|---------|--------|
| code/02_analysis.R | Line 47 | 12345 | Bootstrap SE estimation | example-fit-001 |
| code/02_analysis.R | Line 83 | 6789 | Train/test split | example-fit-002 |
| code/03_tables_figures.R | Line 12 | 99 | Jitter in scatter plots | Display only |
```

Use seeds valid for the actual engine. Record its version, input order,
scope and any parallel streams. Seed once before a resampling loop. Resetting
inside it can repeat one draw. Reuse the actual draws for linked calculations.
Check the generator that makes them, including any estimator-specific seed.

### Cross-Reference Requirement

Link each estimation seed to its run ID, script and line. Check every
non-null manifest seed against the list. Distinguish additional streams
within a run from separate attempts.

---

## 5. Data Documentation

### Codebook (Required)

For every dataset used or produced, provide permitted metadata in a codebook at
`c-research/replication/documentation/codebook-<dataset>.md` in the project,
or at `replication-package/data/codebook-<dataset>.md` in an exported archive:

```markdown
# Codebook: survey_clean.dta

| Variable | Type | Definition | Units | Values | Missing |
|----------|------|-----------|-------|--------|---------|
| welfare | float | Per capita household welfare | USD/day | [0, ∞) | 0.3% |
| weight | float | Survey sampling weight | — | (0, ∞) | 0% |
| urban | int | Urban/rural indicator | — | 0=rural, 1=urban | 0.1% |
| year | int | Survey year | — | 2018–2023 | 0% |
```

### Data Dictionary (Required for administrative/proprietary data)

If the data cannot be included in the archive (restricted access, size,
licensing), provide a data dictionary that enables a reviewer to verify the
code logic without the data:

```markdown
# Data Dictionary: admin_panel.csv (not included — restricted access)

Source: Example Household Panel (made up for this template)
Access: Requires data-use agreement (see data/access-instructions.md)
Observations: ~50,000 households × 5 waves
Key variables: [list with types and ranges]
```

### Personal Identifiers and Restricted Data Checklist

Before packaging the archive, verify:

- [ ] No names, addresses, phone numbers, or email addresses in any dataset
- [ ] No government ID numbers (SSN, NIN, passport)
- [ ] No precise geocoordinates for individuals (aggregate to district or
      higher if required by data-use agreement)
- [ ] Any suppressed cells documented in the codebook

---

## 6. Path Portability

### Forbidden Patterns

Flag a dependency on a machine-specific path that prevents replication as P1.

| Pattern | Example | Why forbidden |
|---------|---------|---------------|
| Windows absolute path | `C:\Users\analyst\data\` | Breaks on Linux/macOS |
| macOS/Linux absolute path | `/opt/example/project/` | Breaks on other machines |
| Tilde expansion | `~/projects/data.csv` | Home directory varies |
| Hardcoded username | `\analyst\` | Other users cannot run |
| Escape from archive | Path outside the documented root | Requires files other readers do not have |

### Required Patterns

| Language | Pattern | Example |
|----------|---------|---------|
| R | From documented archive root | `file.path("data", "raw", "survey.dta")` |
| Python | Script in `code/` | `Path(__file__).resolve().parents[1] / "data" / "raw"` after `from pathlib import Path` |
| Stata | From documented archive root | `use "data/raw/survey.dta"` |

Verify where a path resolves from the documented starting directory.
A URL or comment containing a colon does not establish a path error.

---

## 7. Restricted Data Handling

### `.gitignore` Rules

Every replication archive project must have a `.gitignore` that excludes:

```gitignore
# Data files — never commit raw or derived data
data/raw/
data/derived/
*.dta
*.csv
*.parquet
*.feather

# Secrets
.Renviron
.env
*.pem
*.key
api_keys.*

# System
.DS_Store
Thumbs.db
```

Check the actual tracked files and export inventory. Ignore rules do not
remove files already tracked. Include reference data only with recorded
permission and after disclosure and license checks, regardless of size.

### Synthetic/Simulated Data Alternatives

When sharing is restricted, offer a permitted synthetic example for testing
code. It cannot verify the estimates from the original data.

```r
# data/generate_synthetic.R
# Produces synthetic data with the same structure as the restricted dataset.
# Use for code verification only — results will not match the paper.

set.seed(42)
n <- 5000
synthetic_data <- data.frame(
  welfare = rexp(n, rate = 1/1200),
  weight  = runif(n, 0.5, 2.0),
  urban   = rbinom(n, 1, 0.6),
  year    = sample(2018:2023, n, replace = TRUE)
)
```

### Data-Use Agreement Documentation

For restricted data, provide `data/access-instructions.md`:

```markdown
# Data Access Instructions

The data used in this paper are restricted. To obtain access:

1. Contact [institution] at [email/URL]
2. Submit data-use agreement (template: [URL])
3. Expect [N weeks] processing time
4. Upon approval, download to `data/raw/` (structure matches codebook)

The authors used version [X] accessed on [date].
```

---

## 8. Archive Packaging

### File Inventory

Before submission, verify:

- [ ] Each required file is present or has documented access or generation steps
- [ ] Every output file listed in Section 4 of the README is produced by the
      master script
- [ ] No file in the archive is undocumented (no orphan scripts)
- [ ] Archive can be unzipped and run from a clean environment (no assumed
      pre-installed packages beyond the lockfile)

### What to Include

| Include | Exclude |
|---------|---------|
| All code files | Intermediate output (can be regenerated) |
| All lockfiles | Raw data (if restricted/licensed) |
| README.md | `.Rhistory`, `__pycache__`, `.DS_Store` |
| seeds.md | Personal configuration (`.Renviron`, `.env`) |
| Codebooks | Log files, `.log` |
| Access instructions | Editor backup files |

### Compression and Submission

- Check the destination journal or repository requirements for accepted formats
  and size limits. Use a ZIP when requested.
- Use lowercase, hyphenated filenames: `smith-jones-2026-replication.zip`.
- The zip must unpack to a single top-level directory: `smith-jones-2026/`.
- Test the archive by unzipping to a fresh directory and running the master
  script before submission. Compare each result with the checked original
  under the agreed criterion. Record unavailable checks as inconclusive.

---

## 9. Review Criteria

Use this checklist with the replication-package lens. Rate the impact on
replication. A format difference alone does not block a rerun.

**Check 1 — Archive Structure (P1)**
- [ ] Top-level layout matches the README and applicable venue rules
- [ ] Master script exists and names all subscripts in order
- [ ] Expected runtime documented in master script and README

**Check 2 — README Completeness (P1)**
- [ ] All 6 required sections present (data availability, software, instructions,
      expected output, computational requirements, data citations)
- [ ] Instructions are step-by-step and start from raw data

**Check 3 — Dependency Lockfiles (P1)**
- [ ] Every language used has exact dependency records and restore instructions
- [ ] Restored versions match those that produced the results

**Check 4 — Seed Registry (P0)**
- [ ] Each random operation uses the documented seeded engine and stream
- [ ] seeds.md exists and lists every seed with script + line number
- [ ] seeds.md cross-references manifest.json

**Check 5 — Data Documentation (P1)**
- [ ] Codebook present for every dataset
- [ ] Personal identifiers and restricted data checklist completed
- [ ] Data-use agreement instructions provided for restricted data

**Check 6 — Path Portability (P1)**
- [ ] No absolute paths, tilde paths, or hardcoded usernames
- [ ] All project paths resolve from the documented root

**Check 7 — Restricted Data Handling (P0)**
- [ ] `.gitignore` covers all data directories and secret files
- [ ] No personal identifiers in any committed file
- [ ] Only approved materials included, including any synthetic example

**Check 8 — File Inventory (P2)**
- [ ] README inputs are included or have access or generation instructions
- [ ] All output files are produced by the master script
- [ ] No undocumented files in the archive
