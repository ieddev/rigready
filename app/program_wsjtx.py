"""
program_wsjtx.py - WSJT-X and the two programs made from it, WS and WSJT-Z: which of them are on this computer, and what
does the user enter in them? The three have the same Settings window, so they share this file.

One file like this per family of programs (JTDX, Ham Radio Deluxe, AX25Chat come later). Field names and choices are
written exactly as the program shows them and are therefore never translated.
"""

import glob
import os
import shutil
import sys

import rig_cat as cat
import rig_system as system
import rig_usb as usb

# Key -> name and where to get it. WS was called WSJT-X Improved until version 3.2.
PROGRAMS = {
    "wsjtx": {"name": "WSJT-X", "download": "https://wsjt.sourceforge.io/wsjtx.html"},
    "ws": {"name": "WS", "download": "https://wsjt-x-improved.sourceforge.io/"},
    "wsjtz": {"name": "WSJT-Z", "download": "https://github.com/sq9fve/wsjt-z/releases"},
}
MODE = "PKTUSB"                     # Hamlib's name of the mode for FT8 ...
MODE_NAMES = {"Icom": "USB-D", "Yaesu": "DATA-USB", "Kenwood": "USB DATA"}      # ... and what the transceiver calls it

# The name in the list Rig, where it differs from brand + model
RIG_NAMES = {1035: "Yaesu FT-991"}


def installed():
    """The keys of PROGRAMS that are on this computer."""
    if sys.platform != "win32":
        # WSJT-Z is also called wsjtx on Linux. 'ws' alone could be anything; its companion wsmap could not
        return {key for key, there in (("wsjtx", shutil.which("wsjtx")), ("ws", shutil.which("ws") and shutil.which("wsmap")))
                if there}
    drive = os.environ.get("SystemDrive", "C:") + os.sep
    paths = [p for p in system.installed_programs() if os.path.isfile(p)]
    for pattern in ((drive, "WSJT", "*", "bin", "wsjtx.exe"), (os.environ.get("ProgramFiles", "?"), "wsjtx", "bin", "wsjtx.exe"),
                    (drive, "WS", "bin", "ws.exe"), (drive, "WS", "*", "bin", "ws.exe")):      # C:\\WS\\3.2.1\\bin\\ws.exe
        paths += glob.glob(os.path.join(*pattern))
    return {key for key in map(kind, paths) if key}


def kind(path):
    """Which of the three an .exe is, or ''."""
    name = path.replace("\\", "/").rsplit("/", 1)[-1].lower()
    if name == "wsjtx.exe":
        return "wsjtz" if system.wsjtx_kind(path) == "WSJT-Z" else "wsjtx"
    return "ws" if name == "ws.exe" else ""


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
