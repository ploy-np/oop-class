# Errors are part of an API. Three ways for find() to say "no such account".

class BankError(Exception):
    """Catch this to catch every error of this library."""


class AccountNotFound(BankError, KeyError):
    def __init__(self, number):
        super().__init__(number)
        self.number = number

    def __str__(self):
        return f"no account {self.number!r}"


ACCOUNTS = {"001": 500, "002": 120}


def find_v1(number):
    return ACCOUNTS.get(number)              # None if missing


def find_v2(number):
    return ACCOUNTS.get(number, -1)          # -1 if missing


def find_v3(number):
    """Return the balance of account `number`.

    Raises:
        AccountNotFound: if there is no such account.
    """
    try:
        return ACCOUNTS[number]
    except KeyError:
        raise AccountNotFound(number) from None


try:
    print("v1:", find_v1("009") + 100)
except TypeError as e:
    print("v1: TypeError:", e)
print("v2:", find_v2("009") + 100, "<- no error, a wrong balance")
try:
    find_v3("009")
except AccountNotFound as e:
    print("v3:", type(e).__name__ + ":", e)
    print("    a BankError too:", isinstance(e, BankError))
