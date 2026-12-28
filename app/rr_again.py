"""
rr_again.py - ask once to test and share again, after a new version that reads more menus of a transceiver that was shared
before. What was shared is remembered on this computer only (settings.json, "shared"); nothing here sends anything.
And ask once to share what worked last time but was not shared (settings.json, "unshared": {entry, body}).

An entry: {version, model, id, name, goal, program, known}. id: the answer to ID; (Yaesu). known: the menu commands RigReady
knew when it was shared, [] if they were not read. An entry with only a version comes from the log of RigReady before 0.19.
"""

import re

import programs
import rig_cat as cat
import rig_menus
from rr_update import number

LAST_WITHOUT = "0.18"          # the last version that did not remember what was shared; it already read these menus


def from_log(path):
    """The last time a result was shared according to rigready.log (only Windows has one): [{version}] or []."""
    version = shared = ""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                started = re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d RigReady (\d\S*) http", line)
                if started:
                    version = started.group(1)
                elif line.startswith("result shared: True"):
                    shared = version
    except OSError:
        pass
    return [{"version": shared}] if shared else []


def commands(entry):
    """The menus that this version can read of this transceiver, also those that only matter on higher bands."""
    model = cat.YAESU_ID[entry["id"]][0] if entry.get("id") in cat.YAESU_ID else entry.get("model")
    if entry.get("id") and entry["id"] not in cat.YAESU_ID:
        return []                                          # still not known which one it is
    profile = rig_menus.profile(model, programs.application(entry["goal"]), float("inf")) or {}
    return [c["command"] for c in profile.get("checks", []) if c.get("command")]


def describe(wizard, version):
    """The entry for the transceiver that the wizard has now."""
    rig = wizard.rig
    found = re.match(r"ID(\d{4})$", rig.get("detail") or "")
    entry = {"version": version, "model": rig["model"], "id": found.group(1) if found else "", "name": rig["name"],
             "goal": wizard.goal, "program": wizard.program, "known": []}
    if any(c["raw"] is not None for c in (wizard.menus or {}).get("checked", [])):
        entry["known"] = commands(entry)
    return entry


def same(x, entry):
    """The same transceiver for the same goal? An entry from the log does not tell."""
    return bool(x.get("goal")) and (x["model"], x["id"], x["name"], programs.application(x["goal"])) == (
        entry["model"], entry["id"], entry["name"], programs.application(entry["goal"]))


def add(shared, entry):
    """The new list after sharing; the same transceiver for the same goal is replaced."""
    return [x for x in shared if x.get("goal") and not same(x, entry)] + [entry]


def remember(shared, wizard, version):
    """The new list after sharing what the wizard has now."""
    return add(shared, describe(wizard, version))


def unshared(before, shared, wizard, version, body):
    """What to keep after the user told how the transmit test went. body: what sharing would send, or None if there is
    nothing to share. Not if this transceiver was shared before; a failure takes back only its own earlier success."""
    entry = describe(wizard, version)
    if body and not any(same(x, entry) for x in shared):
        return {"entry": entry, "body": body}
    return None if before and same(before["entry"], entry) else before


def kept(value):
    """The unshared result from settings.json, or None if there is none or it cannot be used."""
    ok = isinstance(value, dict) and isinstance(value.get("body"), dict) and isinstance(value.get("entry"), dict)
    return value if ok and {"version", "model", "id", "name", "goal", "program", "known"} <= set(value["entry"]) else None


def to_ask(shared, version):
    """The entries for which testing again tells something new."""
    def new(x):
        if number(x["version"]) >= number(version):
            return False
        return bool(set(commands(x)) - set(x["known"])) if x.get("goal") else number(x["version"]) < number(LAST_WITHOUT)
    return [x for x in shared if new(x)]


def answered(shared, version):
    """The new list after the user answered: not again, until a later version reads still more."""
    return [{**x, "version": version, "known": commands(x)} if x in to_ask(shared, version) else x for x in shared if x.get("goal")]
