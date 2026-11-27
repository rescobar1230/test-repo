# Conventions

Follows `/home/rigo/.omp/agent/blueprint-defaults.md` §Conventions, with these overrides and additions:

- Override: error classes live in `tally.errors`, not per module.
- Override: test files are exactly those in structure.md; `cli` is covered by acceptance tests and `errors` by C7, A8, A10, A12, A13, A15, A16, so neither has its own `test_<module>.py`.

- Public functions carry a docstring whose first line states what they return; interface-stub docstrings are authoritative.
- `tokenizer` and `counter` are pure: no I/O, no global state.
- The CLI prints results to stdout and errors to stderr as `tally: <message>`; exit code 0 on success, 1 on `TallyError`, 2 on argument errors (argparse default).
- Every runtime or input failure (missing file, unreadable input file, invalid `top` passed to `count`, invalid UTF-8 input, output write failure) raises a subclass of `TallyError` from `tally.errors`. Non-UTF-8 input stays unsupported (Spec out of scope) and is rejected with `InputReadError`. Argument-syntax errors, including `--top` values below 1, are argparse's (exit 2); the CLI declares `--top` with a `type` that rejects values below 1 before `count` is called.
- Imports are absolute (`from tally.counter import count`).
- Tests use plain `assert`, `pytest.raises` for exception rows, and `pytest.mark.parametrize` with the row ids from tests.md as `ids`.
