"""
programs.py - the programs RigReady can help with: their names, whether they are on this computer, and what the user enters
in them. One file per family does the work: program_wsjtx.py, program_mshv.py, program_sstv.py and
program_qsstv.py (AX25Chat comes later).
"""

import glob
import os
import shutil
import sys

import program_mshv as mshv
import program_qsstv as qsstv
import program_sstv as sstv
import program_wsjtx as wsjtx
import rig_hrd as hrd
import rig_system as system

# Key -> goal, name, where to get it, the file that knows it, and whether its card was tried with a real transceiver:
# True, False, or only with ("cat") or without ("nocat") control of the transceiver.
# only: the one system it exists for.
# WS was called WSJT-X Improved until version 3.2.
PROGRAMS = {
    "wsjtx": {"goal": "FT8", "name": "WSJT-X", "download": "https://wsjt.sourceforge.io/wsjtx.html", "family": wsjtx, "tested": True},
    "jtdx": {"goal": "FT8", "name": "JTDX", "download": "https://sourceforge.net/projects/jtdx/", "family": wsjtx, "tested": True},
    "mshv": {"goal": "FT8", "name": "MSHV", "download": "https://sourceforge.net/projects/mshv/", "family": mshv, "tested": False},
    "ws": {"goal": "FT8", "name": "WS", "download": "https://wsjt-x-improved.sourceforge.io/", "family": wsjtx, "tested": True},
    "wsjtz": {"goal": "FT8", "name": "WSJT-Z", "download": "https://github.com/sq9fve/wsjt-z/releases", "family": wsjtx, "tested": True},
    "mmsstv": {"goal": "SSTV", "name": "MMSSTV", "download": "https://hamsoft.ca/pages/mmsstv.php", "family": sstv, "only": "win32", "tested": "cat"},
    "yoniq": {"goal": "SSTV", "name": "YONIQ", "download": "https://hamsoft.ca/pages/mmsstv-yoniq.php", "family": sstv, "only": "win32", "tested": False},
    "qsstv": {"goal": "SSTV", "name": "QSSTV", "download": "https://github.com/ON4QZ/QSSTV", "family": qsstv, "only": "linux", "tested": "nocat"},
}
GOALS = ("FT8", "SSTV")
NO_HRD = {"yoniq", "qsstv"}         # YONIQ uses OmniRig, and that wants the port for itself; HRD is not there for Linux

# Hamlib's names of the modes with sound from the computer -> what the transceiver calls them
MODE_NAMES = {"Icom": {"PKTUSB": "USB-D", "PKTLSB": "LSB-D", "PKTFM": "FM-D"},
              "Yaesu": {"PKTUSB": "DATA-USB", "PKTLSB": "DATA-LSB", "PKTFM": "DATA-FM"},
              "Kenwood": {"PKTUSB": "USB DATA", "PKTLSB": "LSB DATA", "PKTFM": "FM DATA"}}


def modes(goal, hz):
    """Hamlib's names of the modes that are right for this goal on this frequency, the usual one first. SSTV follows the
    habits of phone: LSB below 10 MHz (not on 60 m), USB above it, and also FM from 10 m up."""
    if goal != "SSTV" or 5000000 <= hz < 6000000 or 10000000 <= hz < 28000000:
        return ("PKTUSB",)
    return ("PKTLSB",) if hz < 10000000 else ("PKTUSB", "PKTFM") if hz < 144000000 else ("PKTFM", "PKTUSB")


def mode_name(rig, mode):
    """How this transceiver itself calls the mode, for the modes that matter here."""
    return MODE_NAMES.get(rig["name"].split()[0], MODE_NAMES["Yaesu"]).get(mode, mode)

# Linux: the commands that must all be there. WSJT-Z is also called wsjtx there; 'ws' alone could be anything, its
# companion wsmap could not. MSHV is a folder without a fixed place on Linux.
COMMANDS = {"wsjtx": ("wsjtx",), "jtdx": ("jtdx",), "ws": ("ws", "wsmap"), "qsstv": ("qsstv",)}
SHORTCUTS = r"wsjt|jtdx|mshv|^ws\b|sstv|yoniq"          # Windows: names of shortcuts that may point to one of the programs


def installed(running=()):
    """The keys of PROGRAMS that are on this computer. running: names of programs that are open now."""
    found = {key for key, p in PROGRAMS.items() if p["name"] in running}
    if sys.platform != "win32":
        return found | {key for key, commands in COMMANDS.items() if all(map(shutil.which, commands))}
    drive, program_files = os.environ.get("SystemDrive", "C:") + os.sep, os.environ.get("ProgramFiles", "?")
    paths = [p for p in system.installed_programs() + system.shortcut_targets(SHORTCUTS) if os.path.isfile(p)]
    for path in list(paths):                             # MSHV, MMSSTV and YONIQ list their uninstaller; the program is next to it
        paths += [p for p in sstv.next_to(path) if os.path.isfile(p)] + glob.glob(os.path.join(glob.escape(os.path.dirname(path)), "MSHV_WIN*.exe"))
    for family in (wsjtx, mshv, sstv):
        for pattern in family.places(drive, program_files):
            paths += glob.glob(os.path.join(*pattern))
    return found | {kind(path) for path in paths} - {""}


def kind(path):
    """The key of PROGRAMS for an .exe, or ''."""
    return wsjtx.kind(path) or mshv.kind(path) or sstv.kind(path)


def settings(program, rig, link="direct", found=None):
    """What to enter. link "hrd": the program goes through Ham Radio Deluxe; found is then what HRD told, if we asked."""
    family = PROGRAMS[program]["family"]
    return family.settings(program, rig) if link == "direct" else family.settings_hrd(rig, hrd_data(program, found))


def of_goal(goal, everything=False):
    """The programs for this goal that exist for this system. everything: also the others (for the example)."""
    return {key: p for key, p in PROGRAMS.items() if p["goal"] == goal and (everything or p.get("only", sys.platform) == sys.platform)}


def hrd_data(program, found):
    """May the program choose the data mode itself through HRD? Only if we saw that it knows HRD's name for it."""
    return bool(found) and "error" not in found and hrd.can_set_data(found, program == "mshv")
