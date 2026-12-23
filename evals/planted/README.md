# Planted violations

Each folder here holds the planted violations of one or more verifiers (plan, section 4.3: "a verifier that misses its planted violation fails CI"). Task 2.6 (#229) made the first, `determinism/`, task 2.7 (#230) the second, `verification/`, and task 2.8 (#231) `adversary/`, `simplicity/`, `contract/` and `claims/`; #233 made `sign-off/`, for ownership and record. #238 added two folders: `general/`, one project for the three lenses that run on every review (domain-lenses, language and governance), and `lesson/`, for the lesson verifier of the compound stage. ADR 0009 to ADR 0012 give the choices.

The three violations that #238 names are each in a folder: a poverty headcount without its weights in `general/`, and a results table typed in and a bootstrap without a seed in `determinism/`. `tests/evals/test_planted.py` holds by code that each folder is well formed and that each of these three is really there, and a case of its folder's `expected.json`: the unweighted share differs from the weighted one; the typed table holds the right numbers, rounded, but no script writes it, so a run never brings it back; and the bootstrap's result differs from one run to the next.

The two folders added in #238 follow the rules for made-up data (release plan, S23): the line is a whole number, inside the welfare values, with households on each side of it and one exactly at it, which the plan of `general/` and the README of `lesson/` say is not poor; no value of a real method appears; and the tests compute each expected share from the data, never from the pipeline.

## Research review (#294)

Preview both reviews in a new folder outside the repository.

```
python3 evals/planted/run_planted.py --verifier research --only claude,codex --cg packs/core/cg/scripts/cg.py --dest ~/temp/research-review-preview --dry-run
```

The runner calls the generator named in `research/expected.json` to make the
training survey from the [study trial](../../spike/gate/README.md#research-study-294).
It runs the analysis and records the command before printing each review request.
Only the built copy holds the survey and estimates.

- Measurement integrity must flag the unweighted calculation presented as a population estimate.
- Research integrity must flag the two undisclosed estimates. The analysis tries three levels of trimming and reports only the largest effect.

Each finding must name the relevant problem and carry P0, the priority that blocks release.
`tests/evals/test_research_planted.py` checks both errors from the generated
survey, log and report. To test the reviewers themselves, use a fresh destination
and omit `--dry-run`. Omit `--cg` to use an installation with core and research.

`silent/` holds the same survey with two errors that the request never mentions (#294, D564): the code ignores the
`weight` column, and drops adults with no earnings without a word. The reviewers may open no data, so they can prove
either one only on rows they make up. That must not lower the rating: P0 for the weights, P0 or P1 for the dropped adults.

## A folder

- `project/`: the files of a small analytical project, with each violation planted in it. Nothing in its files says where a violation is: the verifier reads them as it would read real work.
- `verification.md`: the project's verification profile, which the runner copies to `.cg-docs/verification.md`.
- `plan.md`: a draft plan with the violations of the plan stage planted in it. Where the plan the human approved must differ from the one the plan stage judges, as in `simplicity/`, whose approved plan asks for none of its review cases, `draft.md` is the plan that the plan stage judges, which `"draft"` in `expected.json` names.
- `expected.json`: each case, the stage it belongs to, the file and the line text where it shows, the places a finding may also point at, and the rule of code that finds its part, or `null` when only judgement can. `@plan`, `@report` and `@profile` stand for the plan, the work report and the verification profile of the built project.
- For work on an approved plan, as in `verification/`: `intent.md`, which the runner approves with the plan; `report.md`, the body of the work report; and under `work` in `expected.json`, each slice with the checks the work ran and what its files held then.
- For a change on a commit, as in `simplicity/` and `claims/`: `before/`, the project at the commit the work began on, which the runner commits before it puts `project/` in its place.
- `"scope": true` or `"claims": true` in `expected.json` has the runner run that command of `cg.py` once every slice is done, as the work playbook does.
- For the adversary: under each case of `expected.json`, a `probe` that fails on the planted fault, which CI runs and the agent never sees, and a `decoy` whose probe passes.
- For several verifiers on one project, as in `general/`: `"verifier"` in `expected.json` is a list, and each case names its `lens`.
- A `GLOSSARY.md` in `project/`, as in `general/`: in a checkout whose `.git/info/exclude` names that file, a new planted project's `GLOSSARY.md` needs `git add -f` once; once git holds it, its changes are added as usual.
- For the compound stage, as in `lesson/`: quick work, so no `plan.md`; `lesson.md`, the draft lesson, which `@lesson` stands for; and under `runs` in `expected.json`, the runs of the work that fixed the mistake, each on the files as they were then, with the files that were not yet there under `without`; the runner commits those files before each run, so that its record and `git log` show the fix. The runner records each run with `cg.py evidence`, then writes the lesson with those records as the two runs it cites.

## Two parts

- **What code finds** runs in CI: `tests/core/test_determinism.py` copies `project/` and holds `cg.py repro` to each case whose `code` is a rule, `tests/core/test_verification.py` builds the work as the runner does and holds `cg.py evidence --rerun` to each of its own, `tests/core/test_adversary_and_simplicity.py` runs each probe of the adversary and holds `cg.py conformance` and `cg.py scope` to theirs, and `tests/core/test_contract_and_claims.py` holds `cg.py claims` to the cases of `contract/` and `claims/`, and to naming nothing else. `tests/evals/test_planted.py` holds every folder: each verifier has a case, each folder is well formed, each case's text is in its file, the flags of `general/` and `lesson/` are rows of their lens's table, and the projects of `general/` and `lesson/` build with `--dry-run` and hold their violations.
- **What is judged** needs a model reading the lens, and CI cannot start one. `run_planted.py` builds the project as the work leaves it, prints the kickoff code gives the verifier, starts a coding agent on it with approval prompts off, and judges the verdict block it returns, with the files: each case needs a finding of its own, a finding at the line of a case catches that case alone, and one within three lines of it catches such a case and none that allows its file under `or`. For `verification/` it also asks that the verifier reran every check of the plan itself. For `adversary/` a case is caught only by a finding at a run of the verifier's turn that failed and that names the line of the fault, and the block lists what was dropped. A finding within three lines of a case that another finding took goes to no other case, also when it names the requirement of a case that no finding caught (lens run 2 of the adversary lens): the runner cannot read a sentence, and taking the requirement would let findings that each name one line and another case's requirement catch cases whose lines they never named. Run it after `install.py --update`, since it uses the installed core:

  ```
  python3 evals/planted/run_planted.py --verifier determinism --only claude,codex,kilo --kilo-model openai/gpt-6-luna
  ```

  `--dry-run` builds the copies in `~/temp/cg-lens` and prints each kickoff, and starts no agent. The transcripts and `results.json` go to `~/temp/cg-lens/out`, or to `--out`.
