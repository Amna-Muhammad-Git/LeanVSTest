# Lean vs Automated Tests

Can a formal proof catch bugs that ordinary tests miss?

This project checks the same small bank account in two ways:

- **Lean:** the rules are written as theorems, and Lean proves them for every possible input.
- **Python:** unit tests and random property tests check the same rules on sample inputs.

We introduced five deliberate bugs and recorded which method caught each one.

## Results

| Bug | Lean | Python |
|---|---|---|
| M0: correct code (control) | Accepted | All pass |
| M1: no balance check | Caught | Caught |
| M2: refuses exact balance | **Missed** | Caught |
| M3: deposit subtracts | Caught | Caught |
| M4: transfer never debits | Caught | Caught |
| M5: transfer adds extra unit | Caught | Caught |

Lean caught 4 of 5 bugs. Python caught 5 of 5.

Lean missed M2 because the rule it checks ("the balance is never negative") still holds for that bug. A proof is only as strong as the rules written in it.

The full write-up is in [`report/`](report/).

## Project structure

```
lean/          Lean bank account, proofs, and a deliberately broken file
python/        Python bank account, unit tests, and property tests
comparison/    Script that runs all six versions through both checks
report/        Report (PDF, DOCX, and Markdown)
figures/       Screenshots used in the report
```

## Run it

**Lean** (needs [elan](https://github.com/leanprover/elan)):

```bash
cd lean
lake build
```

A successful build ends with `Build completed successfully.`

**Python** (needs Python 3.10+):

```bash
cd python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest -v
```

All 8 tests should pass.

**Full comparison** (from the repo root, with elan and the Python environment active):

```bash
python3 comparison/driver.py
```

Results are saved to `comparison/results.json`.
