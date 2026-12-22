"""
companions.py - programs that run next to the FT8 program: GridTracker2 (map) and Log4OM (logbook). They get in the way in two
places: the serial port, which only one program can open, and the messages of the FT8 program over UDP, which normally only one
program can receive. This file knows what to enter so that each has its own task.

Names of menus and fields are written exactly as the programs show them. Sources: docs.gridtracker.org (Appendix B, Settings,
Log4OM), "Working with JT" of Log4OM, and the source code of JTDX and MSHV.
"""

GRIDTRACKER, LOG4OM = "GridTracker2", "Log4OM"
HOST = "127.0.0.1"
MESSAGES = "2237"                   # the FT8 program sends here
LOGGED = "2236"                     # GridTracker2 sends logged contacts here, to Log4OM
CONNECTIONS = "Settings > Program configuration > Software integration > Connections"

# Which of them are used -> who receives what
SETUPS = {
    "gridtracker": [("GridTracker2: Settings > General > Receive UDP Messages", [("Multicast?", "☐"), ("Port", MESSAGES)])],
    "log4om": [("Log4OM: " + CONNECTIONS, [("UDP Inbound, Port", MESSAGES), ("Service type", "JT_MESSAGE")])],
    "both": [("GridTracker2: Settings > General > Receive UDP Messages", [("Multicast?", "☐"), ("Port", MESSAGES)]),
             ("GridTracker2: Settings > Logging > Log4OM", [("IP", HOST), ("Port", LOGGED), ("Log QSO", "✓")]),
             ("Log4OM: " + CONNECTIONS, [("UDP Inbound, Port", LOGGED), ("Service type", "ADIF_MESSAGE")])],
}


def sender(program):
    """(where, [(field, value)]): what the FT8 program itself needs; the same for every setup."""
    if program == "mshv":
        return ("Options > Network Configuration > UDP Broadcast Settings",
                [("Server", HOST), ("Port", MESSAGES), ("Enable Logged QSO", "✓"), ("Enable Logged QSO ADIF", "✓"),
                 ("Enable Decoded Text", "✓")])
    return ("File > Settings > Reporting",
            [("UDP Server", HOST), ("UDP Server port number", MESSAGES), ("Accept UDP requests", "✓"),
             ("Prompt me to log QSO", "✓"), ("Clear DX call and grid after logging", "✓")])


def in_use(running):
    """The key of SETUPS that fits the programs that are open now, or ''."""
    grid, log = GRIDTRACKER in running, LOG4OM in running
    return "both" if grid and log else "gridtracker" if grid else "log4om" if log else ""
