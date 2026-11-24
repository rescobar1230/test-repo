# Tests

Seams: `tokenize` (S-T), `count` (S-C), the CLI as a process (S-A). Once Blueprint Approval is recorded in index.md, it confirms these seams as user-confirmed. Expected values come from the Spec; never recompute them with the code under test.

## Fixtures

`tests/fixtures/sample.txt` (exact bytes, trailing newline):

```text
The cat sat on the mat. The dog sat, too!
Cats? No: the cat.
```

`tests/fixtures/ties.txt`:

```text
b a c b a c d
```

## S-T: `tokenize` (`tests/test_tokenizer.py`)

| Id | Input | Expected |
| --- | --- | --- |
| T1 | `""` | `[]` |
| T2 | `"Hello world"` | `["hello", "world"]` |
| T3 | `"  spaced\tout\nlines  "` | `["spaced", "out", "lines"]` |
| T4 | `"end. (start) \"quoted\""` | `["end", "start", "quoted"]` |
| T5 | `"don't e-mail"` | `["don't", "e-mail"]` |
| T6 | `"... -- !!"` | `[]` |
| T7 | `"The THE the"` | `["the", "the", "the"]` |
| T8 | `"café Ünïcode"` | `["café", "ünïcode"]` |

## S-C: `count` (`tests/test_counter.py`)

| Id | Words | top | Expected `Tally` |
| --- | --- | --- | --- |
| C1 | `[]` | 5 | `Tally(0, ())` |
| C2 | `["a"]` | 5 | `Tally(1, (WordCount("a", 1),))` |
| C3 | `["b", "a", "b"]` | 5 | `Tally(3, (WordCount("b", 2), WordCount("a", 1)))` |
| C4 | `["b", "a", "c", "b", "a", "c", "d"]` | 2 | `Tally(7, (WordCount("a", 2), WordCount("b", 2)))` |
| C5 | `["z", "y", "x"]` | 5 | `Tally(3, (WordCount("x", 1), WordCount("y", 1), WordCount("z", 1)))` |
| C6 | `["a", "b", "c"]` | 1 | `Tally(3, (WordCount("a", 1),))` |
| C7 | `["a"]` | 0 | raises `InvalidTopError` whose `str()` is `--top must be at least 1, got 0` and `.top == 0` |

## S-A: acceptance (`tests/acceptance/test_cli.py`)

`run_tally(*args, stdin=None, stdout=None, env=None, text=True)` runs `[sys.executable, "-c", "import sys; from tally.cli import main; sys.exit(main())", *args]` with `PYTHONPATH=src` and `LC_ALL=C.UTF-8` as the base env (`env` is merged over it), cwd = repo root, and returns `(exit_code, stdout, stderr)`; stdin is `str` or `bytes`, stdout is a file descriptor or binary file target (when one is given, the returned stdout is `""` or `b""`), and `text=False` returns bytes. Every acceptance subprocess (including A11's console script) runs with `LC_ALL=C.UTF-8` to pin `strerror` text.

| Id | Story | Invocation | Expected |
| --- | --- | --- | --- |
| A1 | US1 | `tests/fixtures/sample.txt` | exit 0; stdout first line `total: 14` |
| A2 | US2 | no file, stdin `"one two two\n"` | exit 0; stdout `total: 3\ntwo 2\none 1\n` |
| A3 | US3 | `tests/fixtures/sample.txt` | stdout `total: 14\nthe 4\ncat 2\nsat 2\ncats 1\ndog 1\n` |
| A4 | US4 | `tests/fixtures/sample.txt --top 2` | stdout `total: 14\nthe 4\ncat 2\n` |
| A5 | US5 | stdin `"The THE the\n"` | stdout `total: 3\nthe 3\n` |
| A6 | US6 | stdin `"end. end\n"` | stdout `total: 2\nend 2\n` |
| A7 | US7 | `tests/fixtures/ties.txt --top 3` | stdout `total: 7\na 2\nb 2\nc 2\n` |
| A8 | US8 | `missing.txt` | exit 1; stdout empty; stderr `tally: file not found: missing.txt\n` |
| A9 | US9 | `tests/fixtures/sample.txt --top 2 --json` | exit 0; stdout `{"total": 14, "top": [{"word": "the", "count": 4}, {"word": "cat", "count": 2}]}\n` |
| A10 | US4 | `tests/fixtures/sample.txt --top 0` | exit 2; stdout empty; stderr contains `--top` |
| A11 | US1 | the installed console script `Path(sys.executable).parent / "tally"` run directly with `tests/fixtures/sample.txt` (not via `run_tally`), cwd = repo root | exit 0; stdout first line `total: 14` |
| A12 | US8 | `tests/fixtures` (a directory) | exit 1; stdout empty; stderr `tally: cannot read tests/fixtures: Is a directory\n` |
| A13 | US8 | `tests/fixtures/sample.txt`, stdout = write end of an `os.pipe()` whose read end is closed before start | exit 1; stderr `tally: cannot write output: Broken pipe\n` |
| A14 | US1 | stdin UTF-8 bytes `café café\n`, env `PYTHONIOENCODING=ascii` | exit 0; stdout bytes = UTF-8 of `total: 2\ncafé 2\n` |
| A15 | US8 | `tests/fixtures/sample.txt`, stdout opened on `/dev/full` | exit 1; stderr `tally: cannot write output: No space left on device\n` |
| A16 | US8 | stdin bytes `b"\xff\xfe bad\n"` | exit 1; stdout empty; stderr `tally: cannot read <stdin>: invalid UTF-8\n` |
