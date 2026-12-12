/-
  Deliberately broken: withdraw WITHOUT the balance check.
  This file is NOT part of the build. Compile it alone to see Lean reject it.
-/
import BankLean.Basic

def withdrawNoCheck (acc : Account) (amt : Int) : Account :=
  { acc with balance := acc.balance - amt }

-- Attempt to prove the invariant. This must FAIL.
theorem withdrawNoCheck_nonneg (acc : Account) (amt : Int)
    (hacc : NonNeg acc) : NonNeg (withdrawNoCheck acc amt) := by
  unfold NonNeg at *
  unfold withdrawNoCheck
  show 0 ≤ acc.balance - amt
  omega
