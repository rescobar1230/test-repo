"""Shared fixtures for acceptance tests."""

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import IO, Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
RunTally = Callable[..., tuple[int, Any, Any]]
BASE_ENV = {**os.environ, "PYTHONPATH": "src", "LC_ALL": "C.UTF-8"}


@pytest.fixture
def run_tally() -> RunTally:
    """Return a helper that runs the tally CLI as a subprocess."""

    def run(
        *args: str,
        stdin: str | bytes | None = None,
        stdout: int | IO[bytes] | None = None,
        env: dict[str, str] | None = None,
        text: bool = True,
    ) -> tuple[int, Any, Any]:
        """Run the CLI and return (exit_code, stdout, stderr) for args, stdin, stdout, and env."""
        capture_stdout = stdout is None
        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                "import sys; from tally.cli import main; sys.exit(main())",
                *args,
            ],
            input=stdin,
            stdin=subprocess.DEVNULL if stdin is None else None,
            stdout=subprocess.PIPE if capture_stdout else stdout,
            stderr=subprocess.PIPE,
            text=text,
            cwd=REPO_ROOT,
            env={**BASE_ENV, **(env or {})},
            check=False,
        )
        return (
            completed.returncode,
            completed.stdout if capture_stdout else ("" if text else b""),
            completed.stderr,
        )

    return run
