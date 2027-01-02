"""
programs.py - the programs RigReady can help with: their names, whether they are on this computer, and what the user enters
in them. One file per family does the work: program_wsjtx.py, program_mshv.py, program_sstv.py,
program_qsstv.py, program_ax25chat.py, program_js8call.py, program_fldigi.py and program_kogge.py.
"""

import glob
import os
import shutil
import sys

import program_ax25chat as ax25chat
import program_fldigi as fldigi
import program_js8call as js8call
import program_kogge as kogge
import program_mshv as mshv
import program_qsstv as qsstv
import program_sstv as sstv
import program_wsjtx as wsjtx
import rig_cat as cat
import rig_hrd as hrd
import rig_system as system

# Key -> goal, name, where to get it, the file that knows it, and whether its card was tried with a real transceiver:
# True, False, or only with ("cat") or without ("nocat") control of the transceiver.
# only: the one system it exists for. wine: a Windows program that also runs on Linux, in Wine.
# WS was called WSJT-X Improved until version 3.2.
PROGRAMS = {
    "wsjtx": {"goal": "FT8", "name": "WSJT-X", "download": "https://wsjt.sourceforge.io/wsjtx.html", "family": wsjtx, "tested": True},
    "jtdx": {"goal": "FT8", "name": "JTDX", "download": "https://sourceforge.net/projects/jtdx/", "family": wsjtx, "tested": True},
    "mshv": {"goal": "FT8", "name": "MSHV", "download": "https://sourceforge.net/projects/mshv/", "family": mshv, "tested": False},
    "ws": {"goal": "FT8", "name": "WS", "download": "https://wsjt-x-improved.sourceforge.io/", "family": wsjtx, "tested": True},
    "wsjtz": {"goal": "FT8", "name": "WSJT-Z", "download": "https://github.com/sq9fve/wsjt-z/releases", "family": wsjtx, "tested": True},
    "js8call": {"goal": "JS8", "name": "JS8Call", "download": "https://js8call.com/downloads.html", "family": js8call, "tested": False},
    "fldigi": {"goal": "Digi", "name": "Fldigi", "download": "https://sourceforge.net/projects/fldigi/files/fldigi/", "family": fldigi, "tested": False},
    "koggechat": {"goal": "Kogge", "name": "KOGGE Chat", "download": "https://www.koggemode.org/chat.html", "family": kogge, "wine": True, "tested": False},
    "mmsstv": {"goal": "SSTV", "name": "MMSSTV", "download": "https://hamsoft.ca/pages/mmsstv.php", "family": sstv, "only": "win32", "tested": "cat"},
    "yoniq": {"goal": "SSTV", "name": "YONIQ", "download": "https://hamsoft.ca/pages/mmsstv-yoniq.php", "family": sstv, "only": "win32", "tested": "cat"},
    "qsstv": {"goal": "SSTV", "name": "QSSTV", "download": "https://github.com/ON4QZ/QSSTV", "family": qsstv, "only": "linux", "tested": True,
              "flatpak": ("net.qsl.QSSTV", "be.telenet.user.QSSTV")},
    "ax25chat": {"goal": "Packet", "name": "AX25Chat", "download": "https://ied.nl/ax25chat/downloads-ax/", "family": ax25chat, "tested": False},
}
# Goal -> how the texts call it
GOALS = {"FT8": "FT8", "JS8": "JS8", "Digi": "Hell, PSK, RTTY", "Kogge": "KOGGE", "SSTV": "SSTV", "Packet": "Packet"}
NO_HRD = {"yoniq", "qsstv", "ax25chat", "fldigi", "koggechat"}     # YONIQ uses OmniRig, and that wants the port for itself; HRD is not there for Linux;
                                            # AX25Chat only knows Hamlib; Fldigi knows Hamlib and flrig;
                                            # KOGGE Chat controls the transceiver itself

# Links where another program controls the transceiver already and stays open -> that program, see rig_via.py
VIA = {"via_flrig": "flrig", "via_cat4om": "cat4om"}
VIA_NAMES = {"flrig": "flrig", "cat4om": "CAT4OM"}
HAS_VIA = {"wsjtx", "jtdx", "ws", "wsjtz", "js8call", "mshv", "fldigi"}         # the others cannot use flrig or rigctld

# Hamlib's names of the modes with sound from the computer -> what the transceiver calls them
MODE_NAMES = {"Elecraft": {"PKTUSB": "DATA A"}, "Icom": {"PKTUSB": "USB-D", "PKTLSB": "LSB-D", "PKTFM": "FM-D"},
              "Yaesu": {"PKTUSB": "DATA-USB", "PKTLSB": "DATA-LSB", "PKTFM": "DATA-FM"},
              "Xiegu": {"PKTUSB": "U-D", "PKTLSB": "L-D", "PKTFM": "NFM"},
              "Kenwood": {"PKTUSB": "USB DATA", "PKTLSB": "LSB DATA", "PKTFM": "FM DATA"}}
# The FT-817, 818, 857 and 897 have one mode DIG; their menu DIG MODE says what it does, and Hamlib reads that menu too
FAMILY_NAMES = {"PKTFM": "PKT", "PKTUSB": "DIG (USER-U)", "PKTLSB": "DIG (USER-L)", "RTTY": "DIG (RTTY)", "RTTYR": "DIG (RTTY)"}


def application(goal):
    """Whose menus and mode this goal needs. The name is that of the file in common/data/ and of the server."""
    return {"JS8": "ft8", "Digi": "ft8", "Kogge": "ft8"}.get(goal, goal.lower())


