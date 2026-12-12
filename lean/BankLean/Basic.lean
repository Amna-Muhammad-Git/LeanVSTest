/-
  A bank account in Lean 4.
  Spec (human-written) -> implementation -> proof, checked by the kernel.
-/

structure Account where
  balance : Int
  deriving Repr

/-! ## Implementation -/

def deposit (acc : Account) (amt : Int) : Account :=
  { acc with balance := acc.balance + amt }

def withdraw (acc : Account) (amt : Int) : Option Account :=
  if amt ≤ acc.balance then
    some { acc with balance := acc.balance - amt }
  else
    none

def transfer (src dst : Account) (amt : Int) : Option (Account × Account) :=
  match withdraw src amt with
  | some s => some (s, deposit dst amt)
  | none => none

/-! ## Specifications -/

def NonNeg (acc : Account) : Prop := 0 ≤ acc.balance

/-! ## Proofs -/

theorem deposit_preserves (acc : Account) (amt : Int)
    (hamt : 0 ≤ amt) (hacc : NonNeg acc) :
    NonNeg (deposit acc amt) := by
  unfold NonNeg at *
  show 0 ≤ acc.balance + amt
  omega

theorem withdraw_balance (acc acc' : Account) (amt : Int)
    (h : withdraw acc amt = some acc') :
    acc'.balance = acc.balance - amt := by
  unfold withdraw at h
  split at h
  · have h' := Option.some.inj h
    subst h'
    rfl
  · contradiction

theorem withdraw_preserves (acc acc' : Account) (amt : Int)
    (h : withdraw acc amt = some acc') :
    NonNeg acc' := by
  unfold NonNeg
  rw [withdraw_balance acc acc' amt h]
  unfold withdraw at h
  split at h
  · rename_i hle
    omega
  · contradiction

theorem transfer_conserves (src dst : Account) (amt : Int)
    (r : Account × Account) (h : transfer src dst amt = some r) :
    r.1.balance + r.2.balance = src.balance + dst.balance := by
  unfold transfer at h
  cases hw : withdraw src amt with
  | none => simp [hw] at h
  | some s =>
    simp only [hw] at h
    have hr := Option.some.inj h
    subst hr
    have hb := withdraw_balance src s amt hw
    show (s.balance) + (dst.balance + amt) = src.balance + dst.balance
    omega

theorem transfer_nonneg (src dst : Account) (amt : Int)
    (r : Account × Account) (hdst : NonNeg dst)
    (hamt : 0 ≤ amt) (h : transfer src dst amt = some r) :
    NonNeg r.1 ∧ NonNeg r.2 := by
  unfold transfer at h
  cases hw : withdraw src amt with
  | none => simp [hw] at h
  | some s =>
    simp only [hw] at h
    have hr := Option.some.inj h
    subst hr
    exact ⟨withdraw_preserves src s amt hw, deposit_preserves dst amt hamt hdst⟩

/-! ## Quick checks -/

#eval deposit ⟨100⟩ 30          -- { balance := 130 }
#eval withdraw ⟨100⟩ 30         -- some { balance := 70 }
#eval withdraw ⟨50⟩ 80          -- none
#eval transfer ⟨100⟩ ⟨20⟩ 30    -- some ({ balance := 70 }, { balance := 50 })

#print axioms transfer_conserves
