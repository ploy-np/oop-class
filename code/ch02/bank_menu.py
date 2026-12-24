# CU Bank, the text menu: all input() and print() live here, all rules live in Bank and Account.
# Run: python bank_menu.py   (type q to quit)
from bank import Bank


def main():
    cu = Bank("CU Bank")
    cu.open_account("Joe", 100, "soup")
    while True:
        action = input("\n(o)pen, (d)eposit, (w)ithdraw, (s)how, (q)uit? ").strip().lower()[:1]
        if action == "q":
            break
        if action == "o":
            number = cu.open_account(input("Name: "), int(input("Starting balance: ")), input("Password: "))
            print("Your account number is", number)
        elif action in ("d", "w"):
            account = cu.accounts.get(int(input("Account number: ")))
            if account is None:
                print("No such account")
                continue
            amount = int(input("Amount: "))
            password = input("Password: ")
            method = account.deposit if action == "d" else account.withdraw
            balance = method(amount, password)
            if balance is not None:
                print("New balance:", balance)
        elif action == "s":
            for number, account in cu.accounts.items():
                print(number, account.name, account.balance)
    print("Done")


if __name__ == "__main__":
    main()
