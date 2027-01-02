"""
program_js8call.py - JS8Call: where is it, and what does the user enter in it? It was made from WSJT-X and has the same choices,
but its tab Radio has two tabs of its own, and Audio has a part for the sound card. Names were compared with the source code of
JS8Call 3.0.3 and with 2.2.0 as Ubuntu 24.04 has it.
"""

import os

import program_wsjtx as wsjtx

CAT, OPTIONS = "Radio > CAT Control", "Radio > Rig Options"
ON_OPTIONS = ("PTT Method", "PTT Method: Port", "Mode", "Split Operation")


def places(drive, program_files):
    return ((program_files + "*", "JS8Call*", "JS8Call*.exe"), (program_files + "*", "js8call*", "bin", "js8call*.exe"))   # new, old


def next_to(path):
    """Where it would be if this file, an uninstaller, is in its folder."""
    return [os.path.join(os.path.dirname(path), name) for name in ("JS8Call.exe", os.path.join("bin", "js8call.exe"))]


def kind(path):
    name = path.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return "js8call" if name.startswith("js8call") and name.endswith(".exe") and "setup" not in name and "install" not in name else ""


def settings(program, rig):
    """[(tab, [(field, value)])] for File > Settings."""
    return _tabs(wsjtx.settings("jtdx", rig))              # the port is called Port, like in JTDX


def settings_hrd(rig, data):
    return _tabs(wsjtx.settings_hrd(rig, data))


def settings_via(rig, via):
    return _tabs(wsjtx.settings_via(rig, via))


def _tabs(tabs):
    out = []
    for tab, fields in tabs:
        if tab == "Audio":
            out.append(("Audio > Modulation Soundcard", fields))
        else:
            out += [("Radio", fields[:1]), (CAT, [f for f in fields[1:] if f[0] not in ON_OPTIONS]),
                    (OPTIONS, [f for f in fields if f[0] in ON_OPTIONS])]
    return out
