# raise: refuse a bad value. The function stops at once and returns nothing.
def deposit(balance, amount):
    if amount <= 0:
        raise ValueError(f"amount must be positive, got {amount}")
    return balance + amount


print(deposit(100, 50))
print(deposit(100, -5))      # stops here
print("never printed")
