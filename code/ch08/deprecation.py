# Renaming a public method without breaking anyone: keep the old name for a while, and warn.
import warnings


class Score:
    """Version 2.0: `value` is a property. `getValue()` is deprecated."""

    def __init__(self):
        self._value = 0

    @property
    def value(self):
        return self._value

    def add(self, points):
        self._value += points

    def getValue(self):
        """Deprecated since 2.0; will be removed in 3.0. Use `.value`."""
        warnings.warn("Score.getValue() is deprecated; use Score.value",
                      DeprecationWarning, stacklevel=2)
        return self.value


warnings.simplefilter("always")   # show every warning
s = Score()
s.add(10)
print(s.value)                    # the new way
print(s.getValue())               # still works, but warns
