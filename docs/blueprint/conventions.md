# Conventions

Follows `/home/rigo/.omp/agent/blueprint-defaults.md` §Conventions, with these overrides and additions:

- Override: error classes live in `tally.errors`, not per module.
- Override: test files are exactly those in structure.md; `cli` is covered by acceptance tests and `errors` by C7, A8, A10, so neither has its own `test_<module>.py`.

- Public functions carry a one-line docstring stating what they return.
- `tokenizer` and `counter` are pure: no I/O, no global state.
- The CLI prints results to stdout and errors to stderr as `tally: <message>`; exit code 0 on success, 1 on `TallyError`, 2 on argument errors (argparse default).
- Every runtime or input failure (missing file, unreadable input file, invalid `top` passed to `count`) raises a subclass of `TallyError` from `tally.errors`. Argument-syntax errors, including `--top` values below 1, are argparse's (exit 2); the CLI declares `--top` with a `type` that rejects values below 1 before `count` is called.
- Imports are absolute (`from tally.counter import count`).
- Tests use plain `assert` and `pytest.mark.parametrize` with the row ids from tests.md as `ids`.
