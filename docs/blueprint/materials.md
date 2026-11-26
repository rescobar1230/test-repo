# Materials

Follows `/home/rigo/.omp/agent/blueprint-defaults.md` except where noted.

## Runtime and tools (exact pins)

| Item | Version |
| --- | --- |
| Python | 3.14 (`requires-python = ">=3.14"`) |
| Runtime dependencies | none (standard library only) |
| Build backend | setuptools 84.2.1 (`[build-system]` `requires = ["setuptools==84.2.1"]`, `build-backend = "setuptools.build_meta"`) |
| pytest | 9.2.0 |
| ruff | 0.17.6 |
| mypy | 2.4.1 |
| actions/checkout | v7.0.1 |
| actions/setup-python | v7.1.0 |

## Commands

| Purpose | Command |
| --- | --- |
| install | `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'` |
| typecheck | `.venv/bin/mypy --strict src tests scripts` |
| lint | `.venv/bin/ruff check . && .venv/bin/ruff format --check .` |
| interfaces | `.venv/bin/python scripts/check_interfaces.py` |
| test | `.venv/bin/pytest -q` |
| single test file | `.venv/bin/pytest -q <path>` |
| run | `.venv/bin/tally [FILE] [--top N] [--json]` |

**Completion commands** (every Unit): typecheck, lint, interfaces, and `.venv/bin/pytest -q <the Unit's test files>`. The Foundation unit's completion commands are install, typecheck, and lint. Separately, as a red-state check that is not a completion command, its `.venv/bin/pytest --collect-only -q` must list every test id from tests.md, and `.venv/bin/pytest -q --tb=no` must report every one of them failing (its tests are red by design; CI stays red until the assembly unit lands).

## pyproject.toml tool config

- `[tool.ruff]` `target-version = "py314"`, `line-length = 100`; `[tool.ruff.lint]` `select = ["E", "F", "W", "I", "B", "UP", "SIM", "D"]`, `ignore = ["D107"]`; `[tool.ruff.lint.pydocstyle]` `convention = "pep257"`.
- `[tool.mypy]` `strict = true`, `disallow_any_explicit = true`, `python_version = "3.14"`.
- `[tool.pytest.ini_options]` `testpaths = ["tests"]`, `pythonpath = ["src"]`.

## CI

`.github/workflows/ci.yml`: on `push` and `pull_request`; one `ubuntu-latest` job: checkout, setup-python (`python-version-file: .python-version`), install, typecheck, lint, interfaces, `.venv/bin/pytest -q`.

## Credentials manifest

None. The project uses no secrets.
