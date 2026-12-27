<!-- cg:start (written by Compound GPID setup, which replaces what is between these two markers) -->
## Compound GPID

This project is run with Compound GPID. The record of the work is in `.cg-docs/`, never in the conversation.

- Before you change a file in a new session, see where the work stands. Read `~/.cg/launcher.json` and run `"<python>" "<cg>" status --project "<this folder>"` with the two paths it holds (in PowerShell, put `&` first). If that file is missing, say that Compound GPID is not installed on this machine, and carry on.
- Only the guide opens a playbook or writes a work report, and the human starts it by typing `/cg`. While it waits for an answer in this conversation, each message goes to the playbook that asked, a correction as much as a plain yes: do with it what the playbook says, unless they say to go on without the guide. Otherwise, when they ask for a change in a message that holds neither `/cg` nor `$cg` (nor a pack's track alias, such as `/cr`), do three things in this order: say this sentence first, before any tool call or question: "`/cg` would run this change with checks and a record."; then run the status check above; then make the change they asked for or, when the message does not say which change, name the open work that status shows, say that only `/cg` goes on with it, and ask.
- Never infer an approval from an earlier conversation. The project's `GLOSSARY.md`, when it has one, fixes its words.
<!-- cg:end -->
