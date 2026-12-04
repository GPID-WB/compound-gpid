# Review of the v1 Python skill before the `lang-python` port

Task 3.1, GitHub issue #239. Reviewed 2026-11-30 by an agent that did not write the skill. Scope: the nine files of `cg-skill-python-best-practices`, exported from branch `v1`. I changed no file except this report.

## Summary

1. The tools it recommends are mostly current (uv, ruff, polars 1.x, FastAPI). But three examples give wrong poverty numbers with no error: a headcount without weights, a weighted mean that is biased when welfare is missing, and a rule that counts missing income as "not poor".
2. Its poverty lines are out of date. The lines $2.15, $3.65 and $6.85 (2017 PPP) appear 15 times. The World Bank moved to $3.00, $4.20 and $8.30 (2021 PPP) in June 2025.
3. Several patterns make two runs of the same code give different outputs: the order of grouped rows, which duplicate row is kept, unsorted file lists, and polars draws that the numpy seed does not control. `cg.py repro` flags some of these and misses one.
4. It is heavy for its readers: 2,384 lines, about a third on web APIs, about 300 lines repeated. It says almost nothing about survey weights, Stata files, pandas 3, or poverty and inequality measures.
5. It already passes the v2 linter. The pack validator fails on one glossary word. The description and the front page still name v1 agents and must be rewritten.

**Recommendation: port with edits.** Inside task 3.1, fix the P0 and P1 items below. Keep it as one skill whose front page says which file to read for which kind of work. Put the missing domain content in a follow-up issue. A full rewrite is not needed. Rough size (guess): one build session plus a review for 3.1, and one more session for the follow-up.

## Words used in this report

- **Lead skill:** the skill folder of a pack that holds `pack.json`. The guide reads its `SKILL.md` before the agent writes code.
- **Linter, validator:** the hub scripts `tools/lint_skills.py` and `tools/validate_pack.py`. Every pack must pass them.
- **`cg.py repro`:** the core command that runs a project twice and compares the outputs. It also scans code for draws with no seed, unsorted file lists, the clock, and a missing lockfile.
- **Lockfile:** a file that records the exact version of every package, such as `uv.lock`.
- **null and NaN:** two kinds of "missing" in polars. null means "no value". NaN is a float that means "not a number" (from 0/0, for example). Polars treats them differently.
- **Labels:** *measured* means I ran it. *Inferred* means I read code or documentation and reasoned from it. *Guess* means I did not check.
- **Priorities:** P0 gives wrong results. P1 should be fixed before 2.0. P2 can wait. P3 is a nit.

## How I checked

- Read all nine files in full. Read ADR 0003, the linter, the budget and pack validators, `packs/lang-r` (with `r-shared/SKILL.md` in full), the principles index and P03, P04 and P10, the repro rules in `cg.py`, the setup and quick playbooks, sections 6.1 and 7 of the v2 plan, issue #239, and v1's `.agents/instructions/python.instructions.md` (read with `git show`, no branch switch).
- Ran small tests on made-up data. I used packages already unpacked in the uv cache (polars 1.43.2, pandas 3.0.5, numpy 2.4 and 2.5, loguru 0.7.3), loaded by path. Nothing was installed. No project data was opened.
- Ran the linter, the glossary check, the validator and the budget check on the skill. The validator ran on a throwaway copy with a draft `pack.json`, deleted in the same command.
- Read package documentation on the web (sources at the end). Only general queries left this machine.

## 1. Relevance: is the advice current?

**R1. P1. Poverty lines out of date.** *Inferred* (lines found by search, which is *measured*; the new values come from the World Bank factsheet).
Where: package-decisions.md:124; logging-and-errors.md:194; project-setup.md:295, 304, 316; api-patterns.md:97, 111, 130 (`"2017 PPP USD"`), 418; polars-patterns.md:57, 150, 158, 160, 162, 258.
Since June 2025 the lines are $3.00, $4.20 and $8.30 a day in 2021 PPP. Typing a bare `2.15` also breaks P10's rule to keep units explicit.
Fix: named constants that carry the PPP year in the name, such as `LINE_EXTREME_2021PPP = 3.00`, passed in as a parameter. Never a bare number.

