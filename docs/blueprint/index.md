# Blueprint: tally

- **Spec:** `.scratch/s3-trial/spec.md` (agent-workspace vault), user stories US1–US9.
- **Repo:** `rescobar1230/test-repo`. Integration branch `blueprint/tally`.
- **Protocol:** `/home/rigo/.omp/agent/blueprint/PROTOCOL.md`.

## Sheets

- [structure](structure.md) · [materials](materials.md) · [conventions](conventions.md) · [interfaces](interfaces/) · [tests](tests.md) · [sequence](sequence.md)

## Units

| Unit | Title | Blocked by |
| --- | --- | --- |
| 01 | Foundation | none |
| 02 | Tokenizer | 01 |
| 03 | Counter | 01 |
| 04 | CLI (assembly) | 02, 03 |

## Approval

Approved 2026-11-23 (label `blueprint:approved` on issue #1; Decision register comment on #1). Approval given by the operating agent under the user's explicit delegation for the S3 trial. Approval confirms every seam in tests.md (S-T, S-C, S-A) as user-confirmed.

## Amendment log

- **A1** (2026-11-23, question #6): materials.md red-state check command `pytest -q --collect-only -q` → `pytest --collect-only -q` (the doubled `-q` prints per-file counts, not ids). Work order #2 updated to match.
- **A2** (2026-11-23, question #7): Work order #4 line "Ties are ordered by first appearance in the input." removed; it contradicted US7, the counter interface, and C4/C5/A7. Ties stay alphabetical. No Sheet change.
- **A3** (2026-11-23, question #8): `InputReadError` added (errors.py interface and src); cli.py interface states FileNotFoundError → `InputNotFoundError`, other OSError → `InputReadError`; acceptance A12 added (tests.md, test_cli.py); conventions failure list adds "unreadable input file"; structure errors row and acceptance row A1–A12; sequence row 04 A1–A12. Work order #5 updated to match.
- **A4** (2026-11-23, question #9): `OutputWriteError` added (errors.py interface and src, exact code); cli.py interface docstring and src `main` state stdout reconfigured to UTF-8, stdin/FILE decoded as strict UTF-8, invalid UTF-8 → `InputReadError(path or "<stdin>", "invalid UTF-8")`, output written and flushed in one guarded block → `OutputWriteError(exc.strerror or str(exc))`, BrokenPipeError redirecting stdout to `os.devnull` first; tests.md pins `LC_ALL=C.UTF-8` for every acceptance subprocess and adds A13–A16; test_cli.py and conftest.py add A13 (closed pipe), A14 (`PYTHONIOENCODING=ascii`), A15 (`/dev/full`), A16 (invalid UTF-8 stdin); conventions failure list adds "invalid UTF-8 input" and "output write failure", noting non-UTF-8 input stays unsupported; structure errors row lists `OutputWriteError` and acceptance A1–A16; sequence row 04 A1–A16. Work order issue bodies are not updated (all Units closed). tests.md S-A preamble documents the extended `run_tally` signature.
- **A5** (2026-11-23, question #10): conventions.md wording: public-function docstring rule now "whose first line states what they return; interface-stub docstrings are authoritative"; tests rule adds `pytest.raises` for exception rows; coverage override line now `errors` by C7, A8, A10, A12, A13, A15, A16. Ruff `D` enforcement remains a retro finding for the user.
- **A6** (2026-11-26, retro report on #1, user request "add checks and patch retro findings"): enforcement added: ruff `D` (pep257, `D107` ignored), mypy `disallow_any_explicit`, and `scripts/check_interfaces.py` (src public surface must equal the interface stubs) as a CI step and completion command; docstrings added to `WordCount`, `Tally` (interface and src), test packages, and the `RunTally` protocols; `REPO_ROOT` defined once in conftest.py; red-state run uses `--tb=no`; CI is red by design until the assembly unit lands (materials.md). No test row or expectation changed.
