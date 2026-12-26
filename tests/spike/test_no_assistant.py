"""The lock of `tests/conftest.py`."""
import subprocess

import pytest


@pytest.mark.parametrize("command", [["copilot", "--version"], ["/opt/homebrew/bin/codex", "--version"], "claude"])
def test_no_test_can_start_a_real_assistant(command):
    with pytest.raises(RuntimeError, match="real assistant"):
        subprocess.run(command)
