# Compound GPID

New here, on Windows? Start with the one-page start: [docs/v2/start.md](docs/v2/start.md).

> [!NOTE]
> This is branch `v2`, the test version of Compound GPID 2.0. You can install it and try it; commands and pages can still change until the release. The [release plan](.cg-docs/release/2.0.md) says what is left.
> Version 1 is on branch `main` and frozen on branch `v1`; its install instructions are in the README there. The public website shows version 1.

Compound GPID helps analysts (economists, researchers and data scientists, and the people who build their packages, pipelines and dashboards) use a coding agent and still own and understand what gets built.

You type `/cg brainstorm` to agree on what you want, `/cg plan` to approve how, and `/cg work` to have it done and checked. The project keeps the record. For a small change, type `/cg` and what you want.

Version 2 is a hub of packs. Everyone installs the core pack; language, research and other packs are added when needed. Every pack is a set of skill folders in the open Agent Skills format, so the same files work in GitHub Copilot, Claude Code, Codex and Kilo, and no coding agent is the base.

The optional `roadmap` pack lets the human ask to add an idea or show the roadmap. A Python script keeps `roadmap.json` in the project folder.

## What is here

| Path | What it is |
|---|---|
| `packs/` | One folder per pack. `packs/core/cg/` is the core pack's lead skill: the guide, its playbooks, the principles and the plugin glossary. |
| `.claude-plugin/marketplace.json` | The pack index, read by `install.py`. It is also a valid Claude Code marketplace, but that is not a supported way to install. |
| `install.py`, `docs/install-block.md` | The installer, and the one install text. |
| `tools/` | Checks run in CI, and the version sync. |
| `docs/adr/` | Decision records: one file for each design choice, with its reasons. |
| `docs/v2/HANDOFF.md` | Where the build stands and what comes next. |
| `SCOPE.md`, `.out-of-scope/` | What belongs in core, the size budgets, and ideas already set aside. |
| `.cg-docs/` | This project's own plans, reviews and solutions, from version 1 on. |
| `spike/` | The host test kit used for ADR 0001, and the gate kit. |
| `evals/planted/` | The planted violations of each verifier, and the script that gives a lens its planted project through a coding agent (ADR 0009). |

[Start here](docs/v2/start.md) for a first task. See [how it works](docs/how-it-works.md), the [reference](docs/reference.md) and the [acknowledgements](docs/acknowledgements.md).

## Credits

Compound GPID builds on Every's Compound Engineering and adapts ideas from addyosmani/agent-skills, mattpocock/skills and cursor/plugins (pstack). The Stata and R packs hold text from dylantmoore/stata-skill and posit-dev/skills. See `docs/adr/0002-sources.md` and `THIRD_PARTY_NOTICES`.

## License

MIT, see `LICENSE`. Text adapted from other projects keeps its own notice in `THIRD_PARTY_NOTICES`.
