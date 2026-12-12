## Lean vs Automated Tests

## Project:Checking a Bank Account

## Abstract:

Software bugs often hide in cases nobody thought to test. The purpose of this research project is simple: can a formal proof catch bugs that ordinary tests miss? To answer this, a small bank account program is written with deposit, withdraw, and transfer functions, and checked in two ways. In Lean, we wrote the rules (rules: a property the code must always satisfy, such as 'the balance is never negative’) as theorems and let Lean's proof checker verify them for every possible input. In Python, we wrote unit tests and random property tests. We then introduced five deliberate bugs, one at a time, into each version and recorded which method caught each one.

Lean caught four of the five bugs. The Python tests caught all five. The one bug Lean missed was a refused withdrawal of the exact balance. This did not break the rule Lean was checking, so Lean accepted it. These results indicate that Lean is strongest when the rules are written down completely, while tests are useful for behavior that a rule doesn't mention. The two methods work best together.

## 1. Introduction

We know that most programs are checked with tests. A test runs the code on a chosen input and compares the result with what we expect. Tests are quick to write, but they only cover the cases someone thought of.

While, lean is a programming language with a builtin proof checker. We can state a rule about our code, such as “the balance is never negative”, and prove it for every possible input. Lean's kernel checks the proof before the code runs.

## 2. The Lean Part

## 2.1 The code

The bank account has a single field, “balance”, which is a whole number that can be positive or negative. The Int type (whole numbers, including negatives) i used on purpose. If I had used a type that can't go below zero, the rule would be automatic and there would be nothing to prove.


Functions written are:

- deposit adds money to the balance.

- withdraw subtracts money, but only if the amount is no more than the balance. Otherwise it returns none, which means "refused."

- transfer withdraws from one account and deposits into another. It only moves money if the withdrawal succeeds.

## 2.2 The rules proved

These are as theorems:

- 1. Deposit keeps the balance non-negative. If the balance starts at zero or more, and the deposit is zero or more, the new balance is also zero or more.

- 2. Withdraw keeps the balance non-negative. If a withdrawal succeeds, the new balance is zero or more.

- 3. Transfer conserves money. After a successful transfer, the total money in both accounts is the same as before. (For example: Alice has 100 and Bob has 20, so the total is 120. When Alice transfers 30 to Bob, she has 70 and Bob has 50, and the total is still 120.)

- 4. Transfer keeps both balances non-negative.

So what the Lean does is it checks each theorem by working through a logical argument. For example, for withdraw, the argument is: the withdrawal only happens when the amount is at most the balance, so subtracting it leaves a result of zero or more. This argument applies to every balance and every amount at once. Lean does not run the function on specific numbers.

## 2.3 What Lean accepts

When the file is compiled, Lean checks every theorem. If one fails, the whole file is rejected. I also checked that the proofs don't rely on hidden assumptions. Lean reports that they depend only on two standard foundations, propext and Quot.sound.

Lean also ran the functions on a few examples at compile time. These examples are not proofs. They only show the functions working on specific numbers.


## 3. The Experiment Performed

Six versions of the bank code were made:

|   | Version |   | Bug |   |
| --- | --- | --- | --- | --- |
| MO | Correct code |   | None (control) |   |
| M1 | No | heck on | can go | negati |
|   | ‘Withdraw refuses exact balance |   | Valid withdrawal is refused |   |
| M3 | Deposit subtracts |   | Money disappears |   |
| M4 |   | Transfer doesn’t take from source | Money is created |   |
| Ms | Transfer adds one extra unit |   | Money is created |   |

M0 is the control. I expected both methods to accept it. M1 through M5 are bugs. Each one is expected to be caught.

For each version, we ran:

- Lean: compile the file. If it compiles, the proofs were accepted. If not, the bug was caught.

- Python: run all eight tests with pytest. If any test fails, the bug was caught.

Both methods checked the same logic and the same bugs.

## 4. The Lean Results

Lean compiled the correct version, and every theorem was accepted. Lean rejected four of the five buggy versions:

- M1 (no balance check): rejected. Lean could not prove the balance stays non- negative.

- M3 (deposit subtracts): rejected.

- M4 (transfer never debits): rejected.

- M5 (transfer adds an extra unit): rejected.

Lean accepted M2 (refusing the exact balance). The reason is refusing a withdrawal of the full balance does not make the balance negative. So the rule I wrote down was still true. Lean totally only depends on the rules written, and this bug breaks a rule we never wrote.


*Figure 1: Lean build results. The correct code builds successfully, with the #eval outputs and the axioms check (propext, Quot.sound). The broken file fails with the omega error.*

## 5. The Python Part

## 5.1 The tests

We wrote two kinds of tests:

- Unit tests (5): each one checks a specific example chosen by a person. For instance, withdraw(100, 100) should return 0.

- Property tests (3): each one checks a rule on 500 random inputs. For example, deposit should never produce a negative balance.

The property tests follow the same rules as the Lean theorems. The difference is how they check. Lean covers all inputs with a proof. The property tests check a sample. Hypothesis, the library used in code, also tries edge cases like zero and very large numbers, because bugs often hide there.

```
---- Unit tests: examples chosen by a developer
test_unit_deposit():
assert deposit(100, 30) == 130
def test_unit_withdraw_ok():
assert withdraw(100, 30) == 70
def test_unit_withdraw_exact_balance():
assert withdraw(100, 100) ==
def test_unit_withdraw_refused()
with pytest.raises(InsufficientFunds):
withdraw(50, 80)
def test_unit_transfer():
assert transfer(100, 20, 30) == (70, 50)
```

*Figure 2: Python unit tests from test_bank.py. Each test checks one example chosen by a person.*


```
\# ---- Property tests: the same rules as the Lean theorems, on random inputs ----
@given(bal=money, amt=money)
@settings(max_examples=500)
def test_prop_deposit_nonneg(bal, amt):
assert deposit(bal, amt) >= ©
@given(bal=money, amt:
@settings(max_example:
def test_prop_withdraw_nonneg(bal, amt):
try:
assert withdraw(bal, amt) >= ©
except InsufficientFunds:
pass
@given(src=money, dst=money, amt=money)
@settings(max_examples=500)
def test_prop_transfer_conserves(src, dst, amt):
try:
s, d = transfer(src, dst, amt)
except InsufficientFunds:
return
assert s + d src + dst
```

*Figure 3: Python property tests from test_bank.py. Each test checks a rule on 500 random inputs.*

## 5.2 What we ran

With the correct code, all 8 tests passed. Then I changed the withdraw check from amount > balance to amount >= balance, which is the off-by-one bug M2. One test failed: test_unit_withdraw_exact_balance. The three property tests still passed.

The property tests passed because the buggy code never produced a negative balance. It refused some valid withdrawals, and the property tests only check for negative balances. The unit test caught the bug because someone wrote down the exact expected result.

*Figure 4: All 8 Python tests pass on the correct code.*


*Figure 5: After changing > to >= in the withdraw check, test_unit_withdraw_exact_balance fails. The other tests still pass.*

## 5.3 Results across all six versions

## 6. Comparison

Lean caught 4 of 5 bugs. Python caught 5 of 5.

Here is what each method is good at.

Lean is strongest for rules written in the spec. When Lean accepts a theorem, it's certain. The rule holds for every possible input, not just the ones we tried. For M1, M3, M4, and M5, the proof covered every case the bug could appear in.

Python is strongest for behavior the spec doesn't mention. The off-by-one bug is a real bug, but it doesn't break the non-negative rule. Only a specific example caught it.

Lean's weak point is the spec. A proof only checks what I wrote down. If the spec is incomplete, the proof can pass even when the behavior is wrong.


Python's weak point is coverage. A test only checks the inputs it runs. If a bug only shows up for an input nobody tested and the random samples missed, the test passes.

Effort is different too. Writing the Lean proofs took more thought and more lines than the Python tests. This comparison measures bugs caught, not how long each took to write.

*Figure 6: Results across all six versions*

## 7. Conclusion

For this bank account, Lean and Python each caught bugs the other could miss.

Lean guarantees that a rule holds for every input, as long as the rule is in the spec. That's a strong guarantee, and it's checked before the program runs.

Python tests are quicker to write and can check behavior the spec doesn't cover. They only catch bugs in the inputs they run.

If we had to pick one, we would want both. Lean proves the core rules. Tests check the details and examples that the rules don't say. The M2 bug shows the lesson: a proof is only as strong as the rules it was given. Adding a rule like "withdrawing the full balance succeeds" would let Lean catch that bug too.
