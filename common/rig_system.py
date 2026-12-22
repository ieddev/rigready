"""
rig_system.py - what differs per computer: finding helper programs, running them without a console window, and
seeing whether a serial port is in use by another program.

Part of the shared "find my transceiver" code of RigReady. Nothing in common/ contains texts for the user: functions
return codes with data (for example {"code": "port_busy", "port": "COM5", "programs": ["WSJT-X"]}) and the program
that uses them turns those into a sentence. Standard Python only.
"""

import glob
import os
import re
import subprocess
import sys

CODE = os.path.dirname(os.path.abspath(__file__))
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)      # Windows: no black console window per helper program


def program(name):
    """Path of rigctl. First RIGREADY_<NAME>, then next to the program (the Windows installer puts it in hamlib\\),
    otherwise just the name (it must then be on the PATH, as after apt install libhamlib-utils)."""
    env = os.environ.get("RIGREADY_" + name.upper())
    if env:
        return env
    file = name + (".exe" if sys.platform == "win32" else "")
    bases = [os.path.dirname(sys.executable)] if getattr(sys, "frozen", False) else []
    bases += [CODE, os.path.dirname(CODE)]
    for base in bases:
        for sub in ("", "hamlib", os.path.join("hamlib", "bin")):
            path = os.path.join(base, sub, file)
            if os.path.isfile(path):
                return path
    return name


def run(cmd, timeout=10, **kwargs):
    """subprocess.run with text output and without a console window on Windows."""
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=NO_WINDOW, **kwargs)


# ---------------------------------------------------------------------------
# Who is using a serial port? (Ham Radio Deluxe, WSJT-X, flrig ...)
# ---------------------------------------------------------------------------
#
# A COM port can be opened by one program at a time. With Ham Radio Deluxe (or another CAT program) running, the
# transceiver seems not to answer. So we look before searching whether the port is in use, and by whom.

# Known programs that keep a CAT or PTT port open: process name (lower case, without .exe) -> name.
CAT_PROGRAMS = {
    "hamradiodeluxe": "Ham Radio Deluxe", "hrdrigcontrol": "Ham Radio Deluxe",
    "rigctld": "rigctld (Hamlib)", "rigctl": "rigctl (Hamlib)", "ax25chat": "AX25Chat",
    "flrig": "flrig", "omnirig": "OmniRig", "wsjtx": "WSJT-X", "jtdx": "JTDX", "js8call": "JS8Call",
    "fldigi": "fldigi", "n1mmlogger.net": "N1MM Logger+", "l4ong": "Log4OM", "log4omcommunicator": "Log4OM",
    "commander": "DXLab Commander", "rms express": "Winlink Express", "vara": "VARA HF", "varafm": "VARA FM",
    "mixw": "MixW", "mixw4": "MixW", "logger32": "Logger32", "swisslog": "Swisslog", "mshv": "MSHV",
    "ft8call": "FT8Call", "sdrconsole": "SDR Console", "hdsdr": "HDSDR", "direwolf": "Direwolf",
    "ucxlog": "UcxLog", "dxlog": "DXLog", "wintelex": "Wintelex", "chirp": "CHIRP", "rt systems": "RT Systems",
}

OWN_PIDS = set()          # helper programs started by the caller itself; those do not count as "another program"


def _win_port_state(port):
    """Windows: 'free', 'busy' (access denied: another program has it open) or 'gone'."""
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                                wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    h = k32.CreateFileW("\\\\.\\" + port, 0xC0000000, 0, None, 3, 0, None)    # GENERIC_READ|WRITE, OPEN_EXISTING
    if h in (None, wintypes.HANDLE(-1).value):
        error = ctypes.get_last_error()
        return "busy" if error == 5 else "gone" if error == 2 else "free"   # 5 = ACCESS_DENIED, 2 = not found
    k32.CloseHandle(h)
    return "free"


def _win_processes():
    """Running programs: [(pid, name without .exe)] from tasklist."""
    try:
        r = run(["tasklist", "/fo", "csv", "/nh"], timeout=15, errors="replace")
    except (OSError, subprocess.SubprocessError):
        return []
    out = []
    for line in (r.stdout or "").splitlines():
        parts = [x.strip('"') for x in line.split('","')]
        if len(parts) >= 2 and parts[1].isdigit():
            out.append((int(parts[1]), re.sub(r"\.exe$", "", parts[0], flags=re.I)))
    return out


def _linux_processes():
    out = []
    for path in glob.glob("/proc/[0-9]*/comm"):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                out.append((int(path.split("/")[2]), f.read().strip()))
        except (OSError, ValueError):
            continue
    return out


def _linux_users(port):
    """Linux: [(pid, name)] of processes that have this port open (via /proc/<pid>/fd)."""
    target = os.path.realpath(port)
    out = []
    for pid, name in _linux_processes():
        try:
            fds = os.listdir(f"/proc/{pid}/fd")
        except OSError:
            continue                                       # someone else's process (no rights) or already gone
        for fd in fds:
            if os.path.realpath(f"/proc/{pid}/fd/{fd}") == target:
                out.append((pid, name))
                break
    return out


def running_programs():
    """Names of the known CAT programs that are running now."""
    names = []
    for pid, name in (_win_processes() if sys.platform == "win32" else _linux_processes()):
        known = CAT_PROGRAMS.get(name.lower())
        if known and pid != os.getpid() and pid not in OWN_PIDS and known not in names:
            names.append(known)
    return names


def port_busy(port):
    """Is this serial port in use by another program? None = free (or impossible to tell), otherwise a list with the
    names of programs that may have it open (empty = in use, but unknown by whom)."""
    if not port:
        return None
    if sys.platform == "win32":
        if not re.fullmatch(r"COM\d+", port, re.I):
            return None
        try:
            if _win_port_state(port) != "busy":
                return None
        except (OSError, AttributeError, ValueError):
            return None
        return running_programs()                          # Windows does not tell who: the known ones running now
    users = [(pid, name) for pid, name in _linux_users(port) if pid != os.getpid() and pid not in OWN_PIDS]
    return list(dict.fromkeys(CAT_PROGRAMS.get(name.lower(), name) for _, name in users)) or None
