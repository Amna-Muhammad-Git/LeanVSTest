class InsufficientFunds(Exception):
    pass

def deposit(balance: int, amount: int) -> int:
    if amount < 0:
        raise ValueError("deposit amount must be non-negative")
    return balance + amount

def withdraw(balance: int, amount: int) -> int:
    if amount < 0:
        raise ValueError("withdraw amount must be non-negative")
    if amount > balance:
        raise InsufficientFunds(f"balance {balance} < {amount}")
    return balance - amount

def transfer(src: int, dst: int, amount: int) -> tuple[int, int]:
    new_src = withdraw(src, amount)
    new_dst = deposit(dst, amount)
    return new_src, new_dst
