# Extending a class you did not write: the shape of Kalb's DisplayMoney(pygwidgets.DisplayText).
class DisplayText:            # stands in for the library
    def __init__(self, value=""):
        self.set_value(value)

    def set_value(self, value):
        self.text = str(value)

    def draw(self):
        print(f"[{self.text:>12}]")


class DisplayMoney(DisplayText):
    def __init__(self, value=0, symbol="฿"):
        self.symbol = symbol      # first: the base calls set_value
        super().__init__(value)

    def set_value(self, value):   # override: format, then let the base store it
        super().set_value(f"{self.symbol}{float(value):,.2f}")


DisplayText(1234.5).draw()
price = DisplayMoney(1234.5)
price.draw()
price.set_value(99)
price.draw()
