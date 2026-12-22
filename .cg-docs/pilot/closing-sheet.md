# Closing the pilot (#243)

Fill this when every person has finished or stopped. Its comment answers the four "Done when" lines of #243 and closes it.

## 1. Friction

List the `dogfood` issues the pilot filed:

```bash
gh issue list --repo GPID-WB/compound-gpid --label dogfood --milestone "v2 M4 Pilot" --state all
```

Each is fixed and closed before the release (S17).

## 2. Gate behavior

Count, from the observation sheets, how each stop went:

| Stop | Times met | Bare approval | Real engagement |
|---|---|---|---|
| The intent | | | |
| The plan's approval | | | |
| Quick work's short contract | | | |
| An action that cannot be undone | | | |
| The final report | | | |
| The lessons of compound | | | |

## 3. Whether to cut a gate

The v2 plan's rule (section 12): cut a stop if the pilot shows bare approvals there. Read it this way: a stop is a candidate when it was met at least twice, by two people or more, and every reply at it was a bare approval.

Two stops are never cut: the stop before an action that cannot be undone, and the final report, where your one reply is the sign-off.

Decision: <no stop is cut / the <stop> stop is cut>, because <the reason, from the table above>.

If a stop is cut, file the change with the command of `friction-template.md`, titled `dogfood (pilot): cut the <stop> stop`, so that 2.0 ships with what the pilot showed.

## 4. Ranking of the remaining packs

Each person named three packs (section 4 of `observation-sheet.md`): the first gets 3 points, the second 2, the third 1. You break ties.

| Pack | Issue | A | B | C | Dev | Points | Rank |
|---|---|---|---|---|---|---|---|
| writing-wb | #241 | | | | | | |
| views | #244 | | | | | | |
| brain | #245 | | | | | | |
| issues sync | #247 | | | | | | |
| wiki | #248 | | | | | | |
| audit | #249 | | | | | | |
| release | #250 | | | | | | |
| maintainer | #251 | | | | | | |

The ranking sets the order of milestones M5 and M6 after 2.0 (section 9 of the v2 plan). The roadmap pack (#246) and the research pack (#240) are in 2.0 and are not ranked.

## 5. Close #243

Write the comment in `~/temp/pilot/closing.md`:

```markdown
Pilot closed on <YYYY-MM-DD>. <two or three> economists, <how many> of them not developers, and one developer used v2 on their own work.

**Friction list.** <how many> `dogfood` issues: #<n>, #<n>. Each is fixed before the release.

**Gate behavior.** <the table of section 2>. <One sentence: where people engaged, where they approved bare.>

**Decision on whether to cut a gate.** <the decision and its reason; the issue number if a stop is cut>

**Ranking of the remaining packs.** 1. <pack> (#<n>) 2. <pack> (#<n>) 3. <pack> (#<n>) ... This sets the order of M5 and M6.

**Launch gate of the v2 plan.** <how many> of <how many> people finished a real task after reading only the participant page.

This comment holds no name, and no data, value or path from anyone's project.
```

Search it, post it, and close the issue. The first command prints nothing when the comment is clean:

```bash
grep -nE '/Users/|C:\\Users|\\Users\\|/home/|~/|@' ~/temp/pilot/closing.md
gh issue comment 243 --repo GPID-WB/compound-gpid --body-file ~/temp/pilot/closing.md
gh issue close 243 --repo GPID-WB/compound-gpid --reason completed
```

C26 then passes. Tell the dispatching session that #243 is closed: it ticks the four boxes of the issue, sets its ClickUp subtask `done`, and writes the ranking and the decision into the handoff. Then delete `~/temp/pilot/`.
