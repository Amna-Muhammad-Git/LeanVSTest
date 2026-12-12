# Lean vs Automated Tests

Can a formal proof catch bugs that ordinary tests miss?

This project checks the same small bank account in two ways:

- **Lean:** the rules are written as theorems, and Lean's proof checker verifies them for every possible input.
- **Python:** unit tests and random property tests (using Hypothesis) check the same rules on sampled inputs.

Five deliberate bugs were introduced one at a time, and the method that caught each one was recorded.

## Results

| ID | Bug | Lean proof | Python tests |
|---|---|---|---|
| M0 | Correct code (control) | Accepted | All pass |
| M1 | No balance check on withdraw | Rejected | Caught |
| M2 | Withdraw refuses exact balance | **Accepted** | Caught |
| M3 | Deposit subtracts | Rejected | Caught |
| M4 | Transfer never debits source | Rejected | Caught |
| M5 | Transfer adds one extra unit | Rejected | Caught |

Lean caught 4 of 5 bugs. Python caught 5 of 5.

The one bug Lean missed (M2) does not break the rule Lean checks ("the balance is never negative"). A proof is only as strong as the rules written in it. Adding the rule "withdrawing the full balance succeeds" would let Lean catch M2 too.

The full write-up is in [`report/`](report/).

## Repository layout

```
lean/          Lean project: bank account, theorems, and a deliberately broken file
python/        Python bank account, unit tests, and property tests
comparison/    Driver script that runs all six versions through both methods
report/        Final report (PDF and DOCX)
figures/       Screenshots used in the report
```

## Requirements

- Linux or macOS (tested on Ubuntu 22.04)
- [elan](https://github.com/leanprover/elan), the Lean version manager. The Lean version is pinned in `lean/lean-toolchain`, so elan installs the right one.
- Python 3.10 or newer

## Lean: verify the proofs

```bash
curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh
source $HOME/.elan/env

cd lean
lake build
```

A successful build ends with `Build completed successfully.` The `#eval` lines print example results, and `depends on axioms: [propext, Quot.sound]` shows that the proofs use no hidden assumptions.

`BankLean/Broken.lean` is **not** part of the build. It is a withdraw with no balance check, and Lean is expected to reject it:

```bash
lake env lean BankLean/Broken.lean
# error: omega could not prove the goal
```

That error is the intended result.

## Python: run the tests

```bash
cd python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest -v
```

All 8 tests should pass. To see the off-by-one bug get caught, change `if amount > balance:` to `if amount >= balance:` in `bank.py` and run the tests again. `test_unit_withdraw_exact_balance` should fail.

## Run the full comparison

From the repo root, with the Python virtual environment active and elan loaded:

```bash
python3 comparison/driver.py
```

The script builds each of the six versions, runs the Lean compiler and pytest on each one, and writes the results to `comparison/results.json`. Expected output:

| Version | Lean | Python |
|---|---|---|
| M0 | accepted | all passed |
| M1 | CAUGHT | CAUGHT |
| M2 | accepted | CAUGHT |
| M3 | CAUGHT | CAUGHT |
| M4 | CAUGHT | CAUGHT |
| M5 | CAUGHT | CAUGHT |

## License

MIT
