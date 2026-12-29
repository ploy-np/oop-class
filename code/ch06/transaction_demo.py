# Ch6: a context manager that undoes a half-finished transfer.
from account import Account, AccountFrozen, Transaction

ann, ben = Account("Ann", 1000), Account("Ben", 200)
ben.frozen = True
try:
    with Transaction(ann, ben):
        ann.withdraw(300)
        print("inside the with: Ann", ann.balance)
        ben.deposit(300)
except AccountFrozen as e:
    print("refused:", e)
print("after: Ann", ann.balance, "Ben", ben.balance)