**R2. P2. `collect(streaming=True)` is deprecated.** *Measured:* polars 1.43.2 warns "the `streaming` parameter was deprecated in 1.25.0; use `engine` instead".
Where: polars-patterns.md:275-276, 289. Fix: `collect(engine="streaming")`.

**R3. P2. `pl.read_parquet(..., schema_overrides=...)` does not exist.** *Measured:* it raises TypeError, "unexpected keyword argument". `scan_parquet` does not take it either. `read_csv` and `scan_csv` do.
Where: polars-patterns.md:240. Fix: `pl.read_parquet(path).cast(SCHEMA)`.

**R4. P1. No rules for pandas, although pandas 3.0 changed its behavior.** *Measured* on pandas 3.0.5. pandas 3.0 came out on 21 January 2026.
- Chained assignment such as `df["b"][df["a"] > 1] = 99` now changes nothing. pandas only raises a `ChainedAssignmentError` warning.
- Text columns now have the `str` type, not `object`.
Where: package-decisions.md:15-22 allows pandas "at the boundary" and in "legacy code" but gives no rules for either. Fix: see G4.

**R5. P2. Development tools that `uv sync` does not install.** *Inferred* from the uv documentation.
The template lists pytest and ruff under `[project.optional-dependencies] dev` (project-setup.md:93-99, 147-152). The commands use `uv add --dev` (project-setup.md:218, 222), which writes to `[dependency-groups]`. `uv sync` installs the `dev` group by default. It does not install optional extras unless asked. So with the template as written, `uv run pytest` finds no pytest in the project.
Fix: use `[dependency-groups] dev = [...]` in both templates.

**R6. P2. `uv sync --frozen` in CI.** *Inferred* from the uv documentation.
Where: project-setup.md:227-228. `--frozen` uses the lockfile without checking that it matches `pyproject.toml`. `--locked` fails when the lockfile is stale, which is what a reproducibility check needs.
Fix: `uv sync --locked`.

**R7. P3. Version floors.** *Inferred* from the Python developer guide and the pytest changelog.
- `requires-python = ">=3.11"` and `py311` targets (project-setup.md:85, 107, 125, 136, 161, 179) are not wrong. But 3.11 only gets security fixes until October 2027; 3.14 is current and 3.15 came out in October 2026. Fix: `>=3.12`, and commit `.python-version` so the interpreter is pinned too.
- pytest 9 (9.2.0 is current) still reads `[tool.pytest.ini_options]`. It adds a native `[tool.pytest]` table and `strict = true`. Raise the floors `pytest>=8.0`, `ruff>=0.4` and `pytest-asyncio>=0.23`.

**R8. P3. Small API details.**
- `status.HTTP_422_UNPROCESSABLE_ENTITY` (api-patterns.md:449) is deprecated in favor of `HTTP_422_UNPROCESSABLE_CONTENT`. *Measured* in the source of starlette 0.48.0 and 1.6.0.
- `asyncio.get_event_loop()` inside a coroutine (api-patterns.md:352) should be `asyncio.get_running_loop()`. *Inferred.*
- `Optional[str]` (api-patterns.md:119, 131) contradicts SKILL.md:28, which asks for `str | None`. *Measured* by reading.

**R9. Checked and still right.**
- plotnine `geom_line(size=1)`: plotnine's reference still lists `size`, not `linewidth`. *Inferred* from the docs.
- polars `unpivot`, `join(validate=...)`, `pl.len()`, `str.strip_chars`, `explain(optimized=True)`: all present. *Measured* from the signatures.
- FastAPI lifespan, `Annotated` and pydantic v2 validators. *Inferred.*

## 2. Correctness: advice that leads to wrong or fragile analysis code

**C1. P0. The model pipeline computes a poverty rate without weights.** *Inferred* by reading.
Where: polars-patterns.md:252-266. It selects `weight`, then computes `pl.col("is_poor").mean()` and `pl.col("welfare").mean()`. Both ignore the weights. P10 names this exact error.
Fix: `(pl.col("is_poor") * pl.col("weight")).sum() / pl.col("weight").sum()`, over rows where welfare is not missing. Say what the weight is a weight of.

