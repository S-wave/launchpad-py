"""
example.py — Basic usage demo for Launchpad.py

Lights up a diagonal line across the grid, then listens for
button presses and echoes each press back as a lit pad.
"""

from launchpad import Launchpad
import time

lp = Launchpad()

# Optional: rotate the grid orientation (0-3)
lp.Rotate(0)

# Light up a diagonal line, x=0..7, y=0..7
for i in range(8):
    lp.Light(i, i, 60)  # velocity 60 = medium brightness

time.sleep(2)

# Turn the diagonal off
for i in range(8):
    lp.Light(i, i, 0)


def on_press(x, y, velocity):
    print(f"Pressed: ({x}, {y}) velocity={velocity}")
    lp.Light(x, y, velocity)  # light up the pressed pad


lp.start_listening(on_press)

print("Listening for button presses. Press Ctrl+C to exit.")
try:
    while True:
        print()
        pass
except KeyboardInterrupt:
    lp.cleanup()
    print("Exited cleanly.")