"""
rig_hrd.py - ask Ham Radio Deluxe (HRD Rig Control) what it sees. HRD keeps the port of the transceiver and lets other programs
in through a TCP server; WSJT-X, JTDX and MSHV use that too. The protocol comes from their source code (HRDTransceiver.cpp).

This file only asks. It refuses every command that is not a 'get', so it can never transmit or change something through HRD.
"""

import re
import socket
import struct
import time

HOST, PORT = "127.0.0.1", 7809
MAGIC = (0x1234ABCD, 0xABCD1234)
HEADER = struct.Struct("<4I")                             # size of the whole message, magic, magic, checksum (not used)
MOST = 1 << 20

# What the FT8 programs look for in HRD's list of modes; anything else they do not recognise. Upper and lower case count.
MODE_LISTS = ("Main Mode", "Mode", "Mode A")
WSJTX_DATA = ("DIG", "DIGU", "DATA-U", "PKT-U", "DATA", "AFSK", "USER-U")
MSHV_DATA = ("DATA-U",)
DATA_ON = ("On", "Data1", "D1", "D1-FIL1")                # Icom: a separate list Data
# A name that means data on the upper sideband, however HRD writes it
DATA_MODE = re.compile(r"(DATA|DIG|PKT|USER)(-?U(SB)?)?|USB-D(ATA)?[1-3]?|AFSK", re.I)


class HrdError(Exception):
    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail = code, detail


class Connection:
    """framed: HRD 5 and 6 (UTF-16 with a header); otherwise plain text, HRD 4."""

    def __init__(self, port, framed, timeout):
        self.framed, self.timeout, self.context = framed, timeout, ""
        try:
            self.socket = socket.create_connection((HOST, port), timeout)
        except OSError as error:
            raise HrdError("no_server", str(error)) from error

    def close(self):
        self.socket.close()

    def ask(self, command):
        if not command.startswith("get "):
            raise ValueError(f"only questions: {command}")
        text = self.context + command
        if self.framed:
            body = (text + "\0").encode("utf-16-le")
            data = HEADER.pack(HEADER.size + len(body), *MAGIC, 0) + body
        else:
            data = (text + "\r").encode("latin-1", errors="replace")
        try:
            self.socket.sendall(data)
            return (self._framed() if self.framed else self._plain()).strip()
        except OSError as error:
            raise HrdError("no_answer", f"{command}: {error}") from error

    def _read(self, size, end):
        data = b""
        while len(data) < size:
            self.socket.settimeout(max(end - time.monotonic(), 0.01))
            part = self.socket.recv(size - len(data))
            if not part:
                raise OSError("connection closed")
            data += part
        return data

    def _framed(self):
        end = time.monotonic() + self.timeout
        size, *magic, _ = HEADER.unpack(self._read(HEADER.size, end))
        if tuple(magic) != MAGIC or not HEADER.size <= size <= MOST:
            raise OSError("not an answer of HRD")
        return self._read(size - HEADER.size, end).decode("utf-16-le", errors="replace").split("\0")[0]

    def _plain(self):
        """There is no mark at the end: it is complete when nothing follows."""
        self.socket.settimeout(self.timeout)
        data = self.socket.recv(65536)
        if not data:
            raise OSError("connection closed")
        self.socket.settimeout(0.2)
        try:
            while len(data) < MOST and (part := self.socket.recv(65536)):
                data += part
        except socket.timeout:
            pass
        return data.decode("latin-1").rstrip("\0\r\n")


def _open(port, timeout):
    for framed in (True, False):
        connection = Connection(port, framed, timeout)
        try:
            connection.ask("get context")
            return connection
        except HrdError as error:
            connection.close()
            last = error
    raise last


def _names(text):
    return [x.strip() for x in text.split(",") if x.strip()]


def status(port=PORT, timeout=4):
    """What HRD sees: {"radio", "version", "hz", "mode", "data" (is the transceiver in a data mode?), "modes", "data_list",
    "buttons", "ptt" (is there a button TX?)}, or {"error": "no_server" | "no_answer" | "no_rig", "detail"}."""
    try:
        connection = _open(port, timeout)
    except HrdError as error:
        return {"error": error.code, "detail": error.detail}
    try:
        return _status(connection)
    except HrdError as error:
        return {"error": error.code, "detail": error.detail}
    finally:
        connection.close()


def _status(hrd):
    version = hrd.ask("get version")
    radios = dict(reversed(x.split(":", 1)) for x in _names(hrd.ask("get radios")) if ":" in x)      # "id:name"
    radio = hrd.ask("get radio")
    if radio not in radios:
        raise HrdError("no_rig", f"radio '{radio}' of {list(radios)}")
    hrd.context = f"[{radios[radio].strip()}] "
    buttons = _names(hrd.ask("get buttons"))
    lists = _names(hrd.ask("get dropdowns"))

    def chosen(name):
        return hrd.ask(f"get dropdown-text {{{name}}}").rpartition(":")[2].strip()

    name = next((x for x in lists if x in MODE_LISTS), "")
    mode, modes = (chosen(name), _names(hrd.ask(f"get dropdown-list {{{name}}}"))) if name else ("", [])
    data_list = _names(hrd.ask("get dropdown-list {Data}")) if "Data" in lists else []
    data_on = bool(data_list) and chosen("Data").lower() not in ("", "off")
    if not data_list and "Data" in buttons and radio.startswith("IC"):
        data_on = hrd.ask("get button-select Data") == "1"
    frequency = hrd.ask("get frequency")
    if not frequency.isdigit():
        raise HrdError("no_answer", f"frequency '{frequency[:40]}'")
    return {"radio": radio, "version": version, "hz": int(frequency), "mode": mode + (" + Data" if data_on else ""),
            "data": bool(DATA_MODE.fullmatch(mode)) or (data_on and mode.upper().startswith("USB")), "modes": modes,
            "data_list": data_list, "buttons": buttons, "ptt": "TX" in buttons}


def can_set_data(found, mshv=False):
    """Can the FT8 program itself choose the data mode through HRD? If not it would choose plain USB, and with that the
    transceiver may transmit the microphone; then the program must leave the mode alone."""
    if mshv:
        return any(x in MSHV_DATA for x in found["modes"])
    return (any(x in WSJTX_DATA for x in found["modes"]) or any(x in DATA_ON for x in found["data_list"])
            or ("Data" in found["buttons"] and found["radio"].startswith("IC")))


def same_radio(found, name):
    """HRD's 'FT-991' and our 'Yaesu FT-991A' are the same transceiver."""
    a, b = (re.sub(r"[^A-Z0-9]", "", x.upper()) for x in (found["radio"], name.split(" ", 1)[-1]))
    return bool(a) and (a in b or b in a)
