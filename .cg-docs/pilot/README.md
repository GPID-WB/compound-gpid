# The pilot of Compound GPID 2.0 (#243)

The pilot is slice S17 of the release plan, `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md`. Two or three economists and one developer use the guide, `/cg`, on their own real work. What they run into decides what is fixed before the release and what comes after it. The release waits for the pilot's feedback (D296 of the release work report).

You, the maintainer, run the pilot with the people, once `--ready` prints `ok` (see the preconditions). The files:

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

## Preconditions as of 27 December 2026

**The invitations wait for one task, due January 8:** [#299](https://github.com/GPID-WB/compound-gpid/issues/299), which names on these pages what passed and the pilot's version. It needs the results of [#298](https://github.com/GPID-WB/compound-gpid/issues/298): each assistant passes the rehearsal and one whole `/cr` study. Kilo, Claude Code and Codex have passed on the pilot's version. Copilot repeated there only the setup, the brainstorm and the plan, since it is paid by use; the rest of its pass is from earlier versions (D722, D738). Posit Assistant is still to be tried. If it has not passed by January 8, it is left out of the invitation (D644 of the release work report), and #298 stays open for it. The other conditions are met: `/cr` carried a whole study on Codex and Claude Code ([#294](https://github.com/GPID-WB/compound-gpid/issues/294), D573), the earlier issues are closed, the trial of the guide passed on the same two (#238), and the maintainer decided that the privacy office need not be asked (D539). The name decision (#254) comes at the end, as the [current plan](../release/2.0.md) says.

One command reads all of this from GitHub: `python3 tools/admin/check_pilot_order.py --ready`. It prints `ok`, or what is still missing.

The pilot's version is `c80b3fd89495ed9687661d0fd380f3aac981c6e9` (D738; until 27 December it was `da58051c`, D729). The participant's page installs that commit and no other, and a test runs its commands on Windows and on a Mac. A new version during the pilot means one new commit with green `v2 checks`, named here, on that page, in the invitation and in the plan. Whoever has installed already types these, with the new commit. On a Mac:

```bash
git -C ~/compound-gpid fetch
git -C ~/compound-gpid checkout --detach <commit>
python3 ~/compound-gpid/install.py --update
```

On Windows, with `python` in place of `py -3` if Windows does not know `py`:

```powershell
git -C "$env:USERPROFILE\compound-gpid" fetch
git -C "$env:USERPROFILE\compound-gpid" checkout --detach <commit>
py -3 "$env:USERPROFILE\compound-gpid\install.py" --update
```

## Your checklist

Run the commands in your checkout of `v2`, after `git pull`. Keep any temporary file in `~/temp/pilot/`, outside the repository and outside OneDrive; delete that folder once #243 is closed.

**Before the pilot**

1. **See that everything is ready.** This must print `ok`. If it prints anything else, wait, and ask the coordinator:

   ```bash
   python3 tools/admin/check_pilot_order.py --ready
   ```

2. **Invite the first person**, one who works on Windows (D649). Send `invitation.md` as your own message. It links to `participant-guide.md`, the only page they need. Most of our users have Windows, and nearly every trial ran on a Mac, so this person finds what the trials cannot.
3. **Start the pilot** when the first person begins. The date of the comment fixes the start, so first see again that everything is ready. Something may have changed since the invitation. This must print `ok`. If it prints anything else, post nothing, and ask the coordinator:

   ```bash
   python3 tools/admin/check_pilot_order.py --ready
   ```

   Then post the comment, and run the check. It must print `ok` too:

   ```bash
   gh issue comment 243 --repo GPID-WB/compound-gpid --body "Pilot started on <YYYY-MM-DD>, with one person on Windows. The others, <number> economists and one developer, follow two or three days later. Materials: .cg-docs/pilot/."
   python3 tools/admin/check_pilot_order.py
   ```

   If it prints anything else, keep the original comment, pause and have the coordinator investigate. Tell the dispatching session the pilot started, so that it sets #243's ClickUp subtask `in progress`.

**During the pilot**

4. **Invite the others two or three days later**, once what stopped the first person is fixed: two or three economists in all, at least one of them not a developer and working in Stata or R, and one developer.
5. Watch at least one session of each person, by shared screen, and fill one `observation-sheet.md` per person.
6. People send you three lines per problem. Write each as a note on `friction-template.md`, check it against the rules there, file it with the command there, and send the issue's number to the dispatching session.

**After the pilot**

7. Fill `closing-sheet.md`, post its comment on #243 and close the issue, with the commands there. C26 then passes.
8. C27 passes only when no `dogfood` issue is open. None is open today; the pilot's issues are fixed and closed before the release.
