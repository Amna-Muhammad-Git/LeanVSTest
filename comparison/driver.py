"""
Runs six versions of the bank code (one correct, five buggy) through both
checks and records which ones are caught.

  Lean:   the proof file must compile (lake env lean). A failure = caught.
  Python: pytest must pass.                             A failure = caught.

Run from the repo root:
    python3 comparison/driver.py

Requires: Lean installed through elan (lake on PATH) and pytest/hypothesis
installed for the Python interpreter running this script.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEAN_DIR = os.path.join(ROOT, "lean")
PY_DIR = os.path.join(ROOT, "python")
RESULTS = os.path.join(HERE, "results.json")

LEAN_SRC = os.path.join(LEAN_DIR, "BankLean", "Basic.lean")
PY_BANK = os.path.join(PY_DIR, "bank.py")
PY_TESTS = os.path.join(PY_DIR, "test_bank.py")

# Each mutant: (id, description, Lean replacement, Python replacement)
# A replacement is (old, new). None means "leave the file unchanged".
MUTANTS = [
    ("M0", "Control: correct code", None, None),
    ("M1", "Withdraw has no balance check",
        ("if amt ≤ acc.balance then", "if true then"),
        ("if amount > balance:", "if False:")),
    ("M2", "Withdraw refuses exact balance (off by one)",
        ("if amt ≤ acc.balance then", "if amt < acc.balance then"),
        ("if amount > balance:", "if amount >= balance:")),
    ("M3", "Deposit subtracts instead of adding",
        ("{ acc with balance := acc.balance + amt }",
         "{ acc with balance := acc.balance - amt }"),
        ("return balance + amount", "return balance - amount")),
    ("M4", "Transfer never debits the source",
        ("| some s => some (s, deposit dst amt)",
         "| some _ => some (src, deposit dst amt)"),
        ("new_src = withdraw(src, amount)", "new_src = src")),
    ("M5", "Transfer credits one extra unit",
        ("some (s, deposit dst amt)", "some (s, deposit dst (amt + 1))"),
        ("new_dst = deposit(dst, amount)", "new_dst = deposit(dst, amount + 1)")),
]


def apply(text, change):
    if change is None:
        return text
    old, new = change
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Pattern must appear exactly once, found {count}: {old!r}")
    return text.replace(old, new)


def lean_check(mutant_src, work):
    """Compile the Lean file with the project's pinned toolchain. True = accepted."""
    path = os.path.join(work, "Basic.lean")
    with open(path, "w", encoding="utf-8") as f:
        f.write(mutant_src)
    t0 = time.time()
    r = subprocess.run(["lake", "env", "lean", path], cwd=LEAN_DIR,
                       capture_output=True, text=True)
    elapsed = time.time() - t0
    output = (r.stdout + r.stderr).strip()
    error = next((line for line in output.splitlines() if "error" in line), "")
    return r.returncode == 0, error, round(elapsed, 1)


def python_check(mutant_bank, work):
    """Run pytest against the mutated bank module. True = all tests passed."""
    with open(os.path.join(work, "bank.py"), "w", encoding="utf-8") as f:
        f.write(mutant_bank)
    shutil.copy(PY_TESTS, work)
    t0 = time.time()
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "test_bank.py"], cwd=work, capture_output=True, text=True)
    elapsed = time.time() - t0
    failed = [line.split("::")[1].split(" ")[0]
              for line in r.stdout.splitlines() if line.startswith("FAILED")]
    summary = next((line for line in reversed(r.stdout.splitlines())
                    if " passed" in line or " failed" in line), "")
    return r.returncode == 0, failed, summary.strip("= "), round(elapsed, 1)


def main():
    with open(LEAN_SRC, encoding="utf-8") as f:
        lean_base = f.read()
    with open(PY_BANK, encoding="utf-8") as f:
        py_base = f.read()

    rows = []
    for mid, desc, lean_change, py_change in MUTANTS:
        with tempfile.TemporaryDirectory() as lean_work, \
             tempfile.TemporaryDirectory() as py_work:
            lean_ok, lean_error, lean_time = lean_check(apply(lean_base, lean_change), lean_work)
            py_ok, py_failed, py_summary, py_time = python_check(apply(py_base, py_change), py_work)

        row = {
            "id": mid,
            "description": desc,
            "lean_accepted": lean_ok,
            "lean_caught": not lean_ok,
            "lean_error": lean_error,
            "lean_seconds": lean_time,
            "python_all_passed": py_ok,
            "python_caught": not py_ok,
            "python_failed_tests": py_failed,
            "python_summary": py_summary,
            "python_seconds": py_time,
        }
        rows.append(row)
        print(f"{mid}  {desc}")
        print(f"     Lean:   {'accepted' if lean_ok else 'CAUGHT'}")
        print(f"     Python: {'all passed' if py_ok else 'CAUGHT (' + ', '.join(py_failed) + ')'}")

    with open(RESULTS, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(f"\nWrote {RESULTS}")


if __name__ == "__main__":
    main()
