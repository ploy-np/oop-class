# CU Bank v4: any number of accounts, in three parallel lists.
# Account number i is position i in every list. Run: python bank_v4_parallel_lists.py
names = []
balances = []
passwords = []


def new_account(name, balance, password):
    names.append(name)
    balances.append(balance)
    passwords.append(password)
    return len(names) - 1


def deposit(account_number, amount, password):
    if password != passwords[account_number]:
        print("Incorrect password")
        return None
    balances[account_number] = balances[account_number] + amount
    return balances[account_number]


joe = new_account("Joe", 100, "soup")
mary = new_account("Mary", 12345, "nuts")
ann = new_account("Ann", 500, "tea")

del names[mary]          # close Mary's account, but in one list only
print(names[mary], balances[mary], passwords[mary])
