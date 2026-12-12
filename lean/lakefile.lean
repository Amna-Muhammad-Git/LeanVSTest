import Lake
open Lake DSL

package «lean-vs-test» where
  leanOptions := #[⟨`autoImplicit, false⟩]

@[default_target]
lean_lib BankLean where
  roots := #[`BankLean.Basic]
