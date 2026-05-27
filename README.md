# Alesis Turbo Hi-Hat Fix (Windows, Python)

Fixes the hi-hat pedal on the Alesis Turbo drum kit so that closed and open hits play the correct sounds in Ableton Live on Windows.

> **Mac and Linux users:** Check out [beebeeep/alesis-hi-hat-fix](https://github.com/beebeeep/alesis-hi-hat-fix), a more fully-featured cross-platform fix written in Rust. It auto-detects the kit, creates its own virtual MIDI port, and also works on Linux. This repo is a Windows-focused Python alternative based on the same logic.

## The Problem

The Alesis Turbo always sends **Note 46** (Open Hi-Hat) when you hit the hi-hat cymbal, regardless of whether the pedal is up or down. It sends **CC #4** with a value of `127` when the pedal is closed and `0` when open — but it sends this at the same moment as the note, so most DAWs can't react in time. The result is that your closed hi-hat hits always trigger the open hi-hat sound.

## The Fix

A small Python script runs in the background and acts as a MIDI translator:

- It reads all MIDI from the Alesis Turbo
- It watches CC #4 to track the pedal position
- When a hi-hat hit comes in on Note 46, it checks the pedal state and either passes Note 46 through (open) or substitutes **Note 42** (closed) before sending it on to your DAW
- All other MIDI messages pass through unchanged

## Credits

The logic for this fix was originally developed by Reddit user [beebeeep](https://github.com/beebeeep), who also has a cross-platform Rust version at [beebeeep/alesis-hi-hat-fix](https://github.com/beebeeep/alesis-hi-hat-fix). This Python version was built for Windows users who want a quick setup without installing Rust.

## Requirements

- Windows 10 or 11
- Python 3 — [python.org](https://python.org)
- [mido](https://mido.readthedocs.io) and [python-rtmidi](https://spotlightkid.github.io/python-rtmidi/) Python libraries
- [loopMIDI](https://www.tobias-erichsen.de/software/loopmidi.html) (free) to create a virtual MIDI port

## Installation

### 1. Install Python libraries

Open Command Prompt and run:

```
pip install mido
pip install python-rtmidi
```

### 2. Set up loopMIDI

1. Download and install loopMIDI
2. Open loopMIDI
3. Type `HiHat Fixed` in the box at the bottom and click **+**
4. Leave loopMIDI running in the system tray whenever you play

### 3. Download the script

Download `hihat_fix.py` from this repository and save it somewhere permanent, for example your Desktop.

## Usage

Every time before opening Ableton:

1. Make sure loopMIDI is running with the `HiHat Fixed` port active
2. Open Command Prompt and run:

```
python hihat_fix.py
```

You should see:

```
AlesisHiHat fix running...
Input:  Alesis Turbo 9
Output: HiHat Fixed 12
Press Ctrl+C to stop.
```

Leave that window open the whole time you play. Press **Ctrl+C** to stop it when you're done.

### 4. Configure Ableton Live

1. Go to **Options > Preferences > MIDI / Sync**
2. In the MIDI Ports section, turn **Track OFF** for the Alesis Turbo input
3. Turn **Track ON** for the HiHat Fixed input
4. Set your drum track's MIDI input to **HiHat Fixed**

### 5. Check your drum rack

Make sure your drum instrument has:
- **Note 46** = Open Hi-Hat
- **Note 42** = Closed Hi-Hat

These are the standard General MIDI percussion note numbers and most drum kits use them by default.

## Troubleshooting

**Script can't find the Alesis Turbo:**
Make sure the kit is plugged in and powered on before running the script. If it still can't find it, run this to list available ports:
```
python -c "import mido; print(mido.get_input_names())"
```
You should see `Alesis Turbo` in the list.

**Script can't find HiHat Fixed:**
Make sure loopMIDI is running and the port is named exactly `HiHat Fixed`.

**Closed hits still trigger open sound:**
Check that Track is turned OFF for the Alesis Turbo in Ableton's MIDI settings. If Ableton is receiving directly from the kit as well as from HiHat Fixed, raw unmodified notes will get through alongside the corrected ones.

**Pedal logic seems backwards:**
The script was written and tested with an Alesis Turbo that sends CC4 = 127 for closed and CC4 = 0 for open. If yours behaves differently, open `hihat_fix.py` in a text editor and swap the values in this section:

```python
if msg.value == 127:
    closed = 1
else:
    closed = 0
```

## License

MIT License — free to use, modify, and share.
