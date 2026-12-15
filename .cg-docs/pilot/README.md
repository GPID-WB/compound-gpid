# The pilot of Compound GPID 2.0 (#243)

The pilot is slice S17 of the release plan, `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md`. Two or three economists and one developer use the guide, `/cg`, on their own real work. What they run into decides what is fixed before the release and what comes after it. The release waits for the pilot's feedback (D296 of the release work report).

You, the maintainer, run the pilot with the people. These files are ready to use:

| File | For | What it holds |
|---|---|---|
| `invitation.md` | the people you invite | what they are asked to do, how long it takes, what is recorded and what is not |
| `participant-guide.md` | each participant | the install, three small tasks to try, what to note down |
| `observation-sheet.md` | you | the stops, where people got stuck, the time per stage |
| `friction-template.md` | participants, then you | one note per problem, and the command that files it as a `dogfood` issue |
| `closing-sheet.md` | you | the ranking of the packs, the decision on the stops, how #243 is closed |

## Done when (from #243)

- [ ] Friction list filed as `dogfood` issues
- [ ] Observation of gate behavior: bare approvals or real engagement
- [ ] Ranking of the remaining packs
- [ ] Decision on whether to cut a gate

A "gate" here is a hard stop: a point where the guide ends its turn and waits for your reply (`packs/core/cg/GLOSSARY.md`).

## Preconditions, as of 2026-12-15

Check C72 runs `python3 tools/admin/check_pilot_order.py`. It reads the first comment on #243 that starts with "Pilot started". It fails if a prerequisite issue was still open at that time, or if no work report records the privacy office's answer under `## Privacy office` with a `Date:` on or before that day. The time of that comment never changes, so post it only when every row below is met.

| Precondition | Today | What meets it |
|---|---|---|
| The Windows test install (S16, #263) is done | met: closed; `python3 tools/admin/check_install_evidence.py` exits 0 | |
| Work and review without stops (#267, S28 to S36) is done | met: closed on 2026-12-09 | |
| S2 to S5, S7, S8 and S11 to S15 are done | met: their issues are closed | |
| Glossary and decision records (S9, #236) and status, help and understand (S10, #237) are done | **not met**: both open | the dispatching session builds and closes them |
| The name (S6, #254) is done | **not met**, and by D295 it stays open until just before the release | the amendment below |
| The privacy office's answer is recorded | **not met**: no work report has a `## Privacy office` section | steps 2 and 3 below |
| #243's "Depends on" line names #254, #233, #234, #236, #237, #239 and #267 (C3, C92) | met | |

## Where the plan no longer matches D295 and D296

D295 decides the name (#254) once, just before the release. D296 runs the pilot in parallel with the other tasks. The plan still puts the name before the pilot:

- **C72 fails.** R53 and C72 count S6 (#254) among the slices done before the pilot. With the name decided at the end, `check_pilot_order.py` prints `254: open, pilot started <time>` and exits 1. It fails again when S27 reruns every check before the tag, and no later step can fix it.
- **C3 passes, but the line it reads is no longer true.** R3 and C3 ask #243's "Depends on" line to name #254, so the line says the pilot waits for the name.
- **The dates.** The table of Estimated dates puts S6 on 2026-12-03 and 2026-12-04. Nothing fails while ClickUp keeps those dates; C87 (`label_v2_issues.py --check-dates`) fails if #254's dates move in ClickUp alone.

**Proposed amendment, the smallest that keeps C72 meaningful.** One line under the plan's `## Amendments`:

> <date>: The name (#254, S6) is decided just before the release (D295), and the pilot runs in parallel with the other tasks (D296). The pilot no longer waits for S6: R53 and C72 read "S2 to S16 but S6", and `PILOT_SLICES` in `tools/admin/check_pilot_order.py` leaves out S6, with its test.

Optional, in the same amendment, so that every record says the same: R3 and C3 no longer name #254, and #243's "Depends on" line drops it; the S6 row of the table of Estimated dates moves to just before S27. The plan changes only with your yes; this folder does not edit it.

## Your checklist

Run the commands in your checkout of `v2`, after `git pull`. Keep any temporary file in `~/temp/pilot/`, outside the repository and outside OneDrive; delete that folder once #243 is closed.

**Before the pilot**

1. **Say yes to the amendment.** Reply to the dispatching session: `yes to the pilot amendment in .cg-docs/pilot/README.md` (add `with the optional part` if you want it). It writes the amendment and the one-line change, and runs the checks.
2. **Ask the privacy office.** The plan asks this before the pilot (its Ask first list). Send:

   > Compound GPID is a set of instructions for coding agents, with a small Python tool. In each project that uses it, it keeps a record of each approval a person gives: the reply, the time, and the person's name and e-mail address as git knows them. These records are committed to the project's repository. Does this need an assessment before we try it with four colleagues on their own projects, and before we publish it as open source?

3. **Record the answer.** Send the dispatching session one line: `privacy office answered on <YYYY-MM-DD>: <what the answer says>`. It adds this section to `.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md`, just above `## Decisions`, with no person's name or address:

   ```markdown
   ## Privacy office

   - Office: <the office, by its role>
   - Date: <YYYY-MM-DD>
   - Answer: <what the answer says, in one or two sentences>
   ```

   If the answer asks for an assessment, the pilot waits for it.
4. **Wait for the prerequisites.** This prints each one still open, and nothing once all are closed:

   ```bash
   for n in 230 232 233 234 236 237 239 259 260 262 263 264 267; do gh issue view $n --repo GPID-WB/compound-gpid --json number,state --jq 'select(.state != "CLOSED") | "#\(.number) is open"'; done
   ```

5. **Invite the people.** Send `invitation.md` as your own message to two or three economists, at least one of them not a developer and working in Stata or R, and to one developer. When they say yes, send them `participant-guide.md`.
6. **Start the pilot.** Post the comment, then run the check. The check must print `ok`:

   ```bash
   gh issue comment 243 --repo GPID-WB/compound-gpid --body "Pilot started on <YYYY-MM-DD>, with <two or three> economists and one developer. The privacy office's answer is recorded under ## Privacy office in .cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md. Materials: .cg-docs/pilot/."
   python3 tools/admin/check_pilot_order.py
   ```

   If it prints anything else, delete that comment on GitHub, fix what it names, and post the comment again. Tell the dispatching session the pilot started, so that it sets #243's ClickUp subtask `in progress`.

**During the pilot**

7. Watch at least one session of each person, by shared screen, and fill one `observation-sheet.md` per person.
8. People send you their notes on `friction-template.md`. Check each against the rules there, file it with the command there, and send the issue's number to the dispatching session.

**After the pilot**

9. Fill `closing-sheet.md`, post its comment on #243 and close the issue, with the commands there. C26 then passes.
10. C27 passes only when no `dogfood` issue is open. Today two from the build are open (#261, #268); they and the pilot's issues are fixed and closed before the release.
