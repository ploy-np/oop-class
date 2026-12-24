# Why multiply by dt? Move for 1 second at three frame rates.
def run(fps, per_frame):
    x, dt = 0.0, 1 / fps
    for _ in range(fps):                       # 1 second of frames
        if per_frame:
            x += 5                             # 5 pixels per frame
        else:
            x += 300 * dt                      # 300 pixels per second
    return x


for fps in (30, 60, 144):
    print(f"{fps:>3} fps   per frame: {run(fps, True):5.0f} px"
          f"   per second: {run(fps, False):5.0f} px")
