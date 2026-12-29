# Kalb's interest-rate story: a stored value becomes a calculation, and client code does not change.
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = balance

    def deposit(self, amount):
        self._balance += amount

    @property
    def interest_rate(self):     # computed on every read
        if self._balance < 1000:
            return 1.0
        return 1.5 if self._balance < 5000 else 2.0


acct = Account("Ann", 900)
print(acct.interest_rate)
acct.deposit(4500)
print(acct.interest_rate)        # same client code, fresh answer
