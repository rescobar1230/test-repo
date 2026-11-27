"""Shared fixtures for acceptance tests."""

import os
import subprocess
import sys
from pathlib import Path
from typing import IO, Literal, Protocol, cast, overload

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
LOCALE_ENV = {"LC_ALL": "C.UTF-8"}
BASE_ENV = {**os.environ, "PYTHONPATH": "src", **LOCALE_ENV}
TextResult = tuple[int, str, str]
BytesResult = tuple[int, bytes, bytes]


class RunTally(Protocol):
    """Run the tally CLI as a subprocess and return text streams."""

    def __call__(
        self,
        *args: str,
        stdin: str | None = ...,
        stdout: int | IO[bytes] | None = ...,
        env: dict[str, str] | None = ...,
    ) -> TextResult:
        """Return (exit_code, stdout, stderr) as text for the given arguments and streams."""
        ...


class RunTallyBytes(Protocol):
    """Run the tally CLI as a subprocess and return byte streams."""

    def __call__(
        self,
        *args: str,
        stdin: bytes | None = ...,
        stdout: int | IO[bytes] | None = ...,
        env: dict[str, str] | None = ...,
    ) -> BytesResult:
        """Return (exit_code, stdout, stderr) as bytes for the given arguments and streams."""
        ...


@overload
def _run(
    args: tuple[str, ...],
    stdin: str | bytes | None,
    stdout: int | IO[bytes] | None,
    env: dict[str, str] | None,
    *,
    text: Literal[True],
) -> TextResult: ...


@overload
def _run(
    args: tuple[str, ...],
    stdin: str | bytes | None,
    stdout: int | IO[bytes] | None,
    env: dict[str, str] | None,
    *,
    text: Literal[False],
) -> BytesResult: ...


def _run(
    args: tuple[str, ...],
    stdin: str | bytes | None,
    stdout: int | IO[bytes] | None,
    env: dict[str, str] | None,
    *,
    text: bool,
) -> TextResult | BytesResult:
    """Run the CLI and return (exit_code, stdout, stderr) for the given streams."""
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
    stdout_value = completed.stdout if capture_stdout else ("" if text else b"")
    if text:
        return completed.returncode, cast(str, stdout_value), cast(str, completed.stderr)
    return completed.returncode, cast(bytes, stdout_value), cast(bytes, completed.stderr)


@pytest.fixture
def run_tally() -> RunTally:
    """Return a helper that runs the tally CLI as a subprocess with text streams."""

    def run(
        *args: str,
        stdin: str | None = None,
        stdout: int | IO[bytes] | None = None,
        env: dict[str, str] | None = None,
    ) -> TextResult:
        """Run the CLI and return (exit_code, stdout, stderr) for args, stdin, stdout, and env."""
        return _run(args, stdin, stdout, env, text=True)

    return run


@pytest.fixture
def run_tally_bytes() -> RunTallyBytes:
    """Return a helper that runs the tally CLI as a subprocess with byte streams."""

    def run(
        *args: str,
        stdin: bytes | None = None,
        stdout: int | IO[bytes] | None = None,
        env: dict[str, str] | None = None,
    ) -> BytesResult:
        """Run the CLI and return (exit_code, stdout, stderr) for args, stdin, stdout, and env."""
        return _run(args, stdin, stdout, env, text=False)

    return run
