# One turn in a trial window

Use only disposable Git projects on macOS. The program opens the normal signed-in
editor profile. VS Code starts with workspace trust disabled for this test window.
Keep the trial window untouched while the program runs. Give each project its own
folder and keep prompts and captured output outside it. Only one trial window
may be open across both editors. Reuse it for all turns in that project.
Always run the close command at the end of a trial, including in cleanup if
the trial runner stops early.

From the repository root, with a file containing exactly `/cg` or `/cr`, run

```sh
python3 spike/gate/window_chat.py --host posit --project "$toy" --max-credits 40 --prompt-file "$prompt"
python3 spike/gate/window_chat.py --host posit --project "$toy" --id "$id" --max-credits 80 --prompt-file "$answer"
python3 spike/gate/window_chat.py --host posit --project "$toy" --close
```

Copilot and Posit Assistant are paid by use, so both need `--max-credits`, the
most the whole conversation may cost. Such a command waits for no other paid
trial: it refuses while one runs. The trial scripts hold that place themselves
and hand it over with `--place`, the open lock file.

Use the returned `id` to continue. Omit it to start a fresh conversation. The
program waits up to `--timeout` seconds (300 by default). A timeout or error requests closure of the trial window. A pending question
keeps the window available for the next message. The driver also closes an
abandoned window after the timeout interval from the last command.
Only a recorded normal end gives `complete: true`. Closing returns `closed: true`.
The driver and its command files live in a private system temporary folder per
editor and project. The editor keeps its own conversation history.

## Posit Assistant

Posit Assistant 1.16.1 prefers an explicit default, then the focused model, then
the remembered model. With none of those, its first ranked name is Claude
Sonnet 5.5 and its default effort is medium. To reproduce that choice on this
Copilot catalog, the program creates the toy's `.vscode/settings.json`. It
refuses to overwrite different settings. Use a separate fresh project for
`--model copilot/gpt-6.3-astra --effort high`. Repeat those options on each
new conversation in that project. Check the recorded model and effort.

The extension stores the approval mode globally. On the trial machine Auto
already reviewed tool calls. If needed, the owner can choose Auto in the
approval menu beside the chat input. This affects other trusted projects.
The program leaves it alone. Answer ordinary questions with the next message.
No command for answering a native Posit question dialog was verified.

The reader checks the terminal turn in `conversation.json`, then reads that
turn's messages from `lm-messages.jsonl`. The display record links child
conversations to their parent. Child calls follow their launch event
in each child's own order. Parallel children have no shared ordering
in those files. The window can discover user skills under `~/.agents/skills`
and `~/.posit/assistant/skills`, and memory in `~/.posit/assistant/AGENTS.md`
when present. Discovery does not establish which instructions the model used.

## VS Code

Use `--host copilot` for the Agent chat backed by Copilot's local session
history in `~/.copilot/session-state`. VS Code 1.151.1 used Auto and recorded
the chosen model separately for each answer. Only the active trial conversation
can continue. An unanswered `ask_user` returns an incomplete turn with the
question in the events. Send the answer with `--id`. The editor interrupts
the dialog and submits the message in the same conversation. Inspect the
project state separately. A later question can still leave the turn incomplete.
The trial profile already allowed tools. User Copilot instructions and personal
skills may apply. No effort control was verified for this window.

Kilo 7.11.3 has a focus command but no verified command for arbitrary prompt
submission. `--host kilo` focuses the input and reports an incomplete turn.
Paste the prompt there, press Return and answer in the same panel.
