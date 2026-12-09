"""Command-line entry point and composition root."""

import argparse
import json
import os
import select
import sys
from collections.abc import Sequence
from io import TextIOWrapper

from tally.counter import count
from tally.errors import (
    InputNotFoundError,
    InputReadError,
    InputTimeoutError,
    InvalidTopError,
    OutputWriteError,
    TallyError,
)
from tally.tokenizer import tokenize


def _positive_int(value: str) -> int:
    """Return value as an int >= 1, or raise an argparse error otherwise."""
    try:
        parsed = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid int value: {value!r}") from None
    if parsed < 1:
        raise argparse.ArgumentTypeError(str(InvalidTopError(parsed)))
    return parsed


def _wait_seconds(value: str) -> int:
    """Return value as an int >= 1, or raise an argparse error otherwise."""
    try:
        parsed = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid int value: {value!r}") from None
    if parsed < 1:
        raise argparse.ArgumentTypeError(f"--wait must be at least 1, got {parsed}")
    return parsed


def _build_parser() -> argparse.ArgumentParser:
    """Return the argument parser for the tally command line.

    Usage: ``tally [FILE] [--top N] [--json] [--wait SECONDS] [--stop-words STOPFILE]``.
    """
    parser = argparse.ArgumentParser(prog="tally")
    parser.add_argument("file", nargs="?", help="input file (default: stdin)")
    parser.add_argument("--top", type=_positive_int, default=5, help="number of top words")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    parser.add_argument(
        "--wait",
        type=_wait_seconds,
        default=None,
        metavar="SECONDS",
        help="give up if stdin sends no input within SECONDS",
    )
    parser.add_argument(
        "--stop-words",
        default=None,
        metavar="STOPFILE",
        help="exclude words listed in STOPFILE",
    )
    return parser


def _decode(data: bytes, path: str) -> str:
    """Return data decoded as strict UTF-8, raising InputReadError otherwise."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InputReadError(path, "invalid UTF-8") from None


def _read_input(path: str | None, wait: int | None) -> str:
    """Return the text read from path, or from stdin when path is None."""
    if path is None:
        if wait is not None and not select.select([sys.stdin.buffer], [], [], wait)[0]:
            raise InputTimeoutError(wait)
        return _decode(sys.stdin.buffer.read(), "<stdin>")
    try:
        with open(path, "rb") as handle:
            return _decode(handle.read(), path)
    except FileNotFoundError:
        raise InputNotFoundError(path) from None
    except OSError as error:
        raise InputReadError(path, error.strerror or str(error)) from None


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
    args = _build_parser().parse_args(argv)
    try:
        stop_words: frozenset[str] = frozenset()
        if args.stop_words is not None:
            lines = _read_input(args.stop_words, None).splitlines()
            stop_words = frozenset(line.strip().lower() for line in lines if line.strip())
        tally = count(tokenize(_read_input(args.file, args.wait)), args.top, stop_words=stop_words)
        try:
            if isinstance(sys.stdout, TextIOWrapper):
                sys.stdout.reconfigure(encoding="utf-8")
            if args.json:
                payload = {
                    "total": tally.total,
                    "top": [{"word": item.word, "count": item.count} for item in tally.top],
                }
                print(json.dumps(payload))
            else:
                print(f"total: {tally.total}")
                for item in tally.top:
                    print(f"{item.word} {item.count}")
            sys.stdout.flush()
        except OSError as error:
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, sys.stdout.fileno())
            os.close(devnull)
            raise OutputWriteError(error.strerror or str(error)) from None
    except TallyError as error:
        print(f"tally: {error}", file=sys.stderr)
        return 1
    return 0
