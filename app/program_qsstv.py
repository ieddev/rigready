"""
program_qsstv.py - QSSTV by ON4QZ, the SSTV program for Linux: what does the user enter in it? It controls the transceiver with
Hamlib, or only keys it with RTS. Names of tabs and fields were compared with QSSTV 9.5.8 as Ubuntu 24.04 has it.
"""

import os

import program_sstv as sstv
import rig_cat as cat


def settings(program, rig):
    """[(tab, [(field, value)])] for Options > Configuration."""
    port = os.path.realpath(rig["port"]) if "/" in rig["port"] else rig["port"]
    if cat.no_cat(rig):
        control = [("Enable PTT serial Interface", "✓"), ("PTT Serial Port", port), ("+RTS", "✓"), ("+DTR, -RTS, -DTR", "☐"),
                   ("Enable Hamlib Cat Interface", "☐"), ("TX on Delay", "0.3")]
    else:
        # It switches the handshake off itself unless told otherwise, and always asks for the plain command to transmit with
        # CAT (Voice port): the one that our own test uses too.
        hardware = rig["model"] in cat.HANDSHAKE_HW and rig.get("handshake") != "none"
        line = [("Enable PTT serial Interface", "✓"), ("PTT Serial Port", rig["ptt_port"]), ("+RTS", "✓")] if rig.get("ptt_port") else [
            ("Enable PTT serial Interface", "☐")]
        control = [*line, ("Enable Hamlib Cat Interface", "✓"),
                   ("Radio Model", f"{cat.hamlib_model(rig['model'])} {cat.MODEL_NAME[rig['model']].replace(' ', ',', 1)}"),
                   ("Serial Port/Host", port), ("Baudrate", str(rig["baud"])), ("Parity", "None"), ("Databits", "8"),
                   ("StopBits", sstv.stop_bits(rig["model"])), ("Handshake", "Hardware" if hardware else "None"),
                   ("PTT Control via", "None" if rig.get("self_keying") or rig.get("ptt_port") else "CAT (Voice port)")]
    # The list also has the names of ALSA; the one with hw: is the sound card itself. PulseAudio would always take the
    # standard sound card of the computer: QSSTV cannot choose another one there.
    device = f"hw:CARD={rig['card']},DEV=0"
    sound = [("Sound", [("Audio Interface", "ALSA"), ("Input Audio Device", device), ("Output Audio Device", device)])]
    # It only puts sound on the left channel (dsp/synthes.cpp). An FT-818 on a Yaesu SCU-17 then transmits a bare carrier; with
    # the channels swapped it works. These transceivers have no USB, so with a CP2105 it is that interface.
    if rig["model"] in cat.FAMILY and "cp2105" in rig["port"].lower():
        sound[0][1].append(("Swap left and right channel", "✓"))
    return (sound if rig["card"] else []) + [("CAT", control)]
