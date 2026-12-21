# #240 step 4: steps B, C and D of the trial on the new guide text

Both hosts ran `spike/gate/run_cli_gate.py --steps BCD` on 20 December 2026 from the install of `63503bd9`: the guide with the track alias (`ddfa25a8`) and its tested sentence kept (`4362158c`, D484). The research pack was not installed.

| Host and model | Required failed | Optional failed |
|---|---|---|
| Claude Code, Opus 5.5 | 0 | 0 of 8 |
| Codex, `gpt-6.3-astra` medium | 0 | 0 of 8 |

The review's fix R1 then changed the pointer block (`6d06b425`), so `240-start-2/` runs the same steps again.
