# A lost update: four threads deposit 1 baht 100,000 times each into one account.
import threading


class Account:
    def __init__(self, balance=0):
        self.balance = balance

    def deposit(self, amount):
        new_balance = self.balance + amount         # 1. read
        self.balance = self._checked(new_balance)   # 2. write

    @staticmethod
    def _checked(balance):
        if balance < 0:
            raise ValueError("balance cannot be negative")
        return balance


def depositor(account, times):
    for _ in range(times):
        account.deposit(1)


def run_once():
    account = Account()
    threads = [threading.Thread(target=depositor, args=(account, 100_000))
               for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return account.balance


if __name__ == "__main__":
    for run in range(1, 4):
        balance = run_once()
        print(f"run {run}: balance = {balance:>7,}   expected 400,000   lost {400_000 - balance:,}")
