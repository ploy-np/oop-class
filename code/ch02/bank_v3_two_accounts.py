# CU Bank v3: the bank needs a second account, so every global is doubled
# and every function branches on the account number. Run: python bank_v3_two_accounts.py
account0_name = "Joe"
account0_balance = 100
account0_password = "soup"
account1_name = "Mary"
account1_balance = 12345
account1_password = "nuts"


def deposit(account_number, amount, password):
    global account0_balance, account1_balance
    if account_number == 0:
        if password != account0_password:
            print("Incorrect password")
            return None
        account0_balance = account0_balance + amount
        return account0_balance
    if account_number == 1:
        if password != account1_password:
            print("Incorrect password")
            return None
        account1_balance = account1_balance + amount
        return account1_balance


def withdraw(account_number, amount, password):
    global account0_balance, account1_balance
    if account_number == 0:
        if password != account0_password:
            print("Incorrect password")
            return None
        if amount > account0_balance:
            print("Not enough money")
            return None
        account0_balance = account0_balance - amount
        return account0_balance
    if account_number == 1:
        if password != account1_password:
            print("Incorrect password")
            return None
        if amount > account1_balance:
            print("Not enough money")
            return None
        account1_balance = account1_balance - amount
        return account1_balance


print(deposit(0, 50, "soup"))
print(withdraw(1, 345, "nuts"))
print(deposit(2, 10, "x"))    # a third account: silently returns None
