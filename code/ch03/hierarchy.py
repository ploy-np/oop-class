# Ch3: a small exception hierarchy; catch the specific one first.
class BankError(Exception):
    pass


class InvalidAmount(BankError, ValueError):
    pass


class InsufficientFunds(BankError):
    def __init__(self, balance, amount):
        super().__init__(f"cannot withdraw {amount}: balance is {balance}")
        self.balance, self.amount = balance, amount


def withdraw(balance, amount):
    if amount <= 0:
        raise InvalidAmount(f"amount must be positive, got {amount}")
    if amount > balance:
        raise InsufficientFunds(balance, amount)
    return balance - amount


for amount in [300, -5, 5000]:
    try:
        print("left:", withdraw(1000, amount))
    except InsufficientFunds as e:
        print("short by", e.amount - e.balance)
    except BankError as e:
        print("bank says:", e)
