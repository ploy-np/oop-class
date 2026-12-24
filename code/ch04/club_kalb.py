# Irv Kalb, Object-Oriented Python (2022), Listing 8-3, with client code that uses direct access.
class Club():
    def __init__(self, clubName, maxMembers):
        self.clubName = clubName
        self.maxMembers = maxMembers
        self.membersList = []

    def addMember(self, name):
        # Make sure that there is enough room left
        if len(self.membersList) < self.maxMembers:
            self.membersList.append(name)
            print('OK.', name, 'has been added to the', self.clubName, 'club')
        else:
            print('Sorry, but we cannot add', name, 'to the', self.clubName, 'club.')
            print('This club already has the maximum of', self.maxMembers, 'members.')

    def report(self):
        print()
        print('Here are the', len(self.membersList), 'members of the', self.clubName, 'club:')
        for name in self.membersList:
            print('    ' + name)
        print()


club = Club('Chess', 2)
club.addMember('Ann')
club.addMember('Ben')
club.addMember('Chai')                 # refused: the club is full
club.membersList.append('Chai')        # 1. skips the check
club.maxMembers = 300                  # 2. changes the rule itself
print(len(club.membersList), 'members, max', club.maxMembers)
club.maxMembers = '5'                  # 3. a wrong type, from a form field
club.addMember('Dao')                  # crashes here, far from the cause
