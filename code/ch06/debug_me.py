# Ch6 debugger demo: the crash is in average_balance, but the bug is somewhere else.
# In VS Code: Run and Debug (F5), tick "Raised Exceptions", then walk up the CALL STACK.
from account import Account


def active(accounts):
    return [a for a in accounts if a.frozen]


def average_balance(accounts):
    return sum(a.balance for a in accounts) / len(accounts)


def report(accounts):
    current = active(accounts)
    print(f"{len(current)} active accounts, average {average_balance(current):.2f}")


report([Account("Ann", 1000), Account("Ben", 200), Account("Chai", 50)])
