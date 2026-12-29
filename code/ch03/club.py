# The Club after the case study: rules inside, a small public interface outside.
class Club:
    def __init__(self, name, max_members):
        if type(max_members) is not int or max_members < 1:
            raise ValueError(f"max_members must be a positive int, got {max_members!r}")
        self.name = name
        self._max_members = max_members
        self._members = []

    @property
    def max_members(self):
        return self._max_members

    @property
    def members(self):
        return tuple(self._members)          # a snapshot, not the list itself

    def add_member(self, name):
        if len(self._members) >= self._max_members:
            raise ValueError(f"{self.name} is full ({self._max_members} members)")
        self._members.append(name)


if __name__ == "__main__":
    club = Club("Chess", 2)
    club.add_member("Ann")
    club.add_member("Ben")
    attempts = [
        lambda: club.add_member("Chai"),
        lambda: club.members.append("Chai"),
        lambda: setattr(club, "max_members", 300),
        lambda: Club("Go", "5"),
        lambda: Club("Go", True),
    ]
    for attempt in attempts:
        try:                                 # try/except: Ch6
            attempt()
        except Exception as e:
            print(f"{type(e).__name__}: {e}")
    print(club.members, club.max_members)