**C2. P0. The weighted mean is biased when welfare is missing.** *Measured.*
Where: package-decisions.md:40-42, `(welfare * weight).sum() / weight.sum()`. The top line skips rows with missing welfare. The bottom line still counts their weights. Test: four rows, three with welfare 10 and one missing. The result is 7.5, not 10. The same pattern in pandas gives 1.33 where `np.average` gives NaN.
Fix: count only the weights of rows with welfare, `pl.col("weight").filter(pl.col("welfare").is_not_null()).sum()`. Or drop missing rows first and log the share of weight dropped.

**C3. P0. Missing income becomes "not poor".** *Measured.*
Where: polars-patterns.md:149-153 and 157-165, `pl.when(income < 2.15).then(True).otherwise(False)`. When the condition is null, polars takes the `otherwise` branch. Test: incomes [1.0, missing, 5.0] give [True, False, False]. A plain comparison gives [True, missing, False]. In the four-band version, missing income lands in `"non_poor"`.
Fix: use the plain comparison. Or put `.when(pl.col("income").is_null()).then(None)` first. Assert that income has no missing values before classifying.

**C4. P1, and P0 when the data hold NaN. Missing checks do not see NaN.** *Measured.*
Where: polars-patterns.md:184-198 and logging-and-errors.md:268-300. Both use `null_count()` and `drop_nulls()`. In polars, NaN is not null. Test: welfare [1, NaN, 5, missing], equal weights. `null_count()` gives 1. `drop_nulls()` keeps the NaN row. The headcount comes out 1/3 instead of 1/2, because the NaN row sits in the denominator and is never "poor". NaN comes from 0/0, the log of a negative number, numpy, or `pl.from_numpy`. (`pl.from_pandas` turns NaN into null by default, *measured*.)
Fix: at load, turn NaN into null on float columns (`fill_nan(None)`), or make the input check fail when `is_nan().sum() > 0`. Do the same for weights.

**C5. P1. Lags, growth rates and running sums depend on row order.** *Measured.*
Where: polars-patterns.md:137-139 and polars-reference.md:114-115 use `.shift(1).over("id")`, `.pct_change().over("id")` and `.cum_sum().over(...)` with no sort. Test: rows for years 2022, 2020, 2021 in that order. The 2022 row gets no lag, and the 2020 row gets the 2022 value as its "lag".
Fix: `.over("id", order_by="year")` (present in polars 1.43, *measured*), or sort first.

**C6. P1. Grouped tables come out in a different order each run.** *Measured:* `group_by` without `maintain_order=True` gave 8 different orders in 8 runs on made-up data with 500 groups.
Where: every grouped example that is written or compared, such as package-decisions.md:40-42, polars-patterns.md:64-76, polars-reference.md:18, logging-and-errors.md:369. Writing such a table makes `cg.py repro` report that the two runs differ. Tests that compare whole tables become flaky.
Fix: `.sort(<keys>)` before any write or comparison, or `maintain_order=True`. In tests, `assert_frame_equal(..., check_row_order=False)`.

**C7. P1. `unique(subset=...)` keeps an arbitrary row.** *Measured* default `keep="any"`, `maintain_order=False`; the effect is *inferred*.
Where: polars-reference.md:19. A de-duplication can keep a different household record on each run.
Fix: sort, then `unique(subset=..., keep="first", maintain_order=True)`. Better, per P10: assert that the keys are unique and stop if they are not.

**C8. P1. The seed block does not seed polars.** *Measured.*
Where: project-setup.md:192-202 seeds `random` and numpy only. polars-reference.md:20 shows `df.sample(n=100)` with no seed. Test: after `random.seed(42)` and `np.random.seed(42)`, `df.sample(n=5)` gave 4 different results in 4 runs. With `seed=42` on the call, or `pl.set_random_seed(42)`, it gave the same result each time.
Fix: `seed=` on every polars draw. `random_state=` for scikit-learn. One `rng = np.random.default_rng(SEED)` passed to the functions that draw. Drop `np.random.seed`, which is the old numpy interface.

**C9. P1. `how="diagonal_relaxed"` hides changes in column types between survey rounds.** *Measured.*
Where: polars-patterns.md:279-285, which says it "casts mismatched types gracefully". Test: `year` stored as a number in one file and as text in another becomes text, with no warning. A later `year >= 2010` then fails. A weight read as text in one round would turn into text the same way, with no warning.
Fix: check each file against `SURVEY_SCHEMA` before stacking, then use `how="diagonal"`, which refuses mixed types.

