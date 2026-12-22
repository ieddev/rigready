"""
rig_menus.py - read the menu settings of a transceiver via CAT and compare them with what an application needs.

Reading only: nothing in the transceiver is changed. Works for transceivers that let their menu be read via CAT
(Yaesu with EX commands, Icom with CI-V 1A 05).

What is checked is data, not code: data/ft8.json, one entry per transceiver and per application (see docs/MENUS.md).
Later the set profiles on ied.nl can supply the same data. The commands go to the transceiver through Hamlib
(rigctl W, send_cmd_rx). No texts for the user here: the explanations are in the data, per language.
"""

import json
import os
import re
import subprocess

import rig_cat as cat
import rig_system as system

DATA = os.path.join(system.CODE, "data")
LANGUAGES = ("nl", "en", "de")


def profile(model, application="ft8", hz=0):
    """The profile {name, checks: [...], note} for this Hamlib model and application, or None. An application can build on
    another one (based_on): then its checks are added to those. hz: leave out checks that only matter on higher bands."""
    try:
        with open(os.path.join(DATA, application + ".json"), encoding="utf-8") as f:
            data = json.load(f)
        own = next((s for s in data["transceivers"] if s["hamlib_model"] == model), None)
    except (OSError, ValueError, KeyError):
        return None
    base = profile(model, data["based_on"], hz) if data.get("based_on") else None
    if not own:
        return base
    checks = (base or {}).get("checks", []) + [c for c in own["checks"] if hz >= c.get("from_hz", 0)]
    return {**(base or {}), **own, "checks": checks}


def without_cat(goal):
    """The transceivers without CAT that we know and that suit this goal: [{key, name, checks, note}]."""
    try:
        with open(os.path.join(DATA, "nocat.json"), encoding="utf-8") as f:
            return [t for t in json.load(f)["transceivers"] if goal in t["goals"]]
    except (OSError, ValueError, KeyError):
        return []


def to_look_at(rig, goal):
    """Like check(), for a transceiver without CAT: the user has to look at every menu. by_hand tells that."""
    p = next((t for t in without_cat(goal) if t["name"] == rig["name"]), None)
    checked = [{"name": c["name"], "command": "-", "path": "", "value": "", "raw": None, "wanted": c["wanted"],
                "status": "unknown", "verified": True, "why": c["why"]} for c in (p or {}).get("checks", [])]
    return {"known": bool(p), "checked": checked, "error": "", "programs": [], "detail": "", "note": (p or {}).get("note"),
            "by_hand": True}


# ---------------------------------------------------------------------------
# Commands to the transceiver (Hamlib W) and their answers
# ---------------------------------------------------------------------------

def is_icom(check):
    return bool(re.fullmatch(r"([0-9A-F]{2})+", check["command"]))


def _data_bytes(check):
    """How many data bytes the Icom answer has: levels (0-255, as 0000-0255) 2, choices 1."""
    return 1 if check.get("values") else 2


def icom_frame(address, check):
    b = bytes([0xFE, 0xFE, address, 0xE0]) + bytes.fromhex(check["command"]) + b"\xFD"
    return "".join(f"\\0x{x:02X}" for x in b), len(b)


def commands(checks, address, echo):
    """The W commands for Hamlib, in the order of checks. echo: our own command comes back too (CI-V USB echo)."""
    out = []
    for c in checks:
        if is_icom(c):
            frame, n = icom_frame(address, c)
            out.append(f"W {frame} {4 + len(c['command']) // 2 + _data_bytes(c) + 1 + (n if echo else 0)}")
        else:
            out.append(f"W {c['command']}; ;")
    return out


def bytes_from(text):
    """Hamlib writes binary answers as \\0xFE\\0xFE...; gives the bytes."""
    return bytes(int(x, 16) for x in re.findall(r"\\0x([0-9A-Fa-f]{2})", text or ""))


def icom_values(stream, checks):
    """Answers FE FE E0 <address> <command> <data> FD from all received bytes. {command: int}."""
    out = {}
    for m in re.finditer(rb"\xFE\xFE\xE0.(.+?)\xFD", stream, re.S):
        for c in checks:
            cmd = bytes.fromhex(c["command"])
            if m.group(1).startswith(cmd) and len(m.group(1)) > len(cmd):
                try:
                    out[c["command"]] = int(m.group(1)[len(cmd):].hex())          # BCD: 01 28 -> 128
                except ValueError:
                    pass
    return out


