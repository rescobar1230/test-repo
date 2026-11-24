"""Acceptance tests S-A: the tally CLI as a process."""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
RunTally = Callable[..., tuple[int, str, str]]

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
        check=False,
    )
    assert completed.returncode == 0
    assert completed.stdout.splitlines()[0] == expected_first_line
