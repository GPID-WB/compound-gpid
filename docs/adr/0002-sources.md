# ADR 0002: Sources Compound GPID 2.0 is based on

Date: 2026-11-24. Status: accepted.

## Decision

Compound GPID 2.0 adapts ideas from three open-source projects. We write our own versions for World Bank work; we do not copy their skills. Each derived file names its source so that credit is exact.

## Pinned sources

| Project | Author | Version | Commit | License |
|---|---|---|---|---|
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Addy Osmani | 0.6.19 | `57d90c8b288b6d87787e6451f24af6e095ef4488` | MIT |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Matt Pocock | 1.3.2 and changes not yet released | `4cf254eb8ad1036500595515332f8b3030c25cce` | MIT |
| [cursor/plugins](https://github.com/cursor/plugins), `pstack/` | Lauren Tan | 0.15.48 | `ca782ed8b3c2c521cead8e1720d55c3a5dbf2347` | MIT (`pstack/LICENSE`) |

Compound GPID also continues to build on Every's Compound Engineering, credited in `docs/why-compound-gpid.md`.

The maintainer keeps a local clone of each project beside this repository, under `projects_WBG/contributions/` (`agent-skills`, `skills`, `plugins`).

## Rules

1. **Read before adapting.** Read the source file in full, at the pinned commit, before writing the file derived from it.
2. **Name the source.** Every derived file carries a `derived-from` field: `owner/repo@commit:path`, several separated by `; `.
3. **Generate the credits.** `CREDITS.md` and the site's acknowledgements page are built from the `derived-from` fields (task 7.2), so they cannot drift from the files.
4. **Keep the notices.** `THIRD_PARTY_NOTICES` reproduces the three license texts. It is built by copying the license files, never typed.
5. **Moving the pin.** Each quarter, diff each source from its pinned commit, decide through the adoption ledger what to adopt, then update this table.

## What is adopted

The working ledger is `docs/adoption-ledger.md`: one row per source component with a verdict, the target in this repository, what changes, and a status.

## Check

Every `derived-from` path in the principle files (then in `skills/cg/principles/`, now `packs/core/cg/principles/`) was checked against the local clones on 2026-11-24: 48 sources, all present.

## Changes

- 2026-12-16 (#283): the pins of agent-skills and mattpocock/skills moved, as rule 5 says, from `e997ac5` (0.6.18) and `d653911`. A review on 2026-12-15 read each source from its old pin to its newest commit: what 2.0 takes is #283, what waits for after 2.0 is #284, which also lists what was looked at and not taken. The rule applied: a source's pin moves, whole, once something is taken from the range the review read (D297, #284); a file derived before keeps in `derived-from` the commit it was read at. So the pin of pstack stays at `ca782ed`, though the review read it too: nothing is taken from its newer commits yet. The six points of #284 are rows of the adoption ledger with status `open (#284)`, so the next diff from a moved pin, which no longer shows them, loses none. Looked at and not taken, as #284 lists: the sources' changes to code review, to commits before review, to fresh contexts for subagents, to handoff documents, to version files and to decision records, which are covered here or do not fit an audit trail, and skills we do not use. The three licenses did not change between the old pins and the new ones.

- 2026-12-23 (#253). For a language skill the source field covers its whole folder. Two outside sources came through version 1. Their LICENSE files are in THIRD_PARTY_NOTICES.
  - Dylan Moore, `dylantmoore/stata-skill@769c111bfac9e7023f30cb2cd1e303f092128bb5:plugins/stata/skills/stata/`. All 58 files added in c1df0b5d match byte for byte. LICENSE is a disclaimer. It says the material is "derived in part from Stata's official documentation and community package documentation" and "The author does not claim copyright over this material". Earlier on the first release day (6 February 2026) the file held the MIT licence, then CC0. The maintainer must decide whether 2.0 may redistribute this text.
  - Posit PBC, MIT, Copyright (c) 2025 Posit PBC. In r-testing, 79 of 758 long lines match `posit-dev/skills@73781cb1124df0b034e399655de77bedf5306c23:r-lib/testing-r-packages/`. The plan of 7 April 2026 credits patterns from unmerged pull request 43, `posit-dev/skills@416ab0c22ef4ad173d7e3a1c5aba04ffdb448c4b:tidyverse/tidy-r/`. No identical lines longer than 25 characters were found in r-tidyverse.
  - The local project is the Global Poverty & Inequality Data team’s work (MIT, see LICENSE). Every’s Compound Engineering is MIT, Copyright (c) 2025 Every (`EveryInc/compound-engineering-plugin@a9f6d530d4446d805a3100387dedd86268d7e695`, the commit `docs/why-compound-gpid.md` names). General practice has no single author or repository.
