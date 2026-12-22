"""
programs.py - the programs RigReady can help with: their names, whether they are on this computer, and what the user enters
in them. One file per family does the work: program_wsjtx.py and program_mshv.py (AX25Chat comes later).
"""

import glob
import os
import shutil
import sys

import program_mshv as mshv
import program_wsjtx as wsjtx
import rig_hrd as hrd
import rig_system as system

# Key -> name, where to get it, the file that knows it, and whether its card was tried with a real transceiver.
# WS was called WSJT-X Improved until version 3.2.
PROGRAMS = {
    "wsjtx": {"name": "WSJT-X", "download": "https://wsjt.sourceforge.io/wsjtx.html", "family": wsjtx, "tested": True},
    "jtdx": {"name": "JTDX", "download": "https://sourceforge.net/projects/jtdx/", "family": wsjtx, "tested": True},
    "mshv": {"name": "MSHV", "download": "https://sourceforge.net/projects/mshv/", "family": mshv, "tested": False},
    "ws": {"name": "WS", "download": "https://wsjt-x-improved.sourceforge.io/", "family": wsjtx, "tested": True},
    "wsjtz": {"name": "WSJT-Z", "download": "https://github.com/sq9fve/wsjt-z/releases", "family": wsjtx, "tested": True},
}
MODE = "PKTUSB"                     # Hamlib's name of the mode for FT8 ...
MODE_NAMES = {"Icom": "USB-D", "Yaesu": "DATA-USB", "Kenwood": "USB DATA"}      # ... and what the transceiver calls it

# Linux: the commands that must all be there. WSJT-Z is also called wsjtx there; 'ws' alone could be anything, its
# companion wsmap could not. MSHV is a folder without a fixed place on Linux.
COMMANDS = {"wsjtx": ("wsjtx",), "jtdx": ("jtdx",), "ws": ("ws", "wsmap")}


def installed(running=()):
    """The keys of PROGRAMS that are on this computer. running: names of programs that are open now."""
    found = {key for key, p in PROGRAMS.items() if p["name"] in running}
    if sys.platform != "win32":
        return found | {key for key, commands in COMMANDS.items() if all(map(shutil.which, commands))}
    drive, program_files = os.environ.get("SystemDrive", "C:") + os.sep, os.environ.get("ProgramFiles", "?")
    paths = [p for p in system.installed_programs() if os.path.isfile(p)]
    for path in list(paths):                             # MSHV lists its uninstaller; the program is next to it
        paths += glob.glob(os.path.join(glob.escape(os.path.dirname(path)), "MSHV_WIN*.exe"))
    for family in (wsjtx, mshv):
        for pattern in family.places(drive, program_files):
            paths += glob.glob(os.path.join(*pattern))
    return found | {kind(path) for path in paths} - {""}


def kind(path):
    """The key of PROGRAMS for an .exe, or ''."""
    return wsjtx.kind(path) or mshv.kind(path)


def settings(program, rig, link="direct", found=None):
    """What to enter. link "hrd": the program goes through Ham Radio Deluxe; found is then what HRD told, if we asked."""
    family = PROGRAMS[program]["family"]
    return family.settings(program, rig) if link == "direct" else family.settings_hrd(rig, hrd_data(program, found))


def hrd_data(program, found):
    """May the program choose the data mode itself through HRD? Only if we saw that it knows HRD's name for it."""
    return bool(found) and "error" not in found and hrd.can_set_data(found, program == "mshv")
