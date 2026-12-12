import pytest
from hypothesis import given, strategies as st, settings
from bank import deposit, withdraw, transfer, InsufficientFunds

money = st.integers(min_value=0, max_value=10**9)

# ---- Unit tests: examples chosen by a developer ----
def test_unit_deposit():
    assert deposit(100, 30) == 130

def test_unit_withdraw_ok():
    assert withdraw(100, 30) == 70

def test_unit_withdraw_exact_balance():
    assert withdraw(100, 100) == 0

def test_unit_withdraw_refused():
    with pytest.raises(InsufficientFunds):
        withdraw(50, 80)

def test_unit_transfer():
    assert transfer(100, 20, 30) == (70, 50)

# ---- Property tests: the same rules as the Lean theorems, on random inputs ----
@given(bal=money, amt=money)
@settings(max_examples=500)
def test_prop_deposit_nonneg(bal, amt):
    assert deposit(bal, amt) >= 0

@given(bal=money, amt=money)
@settings(max_examples=500)
def test_prop_withdraw_nonneg(bal, amt):
    try:
        assert withdraw(bal, amt) >= 0
    except InsufficientFunds:
        pass

@given(src=money, dst=money, amt=money)
@settings(max_examples=500)
def test_prop_transfer_conserves(src, dst, amt):
    try:
        s, d = transfer(src, dst, amt)
    except InsufficientFunds:
        return
    assert s + d == src + dst
