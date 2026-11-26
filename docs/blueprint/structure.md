# Structure

Every file in the finished project, its owner Unit, and what it holds. No other files may be created except by Amendment.

| Path | Owner | Holds |
| --- | --- | --- |
| `pyproject.toml` | 01 | `[project]` `name = "tally"`, `version = "0.1.0"`, `requires-python = ">=3.14"`, `dependencies = []`; `[project.scripts]` `tally = "tally.cli:main"`; `[project.optional-dependencies]` `dev = ["pytest==9.2.0", "ruff==0.17.6", "mypy==2.4.1"]`; `[build-system]` per materials; `[tool.setuptools.packages.find]` `where = ["src"]`; ruff/mypy/pytest config per materials |
| `.python-version` | 01 | `3.14` |
| `.gitignore` | 01 | `.venv/`, `__pycache__/`, `*.egg-info/`, `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/` |
| `.github/workflows/ci.yml` | 01 | CI running the completion commands |
| `scripts/check_interfaces.py` | 01 | Fails when a `src/tally` module's public surface (signatures, classes, fields, docstrings) drifts from its `interfaces/` stub |
| `README.md` | 01 | One-paragraph description and the install/usage commands |
| `src/tally/__init__.py` | 01 | Package marker; `__all__: list[str] = []` |
| `src/tally/errors.py` | 01 | `TallyError`, `InputNotFoundError`, `InvalidTopError`, `InputReadError`, `OutputWriteError`, copied verbatim from `interfaces/` (final, no stubs) |
| `src/tally/tokenizer.py` | 02 | `tokenize` |
| `src/tally/counter.py` | 03 | `WordCount`, `Tally`, `count` |
| `src/tally/cli.py` | 04 | `main`, argument parsing, input reading, text and JSON formatting |
| `tests/__init__.py` | 01 | one-line package docstring |
| `tests/test_tokenizer.py` | 01 | Test table T1–T8 |
| `tests/test_counter.py` | 01 | Test table C1–C7 |
| `tests/acceptance/__init__.py` | 01 | one-line package docstring |
| `tests/acceptance/conftest.py` | 01 | `run_tally` fixture: runs the CLI as a subprocess |
| `tests/acceptance/test_cli.py` | 01 | Acceptance tests A1–A16 |
| `tests/fixtures/sample.txt` | 01 | Fixture text (tests.md §Fixtures) |
| `tests/fixtures/ties.txt` | 01 | Fixture text (tests.md §Fixtures) |

Module boundaries: `tokenizer` knows nothing of counting; `counter` takes already-normalized words; `cli` is the composition root and the only module doing I/O.
