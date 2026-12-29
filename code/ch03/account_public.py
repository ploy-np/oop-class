# Version A: balance is a plain public attribute.
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError(f"cannot withdraw {amount}: balance is {self.balance}")
        self.balance -= amount


acct = Account("Ann", 100)
acct.balance -= 500          # client code skips withdraw()
print(acct.owner, acct.balance)
