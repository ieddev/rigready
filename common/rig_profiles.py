"""
rig_profiles.py - what is known about transceivers on ied.nl (plugin setprofielen, GET /toepassingen): their menus per
application and the settings that worked for others. So a new transceiver or a corrected menu needs no new version.

The files in data/ are the fallback: without internet, or for what the server does not have, they count. What the server
has for an application and a transceiver replaces the built-in entry as a whole. The last answer is kept in a file.

Whatever the server says, nothing here can make us write to a transceiver: a check with a command that is not a plain
question for that very model is thrown away (see reads_only). No texts for the user. Standard Python only.
"""

import json
import os
import re
import urllib.error
import urllib.request

import rig_cat as cat

URL = os.environ.get("RIGREADY_PROFILES_URL") or "https://ied.nl/wp-json/setprofielen/v1/toepassingen"
MAX_SIZE = 3_000_000
# Yaesu: how many digits the number of a menu has. One digit more and it would set the menu instead of asking.
MENU_DIGITS = {1035: 3, 1037: 3, 1034: 3, 1032: 3, 1029: 3, 1028: 3, 1027: 3, 1036: 4,
               1049: 6, 1042: 6, 1040: 6, 1044: 6, 1051: 6}
DEFAULT_SPEEDS = {"Icom": [115200, 19200, 9600]}
SPEEDS = (1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200)

_now = {"version": 0, "updated": "", "transceivers": [], "extra": set()}


def about():
    """{version, updated} of the data from the server that is in use; version 0 = only the built-in data."""
    return {"version": _now["version"], "updated": _now["updated"]}


def reads_only(command, model):
    """Is this command only a question for this model? Yaesu EX070 (as many digits as its menu numbers have), Icom 1A05...."""
    m = re.fullmatch(r"EX(\d+)", command)
    if m:
        return len(m.group(1)) == MENU_DIGITS.get(model)
    return bool(re.fullmatch(r"1A05\d{4}", command)) and model in cat.ICOM_ADDRESS


def _texts(x):
    """{nl, en, de} with only texts in it."""
    return {k: v for k, v in x.items() if isinstance(v, str)} if isinstance(x, dict) else {}


def _check(c, model):
    """A check as in data/ (docs/MENUS.md), or None if it is unusable."""
    if not isinstance(c, dict) or not str(c.get("name") or "").strip():
        return None
    out = {"name": str(c["name"]), "path": str(c.get("path") or ""), "why": _texts(c.get("why")), "verified": c.get("verified") is True}
    if c.get("firmware"):
        out["firmware"] = str(c["firmware"])[:20]
    if isinstance(c.get("from_hz"), int):
        out["from_hz"] = c["from_hz"]
    if not c.get("command"):
        return dict(out, wanted=str(c["wanted"])) if c.get("wanted") else None
    out["command"] = str(c["command"])
    if not reads_only(out["command"], model):
        return None
    if isinstance(c.get("values"), dict) and c["values"]:
        out["values"] = {str(k): str(v) for k, v in c["values"].items()}
    if isinstance(c.get("good"), list) and c["good"]:
        out["good"] = [int(x) for x in c["good"]]
    if isinstance(c.get("range"), list) and len(c["range"]) == 2:
        out["range"] = [int(x) for x in c["range"]]
    return out


def _worked(x):
    """Settings that worked for someone: only what the search can use."""
    ok = isinstance(x, dict) and x.get("baud") in SPEEDS and (x.get("approved") or (x.get("works") or 0) > (x.get("failed") or 0))
    return {"platform": str(x.get("platform") or "alle"), "baud": x["baud"], "handshake": "none" if x.get("handshake") == "none" else "",
            "approved": bool(x.get("approved")), "works": int(x.get("works") or 0)} if ok else None


def _transceiver(t):
    model = int(t.get("hamlib_model") or 0)
    brand, name = str(t.get("brand") or "").strip(), str(t.get("model") or "").strip()
    if not name or model < 0:
        return None
    return {"model": model, "name": f"{brand} {name}".strip(), "brand": brand, "short": name,
           "yaesu_id": [x for x in t.get("yaesu_id") or [] if re.fullmatch(r"\d{4}", str(x))],
           "civ": int(t["civ_address"], 16) if re.fullmatch(r"[0-9A-Fa-f]{2}", str(t.get("civ_address") or "")) else 0,
           "usb": [(str(u.get("vid_pid") or "").lower(), str(u.get("name") or "")) for u in t.get("usb") or [] if isinstance(u, dict)],
           "worked": [w for w in map(_worked, t.get("worked") or []) if w], "applications": {}}