**C10. P1. File list not sorted.** *Measured.*
Where: polars-patterns.md:282-283, `glob.glob(...)`. `cg.py repro` flags this line. Row order then depends on the machine.
Fix: `sorted(glob.glob(...))`, or give the pattern to `pl.scan_parquet`, which reads files in sorted order (*measured*).

**C11. P1. People or households?** *Inferred.*
Where: project-setup.md:300-301 says "one row per individual/household". logging-and-errors.md:236-300 uses the weight as it is. With one row per household, a headcount of people needs the household weight times household size.
Fix: the docstring states the unit of observation and that the weight must count people. This is P10's plan rule: state the unit, the weights and the population of each estimate.

**C12. P2. Merges: unmatched rows are never counted.**
Where: polars-patterns.md:89-110. `validate=` is taught, which is good. P10 also asks for row counts before and after, and for unmatched rows to be explained. *Inferred.* A full join returns both `id` and `id_right` (*measured*), so code that uses `id` gets missing values for rows found only on the right.
Fix: count unmatched rows with an anti join, then log or stop. Use `coalesce=True` on full joins.

**C13. P2. `pivot(..., aggregate_function="mean")` averages duplicates without a word.** *Measured:* two values, 1 and 3, for the same key become 2. Without the argument, polars raises an error.
Where: polars-patterns.md:126. Fix: leave `aggregate_function` out, so that duplicates fail.

**C14. P2. ID codes lose leading zeros.** *Measured:* `pl.read_csv` read the codes "01" and "02" as the numbers 1 and 2.
Where: the schema example (polars-patterns.md:208-241) covers year, welfare and weight only. Fix: read household, region and admin codes as text through `schema_overrides`.

**C15. P2. The tests teach silent fixes.** *Inferred.*
Where: testing-pytest.md:183-191 expects missing values to disappear and duplicate keys to be dropped. That contradicts P10's "fail loudly".
Fix: for missing weights and duplicate keys, expect an error with `pytest.raises`.

**C16. P2. Checks that almost never fail.** *Inferred.*
Where: `assert 0 <= result <= 1` at testing-pytest.md:168, 282, 295 and api-patterns.md:423 checks only the range. P4 treats this as a stand-in for a real check. The float comparison `== 2000.0` at testing-pytest.md:69 works only because the numbers are exact.
Fix: compare with an expected value worked out by hand or taken from an independent source, with a tolerance (`pytest.approx`).

**C17. P2. The logs hide the numbers they are meant to show.** *Measured* with loguru 0.7.3 and the skill's own format (logging-and-errors.md:30-35).
- `logger.info("Processing survey", country="ETH", year=2022)` prints only "Processing survey". The `key=value` pairs are stored on the side and the format never shows them. So the warning "Dropping null welfare rows" (logging-and-errors.md:291-295) prints without the number of rows or the share of weight dropped.
- A message that contains `{...}` together with keyword arguments raises KeyError.
Fix: add `{extra}` to the format, or use the standard `logging` module with the values in the message.

**C18. P2. Wrong claim that loguru captures standard logging "automatically".** *Measured:* a warning sent through the standard `logging` module did not reach the loguru output. loguru's README shows a handler class that is needed for this.
Where: package-decisions.md:137-138. Fix: delete the claim, or show the handler.

**C19. P2. Downloads that do not fail on an error page.**
- "`httpx` has an identical API to `requests`" (package-decisions.md:188) is not true. httpx does not follow redirects by default (`follow_redirects=False` in the httpx 0.28.1 source, *measured*).
- No example calls `raise_for_status()` (package-decisions.md:195-202; api-patterns.md:308-309, 318-326). An error page is then read as data. *Inferred.*
Fix: `raise_for_status()`, `follow_redirects=True` where needed, and a saved, dated copy of each download. `cg.py repro` flags network reads (P3).

**C20. P2. API endpoints that block the server.** *Inferred* from the FastAPI documentation.
Where: api-patterns.md:186-202 and 274 ("Use `async def` for endpoints") run blocking polars work inside `async def`. FastAPI's documentation says to use plain `def` for blocking code, which it then runs in a thread pool.

