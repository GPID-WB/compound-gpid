"""No test may start a real assistant: each message to one costs money. On 26 December a fault planted in the check
of the spending limit let a test open Copilot and start a whole trial (D666)."""
import re
import sys
import tempfile
from pathlib import Path

ASSISTANTS = {"claude", "codex", "code", "copilot", "kilo", "opencode", "pa", "positron"}


def no_assistant(event, args):
    if event != "subprocess.Popen":
        return
    command = args[1]
    if not isinstance(command, (list, tuple)):  # Windows gives the whole command as one text
        command = [next(filter(None, re.match(r'\s*(?:"([^"]+)"|(\S+))', str(command)).groups()))]
    for program in {str(args[0] or command[0]), str(command[0])}:
        path = Path(program)
        # A test's own stand-in is a full path in the temporary folder; a bare name finds the installed program.
        if path.stem.lower() in ASSISTANTS and not (
                path.is_absolute() and Path(tempfile.gettempdir()).resolve() in path.resolve().parents):
            raise RuntimeError(f"A test tried to start a real assistant: {program}")


sys.addaudithook(no_assistant)
