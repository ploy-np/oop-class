# @dataclass writes __init__, __repr__ and __eq__ for you.
# An Entry is one line of an account's history. (Ch3's Transaction was a context manager: a different idea.)
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Entry:
    kind: str                            # "deposit" or "withdraw"
    amount: float

    def __post_init__(self):
        if self.kind not in ("deposit", "withdraw"):
            raise ValueError(f"unknown kind {self.kind!r}")
        if self.amount <= 0:
            raise ValueError(f"amount must be positive, got {self.amount}")


@dataclass
class Statement:
    owner: str
    lines: list[Entry] = field(default_factory=list)  # Ch1!


e = Entry("deposit", 100)
print(e, e == Entry("deposit", 100))
s = Statement("Ann")
s.lines.append(e)
print(s)
e.amount = 1_000_000
