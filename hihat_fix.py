# -*- coding: utf-8 -*-
"""
hihat_fix.py
Reads MIDI from the Alesis Turbo, fixes the hihat note routing,
and forwards everything to the HiHat Fixed loopMIDI virtual port.

Ports are found by name so the script still works even if the
port numbers change when devices are unplugged and replugged.

Logic ported from the working Mac MidiPipe version:
  - CC4 = 127 means pedal is CLOSED -> hihat note sent as note 42
  - CC4 = 0   means pedal is OPEN   -> hihat note sent as note 46

Run this before opening Ableton.
In Ableton, set your drum track input to "HiHat Fixed".
"""

import mido
import sys

INPUT_NAME  = 'Alesis Turbo'
OUTPUT_NAME = 'HiHat Fixed'

HIHAT_NOTE_IN    = 46
HIHAT_CLOSED_OUT = 42
HIHAT_OPEN_OUT   = 46
PEDAL_CC         = 4
DRUM_CHANNEL     = 9   # mido uses 0-indexed channels (9 = channel 10)


def find_port(port_list, name):
    """Find a port by partial name match, return full port name or None."""
    for port in port_list:
        if name.lower() in port.lower():
            return port
    return None


def main():
    # Find input port
    input_port = find_port(mido.get_input_names(), INPUT_NAME)
    if input_port is None:
        print("ERROR: Could not find input port containing '%s'" % INPUT_NAME)
        print("Available inputs:")
        for p in mido.get_input_names():
            print("  %s" % p)
        sys.exit(1)

    # Find output port
    output_port = find_port(mido.get_output_names(), OUTPUT_NAME)
    if output_port is None:
        print("ERROR: Could not find output port containing '%s'" % OUTPUT_NAME)
        print("Is loopMIDI running with a port named 'HiHat Fixed'?")
        print("Available outputs:")
        for p in mido.get_output_names():
            print("  %s" % p)
        sys.exit(1)

    print("AlesisHiHat fix running...")
    print("Input:  %s" % input_port)
    print("Output: %s" % output_port)
    print("Press Ctrl+C to stop.\n")

    closed = 0

    try:
        with mido.open_input(input_port) as inport, \
             mido.open_output(output_port) as outport:

            for msg in inport:

                # Track pedal position - CC4 127 = closed, 0 = open
                if msg.type == 'control_change' and \
                   msg.channel == DRUM_CHANNEL and \
                   msg.control == PEDAL_CC:
                    if msg.value == 127:
                        closed = 1
                    else:
                        closed = 0
                    print("Pedal CC4 = %d (%s)" % (msg.value, "CLOSED" if closed else "open"))
                    continue

                # Fix hihat note based on pedal position
                if msg.type in ('note_on', 'note_off') and \
                   msg.channel == DRUM_CHANNEL and \
                   msg.note == HIHAT_NOTE_IN:
                    target_note = HIHAT_CLOSED_OUT if closed else HIHAT_OPEN_OUT
                    print("Hihat: note %d -> %d (%s)" % (
                        msg.note, target_note,
                        "closed" if closed else "open"
                    ))
                    msg = msg.copy(note=target_note)

                outport.send(msg)

    except KeyboardInterrupt:
        print("\nStopped.")
    except Exception as e:
        print("Error: %s" % e)
        sys.exit(1)


if __name__ == '__main__':
    main()
