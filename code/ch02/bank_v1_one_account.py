# CU Bank v1: one account, kept in global variables (procedural).
# Based on Irv Kalb, Object-Oriented Python (No Starch, 2022), Chapter 1. Run: python bank_v1_one_account.py
account_name = "Joe"
account_balance = 100
account_password = "soup"


def deposit(amount, password):
    global account_balance
    if password != account_password:
        print("Incorrect password")
        return None
    account_balance = account_balance + amount
    return account_balance


def withdraw(amount, password):
    global account_balance
    if password != account_password:
        print("Incorrect password")
        return None
    if amount > account_balance:
        print("Not enough money")
        return None
    account_balance = account_balance - amount
    return account_balance


print(deposit(50, "soup"))
print(withdraw(30, "soup"))
print(withdraw(500, "soup"))
