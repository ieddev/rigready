"""
rr_report.py - what goes to ied.nl (plugin setprofielen), only after a click and after showing what is sent:
- a question or problem to the makers (POST /probleem, which mails it on and keeps nothing);
- a transceiver that worked, for others (POST /melding): without call sign, serial numbers or anything else about the user.
Standard Python only.
"""

import http.client
import json
import os
import platform
import re
import sys
import time
import urllib.error
import urllib.request

import programs
import rig_cat as cat
import rig_profiles as profiles
import rig_system as system
import rig_usb as usb

URL = os.environ.get("RIGREADY_REPORT_URL") or "https://ied.nl/wp-json/setprofielen/v1/probleem"
RESULT_URL = os.environ.get("RIGREADY_RESULT_URL") or "https://ied.nl/wp-json/setprofielen/v1/melding"
AGENT = "RigReady-report (+https://github.com/ieddev/rigready)"
KINDS = {"problem": "Probleem", "question": "Vraag", "rig": "Set ontbreekt of menu heet anders"}   # read by the maker
MAX_TEXT = 4000
EMAIL = re.compile(r"^[^@\s<>\"']{1,64}@[^@\s<>\"']{1,180}\.[A-Za-z]{2,}$")


def check(text, mail):
    """The key of the error text, or ''."""
    if len(text.strip()) < 5:
        return "ask.short"
    if len(text) > MAX_TEXT - 100:                       # room for the line with kind and language
        return "ask.long"
    return "ask.bad_mail" if mail and not EMAIL.match(mail) else ""


def attachment(version, lang, wizard):
    """What RigReady found, as plain text. No names, folders or addresses of the user."""
    lines = ["EXAMPLE with a simulated transceiver (--demo): nothing below was found on a real transceiver", ""] if wizard.backend.demo else []
    lines += [f"RigReady {version} - {time.strftime('%Y-%m-%d %H:%M')}",
             f"System: {platform.system()} {platform.release()} ({platform.machine()}){' in Wine' if system.in_wine() else ''}, language {lang}",
             f"Hamlib: {cat.hamlib_version() or 'missing'}",
             "Transceiver data: {version} {updated}".format(**profiles.about()) if profiles.about()["version"] else "Transceiver data: built-in",
             f"Goal: {wizard.goal or '-'}, program {wizard.program or '-'}, link {wizard.link}, step {wizard.step}" + (f", DEMO {wizard.backend.demo}" if wizard.backend.demo else ""),
             f"Running CAT programs: {', '.join(wizard.programs) or '-'}"]
    if wizard.result:
        lines += ["", "== USB =="]
        for g in wizard.result["groups"]:
            ports = ", ".join(f"{p} [{k}] {cat.usb.usb_id(p)}".strip() for p, k in g["ports"])
            lines.append(f"{g['kind']} {g['name']}: card {g['card'] or '-'}{' (guessed)' if g['guessed'] else ''}; {ports or '-'}")
        skipped = usb.skipped_ports()
        if skipped:
            lines.append("Ports not searched: " + ", ".join(f"{p} ({where or '?'})" for p, where in sorted(skipped.items())))
        lines += ["", "== Search =="] + [f"event: {e}" for e in wizard.result["events"]]
    if wizard.attempts:                                  # also if the search crashed halfway
        lines += [""]
        for a in wizard.attempts:
            lines.append(f"{a['port']} model {a['model']} {a['baud']} baud {a.get('handshake') or ''}: {a['result']} "
                         f"{a['detail']} ({a['seconds']} s)")
    if wizard.rig:
        r = wizard.rig
        lines += ["", "== Rig ==", f"{r['name']} (Hamlib {r['model']}) {r['port']} {r['baud']} baud, handshake "
                  f"{r['handshake'] or 'default'}, card {r['card'] or '-'}{' (guessed)' if r.get('guessed') else ''}, {r['hz']} Hz{f', CI-V {cat.civ(r):02X}' if cat.civ(r) else ''}{', no CAT, PTT by ' + r['ptt'] if cat.no_cat(r) else ''}"]
        if wizard.asks_keying():
            lines.append("Interface transmits by itself when there is sound: " + {None: "not told yet", True: "yes", False: "no or unknown"}[r.get("self_keying")])
        if r.get("via"):
            lines.append(f"Controlled by another program: {r['via']} on {r['port']}")
        if wizard.ptt_port():
            lines.append(f"Transmits by RTS on {wizard.ptt_port()}")
        if r.get("unsure"):
            lines.append("Not told yet which of " + ", ".join(cat.FAMILY.values()))
        enhanced = wizard.backend.enhancements(r)
        if any(enhanced.values()) or sys.platform == "win32":
            lines.append("Audio enhancements in Windows: " + ", ".join(f"{k} {v or 'none found'}" for k, v in enhanced.items()))
    if wizard.menus:
        lines += ["", f"== Menus == {wizard.menus['error']} {wizard.menus['detail']}".rstrip()]
        if wizard.menus.get("mode"):
            lines.append(f"Read in {wizard.menus['mode']}")
        for c in wizard.menus["checked"] + wizard.menus.get("knobs", []):
            lines.append(f"{c['status']:8}{c['name']} ({c['command']}): {c['value'] or '-'} [{c['raw']}]"
                         + (f", wanted {c['wanted']}" if c["wanted"] else ""))
    if wizard.tests:
        lines += ["", "== Tests =="] + [f"{k}: {v}" for k, v in wizard.tests.items()]
    return "\n".join(lines) + "\n"


