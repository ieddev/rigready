"""
A simulated transceiver on a pty, for tests with the real rigctl of Hamlib.

    python3 tests/fake_rig.py ft991a | ic7300 | ic9700

Prints the name of the pty on the first line. Every change of PTT and every menu that is read goes to stderr.
"""

import os
import pty
import sys
import tty

state = {"freq": 14074000, "ptt": 0, "mode": 1, "data": 1, "id": "0670"}
ICOM = {
    "ic7300": (0x94, {"0067": "03", "0078": "00", "0065": "0128", "0060": "0128", "0074": "01"}),
    "ic9700": (0xA2, {"0116": "03", "0120": "04", "0113": "0128", "0106": "0100", "0129": "00"}),
}
YAESU_MENU = {"032": "0", "062": "1", "070": "0", "072": "1", "073": "050"}


def log(text):
    print(text, file=sys.stderr, flush=True)


def yaesu(cmd):
    if cmd == "FA":
        return f"FA{state['freq']:09d};"
    if cmd == "ID":
        return f"ID{state['id']};"
    if cmd == "MD0":
        return "MD0C;"                                   # DATA-USB
    if cmd == "TX":
        return f"TX{state['ptt']};"
    if cmd in ("TX0", "TX1"):
        state["ptt"] = int(cmd[2])
        log(f"PTT {state['ptt']}")
        return ""
    if cmd[:2] == "EX" and cmd[2:] in YAESU_MENU:
        log("menu " + cmd)
        return cmd + YAESU_MENU[cmd[2:]] + ";"
    if state["id"] == "0462" and cmd[:5] == "EX039":      # the same menu on an FTDX3000
        log("CAT TOT " + cmd[5:])
        return ""
    if state["id"] == "0670" and cmd[:5] == "EX032" and len(cmd) == 6:             # Hamlib itself changes CAT TOT when it opens an FT-991
        YAESU_MENU["032"] = cmd[5]
        log("CAT TOT " + cmd[5])
        return ""
    if cmd[:2] == "EX":
        raise SystemExit("write to menu: " + cmd)        # RigReady must never do that
    return {"AI": "AI0;", "VS": "VS0;", "FT": "FT0;", "NA0": "NA00;", "SH0": "SH016;", "PS": "PS1;"}.get(
        cmd, "" if cmd in ("AI0",) else "?;")


def bcd(f):
    s = f"{f:010d}"
    return bytes(int(s[i - 2]) << 4 | int(s[i - 1]) for i in range(10, 0, -2))


def icom(cmd, data, menu):
    if cmd == 0x03 or cmd == 0x25 and len(data) == 1:
        return bytes([cmd]) + data + bcd(state["freq"])
    if cmd == 0x04:
        return bytes([4, state["mode"], 1])
    if cmd == 0x26 and len(data) == 1:
        return bytes([0x26, data[0], state["mode"], state["data"], 1])
    if cmd == 0x1A and data == b"\x06":
        return bytes([0x1A, 6, state["data"], 1])
    if cmd == 0x1A and data[:1] == b"\x05":
        if len(data) != 3:
            raise SystemExit("write to menu: " + data.hex())
        log("menu " + data[1:].hex())
        return bytes([0x1A]) + data + bytes.fromhex(menu[data[1:].hex()]) if data[1:].hex() in menu else b"\xfa"
    if cmd == 0x19:
        return bytes([0x19, 0, ADDRESS])
    if cmd == 0x1C and data == b"\x00":
        return bytes([0x1C, 0, state["ptt"]])
    if cmd == 0x1C and data[:1] == b"\x00":
        state["ptt"] = data[1]
        log(f"PTT {data[1]}")
    return b"\xfb"


def main():
    global ADDRESS
    kind = sys.argv[1]
    echo = kind == "ic9700"                               # one of the two has 'CI-V USB Echo Back' on
    master, slave = pty.openpty()
    tty.setraw(slave)
    print(os.ttyname(slave), flush=True)
    buf = b""
    if kind in ("ft991a", "ftdx3000"):
        state["id"] = {"ft991a": "0670", "ftdx3000": "0462"}[kind]
        while True:
            buf += os.read(master, 256)
            while b";" in buf:
                cmd, buf = buf.split(b";", 1)
                os.write(master, yaesu(cmd.decode(errors="replace")).encode())
    ADDRESS, menu = ICOM[kind]
    while True:
        buf += os.read(master, 256)
        while b"\xfd" in buf:
            frame, buf = buf.split(b"\xfd", 1)
            frame = frame[frame.find(b"\xfe\xfe"):]
            if len(frame) < 5:
                continue
            if echo:
                os.write(master, frame + b"\xfd")
            if frame[2] == ADDRESS:
                answer = icom(frame[4], frame[5:], menu)
                os.write(master, bytes([0xFE, 0xFE, frame[3], ADDRESS]) + answer + b"\xfd")


if __name__ == "__main__":
    main()
