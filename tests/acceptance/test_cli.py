"""Acceptance tests S-A: the tally CLI as a process."""

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
RunTally = Callable[..., tuple[int, Any, Any]]

SAMPLE = "tests/fixtures/sample.txt"
TIES = "tests/fixtures/ties.txt"


@pytest.mark.parametrize(
    ("args", "stdin", "expected_stdout", "first_line_only"),
    [
        ((SAMPLE,), None, "total: 14", True),
        ((), "one two two\n", "total: 3\ntwo 2\none 1\n", False),
        (
            (SAMPLE,),
            None,
            "total: 14\nthe 4\ncat 2\nsat 2\ncats 1\ndog 1\n",
            False,
        ),
        ((SAMPLE, "--top", "2"), None, "total: 14\nthe 4\ncat 2\n", False),
        ((), "The THE the\n", "total: 3\nthe 3\n", False),
        ((), "end. end\n", "total: 2\nend 2\n", False),
        ((TIES, "--top", "3"), None, "total: 7\na 2\nb 2\nc 2\n", False),
        (
            (SAMPLE, "--top", "2", "--json"),
            None,
            '{"total": 14, "top": [{"word": "the", "count": 4}, {"word": "cat", "count": 2}]}\n',
            False,
        ),
    ],
    ids=["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A9"],
)
def test_stdout(
    run_tally: RunTally,
    args: tuple[str, ...],
    stdin: str | None,
    expected_stdout: str,
    first_line_only: bool,
) -> None:
    """Print the expected results to stdout and exit 0."""
    exit_code, stdout, _stderr = run_tally(*args, stdin=stdin)
    assert exit_code == 0
    if first_line_only:
        assert stdout.splitlines()[0] == expected_stdout
    else:
        assert stdout == expected_stdout


@pytest.mark.parametrize(
    ("args", "expected_exit", "expected_stderr", "stderr_exact"),
    [
        (("missing.txt",), 1, "tally: file not found: missing.txt\n", True),
        ((SAMPLE, "--top", "0"), 2, "--top", False),
        (("tests/fixtures",), 1, "tally: cannot read tests/fixtures: Is a directory\n", True),
    ],
    ids=["A8", "A10", "A12"],
)
def test_errors(
    run_tally: RunTally,
    args: tuple[str, ...],
    expected_exit: int,
    expected_stderr: str,
    stderr_exact: bool,
) -> None:
    """Report the error on stderr with the expected exit code and empty stdout."""
    exit_code, stdout, stderr = run_tally(*args)
    assert exit_code == expected_exit
    assert stdout == ""
    if stderr_exact:
        assert stderr == expected_stderr
    else:
        assert expected_stderr in stderr


@pytest.mark.parametrize(
    ("mode", "expected_stderr"),
    [
        ("pipe", "tally: cannot write output: Broken pipe\n"),
        ("devfull", "tally: cannot write output: No space left on device\n"),
    ],
    ids=["A13", "A15"],
)
def test_output_write_failure(
    run_tally: RunTally,
    mode: str,
    expected_stderr: str,
) -> None:
    """Report a failed stdout write on stderr and exit 1."""
    if mode == "pipe":
        read_fd, write_fd = os.pipe()
        os.close(read_fd)
        try:
            exit_code, _stdout, stderr = run_tally(SAMPLE, stdout=write_fd)
        finally:
            os.close(write_fd)
    else:
        with open("/dev/full", "wb") as full:
            exit_code, _stdout, stderr = run_tally(SAMPLE, stdout=full)
    assert exit_code == 1
    assert stderr == expected_stderr


@pytest.mark.parametrize(
    ("stdin", "env", "expected_stdout"),
    [
        (
            "café café\n".encode(),
            {"PYTHONIOENCODING": "ascii"},
            "total: 2\ncafé 2\n".encode(),
        )
    ],
    ids=["A14"],
)
def test_utf8_stdout_with_ascii_stdio(
    run_tally: RunTally,
    stdin: bytes,
    env: dict[str, str],
    expected_stdout: bytes,
) -> None:
    """Write UTF-8 stdout bytes even when the stdio encoding is ASCII."""
    exit_code, stdout, stderr = run_tally(stdin=stdin, env=env, text=False)
    assert exit_code == 0
    assert stdout == expected_stdout
    assert stderr == b""


@pytest.mark.parametrize(
    ("stdin", "expected_stderr"),
    [(b"\xff\xfe bad\n", b"tally: cannot read <stdin>: invalid UTF-8\n")],
    ids=["A16"],
)
def test_invalid_utf8_stdin(
    run_tally: RunTally,
    stdin: bytes,
    expected_stderr: bytes,
) -> None:
    """Reject non-UTF-8 stdin with no stdout and an input-read error."""
    exit_code, stdout, stderr = run_tally(stdin=stdin, text=False)
    assert exit_code == 1
    assert stdout == b""
    assert stderr == expected_stderr


@pytest.mark.parametrize(
    ("args", "expected_first_line"),
    [((SAMPLE,), "total: 14")],
    ids=["A11"],
)
def test_installed_console_script(args: tuple[str, ...], expected_first_line: str) -> None:
    """Run the installed console script directly and print the total."""
    script = Path(sys.executable).parent / "tally"
    completed = subprocess.run(
        [str(script), *args],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        env={**os.environ, "LC_ALL": "C.UTF-8"},
        check=False,
    )
    assert completed.returncode == 0
    assert completed.stdout.splitlines()[0] == expected_first_line
