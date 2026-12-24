# Version B: the balance can change only through deposit() and withdraw().
class InsufficientFunds(Exception):
    pass


class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = balance

    @property
    def balance(self):
        return self._balance

    def withdraw(self, amount):
        if amount > self._balance:
            raise InsufficientFunds(f"cannot withdraw {amount}: balance is {self._balance}")
        self._balance -= amount


acct = Account("Ann", 100)
try:
    acct.balance -= 500      # the same client code
except AttributeError as e:
    print("AttributeError:", e)
try:
    acct.withdraw(500)
except InsufficientFunds as e:
    print("InsufficientFunds:", e)
print(acct.owner, acct.balance)
