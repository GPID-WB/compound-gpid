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

- 2026-12-16 (#283): the pins of agent-skills and mattpocock/skills moved, as rule 5 says, from `e997ac5` (0.6.18) and `d653911`. A review on 2026-12-15 read each source from its old pin to its newest commit: what 2.0 takes is #283, what waits for after 2.0 is #284, which also lists what was looked at and not taken. A whole source moves, not a pin for each file, since the review covered all of it. A file derived before keeps in `derived-from` the commit it was read at. The pin of pstack stays at `ca782ed`: nothing is taken from its newer commits yet. The three licenses did not change between the old pins and the new ones.