def text_values(text, checks):
    """Answers like EX075045; from the text. {command: int}."""
    out = {}
    for c in checks:
        m = re.search(re.escape(c["command"]) + r"\+?(\d+);", text or "")
        if m:
            out[c["command"]] = int(m.group(1))
    return out


def _rigctl(rig, lines):
    try:
        p = system.run(cat.rigctl_cmd(rig, "-", timeout=800), timeout=6 + len(lines) * 2,
                       input="\n".join(lines) + "\n", errors="replace")
    except (OSError, subprocess.SubprocessError) as error:
        return "", str(error)
    if p.returncode != 0 and not p.stdout.strip():
        return "", cat.last_line(p.stderr) or f"rigctl {p.returncode}"
    return p.stdout, ""


def read_values(rig, checks):
    """Reads the commands from the transceiver. Returns ({command: value}, error detail)."""
    unique = list({c["command"]: c for c in checks}.values())
    icom = bool(unique) and is_icom(unique[0])
    if not icom:
        text, error = _rigctl(rig, commands(unique, 0, False))
        return text_values(text, unique), error
    address = cat.ICOM_ADDRESS.get(rig["model"], 0)
    values, error, todo = {}, "", unique
    # First without CI-V echo (the default). With 'CI-V USB Echo Back' on, our own command comes back too and the
    # number of bytes is wrong: then once more with the echo counted, after an ordinary command to empty the buffer.
    for echo in (False, True):
        text, error = _rigctl(rig, (["f"] if echo else []) + commands(todo, address, echo))
        stream = bytes_from(text)
        values.update(icom_values(stream, todo))
        todo = [c for c in todo if c["command"] not in values]
        if not todo or error or bytes([0xFE, 0xFE, address, 0xE0]) not in stream:
            break
    return values, error


# ---------------------------------------------------------------------------
# Judging
# ---------------------------------------------------------------------------

def value_text(check, value):
    """How the transceiver shows this value: the name of the choice, a percentage (Icom level) or a number."""
    if value is None:
        return ""
    values = check.get("values") or {}
    if values:
        return values.get(str(value), str(value))
    return f"{round(value * 100 / 255)}%" if is_icom(check) else str(value)


def wanted_text(check):
    """What it should be, in the words of the transceiver: 'USB' or '20-80%'. '' = any value is fine."""
    if "range" in check:
        return "{}-{}".format(*check["range"]) + ("%" if is_icom(check) else "")
    return value_text(check, check["good"][0]) if check.get("good") else ""


def judge(check, value):
    """'good', 'change' (differs from what is needed), 'info' (any value is fine) or 'unknown' (no answer)."""
    if value is None:
        return "unknown"
    if "range" in check:
        x = round(value * 100 / 255) if is_icom(check) else value
        return "good" if check["range"][0] <= x <= check["range"][1] else "change"
    if check.get("good"):
        return "good" if value in check["good"] else "change"
    return "info"


def check(rig, application="ft8"):
    """Reads and judges the menus of a rig. Returns {known, checked: [...], error, programs, detail}.
    known False: there is no profile for this transceiver yet. error: '', 'port_busy' or 'no_answer'.
    checked: per menu {name, command, path, value, raw, wanted, status, verified, why: {nl, en, de}}.
    note: something to know about this transceiver, {nl, en, de} or None."""
    p = profile(rig["model"], application, rig.get("hz") or 0)
    out = {"known": bool(p), "checked": [], "error": "", "programs": [], "detail": "",
           "note": (p or {}).get("note")}
    if not p:
        return out
    busy = system.port_busy(rig["port"])
    if busy is not None:
        return dict(out, error="port_busy", programs=busy)
    values, out["detail"] = read_values(rig, p["checks"])
    for c in p["checks"]:
        v = values.get(c["command"])
        out["checked"].append({"name": c["name"], "command": c["command"], "path": c.get("path", ""),
                               "value": value_text(c, v), "raw": v, "wanted": wanted_text(c), "status": judge(c, v),
                               "verified": bool(c.get("verified")), "why": c["why"]})
    if not values:
        out["error"] = "no_answer"
    return out
