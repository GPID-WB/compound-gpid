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

## Preconditions as of 18 December 2026

The [current plan](../release/2.0.md) moves the name decision (#254) to the end. All remaining earlier issue prerequisites, including #236 and #237, are closed. Two conditions still hold the pilot.

- The trial must pass. #238 is open. The release plan pauses work that relies on the guide while the trial fails.
- Record the dated response from the privacy office and meet any conditions it sets before the pilot.

The coordinator runs `python3 tools/admin/check_pilot_order.py --ready` before invitations and again before the first start comment. Verify the underlying evidence directly too. Keep the original start time as evidence.

## Your checklist

Run the commands in your checkout of `v2`, after `git pull`. Keep any temporary file in `~/temp/pilot/`, outside the repository and outside OneDrive; delete that folder once #243 is closed.

**Before the pilot**

1. **Confirm readiness with the coordinator.** The naming change was agreed on 18 December. Check the trial result and the revised pilot check before announcing a start.
2. **Ask the privacy office.** The plan asks this before the pilot (its Ask first list). Send:

   > Compound GPID is a set of instructions for coding agents, with a small Python tool. In each project that uses it, it keeps a record of each approval a person gives: the reply, the time, and the person's name and e-mail address as git knows them. These records are committed to the project's repository. Does this need an assessment before we try it with four colleagues on their own projects, and before we publish it as open source?

3. **Record the answer.** Send the dispatching session one line: `privacy office answered on <YYYY-MM-DD>: <what the answer says>`. It adds this section to `.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md`, just above `## Decisions`, with no person's name or address:

   ```markdown
   ## Privacy office

   - Office: <the office, by its role>
   - Date: <YYYY-MM-DD>
   - Answer: <what the answer says, in one or two sentences>
   - Conditions: <none, or what the office requires>
   ```

   If the answer asks for an assessment, the pilot waits for it. The coordinator records the completion date and supporting evidence using the [release checks](../release/checks.md).
4. **Wait for the prerequisites.** This prints each one still open, and nothing once all are closed:

   ```bash
   for n in 230 232 233 234 236 237 239 259 260 262 263 264 267; do gh issue view $n --repo GPID-WB/compound-gpid --json number,state --jq 'select(.state != "CLOSED") | "#\(.number) is open"'; done
   ```

5. **Invite the people.** Send `invitation.md` as your own message to two or three economists, at least one of them not a developer and working in Stata or R, and to one developer. When they say yes, send them `participant-guide.md`.
6. **Start the pilot.** Have the coordinator confirm readiness again. Only then post the comment and run the check. The check must print `ok`:

   ```bash
   gh issue comment 243 --repo GPID-WB/compound-gpid --body "Pilot started on <YYYY-MM-DD>, with <two or three> economists and one developer. The privacy office's answer is recorded under ## Privacy office in .cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md. Materials: .cg-docs/pilot/."
   python3 tools/admin/check_pilot_order.py
   ```

   If it prints anything else, keep the original comment, pause and have the coordinator investigate. Tell the dispatching session the pilot started, so that it sets #243's ClickUp subtask `in progress`.

**During the pilot**

7. Watch at least one session of each person, by shared screen, and fill one `observation-sheet.md` per person.
8. People send you their notes on `friction-template.md`. Check each against the rules there, file it with the command there, and send the issue's number to the dispatching session.

**After the pilot**

9. Fill `closing-sheet.md`, post its comment on #243 and close the issue, with the commands there. C26 then passes.
10. C27 passes only when no `dogfood` issue is open. Today two from the build are open (#261, #268); they and the pilot's issues are fixed and closed before the release.
