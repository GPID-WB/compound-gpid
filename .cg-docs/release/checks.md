# Checks for the 2.0 amendment (#256)

The current release plan supplies the issues and dates. The tests use made-up records and do not contact either service.

## ClickUp listing

Use a newly fetched listing with only the existing six fields per task. Run `python3 tools/admin/label_v2_issues.py --check` for C75 and replace `--check` with `--check-dates` for C87. The default historical listing must fail until it is replaced by verified evidence. Pass a different projected listing with `--listing PATH`. The checks reject an incomplete set, repeated issue numbers or task IDs, and mismatched GitHub labels or links. The dates check also compares both dates and confirms the order field is empty. A six-field listing carries no fetch time. A successful result describes the supplied snapshot, so obtain it after the last update before recording C87. The scripts do not fetch ClickUp or attest the capture time.

## Pilot

Run `python3 tools/admin/check_pilot_order.py --dependencies` for C3 and C92. Run `--ready` before sending invitations and again before posting the start. Run with no argument for C72 after the start. GitHub's timestamp of the first original `Pilot started` comment is the cutoff, even if there is a later start comment.

The work report's `## Privacy office` block keeps the existing `Office`, `Date` and `Answer` lines. Add `- Conditions: none` for an unconditional decision. Otherwise give the conditions, `- Conditions met on: YYYY-MM-DD`, and `- Evidence: <pinned GitHub link to a work-report heading>`. The cited report must list the same conditions and date and include an explicit clearance in `- Outcome: ...`. A date without a time must precede the pilot by calendar day in New York. For a same-day response or completion, add `- Answered at: <timestamp with offset>` or `- Conditions met at: <timestamp with offset>`, respectively. Repeat a completion timestamp in its cited evidence. Keep names, addresses and records from participants out of these sections.

To record the trial result on #238, start the acceptance or preceding comment with `Trial result: passed`. Give `- Codex: <pinned results.json URL>` and `- Claude Code: <pinned results.json URL>`. Use the existing `.cg-docs/gate-m1/<run>/results.json` format. Both records must show no required failure and at most 10% optional failures, including all applicable trial cases. The coordinator checks the actual records and the time of the last result. Closing #238 separately requires review and successful checks. The two links can refer to one file if it holds both results.

## Closure evidence

Run `python3 tools/admin/check_pilot_order.py --acceptances`. The existing checked approval records still count for the first period and for the tasks that require the maintainer's own decision. The cutoff is the first recorded D294 commit, `4838b6ed`. For older approvals outside that format, the original issue comment and the pinned report must give the same dated maintainer reply. For a comment edited after closure, the check uses the version GitHub records at closure.

For future evidence, add a row in the existing evidence-table format to the current release plan. The first cell links to the acceptance comment on the same issue. The second links to the review section in a checked-in work report, pinned to a full commit and heading line. The section names the issue, gives the findings and their resolution, and records the review verdict. For D294, the second cell also links to the actual run with link text `<final commit> passed`. Record the final commit, D294 and the fresh independent review's verdict in the acceptance comment. Post the review or re-check itself on the issue before acceptance with a heading such as `## Fresh independent review of #123` and an explicit verdict such as `No P0 and no P1 open. All findings resolved.`

The checks corroborate the posted records and the successful workflow run. They rely on the project to identify its independent reviewer and to report findings honestly. Run them from a checkout with the linked commits present. Missing linked proof leaves a failing check.
