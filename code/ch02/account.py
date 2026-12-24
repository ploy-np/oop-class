# CU Bank, object-oriented: one class bundles an account's data with the code that guards it.
# Run: python account.py
class Account:
    """A bank account with an owner, a balance and a password."""

    def __init__(self, name, balance, password):
        self.name = name
        self.balance = balance
        self.password = password

    def deposit(self, amount, password):
        """Add amount; return the new balance, or None if the request is refused."""
        if password != self.password:
            print("Incorrect password")
            return None
        if amount <= 0:
            print("Deposit must be positive")
            return None
        self.balance = self.balance + amount
        return self.balance

    def withdraw(self, amount, password):
        """Take amount out; return the new balance, or None if the request is refused."""
        if password != self.password:
            print("Incorrect password")
            return None
        if amount <= 0 or amount > self.balance:
            print("Amount must be positive and at most the balance")
            return None
        self.balance = self.balance - amount
        return self.balance


if __name__ == "__main__":
    joe = Account("Joe", 100, "soup")
    mary = Account("Mary", 12345, "nuts")
    joe.deposit(50, "soup")
    mary.withdraw(345, "nuts")
    print(joe.name, joe.balance)
    print(mary.name, mary.balance)
    print(Account.deposit(joe, 10, "soup"))   # what joe.deposit(10, "soup") really does
