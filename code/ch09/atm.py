# Check-then-act: two ATMs withdraw 800 from the same 1,000-baht account at the same moment.
import threading
import time


class InsufficientFunds(Exception):
    pass


def approve(amount):
    """The bank's fraud check: a call to another server (0.05 s)."""
    time.sleep(0.05)


class UnsafeAccount:
    def __init__(self, balance):
        self.balance = balance

    def withdraw(self, amount):
        if self.balance < amount:            # check
            raise InsufficientFunds(self.balance)
        approve(amount)                      # time passes…
        self.balance -= amount               # act


class SafeAccount:
    def __init__(self, balance):
        self._balance = balance
        self._lock = threading.Lock()

    @property
    def balance(self):
        return self._balance

    def withdraw(self, amount):
        approve(amount)              # slow: not locked
        with self._lock:             # check + act together
            if self._balance < amount:
                raise InsufficientFunds(self._balance)
            self._balance -= amount


def two_atms(account):
    results = {}

    def atm(name):
        try:
            account.withdraw(800)
            results[name] = "paid 800"
        except InsufficientFunds as e:
            results[name] = f"refused (balance {e})"

    threads = [threading.Thread(target=atm, args=(f"ATM-{i}",)) for i in (1, 2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results


if __name__ == "__main__":
    for cls in (UnsafeAccount, SafeAccount):
        account = cls(1000)
        results = two_atms(account)
        print(f"{cls.__name__}:")
        for name in sorted(results):
            print(f"  {name}: {results[name]}")
        print(f"  balance = {account.balance}")
