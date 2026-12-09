"""Command-line entry point and composition root."""

from collections.abc import Sequence


def main(argv: Sequence[str] | None = None) -> int:
    """Run tally and return the process exit code.

    Usage: ``tally [FILE] [--top N] [--json] [--wait SECONDS] [--stop-words STOPFILE]``.
    Reads FILE or stdin when FILE is omitted.
    ``--top`` is an int >= 1 (argparse rejects others with exit 2); default 5.
    ``--wait`` is an int >= 1 (argparse rejects others with exit 2); with stdin, if no byte
    arrives within SECONDS, raises ``InputTimeoutError(SECONDS)``; ignored when FILE is given.
    ``--stop-words`` reads STOPFILE as strict UTF-8, like FILE; each line stripped of
    surrounding whitespace and lowercased is a stop word, and blank lines are ignored.
    Tokens equal to a stop word are excluded from the total and the ranking; matching is exact.
    Reading STOPFILE maps errors exactly like FILE: ``InputNotFoundError(path)`` or
    ``InputReadError(path, reason)``.
    Text output, one line each: ``total: <n>`` then ``<word> <count>`` per top word.
    JSON output: ``json.dumps({"total": n, "top": [{"word": w, "count": c}, ...]})`` on one line.
    stdout is reconfigured to UTF-8 before writing; stdin and FILE are decoded as strict UTF-8.
    A ``TallyError`` prints ``tally: <message>`` to stderr and returns 1.
    ``FileNotFoundError`` while reading FILE raises ``InputNotFoundError(path)``; any
    other ``OSError`` while reading FILE raises ``InputReadError(path, exc.strerror or str(exc))``.
    Invalid UTF-8 in FILE or stdin raises ``InputReadError(path or "<stdin>", "invalid UTF-8")``.
    Output is written and ``sys.stdout.flush()`` called in one guarded block; any ``OSError``
    there raises ``OutputWriteError(exc.strerror or str(exc))``. On ``BrokenPipeError`` stdout
    is first redirected to ``os.devnull`` so the interpreter's final flush at exit prints nothing.
    """
    raise NotImplementedError
