"""First draft of transfer_fee (test-runner demo). Two bugs: test_fees.py finds them."""

FREE_UP_TO = 10_000
RATE = 0.001
MAX_FEE = 50


def transfer_fee(amount: float) -> float:
    if amount < FREE_UP_TO:
        return 0
    return min(amount * RATE, MAX_FEE)
