"""
companions.py - programs that run next to the FT8 program: GridTracker2 (map) and Log4OM (logbook). They get in the way in two
places: the serial port, which only one program can open, and the messages of the FT8 program over UDP, which normally only one
program can receive. This file knows what to enter so that each has its own task.

Names of menus and fields are written exactly as the programs show them. Sources: docs.gridtracker.org (Appendix B, Settings,
Log4OM), "Working with JT" of Log4OM, and the source code of JTDX and MSHV.

It also names what else is useful after making contacts: the DDAC Exporter needs no setting up with the transceiver at all.
"""

import sys

import programs

GRIDTRACKER, LOG4OM = "GridTracker2", "Log4OM"
DDAC = "DDAC Exporter"
# Key in lang/ (with.about_...), name, where to get it, its .exe on Windows, its command on Linux ('' = not there)
HANDY = (("gridtracker", GRIDTRACKER, "https://gridtracker.org", "gridtracker2.exe", "gridtracker2"),
         ("log4om", LOG4OM, "https://www.log4om.com", "l4ong.exe", ""),
         ("ddac", DDAC, "https://ied.nl/ddac-exporter/installatie/", "ddac_exporter.exe", "ddac-exporter"))
HOST = "127.0.0.1"
MESSAGES = "2237"                   # the FT8 program sends here
LOGGED = "2236"                     # GridTracker2 sends logged contacts here, to Log4OM
CONNECTIONS = "Settings > Program configuration > Software integration > Connections"

# Keys of SETUPS that were tried with the real programs; the others say on the card that they were not
TESTED = set()
# Which of them are used -> who receives what. A value that starts with @ is a key in lang/
SETUPS = {
    "gridtracker": [("GridTracker2: Settings > General > Receive UDP Messages", [("Multicast?", "@with.off"), ("Port", MESSAGES)])],
    "log4om": [("Log4OM: " + CONNECTIONS, [("UDP Inbound, Port", MESSAGES), ("Service type", "JT_MESSAGE")])],
    "both": [("GridTracker2: Settings > General > Receive UDP Messages", [("Multicast?", "@with.off"), ("Port", MESSAGES)]),
             ("GridTracker2: Settings > Logging > Log4OM", [("IP", HOST), ("Port", LOGGED), ("Log QSO", "@with.on")]),
             ("Log4OM: " + CONNECTIONS, [("UDP Inbound, Port", LOGGED), ("Service type", "ADIF_MESSAGE")])],
}


def handy(running, everything=False):
    """[(key, name, download, found)]: what goes well with an FT8 program, on this system. everything: also what only exists
    for another system, and nothing found (for the example)."""
    if everything:
        return [(key, name, url, False) for key, name, url, _, _ in HANDY]
    if sys.platform == "win32":
        files = {p.replace("\\", "/").rsplit("/", 1)[-1].lower() for p in programs.windows_programs()}
        return [(key, name, url, name in running or exe in files) for key, name, url, exe, _ in HANDY]
    return [(key, name, url, name in running or bool(programs.command(cmd))) for key, name, url, _, cmd in HANDY if cmd]


def sender(program):
    """(where, [(field, value)]): what the FT8 program itself needs; the same for every setup."""
    if program == "mshv":
        return ("Options > Network Configuration > UDP Broadcast Settings",
                [("Server", HOST), ("Port", MESSAGES), ("Enable Logged QSO", "@with.on"), ("Enable Logged QSO ADIF", "@with.on"),
                 ("Enable Decoded Text", "@with.on")])
    return ("File > Settings > Reporting",
            [("UDP Server", HOST), ("UDP Server port number", MESSAGES), ("Accept UDP requests", "@with.on")])


def advised(program):
    """[(field, value)]: not needed for the connection, but handy; on the same tab as sender()."""
    return [] if program == "mshv" else [("Prompt me to log QSO", "@with.on"), ("Clear DX call and grid after logging", "@with.on")]


def in_use(running):
    """The key of SETUPS that fits these programs (open now, or on this computer), or ''."""
    grid, log = GRIDTRACKER in running, LOG4OM in running
    return "both" if grid and log else "gridtracker" if grid else "log4om" if log else ""
