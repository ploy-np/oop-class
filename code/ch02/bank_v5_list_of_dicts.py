# CU Bank v5: one dict per account, kept in a list. The data travels together,
# but the functions are separate and anyone can change any key. Run: python bank_v5_list_of_dicts.py
accounts = []


def new_account(name, balance, password):
    accounts.append({"name": name, "balance": balance, "password": password})
    return len(accounts) - 1


def deposit(account_number, amount, password):
    account = accounts[account_number]
    if password != account["password"]:
        print("Incorrect password")
        return None
    account["balance"] = account["balance"] + amount
    return account["balance"]


joe = new_account("Joe", 100, "soup")
print(deposit(joe, 50, "soup"))

accounts[joe]["balence"] = 1_000_000    # a typo: no error, just a new key
accounts[joe]["balance"] = -999         # no password, no rules
print(accounts[joe])
