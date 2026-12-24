# Ch3 case study: three ways for withdraw to report "not enough money".
# The caller makes the same everyday mistake each time: it forgets to check the result.
# Only the ATM's main loop, far away, has an error handler.


class ReturnCodeAccount:
    def __init__(self, balance):
        self.balance = balance

    def withdraw(self, amount):
        if amount > self.balance:
            return -1  # error code
        self.balance -= amount
        return self.balance


class PrintingAccount:
    def __init__(self, balance):
        self.balance = balance

    def withdraw(self, amount):
        if amount > self.balance:
            print("Error: insufficient funds")
            return None
        self.balance -= amount
        return self.balance


class InsufficientFunds(Exception):
    pass


class RaisingAccount:
    def __init__(self, balance):
        self.balance = balance

    def withdraw(self, amount):
        if amount > self.balance:
            raise InsufficientFunds(f"only {self.balance} left")
        self.balance -= amount
        return self.balance


for cls in (ReturnCodeAccount, PrintingAccount, RaisingAccount):
    print(f"--- {cls.__name__}")
    acct = cls(100)
    try:
        left = acct.withdraw(500)  # forgot to check
        print(f"ATM: dispense 500, {left} left")
    except InsufficientFunds as e:
        print(f"ATM: refused ({e})")
