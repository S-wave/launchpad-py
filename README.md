# Launchpad.py

A Python library that treats a Novation Launchpad as a 9×9 addressable button and LED grid — built on top of `mido` for MIDI I/O.

Instead of dealing with raw MIDI note numbers and control-change messages, `Launchpad.py` gives you simple (x, y) coordinates to light pads, listen for presses, and handle device orientation — making it easy to build custom visualizations, controllers, or interactive tools on real hardware.

## Features

- **Simple coordinate API** — `Light(x, y, velocity)` instead of raw MIDI notes
- **Input listening** — register a callback and get `(x, y, velocity)` on every button press
- **Grid rotation** — supports all 4 orientations (0°, 90°, 180°, 270°) with correct coordinate transforms, so you can mount or hold the device any way you like
- **Auto-reconnect** — a background watchdog thread detects disconnects and automatically reconnects, so the device coming unplugged doesn't crash your program
- **Clean shutdown** — ports are closed properly on exit via `atexit`

## Installation

```bash
pip install mido python-rtmidi
```

Then just drop `launchpad.py` into your project and import it — no packaging step required yet.

## Quick start

```python
from launchpad import Launchpad
import time

lp = Launchpad()

# Light up a diagonal line
for i in range(8):
    lp.Light(i, i, 60)

time.sleep(2)

# Listen for button presses and light them up on press
def on_press(x, y, velocity):
    print(f"Pressed: ({x}, {y})")
    lp.Light(x, y, velocity)

lp.start_listening(on_press)

try:
    while True:
        time.sleep(0.1)
except KeyboardInterrupt:
    lp.cleanup()
```

See [`example.py`](example.py) for a complete runnable demo.

## API reference

| Method | Description |
|---|---|
| `Light(x, y, velocity)` | Lights the pad at `(x, y)` (0–8 range, includes side/top control buttons) with the given velocity (0–127, where 0 turns it off) |
| `Rotate(rotation)` | Sets grid orientation: `0`, `1`, `2`, or `3` (90° increments) |
| `start_listening(callback)` | Starts listening for button presses; calls `callback(x, y, velocity)` on each press |
| `stop_listening()` | Stops the input listener |
| `cleanup()` | Closes MIDI ports safely |

## Requirements

- A Novation Launchpad (developed and tested on Launchpad S)
- Python 3.x
- `mido` and a MIDI backend (`python-rtmidi` recommended)

## Notes

This was built as a personal project to interface a Launchpad with flight simulator controls via SimConnect, but the library itself is general-purpose — usable for any project that wants a simple grid-based interface to a Launchpad.


