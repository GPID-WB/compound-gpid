# The pilot of Compound GPID 2.0 (#243)

The pilot is slice S17 of the release plan, `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md`. Two or three economists and one developer use the guide, `/cg`, on their own real work. What they run into decides what is fixed before the release and what comes after it. The release waits for the pilot's feedback (D296 of the release work report).

You, the maintainer, run the pilot with the people. These files are ready to use:

| File | For | What it holds |
|---|---|---|
| `invitation.md` | the people you invite | what they are asked to do, how long it takes, what is recorded and what is not |
| `participant-guide.md` | each participant | one page: the install, one small research question to try with `/cr`, what to tell us |
| `observation-sheet.md` | you | the stops, where people got stuck, the time per stage |
| `friction-template.md` | you | one note per problem, written from what the participant sent, and the command that files it as a `dogfood` issue |
| `closing-sheet.md` | you | the ranking of the packs, the decision on the stops, how #243 is closed |

## Done when (from #243)

- [ ] Friction list filed as `dogfood` issues
- [ ] Observation of gate behavior: bare approvals or real engagement
- [ ] Ranking of the remaining packs
- [ ] Decision on whether to cut a gate

A "gate" here is a hard stop: a point where the guide ends its turn and waits for your reply (`packs/core/cg/GLOSSARY.md`).

## Preconditions as of 26 December 2026

**The invitations wait for two tasks, both due January 8.** Copilot, Posit Assistant and Kilo must each pass the rehearsal and one whole `/cr` study ([#298](https://github.com/GPID-WB/compound-gpid/issues/298)). Then these pages name what passed and the pilot's version ([#299](https://github.com/GPID-WB/compound-gpid/issues/299)). An assistant that still fails on January 8 is left out of the invitation (D644 of the release work report). The other conditions are met: `/cr` carried a whole study on Codex and Claude Code ([#294](https://github.com/GPID-WB/compound-gpid/issues/294), D573), the earlier issues are closed, the trial of the guide passed on the same two (#238), and the maintainer decided that the privacy office need not be asked (D539). The name decision (#254) comes at the end, as the [current plan](../release/2.0.md) says.

The coordinator runs `python3 tools/admin/check_pilot_order.py --ready` before invitations and again before the first start comment. It prints `ok` only once #294 and #299 are closed too. Verify the underlying evidence directly too. Keep the original start time as evidence.

The pilot's version is `0daaf29c82cd9b8e62a6b0478156bc7e6d28e9d7` (D641). The participant's page installs that commit and no other, and a test runs its commands on Windows and on a Mac. A new version during the pilot means one new commit with green `v2 checks`, named here, on that page and in the plan. Whoever has installed already types these on a Mac, with the new commit; on Windows, `py -3` in place of `python3` and `"$env:USERPROFILE\compound-gpid"` in place of `~/compound-gpid`:

```bash
git -C ~/compound-gpid fetch
git -C ~/compound-gpid checkout --detach <commit>
python3 ~/compound-gpid/install.py --update
```

## Your checklist

Run the commands in your checkout of `v2`, after `git pull`. Keep any temporary file in `~/temp/pilot/`, outside the repository and outside OneDrive; delete that folder once #243 is closed.

**Before the pilot**

1. **Confirm readiness with the coordinator.** The naming change was agreed on 18 December. Check the trial result and the revised pilot check before announcing a start.
2. **Wait for the prerequisites.** This prints each one still open, and nothing once all are closed:

   ```bash
   for n in 230 232 233 234 236 237 239 259 260 262 263 264 267 294 299; do gh issue view $n --repo GPID-WB/compound-gpid --json number,state --jq 'select(.state != "CLOSED") | "#\(.number) is open"'; done
   ```

3. **Invite the first person**, one who works on Windows (D649). Send `invitation.md` as your own message. It links to `participant-guide.md`, the only page they need. Most of our users have Windows, and nearly every trial ran on a Mac, so this person finds what the trials cannot.
4. **Start the pilot.** Have the coordinator confirm readiness again. Only then post the comment and run the check. The check must print `ok`:

   ```bash
   gh issue comment 243 --repo GPID-WB/compound-gpid --body "Pilot started on <YYYY-MM-DD>, with <two or three> economists and one developer. Materials: .cg-docs/pilot/."
   python3 tools/admin/check_pilot_order.py
   ```

   If it prints anything else, keep the original comment, pause and have the coordinator investigate. Tell the dispatching session the pilot started, so that it sets #243's ClickUp subtask `in progress`.

**During the pilot**

5. **Invite the others two or three days later**, once what stopped the first person is fixed: two or three economists in all, at least one of them not a developer and working in Stata or R, and one developer.
6. Watch at least one session of each person, by shared screen, and fill one `observation-sheet.md` per person.
7. People send you three lines per problem. Write each as a note on `friction-template.md`, check it against the rules there, file it with the command there, and send the issue's number to the dispatching session.

**After the pilot**

8. Fill `closing-sheet.md`, post its comment on #243 and close the issue, with the commands there. C26 then passes.
9. C27 passes only when no `dogfood` issue is open. None is open today; the pilot's issues are fixed and closed before the release.
