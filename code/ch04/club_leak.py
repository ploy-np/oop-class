# A property that returns the internal list hands out the keys.
class Club:
    def __init__(self, name, max_members):
        self.name = name
        self._max_members = max_members
        self._members = []

    @property
    def members(self):
        return self._members             # bug: the list itself, not a copy

    def add_member(self, name):
        if len(self._members) >= self._max_members:
            raise ValueError("club is full")
        self._members.append(name)


club = Club("Chess", max_members=2)
club.add_member("Ann")
names = club.members
names.append("Mallory")
names.append("Eve")
print(club.members)
print(len(club.members))
