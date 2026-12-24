# CU Bank, Chapter 4: a Bank HAS Accounts (composition) and protects their rules (encapsulation).
class BankError(Exception):
    """Base class for every error this module raises."""


class InsufficientFunds(BankError):
    pass


class AccountNotFound(BankError):
    pass


class Account:
    def __init__(self, owner, balance=0):
        if balance < 0:
            raise ValueError(f"opening balance must be at least 0, got {balance}")
        self.owner = owner
        self._balance = balance

    @property
    def balance(self):
        """Read-only: the balance changes only through deposit() and withdraw()."""
        return self._balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError(f"amount must be positive, got {amount}")
        self._balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError(f"amount must be positive, got {amount}")
        if amount > self._balance:
            raise InsufficientFunds(f"cannot withdraw {amount}: balance is {self._balance}")
        self._balance -= amount


class Bank:
    def __init__(self, name):
        self.name = name
        self._accounts = {}          # number -> Account: the bank owns its accounts
        self._next_number = 1

    def open_account(self, owner, balance=0):
        number = self._next_number
        self._accounts[number] = Account(owner, balance)
        self._next_number += 1
        return number

    def _get(self, number):
        try:
            return self._accounts[number]
        except KeyError:
            raise AccountNotFound(f"no account number {number}") from None

    def balance(self, number):
        return self._get(number).balance

    def deposit(self, number, amount):
        self._get(number).deposit(amount)          # delegate: the account knows the rule

    def withdraw(self, number, amount):
        self._get(number).withdraw(amount)

    def transfer(self, src, dst, amount):
        source, target = self._get(src), self._get(dst)   # look both up first ...
        source.withdraw(amount)                           # ... so a failure here changes nothing
        target.deposit(amount)

    def total_deposits(self):
        return sum(account.balance for account in self._accounts.values())


if __name__ == "__main__":
    cu = Bank("CU Bank")
    ann = cu.open_account("Ann", 100)
    ben = cu.open_account("Ben", 50)
    cu.transfer(ann, ben, 30)
    print(cu.balance(ann), cu.balance(ben), cu.total_deposits())
    for bad in [(ann, ben, 500), (ann, 99, 10)]:
        try:
            cu.transfer(*bad)
        except BankError as e:
            print(type(e).__name__ + ":", e)
    print(cu.balance(ann), cu.balance(ben), cu.total_deposits())
