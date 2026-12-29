# len(x) calls x.__len__(): write that method, and len works on your class too.
class Playlist:
    def __init__(self, songs):
        self.songs = list(songs)

    def __len__(self):
        return len(self.songs)


print(len(Playlist(["Yesterday", "Imagine"])))
