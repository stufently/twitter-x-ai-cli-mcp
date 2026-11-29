import re
import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    ("option", "expected_output"),
    [("--help", r"\bUsage:"), ("--version", r"^\d+\.\d+\.\d+(?:\+local)?\n$")],
)
def test_module_entry_point(option: str, expected_output: str) -> None:
    result = subprocess.run(  # noqa: S603 - the interpreter and arguments are controlled by the test
        [sys.executable, "-m", "twitter_x_ai_cli_mcp", option],
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 0, result.stderr
    assert re.search(expected_output, result.stdout)
