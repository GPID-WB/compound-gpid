# The last reviews of #238 and #240, published on 26 December 2026

C138 asks for proof that a fresh reviewer left no P0 and no P1 open before an issue closed. For these two issues the coordinator had the verdict before the close and never published the reviewer's own words. They are here, copied from the session records on the coordinator's machine, with the times those records hold. Local paths are left out. GitHub does not vouch for these times. What GitHub does vouch for is in the last column of the table: the run of `v2 checks`, the report at that run's commit, and the acceptance comment, each dated before the close.

| Issue | Closed (UTC) | Reviewer's verdict (UTC) | What GitHub dates before the close |
|---|---|---|---|
| #238 | 2026-12-20T05:33:55Z | 2026-12-20T05:16:10Z | run `50584419615` on `8a1de8d6`, green at 05:22:30; run `50585202435` on `4e15cafd`, green at 05:33:30, whose report says that re-check 8 found no P0 or P1; the acceptance comment, 05:33:54 |
| #240 | 2026-12-21T06:41:00Z | 2026-12-21T06:28:29Z | run `50743044001` on `e4c3160a`, green at 06:39:49; the acceptance comment, 06:40:59, which says that a fresh review leaves no P0 and no P1 open |

## Review of #238, re-check 8

- Reviewer: a fresh Codex session, `gpt-6.2-sol` at high effort, which built none of it
- Reviewed commit: `8a1de8d6`
- Asked: 2026-12-20T05:09:38Z
- Answered: 2026-12-20T05:16:10Z
- Verdict: no P0 and no P1 open

The review file's first line reads "P0: 0, P1: 0, P2: 4, P3: 0". It then says: "I reviewed commit `8a1de8d6` against `f8200f91`. The four examples from re-check 7 now give the right answer. All six saved waits get their yes. I found three new wording faults and one remaining limit in the possible-block rule. Each is P2 under D469 because the wording was made for this review and I found no matching wording prescribed by the guide." The four P2 stay open as known limits (D476). SHA-256 of the whole file, which is kept outside the repository: `45bec4ac1845d2a2b21f094c1312c926e21bb6558cce00e613fd515760e2b52b`.

After `8a1de8d6` only records changed before the close (`4e15cafd`).

## Review of #240, the check of the fix of X1 and X2

- Reviewer: a fresh Codex session, `gpt-6.2-sol` at high effort, which built none of it
- Reviewed commit: `af0a8da4`
- Asked: 2026-12-21T06:27:33Z
- Answered: 2026-12-21T06:28:29Z
- Verdict: no P0 and no P1 open

The check before this one had found X1 (P0) and X2 (P2) in the `sunab()` example, and the report stops there (D505). This check read their fix. The whole answer:

> **Verdict: accept.** Commit `af0a8da4` introduced no new errors in the reviewed lines.
>
> - **X1 fixed.** The coordinator's script and independent R checks confirmed that `Date` and `POSIXct` values in either column stop with "period and first_treated must be numbered periods."
> - **X2 fixed.** Text and factor values in either column stop with the same message.
> - Integer and double periods recovered the true effect of 2, both for periods starting at zero and for calendar years after dropping the cohort treated before the panel began. Monthly dates converted with `year * 12 + month` also recovered 2 across a year boundary. The coordinator's script estimated 2.01 with simulated noise.
> - Research tests: 13 passed. Skill checks: 32 folders, zero errors.

The brief defined "accept" as "no P0 or P1 open in this scope". After `af0a8da4` only records changed before the close (`e4c3160a`).
