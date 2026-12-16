---
id: P8
name: The reasoning is the artifact
applies-when: "a decision or a limitation that someone who was not present would need"
stages: "sign-off"
verifier: record
status: accepted
derived-from: "docs/philosophy.md (principles 5 and 7); mattpocock/skills@d653911:skills/engineering/domain-modeling/SKILL.md; mattpocock/skills@d653911:skills/productivity/writing-for-agents/SKILL.md; addyosmani/agent-skills@e997ac5:skills/documentation-and-adrs/SKILL.md"
---

# P8 The reasoning is the artifact

The valuable output is the record of reasoning: what the problem was, which approaches were considered, why this one was chosen, and which limits were accepted. It lives in files the team can find. The words it is written in are the subject of P11.

**Why.** Code can run and a table can look clean without the right decisions having been made. If a pitfall is found in one person's chat and nobody else can find it, the organization has not learned.

## In production

### Brainstorm and plan

- Offer a decision record when it is hard to reverse, surprising without context, and the result of a real trade-off (`grilling.md`, Records). One paragraph is enough: the choice, the alternatives, the reason.
- Record a rejected idea in `.cg-docs/out-of-scope/` with its reason, so it is not proposed again.

### Work

- Commit the artifacts with the code they explain.
- At sign-off, fix what a flag of the `record` verifier names where writing the record fixes it, and run the verifiers of sign-off once more. Accept or drop each flag of P2 or P3 left with a written reason; one of P0 or P1 left goes to the human, cited in the decisions list and the final report.

### Every stage

- Point, do not restate. Refer to an artifact by its path. Keep each meaning in one place.

## Evidence it leaves

- The linked chain: intent, plan, work report, review, sign-off.
- Decision records and out-of-scope records.

## Verifier: `record`

**Inspect** the artifacts for this piece of work as a reader who was not present.

Flag when you cannot find:

- what the problem was, precisely;
- which approaches were considered;
- why this approach was chosen;
- which risks were known and which limits were accepted.

Also flag when:

- a decision meets all three conditions above and has no record;
- an artifact says something the code contradicts.

**Prove a flag** by pointing at the place the information should be, or at the two places that disagree.

**Leave alone:** decisions that are easy to reverse, and detail the code already makes obvious.

## Deterministic checks

- Every link between artifacts resolves to a file.
- Frontmatter is valid and flat.
- `cg.py decide` writes a decision record whole, under the human's name, only with a reason for each of the three conditions above, and writes over no record: a changed decision is a new record that supersedes the old one. `validate` holds every decision record to the three. `decide --out-of-scope` writes the record of a rejected idea.
- `cg.py route --stage sign-off` lists each flag of `record` as K1, K2 and so on, records the coordinator's accept or drop of one of P2 or P3 with its reason, and refuses it for one of P0 or P1. For work on a plan with predictions, `validate --strict` names a flag of P2 or P3 left with no decision, and one of P0 or P1 that the final report does not cite.
