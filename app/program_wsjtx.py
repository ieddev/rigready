"""
program_wsjtx.py - WSJT-X: is it on this computer, and what does the user enter in it?

One file like this per program (JTDX, Ham Radio Deluxe, AX25Chat come later). Field names and choices are written
exactly as WSJT-X shows them and are therefore never translated.
"""

import os
import shutil
import sys

import rig_cat as cat
import rig_usb as usb

NAME = "WSJT-X"
DOWNLOAD = "https://wsjt.sourceforge.io/wsjtx.html"
MODE = "PKTUSB"                     # Hamlib's name of the mode for FT8 ...
MODE_NAMES = {"Icom": "USB-D", "Yaesu": "DATA-USB", "Kenwood": "USB DATA"}      # ... and what the transceiver calls it

# The name in the list Rig, where it differs from brand + model
RIG_NAMES = {1035: "Yaesu FT-991"}


def installed():
    if sys.platform == "win32":
        places = [os.path.join(os.environ.get(v, "?"), *rest) for v, *rest in (
            ("SystemDrive", os.sep, "WSJT", "wsjtx", "bin", "wsjtx.exe"),
            ("ProgramFiles", "wsjtx", "bin", "wsjtx.exe"),
            ("LOCALAPPDATA", "WSJT-X"))]                  # its settings: it has been used here
        return any(os.path.exists(p) for p in places)
    return bool(shutil.which("wsjtx"))


def settings(rig):
    """[(tab, [(field, value)])] for File > Settings."""
    radio = [("Rig", RIG_NAMES.get(rig["model"]) or cat.MODEL_NAME[rig["model"]]),
             ("Serial Port", rig["port"]),
             ("Baud Rate", str(rig["baud"])),
             ("Data Bits", "Default"),
             ("Stop Bits", "Default"),
             ("Handshake", "None" if rig.get("handshake") == "none" else "Default")]
    if rig.get("handshake") == "none":                   # it only answered with RTS on
        radio.append(("Force Control Lines, RTS", "High"))
    radio += [("PTT Method", "CAT"), ("Mode", "Data/Pkt"), ("Split Operation", "Fake It")]
    names = usb.sound_names(rig["card"])
    audio = [("Input", names["in"]), ("Output", names["out"])] if rig["card"] else []
    return [("Radio", radio)] + ([("Audio", audio)] if audio else [])
