# Ch6: all or nothing without undo: check everything first, then change.
def sell(stock, order):
    for item, wanted in order.items():   # 1. only check
        if wanted > stock[item]:
            raise ValueError(f"only {stock[item]} {item} left")
    for item, wanted in order.items():   # 2. then change
        stock[item] -= wanted


stock = {"tea": 5, "cake": 1}
try:
    sell(stock, {"tea": 2, "cake": 3})
except ValueError as e:
    print("refused:", e)
print(stock)
