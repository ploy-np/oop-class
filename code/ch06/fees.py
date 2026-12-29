"""Transfer fees: free up to 10,000 baht; above that, 0.1% of the amount, max 50."""

FREE_UP_TO = 10_000
RATE = 0.001
MAX_FEE = 50


def transfer_fee(amount: float) -> float:
    if amount <= 0:
        raise ValueError(f"amount must be positive, got {amount}")
    if amount <= FREE_UP_TO:
        return 0
    return min(amount * RATE, MAX_FEE)
