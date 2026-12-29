# Version B: the balance can change only through deposit() and withdraw().
# (try/except, in Ch6, lets this script print both errors and carry on.)
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = balance

    @property
    def balance(self):
        return self._balance

    def withdraw(self, amount):
        if amount > self._balance:
            raise ValueError(f"cannot withdraw {amount}: balance is {self._balance}")
        self._balance -= amount


acct = Account("Ann", 100)
try:
    acct.balance -= 500      # the same client code
except AttributeError as e:
    print("AttributeError:", e)
try:
    acct.withdraw(500)
except ValueError as e:
    print("ValueError:", e)
print(acct.owner, acct.balance)
