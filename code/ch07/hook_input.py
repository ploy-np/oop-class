# The hook: a text "game" built on input(). The rock should fall every
# second, but while input() waits, nothing else in the program can run.
import time

rock_row, player_col = 0, 2
start = time.perf_counter()
while rock_row < 4:
    cmd = input(f"rock at row {rock_row}. move (a/d)? ")  # blocks
    player_col += {"a": -1, "d": 1}.get(cmd, 0)
    rock_row += 1                              # once per Enter
    waited = time.perf_counter() - start
    print(f"  player col {player_col}, {waited:.1f} s since start")
print("the rock lands")