**C21. P3. Small errors.**
- "Growing list then `pl.from_records()` is O(n²)" (anti-patterns.md:15) is wrong: appending to a list is not quadratic. *Inferred.*
- `x = x or []` (anti-patterns.md:30) replaces an empty list the caller passed in. Use `if x is None: x = []`. *Inferred.*
- "A year read as text silently produces empty filter results, no error" (polars-patterns.md:204-206): polars 1.43 raises an error on such a filter (*measured*). The risk is real for joins and stacking, not for filters.
- Two different `compute_poverty_rate` functions (project-setup.md:292-318 and logging-and-errors.md:236-308). The 3-row docstring example of the first would fail the 100-row rule of the second. *Measured* by reading.
- `uvicorn src.api_name.main:app` (project-setup.md:237) should be `api_name.main:app`. *Inferred.*
- The API key is compared with `!=` (api-patterns.md:225). Use `secrets.compare_digest`. *Inferred.*

## 3. Efficiency

**E1. Size.** *Measured:* 9 files, 2,384 lines, 81,746 bytes (about 20,000 tokens, *inferred* at about 4 bytes a token). SKILL.md has 67 lines, well inside its budget of 500. The description is 893 characters, near the limit of 1,024, and it sits in the context of every session where the pack is installed.

**E2. What an agent reads per task.** *Inferred.*
- Analysis work: SKILL.md, polars-patterns.md and anti-patterns.md, which says "read before reviewing any output". That is 594 lines, about 6,000 tokens. Half of anti-patterns.md (async, FastAPI) does not apply to analysis.
- API work reaches about 1,700 lines.

**E3. About 300 lines repeat.** *Inferred* from the line ranges.
- The loguru test fixture: testing-pytest.md:207-221 and logging-and-errors.md:96-108.
- The FastAPI test fixtures: testing-pytest.md:128-169 and api-patterns.md:391-450.
- The API folder tree: project-setup.md:44-71 and api-patterns.md:9-37.
- Two nearly identical `pyproject.toml` blocks: project-setup.md:77-128 and 130-182.
- Profiling: logging-and-errors.md:313-344 and polars-patterns.md:295-332.
- The `fill_null(0)` warning, three times: anti-patterns.md:20, polars-patterns.md:184-198 and logging-and-errors.md:282-296.
- The async rules: anti-patterns.md:44-85 and api-patterns.md:272-357.
- polars-reference.md repeats most of polars-patterns.md.

**E4. Parts that cost context and change little.** *Guess* (no evals were run).
- The basic polars cheat sheet (polars-reference.md:3-116).
- General Python rules that ruff already enforces: `import *`, `== None`, `type(x) == int` (anti-patterns.md:31-36).
- The `.gitignore` template (project-setup.md:240-283) and the tours of profiling tools.
Cutting these and the repeats removes about 700 lines, close to 30%.

**E5. Balance.** *Inferred.* About 35% of the lines are web-API material: api-patterns.md (450 lines), the async rules and the FastAPI tests. SCOPE.md:3 and the plan's amendment of 2026-11-24 aim the plugin at analysts, not at application development. Keep this material, but load it only for API work.

## 4. Comprehensiveness: what a poverty economist or data engineer needs and does not find

