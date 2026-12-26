"""No test may start a real assistant: each message to one costs money. On 26 December a fault planted in the check
of the spending limit let a test open Copilot and start a whole trial (D666)."""
import sys
import tempfile
from pathlib import Path

ASSISTANTS = {"claude", "codex", "code", "copilot", "kilo", "opencode", "pa", "positron"}


def no_assistant(event, args):
    if event != "subprocess.Popen":
        return
    command = args[1] if isinstance(args[1], (list, tuple)) else [args[1]]
    for program in {str(args[0] or command[0]), str(command[0])}:
        path = Path(program)
        # A test's own stand-in lives in a temporary folder.
        if path.stem.lower() in ASSISTANTS and Path(tempfile.gettempdir()).resolve() not in path.resolve().parents:
            raise RuntimeError(f"A test tried to start a real assistant: {program}")


sys.addaudithook(no_assistant)
