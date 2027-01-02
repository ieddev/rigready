"""
rig_via.py - a transceiver that another program already controls and shares: flrig, or a program that answers like rigctld of
Hamlib, such as CAT4OM. That program keeps the port of the transceiver and stays open; we ask it over the network of the computer.

  find()     which transceiver, on which frequency. Only asks.

rig_cat.py does the rest: a rig with 'via' goes to that program instead of to a port. Nothing here changes the transceiver. Names
of the methods come from the source code of flrig 2.1.00. Standard Python only.
"""

import re
import xmlrpc.client

import rig_cat as cat
import rig_usb as usb

HOST = "127.0.0.1"
# The port that the program listens on unless the user changed it. CAT4OM has one per group, and its manual names no standard.
PORTS = {"flrig": 12345, "cat4om": 4532}
# How flrig calls a transceiver, where that differs from ours by more than spaces, dashes and capitals
FLRIG_NAMES = {"FT818ND": 1041, "FT857D": 1022, "FT2000": 1029, "IC910H": 3044, "XIEGUG90": cat.G90}
BRANDS = (("IC", "Icom"), ("FT", "Yaesu"), ("TS", "Kenwood"), ("TM", "Kenwood"))


class _Transport(xmlrpc.client.Transport):
    def make_connection(self, host):
        connection = super().make_connection(host)
        connection.timeout = 4
        return connection


def flrig(port, method):
    """The answer of flrig to a question, such as rig.get_xcvr. Raises OSError, xmlrpc.client.Error or another error in http."""
    if not method.startswith(("rig.get_", "main.get_")):
        raise ValueError("only questions")
    with xmlrpc.client.ServerProxy(f"http://{HOST}:{port}", transport=_Transport()) as server:
        return getattr(server, method)()


def _plain(name):
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def models():
    """{name: Hamlib model} of everything we know, with the transceivers that only their answer to ID; tells apart."""
    return {**{name: model for model, name in cat.MODEL_NAME.items()}, **{name: model for model, name in cat.YAESU_ID.values()}}


def known(name):
    """(Hamlib model, our name) for what flrig calls it; model 0 if we do not know it."""
    wanted = _plain(name)
    for ours, model in models().items():
        if _plain(ours.split(" ", 1)[1]) == wanted:
            return model, ours
    if wanted in FLRIG_NAMES:
        return FLRIG_NAMES[wanted], cat.MODEL_NAME.get(FLRIG_NAMES[wanted], name)
    brand = next((brand for start, brand in BRANDS if wanted.startswith(start)), "")
    return 0, f"{brand} {name}".strip()


def cards(groups):
    """All sound cards: which port the other program uses, and so which card belongs to it, is not known."""
    return list(dict.fromkeys(g["card"] for g in groups if g["card"]))


def likely_card(groups, name):
    """The card that the user or the search for USB devices gave the name of this transceiver, or else the first one."""
    wanted = re.sub(r"(?<=FT8[1-9]\d)N?D$", "", _plain(name.split(" ", 1)[-1]))        # an FT-897D that the user calls FT-897
    for g in groups:
        if g["card"] and wanted and any(wanted in _plain(x) for x in (g["name"], *usb.own_names(g["card"]))):
            return g["card"]
    return next(iter(cards(groups)), "")


def find(via, port, attempts=None, progress=None):
    """Like rig_cat.find(): {rigs, groups, events, virtual}. Event via_closed: nothing answers there. via_no_rig: the program is
    there, but has no connection with a transceiver."""
    groups = usb.inventory() + usb.builtin_groups()
    result = {"rigs": [], "groups": groups, "events": [], "virtual": []}
    rig = {"model": 0, "name": "", "port": f"{HOST}:{port}", "baud": 0, "handshake": "", "hz": 0, "via": via, "kind": "network", "guessed": True}
    if progress:
        progress(rig["port"], "", 0)
    if via == "flrig":
        try:
            name = str(flrig(port, "rig.get_xcvr")).strip()
        except Exception as error:                         # refused, or something else that listens there
            result["events"].append({"code": "via_closed", "port": rig["port"], "detail": str(error)[:200]})
            return result
        if name.upper() in ("", "NONE"):
            result["events"].append({"code": "via_no_rig", "port": rig["port"]})
            return result
        rig["model"], rig["name"] = known(name)
    status = cat.status(rig)
    if attempts is not None:
        attempts.append({"port": rig["port"], "model": rig["model"], "baud": 0, "hz": status.get("hz", 0), "name": rig["name"],
                         "result": "found" if status.get("hz") else "error", "detail": status.get("detail", via), "seconds": 0})
    if not status.get("hz"):
        refused = "refused" in status.get("detail", "").lower() or via != "flrig" and status.get("error")
        result["events"].append({"code": "via_closed" if refused else "via_no_rig", "port": rig["port"]})
        return result
    rig.update(hz=status["hz"], card=likely_card(groups, rig["name"]), unsure=not rig["name"])
    result["rigs"].append(rig)
    return result


def is_pkt(rig):
    """An FT-817, 818, 857 or 897 on PKT, which is FM: Hamlib takes the word PKT of flrig for data on the upper sideband."""
    try:
        return rig["model"] in cat.FAMILY and flrig(rig["port"].rsplit(":", 1)[1], "rig.get_mode") == "PKT"
    except Exception:
        return False
