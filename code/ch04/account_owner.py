# @property: check a value on the way in; leave out the setter to make it read-only.
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner               # runs the setter below
        self._balance = balance

    @property
    def owner(self):
        return self._owner

    @owner.setter
    def owner(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"owner must be a non-empty name, got {value!r}")
        self._owner = value.strip()

    @property
    def balance(self):                   # no setter: read-only
        return self._balance


acct = Account("  Ann ", 100)
print(repr(acct.owner), acct.balance)
acct.owner = "Ann Smith"
print(acct.owner)
acct.owner = ""