def _join(t, raw):
    """The checks, after the CI-V address is known (reads_only needs it)."""
    for application, x in (raw.get("applications") or {}).items() if isinstance(raw.get("applications"), dict) else ():
        checks = [c for c in (_check(c, t["model"]) for c in x.get("checks") or []) if c]
        if checks:
            t["applications"][str(application)] = {"checks": checks, **({"note": _texts(x["note"])} if _texts(x.get("note")) else {})}
    return t


def _teach(t):
    """A transceiver that rig_cat does not know yet: add it to its tables. Returns whether it was new."""
    m = t["model"]
    if t["civ"]:
        cat.ICOM_ADDRESS[m] = t["civ"]
    for number in t["yaesu_id"]:
        cat.YAESU_ID.setdefault(number, (m, t["name"]))
    if m in cat.MODEL_NAME or (t["brand"] == "Icom" and not t["civ"]):       # without its address we cannot ask an Icom anything
        return False
    cat.MODEL_NAME[m] = t["name"]
    worked = [w["baud"] for w in t["worked"]]
    cat.SPEEDS[m] = list(dict.fromkeys(worked + DEFAULT_SPEEDS.get(t["brand"], [38400, 9600, 4800, 19200])))
    if t["yaesu_id"]:                                      # answers to ID; so the search for a Yaesu finds it
        cat.YAESU_NEWCAT.add(m)
        cat.SPEEDS[m] = []
    cat.BY_NAME.append((m, t["brand"], t["short"], cat.SPEEDS[m]))
    return True


def use(data):
    """Start using an answer of the server. False (and nothing changes) if it is not what we expect."""
    try:
        if data.get("format") != 1 or not data["transceivers"]:
            return False
        pairs = [(t, raw) for raw in data["transceivers"] for t in [_transceiver(raw)] if t]
        new = {"version": int(data.get("version") or 0), "updated": str(data.get("updated") or "")[:20], "transceivers": [],
               "extra": set(_now["extra"])}
        for t, raw in pairs:
            if t["model"] and _teach(t):
                new["extra"].add(t["model"])
            new["transceivers"].append(_join(t, raw))
    except (AttributeError, KeyError, TypeError, ValueError):
        return False
    _now.update(new)
    return True


def forget():
    """Only the built-in data again (for the tests)."""
    _now.update(version=0, updated="", transceivers=[])


# ---------------------------------------------------------------------------
# Asking
# ---------------------------------------------------------------------------

def entry(application, model):
    """{checks, note} of the server for a transceiver with CAT, or None."""
    return next((t["applications"][application] for t in _now["transceivers"]
                 if t["model"] == model and model and application in t["applications"]), None)


def without_cat(application):
    """[{name, checks, note}]: the transceivers without CAT of which the server has menus for this application."""
    return [{"name": t["name"], **t["applications"][application]} for t in _now["transceivers"]
            if not t["model"] and application in t["applications"]]


def preferred(usb_id, platform):
    """[(model, baud, handshake)] that worked for others with this USB chip, the best first. For rig_cat.search()."""
    chip, low = usb_id[:9].lower(), re.sub(r"[^a-z0-9]", "", usb_id.lower())
    found = []
    for t in _now["transceivers"]:
        if t["model"] and any(v == chip and re.sub(r"[^a-z0-9]", "", n.lower()) in low for v, n in t["usb"]):
            model = cat.YAESU_SEARCH if t["model"] in cat.YAESU_NEWCAT else t["model"]
            found += [(not w["approved"], -w["works"], (model, w["baud"], w["handshake"])) for w in t["worked"]
                      if w["platform"] in ("alle", platform)]
    return list(dict.fromkeys(x for *_, x in sorted(found, key=lambda x: x[:2])))


# ---------------------------------------------------------------------------
# Fetching
# ---------------------------------------------------------------------------

def load(path):
    """Use the answer that was kept last time. Returns its ETag, or '' if there is none."""
    try:
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
        return str(kept.get("etag") or "") if use(kept["data"]) else ""
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return ""


def fetch(path, headers, timeout=10):
    """Ask the server, use the answer and keep it in path. Returns 'new', 'same' or what went wrong (for the log)."""
    etag = load(path)
    try:
        ask = {**headers, "Accept": "application/json", **({"If-None-Match": etag} if etag else {})}
        with urllib.request.urlopen(urllib.request.Request(URL, headers=ask), timeout=timeout) as r:
            body, etag = r.read(MAX_SIZE + 1), r.headers.get("ETag") or ""
        if len(body) > MAX_SIZE:
            return "too big"
        data = json.loads(body.decode("utf-8"))
        if not use(data):
            return "not understood"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".new", "w", encoding="utf-8") as f:
            json.dump({"etag": etag, "data": data}, f, ensure_ascii=False)
        os.replace(path + ".new", path)
        return "new"
    except urllib.error.HTTPError as error:
        return "same" if error.code == 304 else f"HTTP {error.code}"
    except (OSError, ValueError) as error:
        return str(error) or type(error).__name__
