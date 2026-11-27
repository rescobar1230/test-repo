# Construction sequence

```mermaid
flowchart LR
  U01[01 Foundation] --> U02[02 Tokenizer]
  U01 --> U03[03 Counter]
  U02 --> U04[04 CLI assembly]
  U03 --> U04
```

| Unit | Owns | Fills | Tests to green | Completion commands | Blocked by | Runs with |
| --- | --- | --- | --- | --- | --- | --- |
| 01 Foundation | every file in structure.md owned by 01; writes `interfaces/` stubs into `src/` | none | none (all tests land red) | install, typecheck, lint | none | none |
| 02 Tokenizer | `src/tally/tokenizer.py` | `tokenize` | T1–T8 | typecheck, lint, `.venv/bin/pytest -q tests/test_tokenizer.py` | 01 | 03 |
| 03 Counter | `src/tally/counter.py` | `count` | C1–C7 | typecheck, lint, `.venv/bin/pytest -q tests/test_counter.py` | 01 | 02 |
| 04 CLI (assembly) | `src/tally/cli.py` | `main` | A1–A16 | typecheck, lint, `.venv/bin/pytest -q` | 02, 03 | none |

02 and 03 own disjoint files and run concurrently.
