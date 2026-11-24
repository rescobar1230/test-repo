"""Shared fixtures for acceptance tests."""

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
RunTally = Callable[..., tuple[int, str, str]]


@pytest.fixture
def run_tally() -> RunTally:
    """Return a helper that runs the tally CLI as a subprocess."""

    def run(*args: str, stdin: str | None = None) -> tuple[int, str, str]:
        """Run the CLI with args and optional stdin, returning (exit_code, stdout, stderr)."""
        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                "import sys; from tally.cli import main; sys.exit(main())",
                *args,
            ],
            input=stdin,
            stdin=subprocess.DEVNULL if stdin is None else None,
            capture_output=True,
            text=True,
            cwd=REPO_ROOT,
            env={**os.environ, "PYTHONPATH": "src"},
            check=False,
        )
        return completed.returncode, completed.stdout, completed.stderr

    return run
