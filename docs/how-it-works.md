# How it works

Type `/cg` in your coding agent (`$cg` in Codex). The guide reads the project files to see where work stands. It chooses a playbook, a set of instructions for one step. Type `/cg help` for suggestions or `/cg understand` followed by a question about the work.

## Set the data rules

On first use, the guide proposes a setup and waits for your approval. Say which data this agent may read. Until a recorded rule or decision allows access, the guide is told to check only file names, sizes and code. It is told to leave data files closed, even for column names or sample rows. The rule also covers rows in logs and notebooks.

Nothing on the computer enforces this instruction. What the coding agent reads goes to the company that runs its model. Keep data the company may not receive outside the project.

The checks certify neither compliance nor security, statistical validity or organizational approval. A person must check the evidence and answer for the result.

## Agree on the work

For a small change, type a request after `/cg`. The guide can make a low-risk change directly. If it could affect a reported number or personal data, the guide asks you to approve the goal, limits and checks first.

For a larger change, try these steps.

1. Type `/cg brainstorm` and describe the question. Answer the guide's questions and confirm its record of what you want.
2. Type `/cg plan`. Check the proposed work, the tests and what remains outside the plan. Record what results you expect or say when you have no prediction. The guide waits for a clear yes.
3. Type `/cg work`. The guide works through the approved plan in small steps and checks each one. It stops before actions that cannot be undone, such as publishing results, and asks before reading data without permission. The guide then runs the review with fresh reviewers. The guide fixes serious problems and explains its decisions on the rest. The guide ends with a final report and one question. Compare predictions with results and confirm or change the decisions in one reply.

For a separate review of completed work, type `/cg review`.

## Resume or keep a lesson

The project keeps its setup, decisions, plans, checks and work reports in `.cg-docs/`. Type `/cg status` to see what waits for you. After a fix, use `/cg compound` to record a lesson that can prevent the same mistake.

## Choose packs

A pack groups instructions for a kind of work. Core supplies the guide. Language packs cover Python, R and Stata. The [research pack](research/index.md) adds methods and checks for economics. See the [reference](reference.md) for the full list.
