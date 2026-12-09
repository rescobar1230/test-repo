"""Acceptance tests S-A: the tally CLI as a process."""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from tests.acceptance.conftest import (
    LOCALE_ENV,
    REPO_ROOT,
    RunTally,
    RunTallyBytes,
    held_tally,
)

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
    run_tally_bytes: RunTallyBytes,
    stdin: bytes,
    env: dict[str, str],
    expected_stdout: bytes,
) -> None:
    """Write UTF-8 stdout bytes even when the stdio encoding is ASCII."""
    exit_code, stdout, stderr = run_tally_bytes(stdin=stdin, env=env)
    assert exit_code == 0
    assert stdout == expected_stdout
    assert stderr == b""


@pytest.mark.parametrize(
    ("stdin", "expected_stderr"),
    [(b"\xff\xfe bad\n", b"tally: cannot read <stdin>: invalid UTF-8\n")],
    ids=["A16"],
)
def test_invalid_utf8_stdin(
    run_tally_bytes: RunTallyBytes,
    stdin: bytes,
    expected_stderr: bytes,
) -> None:
    """Reject non-UTF-8 stdin with no stdout and an input-read error."""
    exit_code, stdout, stderr = run_tally_bytes(stdin=stdin)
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
        env={**os.environ, **LOCALE_ENV},
        check=False,
    )
    assert completed.returncode == 0
    assert completed.stdout.splitlines()[0] == expected_first_line


@pytest.mark.parametrize("value", ["0", "-1", "x"], ids=["W1", "W2", "W3"])
def test_wait_rejects_values_below_one_or_non_int(
    run_tally: RunTally,
    value: str,
) -> None:
    """Criterion 1: --wait 0, -1, and x are argparse usage errors (exit 2)."""
    exit_code, stdout, stderr = run_tally("--wait", value, stdin="")
    assert exit_code == 2
    assert stdout == ""
    assert "usage:" in stderr
    assert "argument --wait" in stderr


def test_wait_times_out_when_no_byte_arrives() -> None:
    """Criterion 2: stdin held open with no bytes and --wait 1 exits 1 after about 1s."""
    started = time.monotonic()
    with held_tally("--wait", "1") as tally:
        exit_code, stdout, stderr = tally.wait(timeout=5)
    elapsed = time.monotonic() - started
    assert exit_code == 1
    assert stdout == b""
    assert stderr == b"tally: no input within 1s\n"
    assert elapsed < 3


def test_wait_does_not_fire_after_the_first_byte() -> None:
    """Criterion 3: a first byte within the wait disables the timeout for the remaining input."""
    with held_tally("--wait", "1") as tally:
        tally.write(b"one two ")
        time.sleep(1.5)
        tally.write(b"two\n")
        tally.close_stdin()
        exit_code, stdout, stderr = tally.wait(timeout=5)
    assert exit_code == 0
    assert stdout == b"total: 3\ntwo 2\none 1\n"
    assert stderr == b""


def test_wait_has_no_effect_with_file() -> None:
    """Criterion 5: with FILE, --wait is ignored and the file result prints."""
    with held_tally(SAMPLE, "--wait", "1") as tally:
        exit_code, stdout, stderr = tally.wait(timeout=5)
    assert exit_code == 0
    assert stdout == b"total: 14\nthe 4\ncat 2\nsat 2\ncats 1\ndog 1\n"
    assert stderr == b""


def test_wait_treats_eof_as_input(run_tally: RunTally) -> None:
    """Criterion 6: EOF before any byte counts as input, so empty stdin prints total: 0."""
    exit_code, stdout, stderr = run_tally("--wait", "1", stdin="")
    assert exit_code == 0
    assert stdout == "total: 0\n"
    assert stderr == ""


STOP = "tests/fixtures/stop.txt"


def test_stop_words_excluded_from_text_output(run_tally: RunTally) -> None:
    """Criterion 1 and 2: STOPFILE words, stripped and lowercased, leave text output."""
    exit_code, stdout, stderr = run_tally(SAMPLE, "--stop-words", STOP)
    assert exit_code == 0
    assert stdout == "total: 8\nsat 2\ncats 1\ndog 1\nmat 1\nno 1\n"
    assert stderr == ""


def test_stop_words_excluded_from_json_output(run_tally: RunTally) -> None:
    """Criterion 5: --json applies the same exclusion to total and top."""
    exit_code, stdout, stderr = run_tally(SAMPLE, "--top", "2", "--json", "--stop-words", STOP)
    assert exit_code == 0
    assert (
        stdout
        == '{"total": 8, "top": [{"word": "sat", "count": 2}, {"word": "cats", "count": 1}]}\n'
    )
    assert stderr == ""


def test_missing_stop_words_file_fails_like_missing_input(run_tally: RunTally) -> None:
    """Criterion 3: a missing STOPFILE prints the file-not-found error and exits 1."""
    exit_code, stdout, stderr = run_tally(SAMPLE, "--stop-words", "missing-stop.txt")
    assert exit_code == 1
    assert stdout == ""
    assert stderr == "tally: file not found: missing-stop.txt\n"


def test_invalid_utf8_stop_words_file_is_a_read_error(run_tally: RunTally, tmp_path: Path) -> None:
    """Criterion 4: STOPFILE is strict UTF-8, mapped to the input file's read error."""
    stop_file = tmp_path / "stop-words.txt"
    stop_file.write_bytes(b"\xff\xfe\n")
    exit_code, stdout, stderr = run_tally(SAMPLE, "--stop-words", str(stop_file))
    assert exit_code == 1
    assert stdout == ""
    assert stderr == f"tally: cannot read {stop_file}: invalid UTF-8\n"