**G1. P1. Survey weights and weighted statistics.** There is one weighted-mean line, and it is biased (C2). Missing:
- weighted means, totals and shares when data are missing;
- weighted quantiles (polars' `quantile` has no weights, *measured* signature);
- person weights versus household weights;
- standard errors under the survey design (strata, primary sampling units).
In Python, `svy` replaces `samplics` and says it matches R's `survey` package (*inferred* from its PyPI page, not tested). lang-r's `r-analytical/workflows/survey-analysis.md` (270 lines) is a model.

**G2. P1. Poverty and inequality measures.** FGT0, FGT1 and FGT2 averaged over the whole population with weights, a weighted Gini, and income shares. Each needs a small test against a reference value, using current lines and their PPP year. lang-r's `welfare-patterns.md` has the shape.

**G3. P1. Reading Stata `.dta` files.** The skill says nothing about it. Options: `pandas.read_stata` (its arguments `convert_categoricals`, `convert_missing` and `preserve_dtypes` exist, *measured* on pandas 3.0.5), `pyreadstat` (value labels, user missing values `.a` to `.z`, polars output) and `polars-readstat` (*inferred* from their documentation). Traps: Stata's extended missing values turn into NaN or null; labels versus codes; float precision.

**G4. P1. pandas at the boundary and in older code.** Many World Bank Python users and libraries (statsmodels, pyfixest, `read_stata`) still use pandas. Needed rules:
- `groupby` drops rows whose key is missing by default. *Measured:* in a 3-row example, half the weight vanished. Use `dropna=False`.
- Chained assignment does nothing in pandas 3 (*measured*).
- `merge(validate=..., indicator=True)` to check merges (*measured*: both exist).
- Text columns now have the `str` type.

**G5. P1. Testing analysis code as P4 asks.**
- Tolerances: `pytest.approx` and `assert_frame_equal(rtol=...)`.
- Before restructuring code, save the current outputs and compare old with new.
- Check results against an independent number: a Stata or R run, or a published PIP figure.
- Check that a warning was raised. pytest's `caplog` does not see loguru messages (loguru's documentation points to a replacement).

**G6. P2. Reproducible runs beyond `uv.lock`.**
- Commit `.python-version`.
- `uv sync --locked`.
- One command that makes all outputs, such as `uv run python run.py`.
- Notebooks run top to bottom by a command (`quarto render`, or `jupyter nbconvert --execute`); `cg.py repro` also scans `.ipynb`.
- No clock in outputs, and outputs written in a fixed order.

**G7. P2. Econometrics.** `pyfixest` ports R's fixest, with weights and clustered standard errors (its documentation). statsmodels and linearmodels are the other options. `r-analytical` uses fixest, so a user moving between R and Python needs this bridge.

**G8. P2. World Bank data APIs.** I found no official Python client for PIP; the search found only R's `pipr` and the API documentation (*inferred*). Give a short httpx pattern with `raise_for_status()` and a saved, dated copy of each download.

**G9. P2. World Bank chart style.** `r-visualization` says never to use `theme_minimal()` for GPID output. This skill uses it (package-decisions.md:69, 77). Whether a Python World Bank chart theme exists: not checked (*guess*).

**G10. P3. Data rules (P12).** Add one line: never log or print rows of microdata.

## 5. Fit with v2

**F1. Linter and validator.** *Measured.*
- Linter on the skill as it is: 0 errors.
- Validator on a draft pack: 1 problem, the glossary error at references/python-anti-patterns.md:99 ("manually"). It also gives 30 advisory notes, mostly "workflow", "test" and "module"; lang-r also keeps `workflows/` folders.
- Budget: 0 of 1,500 lines of pack tooling.

**F2. P1. Name and description.** Rename the folder and `name` (for example `py-shared`, or `python`); the name must match the folder and be unique in the hub. Rewrite the description the way `r-shared` does ("Read first for any Python work..."), in about 300 characters. Drop the v1 agent names (SKILL.md:3, 67), "ALWAYS load" and the print-and-logging trigger. Also drop "Copilot" (anti-patterns.md:3) and the v1 file `compound-gpid.local.md` in the `.gitignore` (project-setup.md:281-282); v2 keeps project settings in `.cg-docs/config.json`.

**F3. P1. The front page must say which file to read for which work.** The quick playbook (packs/core/cg/playbooks/quick.md:73) has the agent read the lead skill and load what it names. `r-shared` does this (r-shared/SKILL.md:10-25). Today SKILL.md is a list of links, plus "load whenever any .py file is open".
Fix: "for analysis read X and Y; for tests read Z; for an API read W", followed by the short base rules.

**F4. P1. Fold in v1's Python instructions, minus the repository-only lines.** Plan section 7 sends v1's "language instructions" to the language packs, and `r-shared` absorbed `r.instructions.md` (r-shared/SKILL.md:12). v1 has `.agents/instructions/python.instructions.md` (128 lines).
- It contradicts the skill on logging: its line 92 says "Use `logging` module instead of `print()`".
- It holds rules about the hub's own repository that must not go into a user pack: lines 27-38 (the Pester suite and `scripts/tests/`), lines 94-95 and 122-126 (links to v1 `.cg-docs` solutions, and `secure_fs`).

