"""Command-line entry point and composition root."""

import argparse
import json
import os
import sys
from collections.abc import Sequence
from io import TextIOWrapper

from tally.counter import count
from tally.errors import (
    InputNotFoundError,
    InputReadError,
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


def _build_parser() -> argparse.ArgumentParser:
    """Return the argument parser for ``tally [FILE] [--top N] [--json]``."""
    parser = argparse.ArgumentParser(prog="tally")
    parser.add_argument("file", nargs="?", help="input file (default: stdin)")
    parser.add_argument("--top", type=_positive_int, default=5, help="number of top words")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    return parser


def _decode(data: bytes, path: str) -> str:
    """Return data decoded as strict UTF-8, raising InputReadError otherwise."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InputReadError(path, "invalid UTF-8") from None


def _read_input(path: str | None) -> str:
    """Return the text read from path, or from stdin when path is None."""
    if path is None:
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

    Usage: ``tally [FILE] [--top N] [--json]``. Reads FILE, or stdin when FILE is omitted.
    ``--top`` is an int >= 1 (argparse rejects others with exit 2); default 5.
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
        tally = count(tokenize(_read_input(args.file)), args.top)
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
            if isinstance(error, BrokenPipeError):
                devnull = os.open(os.devnull, os.O_WRONLY)
                os.dup2(devnull, sys.stdout.fileno())
                os.close(devnull)
            raise OutputWriteError(error.strerror or str(error)) from None
    except TallyError as error:
        print(f"tally: {error}", file=sys.stderr)
        return 1
    return 0
