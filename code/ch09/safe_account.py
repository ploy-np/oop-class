# The fix: one Lock per account, held while the balance is read AND written.
import threading
import time


class Account:
    def __init__(self, balance=0):
        self._balance = balance
        self._lock = threading.Lock()     # private, next to the data

    @property
    def balance(self):
        return self._balance

    def deposit(self, amount):
        with self._lock:                  # one thread at a time
            new_balance = self._balance + amount
            self._balance = self._checked(new_balance)

    @staticmethod
    def _checked(balance):
        if balance < 0:
            raise ValueError("balance cannot be negative")
        return balance


def depositor(account, times):
    for _ in range(times):
        account.deposit(1)


if __name__ == "__main__":
    for run in range(1, 4):
        account = Account()
        start = time.perf_counter()
        threads = [threading.Thread(target=depositor, args=(account, 100_000))
                   for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        print(f"run {run}: balance = {account.balance:>7,}   in {time.perf_counter() - start:.2f} s")
