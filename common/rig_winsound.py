"""
rig_winsound.py - see whether Windows processes the sound of the transceiver itself (Audio enhancements, such as Voice Clarity).

That is made for speech: it takes noise and weak digital signals away, also when the level looks right. We only read the
setting, we never change it. Windows keeps it per sound card and per direction in the registry (PKEY_AudioEndpoint_Disable_SysFx).
Microsoft does not document that place, so if reading fails the answer is None: unknown.

Part of the shared code of RigReady: no texts for the user. Standard Python only.
"""

import os
import re
import sys

import rig_usb as usb

DEVICES = r"SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio"
FOLDER = {"in": "Capture", "out": "Render"}
DISABLED = "{1da5d803-d492-4edd-8c23-e0c0ffee7f0e},5"        # 1 = the user switched the enhancements off
# Values that name a filter: those of the driver (PKEY_FX_...; 0, 3 and 4 are only a kind, a settings page and a name) and Voice
# Clarity, which comes with Windows itself since 24H2: {9e6136e0-...},100 = SWD\DRIVERENUM\{...}#VocaEffectPack&...
# Without such a value there is nothing to switch off, and Windows does not show the choice: seen on 23H2 with an IC-7300.
FILTER = re.compile(r"\{d04e05a6-594b-4fb6-a80d-01af5eed7d1d\},(?![034]$)\d+$|\{9e6136e0-57ab-4949-b57a-3627be142855\},\d+$", re.I)
ACTIVE = 1
PREFIX = {"in": "{0.0.1.00000000}.", "out": "{0.0.0.00000000}."}
SOUND = "ms-settings:sound"


def _value(path, name):
    """A value from HKEY_LOCAL_MACHINE, or None if it is not there."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:
            return winreg.QueryValueEx(key, name)[0]
    except OSError:
        return None


def _values(path):
    """All values of a key in HKEY_LOCAL_MACHINE: {name: value}, empty if it is not there."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:
            return {name: value for name, value, _ in (winreg.EnumValue(key, i) for i in range(winreg.QueryInfoKey(key)[1]))}
    except OSError:
        return {}


def _path(card, direction):
    """Where the registry keeps this microphone or speaker, or '' if it is not there (any more), as in another USB port."""
    endpoint = usb.endpoint(card, direction)
    path = "\\".join((DEVICES, FOLDER[direction], endpoint))
    state = _value(path, "DeviceState") if endpoint else None
    return path if isinstance(state, int) and state & 0xF == ACTIVE else ""        # the higher bits may be in use


def _state(card, direction):
    path = _path(card, direction)
    if not path:
        return None
    values = _values(path + r"\FxProperties")
    disabled = values.get(DISABLED)
    if disabled != 1 and not any(FILTER.match(name) and value for name, value in values.items()):
        return None
    return "default" if disabled is None else "off" if disabled == 1 else "on"


def enhancements(card):
    """{'in': state, 'out': state}: 'off', 'on', 'default' (never chosen: Windows decides, usually on) or None
    (no filter found, or impossible to read)."""
    result = {"in": None, "out": None}
    if sys.platform != "win32" or not card:
        return result
    for direction in result:
        try:
            result[direction] = _state(card, direction)
        except Exception as error:                          # only advice: it may never stop a test
            print(f"audio enhancements: {type(error).__name__}: {error}", flush=True)
    return result


def settings_page(card, direction):
    """The address of the page with the settings of this microphone or speaker itself (Microsoft, 'Launch Windows Settings'),
    otherwise that of the page Sound."""
    if direction in FOLDER and _path(card, direction):
        return f"ms-settings:sound-properties?endpointId={PREFIX[direction]}{usb.endpoint(card, direction)}"
    return SOUND


def open_settings(card, direction):
    """Open that page in the settings of Windows."""
    if sys.platform != "win32":
        return
    for page in dict.fromkeys((settings_page(card, direction), SOUND)):
        try:
            os.startfile(page)
            return
        except OSError as error:
            print(f"sound settings: {error}", flush=True)
