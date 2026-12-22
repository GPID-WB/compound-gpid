# The research track: what each stage checks, and when it asks the researcher

Draft of 22 December 2026 for the maintainer's decision (#294). It becomes the text of `packs/research/cr/playbooks/research.md` once agreed.

## The rule

The researcher makes every choice of method. The plugin explains the options and what each one would change, records the choice, and checks that the work follows it.

The plugin asks at the stops the guide already has. It adds none:

1. **The intent**, at the end of the brainstorm: what is studied.
2. **The plan**: how it is studied.
3. **An action that cannot be undone**, or data nobody has cleared.
4. **The final report**: what was found, and whether the researcher agrees.

## The stages

| Stage | It checks | It asks the researcher | At which stop | Skills | Reviewer lenses |
|---|---|---|---|---|---|
| Scope | The question, population, unit, outcome, comparison and period are written down, and what the answer may be used for | Which question, whose results, what a useful answer looks like, and any choice that favours one group over another | Intent | research-scoping | research-integrity |
| Evidence | Each source is allowed, has a version, and supports the claim it is cited for; the data cover the population | Which sources count; what to do with missing or doubtful data | Intent; plan for data rules | evidence-provenance, research-eda | provenance-audit |
| Theory | The mechanism and its assumptions are stated; each equation matches the code | Which assumptions they accept | Plan | mathematical-derivation, theory-data-dialogue | mathematical-verification |
| Method | What is estimated is named; the design can identify it; weights, sample and standard errors fit how the data were collected | The estimator, the weights, the sample, the standard errors, the main specification and the alternatives, and what result would change their mind | Plan | identification-strategies, structural-econometrics, ml-economics, measurement | identification-audit, econometric-reasoning, ml-methodology, measurement-integrity |
| Execute | The code does what the plan says; every estimate that was run is logged; seeds are set | Nothing new. See "When the data disagree with the plan" | None | research-integrity, and the method's own skill | research-integrity, specification-analysis |
| Verify | The number is computed again in a second way; the diagnostics the design needs are there | Nothing new | None | symbolic-verification, research-integrity | those of the method, in the review |
| Communicate | Each number in the text matches its output; cause is not claimed for a description; limits and uncertainty are stated | Whether they agree with the result and its wording | Final report | academic-writing, publication-output | academic-writing, publication-output |
| Maintain | Someone else can rerun it from the instructions | What may be shared, and under which rules | Plan; again before anything is published | replication-standards | replication-package |

## When the data disagree with the plan

A check may fail during the work: the groups differ before the programme, the instrument is weak, a variable is missing for half the sample. The plugin then:

- does not switch to another method, and does not drop the check;
- finishes the work that does not depend on it;
- marks the result as not supported, says why, and lists the options with what each would change;
- asks in the final report. A change of method is a new version of the plan, with its own yes.

## Where research-evidence fits

It serves the Evidence stage, and Communicate when a text cites documents. The pack uses it when it is installed. When it is missing and the study reads documents, the pack says so once, gives the one command that installs it, and goes on with its own record of sources. It never installs it by itself (the maintainer's decision of 1 December 2026).

## What changes in the pack

1. The table above replaces the one in `research.md`, so that the stops and the lenses are visible.
2. `research.md` gains the rule for a failed check.
3. The message and the install command for research-evidence are added.

Not checked yet: whether both assistants follow the table in a real run. The trial study of #294 shows that.