**F5. P1. Work with the core's checks.** Teach the forms that `cg.py repro` looks for: `uv.lock` committed; seeds (but see N1); `sorted()` around file lists; outputs in a fixed order before they are written; no clock in outputs; a saved copy for every download. Add the Python lines for the project's verification profile:
- Run: `uv run python <entry>.py`.
- Doctor: `uv sync --locked`.
- Checks: `uv run pytest`, with no `--exit-zero` and no `python -O`. The core flags both as checks that cannot fail, and `-O` also strips `assert` lines.

**F6. P1. Files the hub needs.**
- `pack.json` with the six keys, and empty `lenses` and `tracks`, like lang-r.
- `.claude-plugin/plugin.json`.
- One entry in `.claude-plugin/marketplace.json`.
`install.py` already names lang-python in the "developer" profile (install.py:37) but not in "economist" (install.py:36). Setup already proposes lang-python for `.py`, `.ipynb` and `pyproject.toml` files (playbooks/setup.md:24).

**F7. P2. Split into several skills? I recommend not now.** *Inferred.* One skill whose SKILL.md sends the agent to files grouped by kind of work (analysis, testing, API) gives the same loading per task. The guide loads through the lead skill, not through descriptions: ADR 0003, change of 2026-11-25, records that descriptions alone loaded no R skill in 15 sessions. This also matches plan section 6.1: port close to as-is, and consolidate later only where tests of routing show collisions.
If the maintainer prefers the lang-r shape (`py-shared`, `py-analytical`, `py-testing`, `py-technical`), cut two cross-file links first. api-patterns.md:367 points to logging-and-errors.md, and testing-pytest.md:231 points to project-setup.md. After a split these links would cross skill folders, which ADR 0003 rule 4 and the linter forbid.

**F8. P3. No lens is needed for 3.1.** lang-r has none, and the core's general data lens already covers weights and merges.

## 6. Recommendation

**Port with edits.** Not as it is: the P0 items would teach wrong poverty numbers, and P10 makes a silent wrong result a P0 that blocks everything. Not a rewrite: the structure, the tools and most patterns are sound and current.

Inside task 3.1 (about one build session plus a review; *guess*):

1. Fix C1 to C3 (P0) and C4 to C11 (P1).
2. Replace the poverty lines with 2021 PPP named constants (R1). Fix R2, R3, R5 and R6.
3. v2 fit: rename, rewrite the description, write the front page with its routing and the base rules taken from `python.instructions.md` (F2 to F5), add `pack.json` and the manifests (F6), and fix the glossary word (F1).
4. Cut the repeats and the low-value parts (E3, E4). Put the API material behind the routing (E5). Expected size: about 1,500 to 1,700 lines.
5. Apply the maintainer's answer to Q1 (logging).

In a follow-up issue in milestone M3 (about one session; *guess*): G1 to G5 first, then G6 to G9.

## Questions for the maintainer

- **Q1. Logging.** Keep loguru as the rule, or use the standard `logging` module by default? I recommend `logging` for packages and scripts, with loguru allowed in applications. It removes a dependency, matches line 92 of the v1 instructions, and loguru's own documentation asks libraries not to add handlers.
- **Q2. pandas.** Keep "never pandas for new code"? I recommend keeping polars as the default and adding a short pandas 3 safety section (G4). A setting like lang-r's `r-syntax` only if users ask for it.
- **Q3. Split.** Four skills now, in the lang-r shape, or one skill with routing? I recommend one skill now (F7).
- **Q4. Domain content.** G1 to G5 inside 3.1, or in a follow-up issue? I recommend a follow-up issue, so that 3.1 stays close to as-is apart from the fixes.
- **Q5. Install profile.** Add lang-python to the "economist" profile? I recommend leaving it out, since setup proposes it whenever it finds `.py` files.

## Noticed but not touching

- **N1. A gap in the core's seed check.** `cg.py repro`'s Python seed rule is at packs/core/cg/scripts/cg.py:197-200. I ran its own regular expression (*measured*):
  - it raises a false alarm on `df.sample(n=100, seed=42)`;
  - it raises no alarm on an unseeded polars `df.sample` when `random.seed` or `np.random.seed` sits above it, which is exactly what this skill teaches (C8);
  - it does not recognize `pl.set_random_seed(42)`.
  This is worth a core issue.