def full_text(kind, text, extra):
    return f"[{KINDS.get(kind, KINDS['problem'])}]\n\n{text.strip()}\n\n{extra}"


def send(installation, version, lang, kind, text, call="", mail="", extra="", timeout=20):
    """Returns (sent, detail for the log, reason the server gave for refusing it or '')."""
    body = {"installatie": installation, "programma": "RigReady", "versie": version,
            "platform": "windows" if sys.platform == "win32" else "linux", "roepnaam": call.strip().upper(),
            "contact": mail, "omschrijving": f"[{KINDS.get(kind, KINDS['problem'])}, taal {lang}]\n{text.strip()}",
            "bijlage": extra}
    ok, detail, reason = _post(URL, body, timeout)
    return ok, detail, "" if reason == UNSURE else reason


def callsign(text):
    """'pd3pam/p' -> 'PD3PAM', or '' if it is not a call sign. The same rule as on the server (deelnemers.php of setprofielen)."""
    call = re.sub(r"/(P|M|MM|AM|A|QRP)$", "", re.sub(r"\s+", "", text).upper())
    return call if re.fullmatch(r"(?=.*[A-Z])(?=.*[0-9])[A-Z0-9]{3,10}", call) else ""


def result(installation, version, wizard, program, firmware=""):
    """What we share about a transceiver that worked: the body for POST /melding (docs/API.md of setprofielen). The names of
    the fields are Dutch, because they are those of the server."""
    r, nocat = wizard.rig, cat.no_cat(wizard.rig)
    settings = {"cat_model": r["model"], "ptt_methode": r["ptt"] if nocat else "VOX" if wizard.self_keying() else "RTS" if wizard.ptt_port() else "CAT", "modem": "", "geluid": r["card"],
                "cat_mode": "FM" if nocat else (wizard.tests.get("control") or {}).get("mode", "")}
    settings.update({"aansluiting": "digirig" if r["kind"] == "digirig" else "anders"} if nocat else      # the server has no name for an AIOC
                    {"cat_baud": r["baud"], "cat_handshake": "geen" if r.get("handshake") == "none" else ""})
    body = {"installatie": installation, "programma": "RigReady", "versie": version,
            "platform": "windows" if sys.platform == "win32" else "linux", "hamlib": cat.hamlib_version(),
            "toepassing": programs.application(wizard.goal), "doel": program, "usb": usb.chip(r["port"]), "profiel": settings, "uitkomst": "werkt"}
    if nocat:
        body["set_naam"] = r["name"]
    number = re.match(r"ID(\d{4})$", r.get("detail") or "")
    if number:
        body["yaesu_id"] = number.group(1)
    values = {c["command"]: c["raw"] for c in (wizard.menus or {}).get("checked", []) if c["raw"] is not None}
    if values:
        body["menus"] = values
    if firmware.strip():
        body["firmware"] = firmware.strip()[:40]
    return body


def share(body, timeout=45):
    """Returns (sent, detail for the log, reason of the server, UNSURE or ''). The server may take long: until plugin 0.28 of setprofielen it
    first sent two mails. Sharing twice does no harm, it counts once per installation."""
    return _post(RESULT_URL, body, timeout)


UNSURE = "?"               # as the reason: it was sent, but no proper answer came back, so it may well have arrived


def _post(url, body, timeout):
    request = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
        "User-Agent": AGENT, "Accept": "application/json", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as r:
            answer = json.loads(r.read().decode() or "{}")
        return bool(isinstance(answer, dict) and answer.get("ok")), str(answer)[:300], ""
    except urllib.error.HTTPError as error:
        data = error.read()[:2000]
        try:
            answer = json.loads(data.decode())
            reason = str(answer.get("fout") or answer.get("message") or "")
        except (ValueError, AttributeError):
            reason = ""
        return False, f"HTTP {error.code}: {data[:300]!r}", f"{reason[:200]} (HTTP {error.code})".strip()
    except urllib.error.URLError as error:                 # no connection, so nothing was sent
        return False, str(error), ""
    except (OSError, ValueError, http.client.HTTPException) as error:
        return False, f"{type(error).__name__}: {error}", UNSURE
