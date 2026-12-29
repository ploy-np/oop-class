# Ch6 hook: a bare except hides a bug. The transfer says "failed", yet money vanishes.
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def withdraw(self, amount):
        if amount > self.balance:
            return False
        self.balance -= amount
        return True

    def deposit(self, amount):
        self.balance += amount


def transfer(src, dst, amount):
    try:
        if src.withdraw(amount):
            dst.deposite(amount)
            return True
        return False
    except:
        return False


ann, ben = Account("Ann", 1000), Account("Ben", 200)
for amount in [300, 5000, 100]:
    ok = transfer(ann, ben, amount)
    print(f"transfer {amount:>4}: {'ok' if ok else 'failed'}")
print(f"Ann {ann.balance}, Ben {ben.balance}, total {ann.balance + ben.balance}")
