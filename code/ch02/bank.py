# CU Bank, object-oriented: a Bank object manages many Account objects.
# No input() or menus here: the class only stores and checks. Run: python bank.py
from account import Account


class Bank:
    """Owns the accounts and hands out account numbers."""

    def __init__(self, name):
        self.name = name
        self.accounts = {}          # account number -> Account
        self.next_number = 1

    def open_account(self, name, balance, password):
        """Create an account and return its new account number."""
        number = self.next_number
        self.accounts[number] = Account(name, balance, password)
        self.next_number = self.next_number + 1
        return number

    def close_account(self, number, password):
        """Remove the account and return its balance, or None if refused."""
        account = self.accounts.get(number)
        if account is None or password != account.password:
            return None
        del self.accounts[number]
        return account.balance

    def total_deposits(self):
        return sum(account.balance for account in self.accounts.values())


if __name__ == "__main__":
    cu = Bank("CU Bank")
    joe = cu.open_account("Joe", 100, "soup")
    mary = cu.open_account("Mary", 12345, "nuts")
    cu.accounts[joe].deposit(50, "soup")
    print(f"{cu.name}: {len(cu.accounts)} open, total {cu.total_deposits()}")
    print("closing Mary's account returns", cu.close_account(mary, "nuts"))
    print(f"{cu.name}: {len(cu.accounts)} open, total {cu.total_deposits()}")
