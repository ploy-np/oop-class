# Two transfers in opposite directions, each locking its source account first.
import threading
import time


class Account:
    def __init__(self, number, balance):
        self.number, self.balance = number, balance
        self.lock = threading.Lock()


def transfer(src, dst, amount):
    with src.lock:
        time.sleep(0.1)              # write an audit record
        with dst.lock:
            src.balance -= amount
            dst.balance += amount


def transfer_ordered(src, dst, amount):
    # always lock the lower account number first
    first, second = sorted([src, dst], key=lambda a: a.number)
    with first.lock:
        time.sleep(0.1)
        with second.lock:
            src.balance -= amount
            dst.balance += amount


def try_both(fn):
    a, b = Account(1, 500), Account(2, 500)
    t1 = threading.Thread(target=fn, args=(a, b, 100), daemon=True)    # daemon: don't keep the
    t2 = threading.Thread(target=fn, args=(b, a, 50), daemon=True)     # program alive if stuck
    t1.start()
    t2.start()
    t1.join(timeout=2)
    t2.join(timeout=2)
    stuck = t1.is_alive() or t2.is_alive()
    print(f"{fn.__name__:17} after 2 s: " + ("both threads still waiting: DEADLOCK" if stuck else f"done, a = {a.balance}, b = {b.balance}"))


if __name__ == "__main__":
    try_both(transfer)
    try_both(transfer_ordered)
