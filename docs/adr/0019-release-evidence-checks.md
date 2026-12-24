# ADR 0019 · Checking release evidence against the December amendment

18 December 2026. Coordinator decision under [ADR 0016](0016-budgets-are-a-signal-to-look.md), pending independent review.

The old programs checked 25 tasks, treated the final name as a pilot prerequisite and missed 12 documented acceptances. The [current order](../../.cg-docs/release/2.0.md) changes all three. The hub tooling limit rises from 2,150 to 2,546 lines. The test limit formula and all core limits stay unchanged.

- The listing program adds 60 lines net. It reads the current table and checks complete dates, distinct task and issue identities, the order field and GitHub links. The previous date check could pass an incomplete list.
- The pilot and acceptance program adds 336 lines net. It checks the earliest start, dated response and conditions, both assistants' trial results, the change of acceptance rule and the original review, report and run records. An unverified claim of success cannot replace the underlying evidence.

The programs share the date reader. The trial uses the runner's existing check list and scoring rule. The older approval reader stays because six earlier decisions still rely on it. We kept the work in the release tools so it adds nothing to an installed guide. Reverting this change requires checking each amended condition against its evidence before relying on the older programs.

**23 December 2026, #252.** The hub tooling limit rises by 113 lines, to 2,659, under ADR 0016. `install.py --remove-v1` used to delete a copied version 1 folder whole, with any file the user had added or changed in it. It now compares each file with version 1's own checksums, goes on after a file it cannot remove and keeps the proof for a second run. It names the files that only version 1's `cg-unlink` can take out, the files it finds inside version 1's folders that may be the user's, and the links it cannot follow. This list helps to find files; it proves no folder empty of them, so neither the installer nor the guide advises deleting one. Seven of the lines came with the first build, 78 with the fixes of its first review and 26 with those of the second, and 2 with a broken link that Python 3.9 on Windows cannot follow.
