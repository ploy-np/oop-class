"""CU Bank accounts with exceptions: the module tested by test_account.py."""


class BankError(Exception):
    """Base class for every error this module raises."""


class InvalidAmount(BankError, ValueError):
    """The amount is not a positive number."""


class InsufficientFunds(BankError):
    """The account does not hold enough money."""

    def __init__(self, balance, amount):
        super().__init__(f"cannot withdraw {amount}: balance is {balance}")
        self.balance = balance
        self.amount = amount


class AccountFrozen(BankError):
    """The account is frozen: no deposits or withdrawals."""


class Account:
    def __init__(self, owner: str, balance: int = 0):
        self.owner = owner
        self._balance = balance
        self.frozen = False

    @property
    def balance(self) -> int:
        return self._balance

    def _check(self, amount) -> None:
        if self.frozen:
            raise AccountFrozen(f"{self.owner}'s account is frozen")
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidAmount(f"amount must be a positive number, got {amount!r}")

    def deposit(self, amount) -> int:
        self._check(amount)
        self._balance += amount
        return self._balance

    def withdraw(self, amount) -> int:
        self._check(amount)
        if amount > self._balance:
            raise InsufficientFunds(self._balance, amount)
        self._balance -= amount
        return self._balance


class Transaction:
    """Context manager: if the block raises, put every balance back."""

    def __init__(self, *accounts: Account):
        self.accounts = accounts

    def __enter__(self):
        self.saved = [a.balance for a in self.accounts]
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            for account, balance in zip(self.accounts, self.saved, strict=True):
                account._balance = balance  # same module, so allowed
        return False  # never swallow: let the exception carry on


def transfer(src: Account, dst: Account, amount) -> None:
    """Move amount from src to dst: all of it, or nothing."""
    with Transaction(src, dst):
        src.withdraw(amount)
        dst.deposit(amount)
