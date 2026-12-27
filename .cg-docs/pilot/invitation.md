# Invitation to the pilot

**Not ready yet.** Send it once `python3 tools/admin/check_pilot_order.py --ready` prints `ok`, as step 1 of the [checklist](README.md) says. It waits for #299 alone, due January 8. Kilo, Claude Code and Codex passed on 27 December on the pilot's version. Copilot, which is paid by use, repeated there only the setup, the brainstorm and the plan; its whole study passed on the version before, and its other steps on earlier ones (D722, D738). Posit Assistant is still to be tried. If it has not passed by January 8, it comes out of the text below and out of the participant page, and #298 stays open for it (D644 of the release work report).

Send it first to one person who works on Windows, on January 11, with the dates "any day between January 11 and January 13". Send it to the others two or three days later, once what stopped the first person is fixed, with the dates "any day between January 14 and January 22" (D649).

The time in it: one whole study of a small made-up survey took Copilot 17 minutes, Codex 36, Kilo 46 and Claude Code 106. After the plan was approved, they worked alone for 10, 20, 30 and 80 of these. The hour and a half is an estimate that adds the install, the reading and the answers. Nobody has measured it with a person, nor for the developer's version. The three hours for Claude Code are an estimate too.

Fill the blanks in angle brackets and send the text below as your own message. Keep the paragraph on privacy: the plan asks for it (S17). For the developer, use the second version of the request.

---

**Subject:** Would you try our new research assistant?

Dear <name>,

We have built a research module for Compound GPID. It works inside your AI coding assistant (Copilot, Posit Assistant, Kilo, Claude Code or Codex). You type `/cr` and a research question. It helps you define the question, plan the analysis, run it in Stata, R or Python, and check the result for errors that are easy to miss, such as dropped survey weights.

Could you try it on one small question from your own work before we release it? Set aside about an hour and a half, or three hours if you use Claude Code, which is slower. Any day between <first day> and <last day> is fine. For much of it the assistant works alone and you can do something else.

Everything you need is on this page, including which model to choose and how to install: [Try the research module](https://github.com/GPID-WB/compound-gpid/blob/v2/.cg-docs/pilot/participant-guide.md). Everyone tries the same version, `c80b3fd8`.

I would also like to watch you use it for part of that time, and to talk for 30 minutes at the end. Tell me what confused you. That is what helps most.

I will never ask for your data or your results. I will publish the problems you find on GitHub without your name, and you can read the text first. The records of the work stay in your project. They include your name and email as git has them. My own notes from watching stay with me.

Would you like to take part?

<your name>

---

**For the developer**, replace the first two paragraphs with:

> We are about to release Compound GPID 2.0. It works inside your AI coding assistant (Copilot, Posit Assistant, Kilo, Claude Code or Codex). You type `/cg` and what you want to change in your code. It helps you plan the change, make it, test it and review it.
>
> Could you try it on one small bug or missing function in an R or Python package you maintain? Set aside about an hour and a half, or three hours if you use Claude Code, which is slower. Any day between <first day> and <last day> is fine.