def links(program):
    """The ways this program can reach the transceiver: itself, through Ham Radio Deluxe, through flrig."""
    return ("direct",) + (() if program in NO_HRD else ("hrd",)) + (("flrig",) if program == "fldigi" else ()) + (
        tuple(VIA) if program in HAS_VIA else ())


def modes(goal, hz):
    """Hamlib's names of the modes that are right for this goal on this frequency, the usual one first. SSTV follows the
    habits of phone: LSB below 10 MHz (not on 60 m), USB above it, and also FM from 10 m up. Packet is
    FM, except on HF (the same limit as in AX25Chat)."""
    if goal == "Packet":
        return ("PKTUSB",) if hz < 30000000 else ("PKTFM",)
    if goal != "SSTV" or 5000000 <= hz < 6000000 or 10000000 <= hz < 28000000:
        return ("PKTUSB",)
    return ("PKTLSB",) if hz < 10000000 else ("PKTUSB", "PKTFM") if hz < 144000000 else ("PKTFM", "PKTUSB")


def modes_of(rig, goal, hz):
    """modes() for this transceiver: without a data mode, plain USB, LSB or FM is right."""
    return tuple(m if rig.get("data", True) else m.replace("PKT", "") for m in modes(goal, hz))


def mode_name(rig, mode):
    """How this transceiver itself calls the mode, for the modes that matter here."""
    if rig["model"] in cat.FAMILY and mode in FAMILY_NAMES:
        return FAMILY_NAMES[mode]
    return MODE_NAMES.get(rig["name"].split()[0], MODE_NAMES["Yaesu"]).get(mode, mode)

# Linux: the commands that must all be there. WSJT-Z is also called wsjtx there; 'ws' alone could be anything, its
# companion wsmap could not. MSHV is a folder without a fixed place on Linux.
COMMANDS = {"wsjtx": ("wsjtx",), "jtdx": ("jtdx",), "ws": ("ws", "wsmap"), "qsstv": ("qsstv",),
            "ax25chat": ("ax25chat",), "js8call": ("js8call",), "fldigi": ("fldigi",)}
SHORTCUTS = r"wsjt|jtdx|mshv|^ws\b|sstv|yoniq|ax25chat|js8call|fldigi|kogge|gridtracker|log4om|ddac"          # Windows: names of shortcuts that may point to one of the programs


def command(name):
    """Linux: is there such a command? Also in the folder of the user, where AX25Chat is; the desktop may not have that on its PATH."""
    return shutil.which(name) or shutil.which(name, path=os.path.expanduser("~/.local/bin"))


def flatpak(program):
    """Linux: the names under which this program is here as a Flatpak. That brings its own list of sound cards, and is not a
    command, so installed() does not see it."""
    folders = "/var/lib/flatpak/app", os.path.expanduser("~/.local/share/flatpak/app")
    return [name for name in PROGRAMS[program].get("flatpak", ()) if any(os.path.isdir(os.path.join(f, name)) for f in folders)]


def windows_programs():
    """Windows: the .exe files that the list of installed apps and the shortcuts tell about."""
    return [p for p in system.installed_programs() + system.shortcut_targets(SHORTCUTS) if os.path.isfile(p)]


def installed(running=()):
    """The keys of PROGRAMS that are on this computer. running: names of programs that are open now."""
    found = {key for key, p in PROGRAMS.items() if p["name"] in running}
    if sys.platform != "win32":
        found |= {key for key, commands in COMMANDS.items() if all(map(command, commands))}
        return found | {key for key, p in PROGRAMS.items() if p.get("wine") for pattern in p["family"].places(
            "", os.path.join(glob.escape(system.wine_folder()), "drive_c", "Program Files")) if glob.glob(os.path.join(*pattern))}
    drive, program_files = os.environ.get("SystemDrive", "C:") + os.sep, os.environ.get("ProgramFiles", "?")
    paths = windows_programs()
    for path in list(paths):                             # most list their uninstaller; the program is next to it
        paths += [p for family in (sstv, js8call, fldigi, kogge) for p in family.next_to(path) if os.path.isfile(p)] + glob.glob(os.path.join(glob.escape(os.path.dirname(path)), "MSHV_WIN*.exe"))
    for family in (wsjtx, mshv, sstv, ax25chat, js8call, fldigi, kogge):
        for pattern in family.places(drive, program_files):
            paths += glob.glob(os.path.join(*pattern))
    return found | {kind(path) for path in paths} - {""}


def kind(path):
    """The key of PROGRAMS for an .exe, or ''."""
    return wsjtx.kind(path) or mshv.kind(path) or sstv.kind(path) or ax25chat.kind(path) or js8call.kind(path) or fldigi.kind(path) or kogge.kind(path)


def settings(program, rig, link="direct", found=None):
    """What to enter. link "hrd": the program goes through Ham Radio Deluxe; found is then what HRD told, if we asked.
    link "flrig": it goes through flrig, and the user sets up both."""
    family = PROGRAMS[program]["family"]
    if link == "flrig":
        return family.settings_flrig(rig)
    if link in VIA:
        return family.settings_via(rig, VIA[link])
    return family.settings(program, rig) if link == "direct" else family.settings_hrd(rig, hrd_data(program, found))


def of_goal(goal, everything=False):
    """The programs for this goal that exist for this system. everything: also the others (for the example)."""
    return {key: p for key, p in PROGRAMS.items() if p["goal"] == goal and (everything or p.get("only", sys.platform) == sys.platform)}


def hrd_data(program, found):
    """May the program choose the data mode itself through HRD? Only if we saw that it knows HRD's name for it."""
    return bool(found) and "error" not in found and hrd.can_set_data(found, program == "mshv")