- **N2. The R pack has the same out-of-date lines.** r-analytical/workflows/welfare-patterns.md:44-47, 67, 118, 171; r-analytical/references/r-analytical-anti-patterns.md:16, 28, 60, 65; r-analytical/references/quarto-research.md:39, 77.
- **N3. mai-python.** `~/.agents/skills/mai-python` uses `requests` and exact pins, while this skill bans `requests` in new code (package-decisions.md:186). Its purpose is different (connecting to mAI Factory), and the overlap is small (both use uv). No real conflict.
- **N4. Security rules in v1's instructions.** v1's `python.instructions.md` has security rules about the hub's own tooling (urllib redirects, path containment, `secure_fs`). They may belong in CONTRIBUTING or the maintainer pack, not in lang-python.

## Checks run

| Check | Command | Exit code | Verdict |
|---|---|---|---|
| Linter | `python3.14 -I -B tools/lint_skills.py <skill folder>` | 0 | verified, 0 errors |
| Glossary | `python3.14 -I -B tools/check_glossary.py --notes <skill folder>` | 1 | not verified: 1 error, 30 notes |
| Validator | `python3.14 -I -B tools/validate_pack.py <throwaway copy with draft pack.json>` | 1 | not verified: 1 problem, the glossary error |
| Budget | `python3.14 -I -B tools/check_budgets.py --pack <throwaway copy>` | 0 | verified: 0 of 1,500 lines |
| Probes on made-up data | `probe_polars.py`, `probe_polars2.py`, `probe_pandas.py`, `probe_loguru.py`, `probe_seed.py`, `probe_repro.py` | ran to the end | results quoted above |

The probe scripts are in `/private/tmp/claude-502/-Users-acastanedaa-Library-CloudStorage-OneDrive-WBG-Documents-projects-WBG-GPID-compound-gpid/f759758d-4e10-4f84-a887-7f16e68fc914/scratchpad/probes/`. That folder is temporary; ask if they should be kept. Each one runs with `-I`, through the Python version named inside it.

**Assumptions** (what changes if wrong):
- The draft `pack.json` used the hub's core version, 1.99.0.9000, for `requires-core`. If wrong, only the validator line could change.
- The package versions in the uv cache stand for "current": polars 1.43.2, pandas 3.0.5, loguru 0.7.3, httpx 0.28.1, starlette 1.6.0. With older pinned versions, R2 and the `order_by` fix in C5 may not apply.
- Tokens are estimated at about 4 bytes each.

**Not checked:**
- How ruff and pyright behave on the examples.
- Running the FastAPI examples.
- The APIs of svy, samplics, pyreadstat and polars-readstat.
- Whether a Python World Bank chart theme exists.
- pytest-asyncio 1.x.
- Whether the edits change agent behavior; no evals were run.

## Sources

- World Bank, June 2025 update to global poverty lines: https://www.worldbank.org/en/news/factsheet/2025/06/05/june-2025-update-to-global-poverty-lines
- uv, managing dependencies: https://docs.astral.sh/uv/concepts/projects/dependencies/ ; locking and syncing: https://docs.astral.sh/uv/concepts/projects/sync/
- pytest changelog: https://docs.pytest.org/en/stable/changelog.html
- FastAPI, concurrency and async: https://fastapi.tiangolo.com/async/
- loguru recipes: https://loguru.readthedocs.io/en/stable/resources/recipes.html ; README: https://github.com/Delgan/loguru/blob/master/README.md
- pandas 3.0.0 what's new: https://pandas.pydata.org/docs/whatsnew/v3.0.0.html
- plotnine geom_line: https://plotnine.org/reference/geom_line.html
- Python versions: https://devguide.python.org/versions/
- pyfixest: https://py-econometrics.github.io/pyfixest/ ; svy: https://pypi.org/project/svy/ ; samplics: https://samplics-org.github.io/samplics ; polars-readstat: https://pypi.org/project/polars-readstat/ ; pipr: https://cran.r-project.org/web/packages/pipr/index.html
- Local package sources (read only): the uv cache at `~/.cache/uv/archive-v0/` (polars 1.43.2, pandas 3.0.5, loguru 0.7.3, httpx 0.28.1, starlette 0.48.0 and 1.6.0).
