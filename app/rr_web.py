"""
rr_web.py - the screens of RigReady: a small web server on this computer only, shown in its own window (rigready.py) or
in the browser. One screen per step; all texts come from lang/.

Safety: it listens on 127.0.0.1 only, refuses requests for another host name, and accepts an action (such as the
transmit test) only with the secret token that is in its own pages. So no website can operate the transceiver.
"""

import html
import http.server
import json
import os
import re
import secrets
import sys
import threading
import time
import urllib.parse
import uuid

import companions
import programs
import rig_cat as cat
import rig_hrd
import rig_https
import rig_menus
import rig_profiles
import rig_system as system
import rig_usb as usb
import rig_via
import rr_again
import rr_backend
import rr_report as report
import rr_text
import rr_update
from rr_wizard import STEPS

STATIC = os.path.join(rr_text.BASE, "app", "static")
GITHUB = "https://github.com/ieddev/rigready"
DONATE = "https://www.paypal.biz/ieddev"        # PayPal page for a voluntary contribution; empty = nothing in About
HRDPTT = "https://github.com/ja7ude/HRDPTT_vs2026"      # 0.60: the first that works with HRD 6.10
# These have no choice for RTS with CAT, so on a DigiRig they may keep the transceiver transmitting
RTS_UNKNOWN = ("qsstv", "koggechat", "ax25chat")
WITHOUT_CAT = ("wsjtx", "ws", "wsjtz", "jtdx", "js8call", "mshv")      # can do without control if the interface keys by itself
OMNIRIG = "https://dxatlas.com/omnirig/"
FILES = {"rigready.css": "text/css", "rigready.js": "text/javascript", "rigready.svg": "image/svg+xml"}
e = html.escape

CHECK = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4.5 10.5l3.6 3.6 7.4-8"/></svg>'


def data_folder():
    if os.environ.get("RIGREADY_FOLDER"):
        return os.environ["RIGREADY_FOLDER"]
    if sys.platform == "win32":
        return os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "RigReady")
    return os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "rigready")


class App:
    """The wizard plus everything around it: language, version, the message to the makers."""

    def __init__(self, wizard, version="test"):
        self.wizard, self.version = wizard, version
        self.token = secrets.token_urlsafe(24)
        self.window = False                                # shown by pywebview, whose bridge needs eval in the page
        self.wine = system.in_wine()
        self.update = rr_update.Update(version)
        self.checked = ""                                  # answer to Check for updates: a text key
        self.settings_file = os.path.join(data_folder(), "settings.json")
        try:
            with open(self.settings_file, encoding="utf-8") as f:
                self.settings = dict(json.load(f))
        except (OSError, ValueError, TypeError):
            self.settings = {}
        if not self.settings.get("installation"):          # a random number, so the makers can count without knowing anyone
            self.save(installation=str(uuid.uuid4()))
        if not isinstance(self.settings.get("shared"), list):
            self.save(shared=rr_again.from_log(os.path.join(data_folder(), "rigready.log")))
        self.t = rr_text.Text(self.settings.get("lang") or rr_text.system_language())
        self.message = {"kind": "problem", "text": "", "call": "", "mail": self.settings.get("mail", ""), "include": True}
        self.reason = ""                                   # why the server refused the message
        self.sent = None                                   # None, True or the key of an error text
        self.share_error = None                            # None = sharing did not fail; otherwise what the server said
        self.unshared = rr_again.kept(self.settings.get("unshared"))      # worked last time, but was not shared
        self.unshared_error = None                         # the same as share_error, for that one
        self.thanks = ""                                   # it was shared after all: the text to thank with
        self.call = ""                                     # typed for the list of participants; kept until sharing worked
        self.call_wrong = False
        self.joined = {}                                   # the call sign that went along with the last result, for the thanks
        self.last_seen = time.time()

    def start_background(self):
        """Look for a new version and for transceiver data. Not for the example, but it is when the user leaves that."""
        self.update.start()
        self.fetch_profiles()

    def fetch_profiles(self):
        """Get what ied.nl knows about transceivers, in the background: now and then once a day."""
        path = os.path.join(data_folder(), "profiles.json")
        rig_profiles.load(path)
        headers = {"User-Agent": report.AGENT, "X-Setprofielen-Programma": f"RigReady/{self.version}",
                   "X-Setprofielen-Platform": "windows" if sys.platform == "win32" else "linux",
                   "X-Setprofielen-Installatie": self.settings["installation"]}

        def work():
            while True:
                print(f"transceiver data: {rig_profiles.fetch(path, headers)}, version {rig_profiles.about()['version']}", flush=True)
                time.sleep(rr_update.DAY)
        threading.Thread(target=work, daemon=True).start()

    def save(self, **values):
        self.settings.update(values)
        try:
            os.makedirs(os.path.dirname(self.settings_file), exist_ok=True)
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(self.settings, f)
        except OSError as error:
            print(f"settings: {error}", flush=True)

    # -------------------------------------------------------------- building blocks

    def form(self, action, inner, cls="", form_id="", **hidden):
        fields = "".join(f'<input type="hidden" name="{k}" value="{e(str(v))}">' for k, v in hidden.items())
        return (f'<form method="post" action="/do" class="{cls}"{f' id="{form_id}"' if form_id else ""}><input type="hidden" name="token" value="{self.token}">'
                f'<input type="hidden" name="action" value="{action}">{fields}{inner}</form>')

    def button(self, action, text, cls="primary", **hidden):
        return self.form(action, f'<button class="{cls}">{text}</button>', "inline", **hidden)

    def foot(self, back="", *right):
        left = self.button("go", self.t("back"), "quiet", step=back) if back else "<span></span>"
        return f'<div class="foot">{left}<div class="right">{"".join(right)}</div></div>'

    def next(self, step, text=""):
        return self.button("go", text or self.t("next"), step=step)

    @staticmethod
    def note(kind, text, role=""):
        return f'<div class="note {kind}"{f" role={role}" if role else ""}>{text}</div>'

    @staticmethod
    def option(title, sub, state="", tag="", tag_cls=""):
        """A tile: state 'on' (chosen) or 'off' (comes later)."""
        return (f'<div class="tile {state}"{" aria-current=true" if state == "on" else ""}><b>{title}</b><small>{sub}</small>'
                + (f'<span class="tag {tag_cls}">{tag}</span>' if tag else "") + "</div>")

    def update_note(self, popup=False):
        """'' or the bar with the new version; popup: also ask it in a dialog (once, until the user clicks Later)."""
        t, new = self.t, self.update.new
        if not new or self.wizard.busy():
            return ""
        yes = self.button("update", t("update.do"))
        news = f'<a href="{GITHUB}/releases/tag/v{e(new["version"])}" data-extern target="_blank" rel="noopener">{t("update.news")}</a>'
        bar = f'<div class="update" data-update>{t("update.new", version=new["version"])} {news} {yes}</div>'
        if not popup or self.update.later == new["version"]:
            return bar
        how = t("update.how_deb" if self.update.ending == ".deb" else "update.how_exe")
        return bar + (f'<dialog aria-labelledby="update"><h2 id="update">{t("update.new", version=new["version"])}</h2><p>{how}</p><p>{news}</p>'
                      f'<div class="right">{self.button("later", t("update.later"), "second")}{yes}</div></dialog>')

    def to_ask_again(self):
        """What was shared before and is worth testing again with this version. Not for the example."""
        return [] if self.wizard.backend.demo or self.wizard.busy() else rr_again.to_ask(self.settings["shared"], self.version)

    def update_first(self):
        """One question at a time: first the one about the newest version."""
        return bool(self.update.new and self.update.later != self.update.new["version"])

    def unshared_note(self):
        """'' or the question to share what worked last time. Only in the first start after it: once shown, it is forgotten."""
        t, w = self.t, self.wizard
        if not self.unshared or w.backend.demo or w.busy() or self.update_first():
            return ""
        if self.settings.get("unshared") and self.unshared_error is None:      # after a failure it may come back once more
            self.save(unshared=None)
        name = self.unshared["entry"]["name"]
        no = self.button("unshared", t("share.no"), "second", answer="no")
        yes = self.form("unshared", f'<button class="primary big">{t("share.do", name=name)}</button>', "inline", "late", answer="yes")
        return (f'<dialog class="share" aria-labelledby="unshared"><h2 id="unshared">{t("share.late", name=name)}</h2><p>{t("share.late_text")}</p>'
                f'{self.what_is_shared(self.unshared["body"], self.unshared["entry"]["program"])}{self.call_field("late")}{self.share_failed(self.unshared_error)}<div class="right">{no}{yes}</div></dialog>')

    def do_unshared(self, yes, call=""):
        """Send what worked last time, or forget it. If sending fails the question stays, also for the next start."""
        kept, self.unshared_error = self.unshared, None
        if yes:
            along = self.with_call(call)
            if along is None:
                return
            ok, detail, reason = report.share({**kept["body"], **along})
            print(f"result shared: {ok} {detail}", flush=True)
            if not ok:
                self.unshared_error = reason
                self.save(unshared=kept)
                return
            self.thanks = self.thank(along)
            self.save(shared=rr_again.add(self.settings["shared"], kept["entry"]))
        self.unshared, self.call, self.call_wrong = None, "", False
        self.save(unshared=None)

    def again_note(self):
        """'' or the question to test and share again. It stays until the user answers, and then does not come back."""
        t, ask = self.t, self.to_ask_again()
        if not ask or self.update_first():
            return ""
        names = ", ".join(dict.fromkeys(x["name"] for x in ask if x.get("name")))
        text = t("again.text", name=names) if names else t("again.text_before")
        return (f'<dialog aria-labelledby="again"><h2 id="again">{t("again.title")}</h2><p>{text}</p><p>{t("again.how")}</p>'
                f'<div class="right">{self.button("again", t("again.no"), "second", answer="no")}'
                f'{self.button("again", t("again.yes"), answer="yes")}</div></dialog>')

    def do_again(self, yes):
        w, ask = self.wizard, self.to_ask_again()
        self.save(shared=rr_again.answered(self.settings["shared"], self.version))
        if yes and len(ask) == 1 and ask[0].get("goal") in programs.GOALS:
            w.choose_goal(ask[0]["goal"])
            if ask[0].get("program") in self.choices():
                w.choose_program(ask[0]["program"])

    def update_error(self):
        t, error = self.t, self.update.error
        if not error:
            return ""
        detail = f'<br><code>{e(error.detail)}</code>' if error.detail else ""
        return self.note("info" if error.code == "cancelled" else "bad", t("update." + error.code) + detail, "alert")

    def page(self, body, title="", step=""):
        t, w = self.t, self.wizard
        busy = w.busy()
        items = []
        for i, s in enumerate(STEPS):
            here = s == step
            done = not here and w.may(s)
            mark = CHECK if done and i < STEPS.index(w.step) else str(i + 1)
            label = f'<i>{mark}</i><span>{t("step." + s)}</span>'
            state = "now" if here else "done" if done and i < STEPS.index(w.step) else ""
            if done and not busy:
                label = self.button("go", label, "step", step=s)
            else:
                label = f'<div class="step">{label}</div>'
            items.append(f'<li class="{state}"{" aria-current=step" if here else ""}>{label}</li>')
        langs = "".join(self.button("lang", x.upper(), "lang" + (" on" if x == t.lang else ""), lang=x)
                        for x in rr_text.LANGUAGES)
        demo = ""
        if w.backend.demo:
            leave = "" if busy else self.button("real", t("demo.leave"))
            demo = f'<div class="demo example"><span>{t("demo")}</span>{leave}</div>'
        if self.wine:
            demo += (f'<div class="demo" role="alert">{t("wine")} <a href="{GITHUB}/releases" data-extern target="_blank" rel="noopener">'
                     f'{t("wine.get")}</a></div>')
        return f"""<!doctype html><html lang="{t.lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title or "RigReady"}</title>
<link rel="icon" href="/rigready.svg"><link rel="stylesheet" href="/rigready.css"></head>
<body{' data-busy="1"' if busy else ""}>
<header><a class="brand" href="/"><img src="/rigready.svg" alt="">RigReady</a><div class="tools">
<a href="/ask">{t("nav.ask")}</a><a href="/about">{t("nav.about")}</a><div class="langs">{langs}</div></div></header>
{demo}{self.update_note(popup=step not in ("", "test"))}<nav aria-label="RigReady"><ol>{"".join(items)}</ol></nav><main{" class=goal" if step == "goal" else ""}>{body}</main>{(self.unshared_note() or self.again_note()) if step == "goal" else ""}
<script src="/rigready.js"></script></body></html>"""

    # -------------------------------------------------------------- the steps

    def step_page(self):
        step, crash = self.wizard.step, ""
        if self.wizard.tests.get("crash") and not self.wizard.busy():
            crash = self.note("bad", f'{self.t("crash")} {self.link_ask(self.t("crash.send"), "problem")}', "alert")
        if self.wizard.job["name"] == "update":
            return self.page(self.working(self.t("update.busy")))
        return self.page(self.update_error() + crash + getattr(self, "page_" + step)(), self.t("step." + step) + " · RigReady", step)

    @property
    def program(self):
        """Name of the chosen program, as it calls itself."""
        return programs.PROGRAMS[self.wizard.program]["name"]

    @property
    def goal(self):
        """The chosen goal, as the texts call it."""
        return programs.GOALS[self.wizard.goal]

    def page_goal(self):
        t, w = self.t, self.wizard
        later = t("later")
        chosen = "".join(self.button("goal", f'<b>{"FT8 / FT4" if goal == "FT8" else name}</b><small>{t("goal." + goal.lower())}</small>',
                                     "tile" + (" on" if w.goal == goal else ""), goal=goal) for goal, name in programs.GOALS.items())
        goals = (chosen + self.option("CW", t("goal.cw"), "off", later) + self.option("Phone", t("goal.phone"), "off", later))
        thanks = self.note("good", self.thanks, "status") if self.thanks else ""
        body = f'{thanks}<h1>{t("goal.title")}</h1><p class="sub">{t("goal.sub")}</p><div class="tiles four">{goals}</div>'
        if w.goal:
            here = set(programs.PROGRAMS) if w.backend.demo else programs.installed(w.backend.programs())
            tiles = "".join(self.program_tile(key, p, key in here) for key, p in self.choices().items())
            body += (f'<h2>{t("goal.program")}</h2><p class="sub">{t("goal.program_sub")}</p><div class="tiles three">{tiles}</div>')
            body += self.flatpak_note()
            if w.program and w.program not in here:
                body += self.note("info", f'{t("goal.download", program=self.program)} <a href="{programs.PROGRAMS[w.program]["download"]}" '
                                  f'data-extern target="_blank" rel="noopener">{t("goal.download_link", program=self.program)}</a>')
            if self.in_wine():
                body += self.note("info", t("goal.wine", program=self.program))
        return body + self.foot("", self.next("link") if w.program else f'<button class="primary" disabled>{t("next")}</button>')

    def program_tile(self, key, program, here):
        """A program to choose. Not on this computer: with a button to its download page, which does not choose it."""
        t, on = self.t, " on" if key == self.wizard.program else ""
        text = f'<b>{program["name"]}</b><small>{t("goal." + key)}</small>'
        if here:
            return self.button("program", f'{text}<span class="tag good">{t("goal.installed")}</span>', "tile" + on, program=key)
        return (f'<div class="tile offer{on}">{self.button("program", text, "pick", program=key)}'
                f'<div class="get"><span class="tag">{t("goal.not_installed")}</span>'
                f'<a class="download" href="{program["download"]}" aria-label="{t("goal.download_link", program=program["name"])}" '
                f'data-extern target="_blank" rel="noopener">{t("goal.get")}</a></div></div>')

    def flatpak_note(self):
        """Is the chosen program here as a Flatpak? Then its list lacks the sound card of the transceiver."""
        w = self.wizard
        names = programs.flatpak(w.program) if w.program and not w.backend.demo else []
        return self.note("warn", self.t("goal.flatpak", program=self.program, name=" ".join(names))) if names else ""

    def page_link(self):
        t, w = self.t, self.wizard
        later = t("later")

        def choice(link, title, sub, tag=""):
            return self.button("link", f"<b>{title}</b><small>{sub}</small>{tag}", "tile" + (" on" if w.link == link else ""), link=link)

        possible, via = programs.links(w.program), ""
        for link, name in programs.VIA.items() if set(programs.VIA) & set(possible) else ():
            via += choice(link, t("link.via", via=programs.VIA_NAMES[name]), t("link.via_sub_" + name, program=self.program),
                          f'<span class="tag good">{t("link.open_now")}</span>' if programs.VIA_NAMES[name] in w.programs else "")
        name, sub = "Ham Radio Deluxe", t("link.hrd_sub", program=self.program)
        tiles = (choice("direct", t("link.direct", program=self.program), self.own("link.direct_sub"),
                        f'<span class="tag good">{t("link.advice")}</span>')
                 + (choice("flrig", "flrig", t("link.flrig_sub", program=self.program)) if "flrig" in programs.links(w.program) else
                    choice("hrd", name, sub) if self.link_possible("hrd") else
                    self.option(name, sub, "off", t("link.hrd_not" if self.on_windows() else "link.hrd_windows", program=self.program)))
                 + via + self.option(t("link.other"), t("link.other_sub_via") if via else self.own("link.other_sub"), "off", later))
        now = programs.VIA_NAMES.get(w.via()[0], "")
        # With CAT4OM it may be any program that answers like rigctld, and programs that go through it may stay open too
        close = [p for p in w.programs if p != companions.GRIDTRACKER] if not now else []
        note = self.note("warn", t("link.running", programs=t.names(close))) if close else ""
        if companions.GRIDTRACKER in w.programs:             # may stay open, it usually leaves the port alone
            note += self.note("info", t("link.gridtracker"))
        if now:
            port = (f'<label class="field"><span>{t("link.via_port", via=now)}</span><input name="port" form="next" type="number" min="1" max="65535" required '
                    f'value="{w.via()[1]}"></label>')      # goes along with the button to the next step
            note += self.note("info", t("link.via_how", via=now, program=self.program)) + f"<details{' open' if w.via()[0] == 'cat4om' else ''}><summary>{t('link.via_other_port')}</summary>{port}</details>"
        note = note or self.note("good", t("link.free"))
        if w.link == "hrd":
            note = self.note("info", t("link.hrd_how")) + note
        if w.link == "flrig":
            note = self.note("info", f'{t("link.flrig_how", program=self.program)} {self.link(programs.fldigi.FLRIG, t("link.flrig_get"))}') + note
        return (f'<h1>{t("link.title")}</h1><p class="sub">{t("link.sub")}</p><div class="tiles three">{tiles}</div>{note}'
                + self.foot("goal", self.form("go", f'<button class="primary">{t("next")}</button>', "inline", "next", step="find")))

    def choices(self):
        """The programs for the chosen goal; the example shows those for other systems too."""
        return programs.of_goal(self.wizard.goal, bool(self.wizard.backend.demo))

    def on_windows(self):
        """Ham Radio Deluxe only exists for Windows."""
        return sys.platform == "win32" or bool(self.wizard.backend.demo)

    def in_wine(self):
        """Linux, with a program for Windows that runs in Wine there."""
        return not self.on_windows() and bool(programs.PROGRAMS.get(self.wizard.program, {}).get("wine"))

    def wine_sound(self):
        """A program in Wine shows the names of PulseAudio or PipeWire, and only the cards that those offer."""
        card = self.wizard.rig["card"]
        names = usb.desktop_sound(card)
        if names is None:
            return self.note("info", self.t("wine.sound_unknown", program=self.program))
        if all(names.values()):
            return self.note("info", self.t("wine.sound", program=self.program))
        name, off = usb.desktop_card(card)
        users = [] if off else usb.sound_users(card)
        if users:
            return self.note("warn", self.t("wine.sound_busy", program=self.program, users=", ".join(users)))
        return self.note("warn", self.t("wine.sound_off" if off else "wine.no_sound", program=self.program, card=name))

    def link_possible(self, link):
        return link in programs.links(self.wizard.program) and (link != "hrd" or self.on_windows())

    def own(self, key, **values):
        """A text; the program or the goal can have its own version, such as card.sub.mshv or card.sub.sstv."""
        w = self.wizard
        keys = [f"{key}.{w.program}", f"{key}.{w.goal.lower()}", key]
        if w.link != "direct":
            keys = [f"{key}.{w.link}_{w.program}", f"{key}.{w.link}_{w.goal.lower()}", f"{key}.{w.link}"] + keys
        if w.via()[0]:
            keys = [f"{key}.{w.link}", f"{key}.via_{w.program}", f"{key}.via", *keys[2:]]
        if w.self_keying():
            keys = ([f"{key}.self_{w.link}"] if w.link != "direct" else [f"{key}.self_{w.program}"]) + [f"{key}.self"] + keys
        if w.rig and w.ptt_port():
            keys = [f"{key}.rts"] + keys
        if self.without_cat():
            keys = [f"{key}.nocat_{w.program}", f"{key}.nocat"] + keys
        return self.t(next(filter(self.t.has, keys)), program=self.program, goal=self.goal, cable=self.t.plain("kind." + self.cable()),
                      **{"ptt_port": w.rig and w.ptt_port() or "", "via": programs.VIA_NAMES.get(w.via()[0], ""), **values})

    def without_cat(self):
        return bool(self.wizard.rig) and cat.no_cat(self.wizard.rig)

    def cable(self):
        """The cable without CAT that is connected: 'digirig' or 'aioc'."""
        w = self.wizard
        return ((w.rig if self.without_cat() else w.result and cat.without_cat(w.result, "")) or {}).get("kind") or "digirig"

    def known_without_cat(self):
        return rig_menus.without_cat(self.wizard.goal, self.cable())

    def on_virtual(self):
        """Tiles to tell on which virtual port of another program an FT-817, 818, 857 or 897 is, or '' if there are none. Smaller if
        something was found already: many computers have such ports for other reasons."""
        t, w = self.t, self.wizard
        ports = [p for p in w.result.get("virtual", []) if p not in [r["port"] for r in w.result["rigs"]]]
        if not ports:
            return ""
        tiles = "".join(self.button("virtual", f'<b>{e(p)}</b><small>{t("find.virtual_port")}</small>', "tile", port=p) for p in ports)
        body = f'<p class="sub">{t("find.virtual_sub")}</p><div class="tiles three">{tiles}</div>'
        if w.rig:
            return f'<details><summary>{t("find.virtual")}</summary>{body}</details>'
        return f'<h2>{t("find.virtual")}</h2>{body}'

    def by_hand(self):
        """For who knows it: choose the transceiver and the port. Closed, because the search finds most of them; open after a try."""
        t, w = self.t, self.wizard
        ports, (name, port) = cat.ports_by_hand(w.result), w.by_hand
        if not ports:
            return ""

        def choose(field, label, options, now):
            first = "" if now in options else f'<option value="" disabled selected>{t("find.hand_pick")}</option>'
            rows = "".join(f'<option value="{e(value)}"{" selected" if value == now else ""}>{e(text)}</option>' for value, text in options.items())
            return f'<label class="field"><span>{label}</span><select name="{field}" required>{first}{rows}</select></label>'
        names = sorted(w.backend.names_by_hand())
        where = {p: f'{usb.short_port(p)} ({t.plain("find.virtual_word") if k == "virtual" else usb.name(p) if "/" in p else t.plain("kind." + k)})' for p, k in ports}
        fields = choose("name", t("find.hand_rig"), dict(zip(names, names)), name) + choose("port", t("find.hand_port"), where, port)
        return (f'<details{" open" if name else ""}><summary>{t("find.hand")}</summary><p class="sub">{t("find.hand_sub")}</p>{self.note("warn", t("find.hand_warn"))}'
                + self.form("by_hand", f'{fields}<button class="second">{t("find.hand_try")}</button>') + f'<p class="hint">{t("find.hand_missing")}</p></details>')

    def on_digirig(self):
        """Tiles to tell which transceiver hangs on the DigiRig or AIOC, or '' if there is none or this goal has nothing for it."""
        t, w = self.t, self.wizard
        known = self.known_without_cat()
        if not cat.without_cat(w.result, ""):
            return ""
        aioc = self.cable() == "aioc"                      # the plug of a handheld: nothing with CAT there
        if aioc and not known:
            return ""
        title = t("find.digirig", cable=t.plain("kind." + self.cable()))
        with_cat = "".join(self.button("digirig", f'<b>{name}</b><small>{t("find.digirig_cat")}</small>', "tile", model=model)
                           for name, model in (("Yaesu FT-817, 818, 857, 897", cat.FAMILY_SEARCH), ("Xiegu G90", cat.G90)))
        if not known:
            return f'<h2>{title}</h2><div class="tiles three">{with_cat}</div>'
        now = w.rig["name"] if self.without_cat() else ""
        names = [(k["name"], t("find.digirig_known")) for k in known] + [(t.plain("find.digirig_other"), t("find.digirig_other_sub"))]
        tiles = "".join(self.button("nocat", f"<b>{e(name)}</b><small>{sub}</small>", "tile" + (" on" if name == now else ""), name=name)
                        for name, sub in names) + ("" if aioc else with_cat)
        return f'<h2>{title}</h2><p class="sub">{t("find.digirig_sub")}</p><div class="tiles three">{tiles}</div>'

    def working(self, title, more=""):
        """The screen while a job runs; rigready.js fills in the progress and reloads when it is done."""
        return (f'<div class="working" aria-live="polite"><div class="waves" aria-hidden="true"><i></i><i></i><i></i></div>'
                f'<h1>{title}</h1><p class="sub" data-progress>&nbsp;</p>{more}</div>')

    def events(self):
        t, out = self.t, ""
        for ev in self.wizard.result["events"]:
            if ev["code"] == "port_busy":
                out += self.busy_note(ev["port"], ev["programs"])
            else:
                out += self.note("warn", self.own("event." + ev["code"], port=usb.short_port(ev.get("port", ""))))
        return out

    def busy_note(self, port, programs):
        t = self.t
        who = t("busy.by", who=t.names(programs)) if programs else t("busy.unknown")
        grid = " " + t("busy.gridtracker") if companions.GRIDTRACKER in (programs or ()) else ""
        return self.note("bad", f'<b>{t("busy.title", port=usb.short_port(port))}.</b> {who} {t("busy.do")}{grid}', "alert")

    def page_find(self):
        t, w = self.t, self.wizard
        if w.job["name"] == "find":
            enough = "" if w.result else (f'<div data-found{"" if w.found_so_far() else " hidden"}><p><b data-found-text>'
                                          f'{t("find.so_far", name=w.found_so_far())}</b></p>{self.button("enough", t("find.enough"))}</div>')
            return self.working(t("find.busy_title"), enough)
        if not w.result:
            todo = "".join(f"<li>{self.own('find.before' + n)}</li>" for n in "123")
            return (f'<h1>{t("find.title")}</h1><p class="sub">{t("find.sub")}</p><section class="card"><h2>{t("find.before")}</h2>'
                    f'<ul class="todo">{todo}</ul></section>' + self.foot("link", self.button("search", t("find.start"))))
        if not w.rig and w.via()[0]:
            log = f'<details><summary>{t("find.log")}</summary><pre>{e(self.attachment())}</pre></details>'
            return (f'<h1>{t("find.none")}</h1>{self.events()}{log}'
                    + self.foot("link", self.link_ask(t("find.help"), "problem"), self.button("search", t("find.again"))))
        if not w.rig:
            silent = any(g["kind"] in ("icom", "yaesu", "serial") for g in w.result["groups"])
            rows = "".join(f'<tr><td>{e(g["name"]) or t("kind." + g["kind"])}</td>'
                           f'<td>{e(", ".join(usb.short_port(p) for p, _ in g["ports"])) or "–"}</td><td>{"<br>".join(map(e, usb.own_names(g["card"]))) or "–"}</td></tr>'
                           for g in w.result["groups"])
            seen = (f'<h2>{t("find.seen")}</h2><table><tr><th>{t("find.part")}</th><th>{t("find.control")}</th>'
                    f'<th>{t("find.sound")}</th></tr>{rows}</table>') if rows else ""
            inside = [p for g in w.result["groups"] if g["kind"] == "com" for p, _ in g["ports"]]
            only_sound = not silent and any(g["kind"] == "sound" for g in w.result["groups"])
            blocked = any(x["code"] in ("port_busy", "no_hamlib", "no_permission") for x in w.result["events"])
            digirig = next((g["kind"] for g in w.result["groups"] if g["kind"] in cat.NO_CAT), "")
            choice, suits = self.on_digirig(), bool(self.known_without_cat())
            text = self.own("find.none_silent" if silent else f"find.none_{digirig}" if digirig else
                            "find.none_sound" if only_sound else "find.none_usb")
            if sys.platform == "win32" and not silent and not digirig:
                text += " " + t("find.none_driver")
            if inside:
                text += " " + t("find.none_com", port=", ".join(inside))
            why = "" if blocked or choice and suits else f'<p class="sub">{text}</p>'
            if why and only_sound and not digirig and w.link == "direct" and w.program in WITHOUT_CAT:
                why += self.note("info", self.own("find.without_cat"))
            choice += self.on_virtual() + ("" if any(x["code"] == "no_hamlib" for x in w.result["events"]) else self.by_hand())
            log = f'<details><summary>{t("find.log")}</summary><pre>{e(self.attachment())}</pre></details>'
            return (f'<h1>{t("find.none_cat" if choice and suits else "find.none")}</h1>{why}{self.events()}{choice}{seen}{log}'
                    + self.foot("link", self.link_ask(t("find.help"), "problem"), self.button("search", t("find.again"))))
        r = w.rig
        choice = ""
        if len(w.result["rigs"]) > (0 if self.without_cat() else 1):
            tiles = "".join(self.button("choose", f'<b>{e(x["name"])}</b><small>{e(usb.short_port(x["port"]))}</small>',
                                        "tile" + (" on" if x is r else ""), number=i) for i, x in enumerate(w.result["rigs"]))
            choice = f'<h2>{t("find.or_cat" if self.without_cat() else "find.which")}</h2><div class="tiles three">{tiles}</div>'
        ok = f'<span class="state good">{CHECK}'
        guess = "find.sound_none" if not r["card"] else "find.sound_builtin" if self.builtin(r["card"]) else "find.sound_guess"
        sound = (f'{ok}{t("find.sound_ok")}</span>' if r["card"] and not r["guessed"] else
                 f'<span class="state warn">{t(guess)}</span>')
        choice += self.which_model() + self.which_card() + self.who_keys() + ("" if r.get("via") else self.on_digirig() + self.on_virtual())
        port, later = usb.short_port(r["port"]), f'<td><span class="state">{t("find.test_later")}</span></td></tr>'
        by = "–" if w.asks_keying() and r.get("self_keying") is None else t("find.via_self") if w.self_keying() else t(
            "find.via_port", port=w.ptt_port()) if w.ptt_port() else t("find.via", via=programs.VIA_NAMES[r["via"]], port=port) if r.get("via") else t("find.via_cat")
        control = (f'<tr><td>{t("find.control")}</td><td>{t("find.no_cat")}</td><td></td></tr>'
                   f'<tr><td>{t("find.ptt")}</td><td>{t("find.via_rts", port=port, line=r["ptt"], cable=t.plain("kind." + self.cable()))}</td>{later}' if self.without_cat() else
                   f'<tr><td>{t("find.control")}</td><td>{t("find.via", via=programs.VIA_NAMES[r["via"]], port=port) if r.get("via") else t("find.baud", port=port, baud=r["baud"])}</td>'
                   f'<td>{ok}{t("find.answers")}</span></td></tr><tr><td>{t("find.ptt")}</td><td>{by}</td>{later}')
        table = (f'<table><tr><th>{t("find.part")}</th><th>{t("find.what")}</th><th></th></tr>{control}'
                 f'<tr><td>{t("find.sound")}</td><td>{"<br>".join(map(e, usb.own_names(r["card"]))) or "–"}</td><td>{sound}</td></tr></table>')
        unknown = "" if r.get("unsure") or self.has_profile() else self.note("info", t("find.no_profile"))
        title = (t("find.via_found" if r.get("via") else "find.family_found") if r.get("unsure") else
                 t("find.chosen" if self.without_cat() or r["model"] in cat.FAMILY and r.get("via") != "flrig" or r.get("via") == "cat4om" else
                   "demo.found" if w.backend.demo else "find.found", name=r["name"]))
        return (f'<h1>{title}</h1><p class="sub">{self.own("find.found_sub", mhz=t.mhz(r["hz"]))}</p>'
                f'{choice}{table}{unknown}{self.events()}'
                + self.foot("link", self.link_ask(t("find.not_mine"), "rig"), self.button("search", t("find.again"), "second"),
                            f'<button class="primary" disabled>{t("find.right")}</button>' if not w.known() else
                            self.next("menus", t("find.right"))))

    def which_model(self):
        """Tiles for the transceivers that answer the same way, or '' if the search is certain."""
        t, r = self.t, self.wizard.rig
        if r.get("via") == "cat4om":                       # it does not tell
            names = "".join(f'<option{" selected" if name == r["name"] else ""}>{e(name)}</option>' for name in sorted(rig_via.models()))
            other = not r["unsure"] and not r["model"]
            pick = f'<option value="" disabled selected>{t("find.via_pick")}</option>' if r["unsure"] else ""
            return (f'<h2>{t("find.family")}</h2><p class="sub">{t("find.via_which")}</p>' + self.form("name",
                    f'<label class="field"><select name="name" aria-label="{t("find.family")}" required>{pick}<option value="other"{" selected" if other else ""}>{t("find.via_unlisted")}</option>{names}</select></label>'
                    f'<button class="second">{t("find.via_choose")}</button>'))
        if r["model"] not in cat.FAMILY or r.get("via"):        # flrig told it
            return ""
        tiles = "".join(self.button("model", f"<b>{e(name)}</b>", "tile" + (" on" if m == r["model"] and not r.get("unsure") else ""), model=m)
                        for m, name in cat.FAMILY.items())
        return f'<h2>{t("find.family")}</h2><p class="sub">{t("find.family_sub")}</p><div class="tiles three">{tiles}</div>'

    def builtin(self, card):
        """Is this a sound card inside the computer?"""
        return any(g["card"] == card and g["kind"] == "builtin" for g in self.wizard.result["groups"])

    def which_card(self):
        """Tiles for the sound cards that may belong to a transceiver on a separate CAT cable, or '' if there is no choice."""
        t, r = self.t, self.wizard.rig
        cards = self.wizard.cards()
        if len(cards) < 2:
            return ""
        tiles = "".join(self.button("card", f'<b>{"<br>".join(map(e, usb.own_names(c)))}</b><small>{t("find.card_builtin" if self.builtin(c) else "find.card_usb")}</small>',
                                    "tile" + (" on" if c == r["card"] else ""), card=c) for c in cards)
        return f'<h2>{t("find.card")}</h2><p class="sub">{t("find.card_sub_via" if r.get("via") else "find.card_sub")}</p><div class="tiles three">{tiles}</div>'

    def who_keys(self):
        """Tiles to tell whether the interface keys the transceiver by itself, like a SignaLink, or RTS on a second port does, like a
        microHAM; or '' if that cannot be."""
        t, w = self.t, self.wizard
        if not w.asks_keying():
            return ""
        now, ports = w.rig.get("self_keying"), w.ptt_ports()
        if ports:
            tile = lambda name, sub, on, **values: self.button("keying", f"<b>{name}</b><small>{sub}</small>", "tile" + (" on" if on else ""), **values)
            tiles = "".join(tile(t("find.keys_rts", port=p), t("find.keys_rts_sub"), now is not None and w.ptt_port() == p, answer="rts", port=p) for p in ports)
            tiles += tile(t("find.keys_cat"), t("find.keys_cat_sub"), now is False and not w.ptt_port(), answer="no")
            tiles += tile(t("find.keys_self"), t("find.keys_self_sub"), now is True, answer="yes")
            return f'<h2>{t("find.keys")}</h2><p class="sub">{t("find.keys_sub")}</p><div class="tiles three">{tiles}</div>'
        tiles = "".join(self.button("keying", f'<b>{t("find.self_" + a)}</b><small>{t(f"find.self_{a}_sub")}</small>',
                                    "tile" + (" on" if now is (a == "yes") else ""), answer=a) for a in ("yes", "no"))
        return f'<h2>{t("find.self")}</h2><p class="sub">{t("find.self_sub")}</p><div class="tiles">{tiles}</div>'

    def has_profile(self):
        return self.without_cat() or not self.wizard.rig.get("unidentified") and bool(rig_menus.profile(self.wizard.rig["model"], programs.application(self.wizard.goal)))

    def link_ask(self, text, kind):
        return f'<a class="quiet" href="/ask?kind={kind}">{text}</a>'

    def page_menus(self):
        t, w = self.t, self.wizard
        if w.job["name"] == "menus" or not w.menus:
            return self.working(t("menus.busy"))
        m = w.menus
        head = f'<h1>{t("menus.title", name=w.rig["name"].split(" ", 1)[1])}</h1><p class="sub">{t("menus.sub.via" if w.rig.get("via") else "menus.sub.nocat", goal=self.goal) if m.get("by_hand") else self.own("menus.sub")}</p>'
        again = "" if m.get("by_hand") else self.button("menus", t("menus.again"), "second")
        if m["error"] == "port_busy":
            return head + self.busy_note(w.rig["port"], m["programs"]) + self.foot("find", again, self.next("test"))
        if not m["known"]:
            return head + self.note("info", t("menus.none", goal=self.goal)) + self.foot("find", self.next("test"))
        knobs = m.get("knobs", [])
        everything = m["checked"] + knobs
        states = [c["status"] for c in everything]
        change = states.count("change")
        note = (self.note("warn", t("menus.by_hand")) if m.get("by_hand") else
                self.note("bad", t("menus.no_answer"), "alert") if m["error"] else
                self.note("warn", t("menus.change_one") if change == 1 else t("menus.change_more", n=change)) if change else
                self.note("warn", t("menus.some_unknown")) if "unknown" in states else self.note("good", t("menus.all_good")))
        buttons = f'<h2>{t("menus.knobs")}</h2><p class="sub">{t("menus.knobs_sub")}</p>{self.table(knobs, t("menus.knob"))}' if knobs else self.knobs_later(m)
        extra = f'<p class="hint">{t.pick(m["note"])}</p>' if m.get("note") else ""
        manual = any(not c["verified"] for c in everything)
        tell = extra + f'<p class="hint">{t("menus.manual_note") if manual else self.own("menus.tested")} <a href="/ask?kind=rig">{t("menus.tell")}</a></p>'
        top = f'<div class="again">{again}</div>' if again else ""     # also at the bottom; the page is long
        return head + note + top + self.table(m["checked"], t("menus.menu")) + buttons + tell + self.foot("find", again, self.next("test"))

    def table(self, checked, title):
        """The settings that were read, what must change first."""
        t, rows = self.t, ""
        for c in sorted(checked, key=lambda c: c["status"] != "change"):
            st = c["status"]
            cls = {"good": "good", "change": "warn", "unknown": "warn"}.get(st, "")
            mark = f'<span class="state {cls}">{CHECK if st == "good" else ""}{t("menus." + st)}</span>'
            source = "" if c["verified"] else f' <span class="source">{t("menus.manual")}</span>'
            if c.get("firmware"):
                source += f' <span class="source">{t("menus.firmware", version=c["firmware"])}</span>'
            path = f'<small class="path">{e(c["path"])}</small>' if c["path"] else ""
            rows += (f'<tr class="{st}"><td>{path}<b>{e(c["name"])}</b>{source}<small>{t.pick(c["why"], self.program)}</small></td>'
                     f'<td data-label="{t("menus.wanted")}">{e(c["wanted"]) or t("menus.any")}</td>'
                     f'<td data-label="{t("menus.now")}">{e(c["value"]) or "–"}</td><td>{mark}</td></tr>')
        return (f'<table class="menus"><tr><th>{title}</th><th>{t("menus.wanted")}</th><th>{t("menus.now")}</th>'
                f'<th></th></tr>{rows}</table>')

    def knobs_later(self, m):
        """The buttons were not read because the transceiver is in another mode than this goal needs: ask for that mode."""
        wanted = programs.modes(self.wizard.goal, m.get("hz") or 0)[0]
        if not m.get("mode") or m["mode"] in programs.modes(self.wizard.goal, m["hz"]) or not rig_menus.knobs(self.wizard.rig["model"], wanted):
            return ""
        return self.note("info", self.t("menus.knobs_mode", mode=self.mode_name(m["mode"]), wanted=self.mode_name(wanted)))

    def mode_name(self, mode):
        return programs.mode_name(self.wizard.rig, mode) if mode else self.t("test.mode_unknown")

    def wanted(self, hz):
        """The mode or modes that are right on this frequency, in the words of the transceiver."""
        return self.t.names([self.mode_name(m) for m in programs.modes_of(self.wizard.rig, self.wizard.goal, hz)
                             if m != "PKTFM" or self.wizard.rig["model"] != cat.G90])      # that one has no data mode for FM

    def pkt_is_fm(self, mode, hz):
        """'' or, for an FT-817, 818, 857 or 897 that is not on PKT: that PKT is its FM with sound from the computer. Those
        transceivers have no DATA-FM, and nothing on the screen tells that. FM itself would transmit the microphone."""
        w = self.wizard
        if w.rig["model"] not in cat.FAMILY or mode == "PKTFM" or "PKTFM" not in programs.modes(w.goal, hz):
            return ""
        return " " + self.t("test.pkt_is_fm" + (".sstv" if w.goal == "SSTV" else ""))

    def page_test(self):
        t, w = self.t, self.wizard
        job, tests = w.job["name"], w.tests
        off = " disabled" if job else ""

        def card(number, name, body, outcome=""):
            running = job == name
            content = (f'<div class="running"><p data-progress>{t("test.running")}</p><div class="bar"><i data-bar></i></div></div>'
                       if running else body)
            return (f'<section class="card test {outcome}"><h2><i>{CHECK if outcome == "good" else number}</i>{t("test." + key[name])}</h2>'
                    f'<p class="hint">{self.own("test." + key[name] + "_sub")}</p>{"" if running else result.get(name, "")}{content}</section>')

        key = {"control": "control", "receive": "receive", "send": "send"}
        result, state = {}, {}

        def say(name, kind, text):
            state[name], result[name] = kind, f'<p class="outcome {kind}">{text}</p>'

        c = tests.get("control")
        if c:
            if c.get("error") == "port_busy":
                say("control", "warn", f'{t("busy.title", port=usb.short_port(w.rig["port"]))}. {t("busy.do")}')
            elif "error" in c:
                say("control", "warn", self.own("test.no_answer"))
            else:
                right = c["mode"] in programs.modes_of(w.rig, w.goal, c["hz"])
                say("control", "good" if right and not c.get("pkt_9600") else "warn", t("test.mode_ok" if right else "test.mode_wrong", mhz=t.mhz(c["hz"]),
                    mode=self.mode_name(c["mode"]), wanted=self.wanted(c["hz"]), goal=self.goal) + self.pkt_is_fm(c["mode"], c["hz"])
                    + (". " + t("test.pkt_9600") if right and c.get("pkt_9600") else ""))
        r = tests.get("receive")
        if r:
            name = r["result"]
            if name in ("nothing", "soft") and sys.platform != "win32" and not w.backend.demo:
                name += "_linux"
            level = f' <small>{t("test.level", db=r["db"])}</small>' if "db" in r else ""
            text, enhanced = t("test." + name), w.backend.enhancements(w.rig)["in"]
            if w.receive_outdated():
                say("receive", "warn", t("enh.changed"))
            else:
                if name in ("nothing", "soft", "loud") and enhanced in ("on", "default"):
                    text = t("enh.first") + (f' {t("enh.first_no_choice")} {text}' if enhanced == "default" else "")
                elif name in ("nothing", "soft") and not enhanced:
                    text += " " + t("enh.unknown_in")
                say("receive", "good" if name in ("good", "high") else "warn", text + level)
        s = tests.get("send")
        question = ""
        if s:
            error = s["error"]
            if not error:
                answer = tests.get("answer")
                name = answer + ("_linux" if answer == "nopower" and sys.platform != "win32" and not w.backend.demo and not w.self_keying() else "") if answer else ""
                text = self.own("test.answer_" + name) if answer else self.own("test.sent")
                meters = s.get("meters") or {}
                power = meters.get("power")
                if answer == "nopower" and w.rig["model"] == 1035 and not w.self_keying() and (meters.get("alc") or 0) < 0.02 \
                        and (tests.get("control") or {}).get("mode") in ("PKTUSB", "PKTLSB"):
                    # Its input level for DATA is not in the menu and cannot be read via CAT. Too low: ALC at zero, little power,
                    # while everything we read looks right and the same sound card works in USB.
                    text, name = t("test.answer_nopower_dtgain"), ""
                elif answer == "nopower" and (power or 0) >= 0.02:     # the sound does arrive, so advice about the sound would mislead
                    text, name = t("test.answer_nopower_meter"), ""
                if power is not None:
                    text += " " + t("test.meter" if power >= 0.005 else "test.meter_zero", percent=max(1, round(power * 100)))
                if name == "nopower":
                    out = w.backend.enhancements(w.rig)["out"]
                    text += "" if out == "off" else " " + t("enh.first_out" if out else "enh.unknown_out")
                say("send", {"yes": "good", None: ""}.get(answer, "warn"), text)
                question = self.question()
            elif error == "port_busy":
                say("send", "warn", f'{t("busy.title", port=usb.short_port(s.get("port") or w.rig["port"]))}. {t("busy.do")}')
            else:
                say("send", "bad" if error == "stuck" else "warn", self.own(
                    "test." + error, mode=self.mode_name(s.get("mode", "")), wanted=self.wanted(s.get("hz") or 0), mhz=t.mhz(s.get("hz") or 0))
                    + (self.pkt_is_fm(s["mode"], s["hz"]) if error == "not_mode" else "")
                    + (" " + t("test.lost_why") + (" " + t("test.lost_self") if w.asks_keying() else "") if s.get("lost") else ""))
        warn = "".join(f"<li>{t('test.warn' + n)}</li>" for n in "1234")
        send = self.form("send", f'<div class="before"><b>{t("test.warn")}</b><ul>{warn}</ul></div><label class="tick"><input type="checkbox" '
                         f'name="confirmed" value="1" required{off}><span>{self.own("test.confirm")}</span></label>'
                         f'<button class="danger"{off}>{t("test.do_send")}</button>')
        n = 0 if self.without_cat() else 1
        control = card(1, "control", self.form("control", f'<button class="second"{off}>{t("test.do_control")}</button>'),
                       state.get("control", "")) if n else ""
        cards = (control + card(n + 1, "receive", self.form("receive", f'<button class="second"{off}>{t("test.do_receive")}</button>'), state.get("receive", ""))
                 + card(n + 2, "send", question or send, state.get("send", "")))
        return (f'<h1>{t("test.title")}</h1><p class="sub">{self.own("test.sub")}</p>{"" if job else self.enhancements_note() + self.share_card()}<div class="tests">{cards}</div>'
                + self.foot("menus", "" if job else self.button("go", t("next"), "second" if self.may_share() and not tests.get("shared") else "primary", step="card")))

    def enhancements_note(self):
        """'' or: Windows processes the sound of the transceiver itself. Also with a good level, because then weak stations
        disappear without anyone noticing."""
        t, w = self.t, self.wizard
        state = w.backend.enhancements(w.rig)
        wrong = [d for d in ("in", "out") if state[d] in ("on", "default")]
        if not wrong:
            return ""
        names = usb.sound_names(w.rig["card"])
        where = t.plain("enh.both" if wrong[1:] else "enh." + wrong[0])
        now = "enh.on" if all(state[d] == "on" for d in wrong) else "enh.default"
        why = f' {self.own("enh.why")}' if "in" in wrong else ""
        steps = "".join(f'<li>{t("enh.how_" + d, card=names[d])}</li>' for d in wrong)
        buttons = "".join(self.button("sound", t("enh.open_" + d), "second", direction=d) for d in wrong)
        return self.note("warn", f'<b>{t("enh.title")}</b> {t(now, where=where)}{why}'
                         f'<details><summary>{t("enh.how")}</summary><ol><li>{t("enh.how_open")}</li>{steps}</ol><p>{t("enh.how_rest")}</p></details>'
                         f'<div class="pair noprint">{buttons}{self.button("look", t("enh.look"), "second")}</div>')

    def question(self):
        """'' or the question whether the transceiver transmitted; only the user can see that. Also on the card, for who went on without."""
        sent = self.wizard.tests.get("send")
        if not sent or sent["error"] or self.wizard.tests.get("answer"):
            return ""
        t = self.t
        return (f'<div class="ask"><b>{t("test.question")}</b> {t("test.question_why")}<div>' + "".join(
            self.button("answer", self.own("test." + a), "second", answer=a) for a in ("yes", "nopower", "no")) + "</div></div>")

    def may_share(self):
        """Only what really worked: the user saw the transceiver transmit. Packet not: AX25Chat asks for that
        itself. An unknown transceiver without CAT says nothing to others."""
        w = self.wizard
        return bool(w.tests.get("answer") == "yes" and programs.application(w.goal) in ("ft8", "sstv")
                    and w.rig.get("handshake") != "off"    # the server has no word for that
                    and not w.rig.get("via")               # the server wants to know how the transceiver itself is connected
                    and (not self.without_cat() or any(k["name"] == w.rig["name"] for k in self.known_without_cat())))

    def to_share(self, firmware=""):
        return report.result(self.settings["installation"], self.version, self.wizard, self.program, firmware)

    def share_failed(self, reason):
        if reason == report.UNSURE:
            return self.note("warn", self.t("share.unsure"), "alert")
        return "" if reason is None else self.note("bad", self.t("share.failed") + (f"<br>{e(reason)}" if reason else ""), "alert")

    def call_field(self, form=""):
        """Empty unless the user wants to be on the public list of participants. form: the id of the form it belongs to."""
        t = self.t
        wrong = f'<p class="wrong" role="alert">{t("share.call_wrong")}</p>' if self.call_wrong else ""
        return (f'<div class="join"><label class="field"><span>{t("share.call")}</span><input name="call" maxlength="14" autocomplete="off" '
                f'autocapitalize="characters" spellcheck="false" aria-describedby="why" value="{e(self.call)}"{f' form="{form}"' if form else ""}></label>'
                f'{wrong}<p id="why" class="sub">{t("share.call_why")}</p></div>')

    def with_call(self, typed):
        """What goes along for the list of participants: {} if nothing was typed, or None if it is not a call sign."""
        self.call = typed.strip()[:14]
        call = report.callsign(self.call)
        self.call_wrong = bool(self.call and not call)
        return None if self.call_wrong else {"roepnaam": call} if call else {}

    def thank(self, along):
        return self.t("share.done") + (" " + self.t("share.call_done", call=along["roepnaam"]) if along else "")

    def what_is_shared(self, body, program, extra=""):
        """In plain words what goes along and what does not, and behind a click exactly what is sent."""
        t = self.t
        items = [t("share.what_rig")] + ([t("share.what_menus")] if body.get("menus") else []) + [
            t("share.what_program", program=programs.PROGRAMS[program]["name"] if program in programs.PROGRAMS else program), t("share.what_number")]
        return (f'<p class="stays">{t("share.what")}</p><ul class="goes">{"".join(f"<li>{CHECK}<span>{x}</span></li>" for x in items)}</ul><p class="stays">{t("share.not")}</p>'
                f'<details><summary>{t("ask.look")}</summary>{extra}<pre>{e(json.dumps(body, ensure_ascii=False, indent=2))}</pre></details>')

    def on_the_air(self):
        """After a test with low power, perhaps on a dummy load: back to normal use. Only if that test went well."""
        if self.wizard.tests.get("answer") != "yes":
            return ""
        steps = "".join(f"<li>{self.t('card.air' + n, program=self.program)}</li>" for n in "1234")
        return f'<section class="card"><h2>{self.t("card.air")}</h2><ol class="last">{steps}</ol></section>'

    def share_card(self):
        t, name = self.t, self.wizard.rig["name"]
        if self.wizard.goal == "Packet" and self.wizard.tests.get("answer") == "yes":
            return (f'<section class="card share noprint"><h2>{t("share.title", name=name)}</h2>'
                    f'<p>{t("share.packet", program=self.program)}</p></section>')
        if not self.may_share():
            return ""
        if self.wizard.tests.get("shared"):
            return f'<div class="noprint">{self.note("good", self.thank(self.joined), "status")}</div>'
        firmware = f'<label class="field"><span>{t("share.firmware")}</span><input name="firmware" maxlength="40" autocomplete="off"></label>'
        form = self.what_is_shared(self.to_share(), self.wizard.program, firmware) + self.call_field() + f'<button class="primary big">{t("share.do", name=name)}</button>'
        return (f'<section class="card share noprint"><h2>{t("share.title", name=name)}</h2><p>{t("share.text")}</p>'
                f'{self.share_failed(self.share_error)}{self.form("share", form)}</section>')

    def shared(self):
        """Sharing went well. With all tests good, step 5 is finished too: go on to the card, with the thanks at the top."""
        self.wizard.tests["shared"], self.call = True, ""
        if not self.open_tests():
            self.wizard.go("card")

    def do_share(self, firmware, call=""):
        along = self.with_call(call)
        if along is None:
            return
        self.joined = along
        if self.wizard.backend.demo:                       # the example only shows how it goes
            self.shared()
            return
        ok, detail, reason = report.share({**self.to_share(firmware), **along})
        print(f"result shared: {ok} {detail}", flush=True)
        self.share_error = None if ok else reason
        if ok:
            self.shared()
            self.save(shared=rr_again.remember(self.settings["shared"], self.wizard, self.version))
            self.keep_unshared()

    def keep_unshared(self):
        """After an answer or after sharing: remember for the next start what worked but was not shared."""
        w = self.wizard
        if not w.backend.demo:
            self.unshared = None                           # the user is testing again; no question in between
            body = self.to_share() if self.may_share() else None
            self.save(unshared=rr_again.unshared(rr_again.kept(self.settings.get("unshared")), self.settings["shared"], w, self.version, body))

    def values(self, fields, typed=()):
        """A field or value that starts with @ is a key in lang/: it has no name on the screen of the program, or one per language.
        typed: fields whose value is not in the list of the program, so the user has to type it."""
        return '<table class="values">' + "".join(
            f'<tr><td>{self.t(f[1:]) if f[0] == "@" else e(f)}</td><td><b>{self.t(v[1:]) if v[:1] == "@" else e(v)}</b>{" " + self.t("sstv.type") if f in typed else ""}</td></tr>' for f, v in fields) + "</table>"

    def handy(self):
        """Under the card: programs that go well with this one, with one sentence on what they do and when."""
        t, w, tiles = self.t, self.wizard, ""
        for key, name, url, found in companions.handy(w.programs, bool(w.backend.demo)):
            if name == companions.DDAC and t.lang != "nl":      # a Dutch contest and a program in Dutch
                continue
            get = f'<span class="tag good">{t("goal.installed")}</span>' if found else self.link(url, t("goal.download_link", program=name))
            tiles += f'<div class="tile"><b>{name}</b><small>{t("with.about_" + key)}</small>{get}</div>'
        return f'<section class="noprint"><h2>{t("with.handy")}</h2><p class="sub">{t("with.handy_sub")}</p><div class="tiles three handy">{tiles}</div></section>'

    def companions(self):
        """The card: how to run GridTracker2 and Log4OM next to the program. What is open now is unfolded."""
        t, now = self.t, companions.in_use(self.wizard.programs)
        where, fields = companions.sender(self.wizard.program)
        setups = "".join(
            f'<details{" open" if key == now else ""}><summary>{t("with." + key)}</summary><p>{t("with." + key + "_sub")}</p>'
            + "".join(f'<h3>{e(place)}</h3>{self.values(rows)}' for place, rows in parts) + "</details>"
            for key, parts in companions.SETUPS.items())
        return (f'<section class="card with"><h2>{t("with.title")}</h2><p>{t("with.port_hrd" if self.wizard.link == "hrd" else "with.port", program=self.program)}</p>'
                f'<p>{t("with.messages", program=self.program)}</p><h3>{self.program}: {e(where)}</h3>{self.values(fields)}'
                f'{setups}<p class="hint">{t("with.source")}</p></section>')

    def hrd_error(self, found):
        closed = found["error"] == "no_server" and "Ham Radio Deluxe" not in self.wizard.programs
        return self.note("bad", self.t("hrd." + ("closed" if closed else found["error"]), port=rig_hrd.PORT), "alert")

    def hrd_sstv(self, found, wanted):
        """What to say about HRD if MMSSTV goes through it: the plug-in it needs, and which mode the user must choose."""
        t, w, out = self.t, self.wizard, ""
        if found and "error" in found:
            out = self.hrd_error(found)
        elif found:
            if not rig_hrd.same_radio(found, w.rig["name"]):
                out += self.note("bad", t("hrd.other_radio", name=w.rig["name"]), "alert")
            if not found["ptt"] and not w.self_keying() and not w.ptt_port():
                out += self.note("bad", t("hrd.no_tx", program=self.program), "alert")
            out = self.note("warn" if out else "good", t("hrd.sees", radio=found["radio"], mhz=t.mhz(found["hz"]), mode=found["mode"] or "?")) + out
        if w.self_keying() or w.ptt_port():                # then the plug-in has nothing to do
            return out + self.note("info", t("sstv.hrd_mode", program=self.program, wanted=wanted))
        return (self.note("warn", f'{t("sstv.hrdptt", program=self.program)} {self.link(HRDPTT, t("sstv.hrdptt_get"))}') + out
                + self.note("info", t("sstv.hrd_mode", program=self.program, wanted=wanted)))

    @staticmethod
    def link(url, text):
        return f'<a href="{url}" data-extern target="_blank" rel="noopener">{text}</a>'

    def hrd_card(self):
        """The card, when the program goes through Ham Radio Deluxe: connect HRD, and look whether it sees the transceiver."""
        t, w, out = self.t, self.wizard, ""
        brand, model = w.rig["name"].split(" ", 1)
        fields = [("Company", brand), ("Radio", model), ("COM Port", usb.short_port(w.rig["port"])), ("Speed", str(w.rig["baud"]))]
        if brand == "Yaesu":
            fields.append(("Flow Control / Interface Power: RTS", "✓"))
        found, wanted = w.tests.get("hrd"), self.wanted(w.rig["hz"])
        if w.goal == "SSTV":                               # MMSSTV leaves the mode alone
            out = self.hrd_sstv(found, wanted)
        elif not found:
            out = self.note("warn", t("hrd.not_checked", program=self.program, wanted=wanted))
        elif "error" in found:
            out = self.hrd_error(found) + self.note(
                "warn", t("hrd.not_checked", program=self.program, wanted=wanted))
        else:
            sees = t("hrd.sees", radio=found["radio"], mhz=t.mhz(found["hz"]), mode=found["mode"] or "?")
            if not rig_hrd.same_radio(found, w.rig["name"]):
                out += self.note("bad", t("hrd.other_radio", name=w.rig["name"]), "alert")
            if not found["data"]:
                out += self.note("warn", t("hrd.not_data", wanted=wanted, goal=self.goal))
            if not found["ptt"] and not w.self_keying() and not w.ptt_port():
                out += self.note("bad", t("hrd.no_tx", program=self.program), "alert")
            out = (self.note("warn", sees) if out else self.note("good", sees)) + out
            out += self.note("info", t("hrd.mode_known" if programs.hrd_data(w.program, found) else "hrd.mode_unknown",
                                       program=self.program, wanted=wanted))
        return (f'<section class="card hrd"><h2>{t("hrd.title")}</h2><p>{t("hrd.connect")}</p>{self.values(fields)}'
                f'<p>{t("hrd.then", mhz=t.mhz(w.rig["hz"]))}</p>{out}'
                f'<div class="noprint">{self.button("hrd", t("hrd.check"), "second")}</div></section>')

    def open_tests(self):
        """The tests that are not good yet."""
        w = self.wizard
        return [n for n, ok in (
            ("control", self.without_cat() or "mode" in (w.tests.get("control") or {})), ("receive", (w.tests.get("receive") or {}).get("result") in ("good", "high") and not w.receive_outdated()),
            ("send", w.tests.get("answer") == "yes")) if not ok]

    def page_card(self):
        t, w = self.t, self.wizard
        if w.job["name"] == "hrd":
            return self.working(t("hrd.busy"))
        through = w.link == "hrd"
        type_baud = w.goal == "SSTV" and not through and programs.sstv.type_baud(w.program, w.rig)
        parts = ""
        for tab, fields in programs.settings(w.program, w.rig, w.link, w.tests.get("hrd")):
            parts += f'<section><h2>{self.own("card.tab", tab=t.plain(tab[1:]) if tab[0] == "@" else tab)}</h2>{self.values(fields, ("Baud",) if type_baud else ())}</section>'
        if sys.platform != "win32" and w.rig["card"] and not w.backend.demo and w.program not in ("qsstv", "ax25chat"):
            parts += self.wine_sound() if self.in_wine() else self.note("info", t("card.linux_sound" + (".builtin" if self.builtin(w.rig["card"]) else ""), program=self.program, card=w.rig["card"]))
        if w.rig.get("via"):
            pass
        elif self.in_wine():
            names, port = programs.system.wine_ports(w.rig["port"]), usb.short_port(w.rig["port"])
            parts += self.note("info", t("wine.ports" if names[1:] else "wine.port", program=self.program, port=port, name=" / ".join(names))
                               ) if names else self.note("warn", t("wine.no_port", program=self.program, port=port))
        elif w.rig["port"].startswith("/dev/serial/") and not through and w.program != "ax25chat":
            parts += self.note("info", t("card.linux_port", port=usb.short_port(w.rig["port"]), fixed=w.rig["port"]))
        open_ = [t.plain("test." + n) for n in self.open_tests()]
        notes = self.note("warn", t("card.open_test", what=", ".join(open_).lower() if t.lang != "de" else ", ".join(open_))) if open_ else ""
        notes += self.enhancements_note()
        question = self.question()
        if question:
            notes += f'<section class="card noprint">{question}</section>'
        if w.menus and any(c["status"] == "change" for c in w.menus["checked"]):
            notes += self.note("warn", t("card.open_menus", goal=self.goal))
        if w.self_keying():
            notes += self.note("info", t("card.self", program=self.program))
        sstv_cat = w.goal == "SSTV" and not through and not self.without_cat() and not w.self_keying() and not w.ptt_port()
        if sstv_cat and w.program == "yoniq":
            notes += self.note("info", f'{t("sstv.omnirig", program=self.program)} {self.link(OMNIRIG, t("sstv.omnirig_get"))}')
        if sstv_cat and w.program == "mmsstv" and not programs.sstv.radio_command(w.rig):
            notes += self.note("warn", t("sstv.no_commands", program=self.program, name=w.rig["name"]))
        if w.program == "ax25chat" and not programs.ax25chat.knows(w.rig):
            notes += self.note("warn", t("packet.unknown_rig", program=self.program, name=w.rig["name"]))
        elif w.program == "ax25chat" and w.rig["kind"] == "virtual":
            notes += self.note("warn", t("packet.virtual", program=self.program, port=w.rig["port"]))
        if cat.rts_keys(w.rig) and not (w.program == "ax25chat" and w.rig["kind"] == "virtual"):
            notes += self.note("warn", t("card.rts_port", program=self.program, port=w.rig["port"], ptt_port=w.ptt_port()) if w.ptt_port() else t("card.rts_unknown" if w.program in RTS_UNKNOWN and not through else "card.rts", program=self.program))
        if w.link == "flrig":
            notes += self.note("info", t("flrig.menus")) if programs.fldigi.flrig_name(w.rig) else self.note(
                "warn", t("flrig.unknown_rig", program=self.program, name=w.rig["name"]))
        if type_baud:
            notes += self.note("warn", t("sstv.type_baud", program=self.program, baud=w.rig["baud"]))
        if w.rig.get("more"):
            notes += self.note("info", t("card.by_hand", program=self.program))
        source = (self.note("info", self.own("hrd.untested")) if through else
                  self.note("info", t("via.untested", via=programs.VIA_NAMES[w.rig["via"]])) if w.rig.get("via") else
                  "" if programs.PROGRAMS[w.program]["tested"] in (True, "nocat" if self.without_cat() else "cat") else self.note("info", self.own("card.from_source")))
        names = {x: self.mode_name(m) for x, m in (("lsb", "PKTLSB"), ("usb", "PKTUSB"), ("fm", "PKTFM"))}
        last = "".join(f"<li>{self.own('card.last' + n, **names)}</li>" for n in "123")
        share = self.share_card()
        if w.tests.get("shared") or self.share_error is not None or self.call_wrong:
            notes, share = share + notes, ""               # the page starts at the top again: show there how the sharing went
        return (f'<h1>{self.own("card.title")}</h1><p class="sub"><b>{e(w.rig["name"])}</b>, {self.goal}. {self.own("card.sub")}</p>{notes}{self.hrd_card() if through else ""}'
                f'<div class="sheet">{parts}</div><p class="hint">{self.own("card.rest")}</p>{source}'
                f'<section class="card"><h2>{t("card.last")}</h2><ol class="last">{last}</ol></section>{self.on_the_air()}'
                + share + (self.handy() + self.companions() if w.goal == "FT8" else "")
                + self.foot("test", self.button("restart", t("card.restart"), "second"),
                            f'<button type="button" class="primary" data-print>{t("card.print")}</button>'))

    # -------------------------------------------------------------- message and about

    def attachment(self):
        return report.attachment(self.version, self.t.lang, self.wizard)

    def ask_page(self):
        t, m = self.t, self.message
        title = f'<h1>{t("ask.title")}</h1>'
        if self.sent is True:
            reply = " " + t("ask.sent_reply", mail=m["mail"]) if m["mail"] else ""
            return self.page(title + self.note("good", t("ask.sent") + reply, "status")
                             + f'<div class="foot"><a class="quiet" href="/">{t("back")}</a></div>')
        kinds = "".join(f'<label class="tile"><input type="radio" name="kind" value="{k}"{" checked" if m["kind"] == k else ""}>'
                        f'<b>{t("ask." + k)}</b><small>{t("ask." + k + "_sub")}</small></label>' for k in report.KINDS)
        why = f'<br>{t("ask.reason", reason=self.reason)}' if self.sent == "ask.failed" and self.reason else ""
        error = self.note("bad", t(self.sent) + why, "alert") if self.sent else ""
        save = f'<button class="second" name="save" value="1">{t("ask.save")}</button>' if self.sent == "ask.failed" else ""
        body = (f'<div class="tiles three">{kinds}</div>'
                f'<label class="field"><span>{t("ask.text")}</span><textarea name="text" rows="5" required maxlength="3900">{e(m["text"])}</textarea></label>'
                f'<div class="two"><label class="field"><span>{t("ask.call")}</span><input name="call" maxlength="12" value="{e(m["call"])}"></label>'
                f'<label class="field"><span>{t("ask.mail")}</span><input name="mail" type="email" maxlength="120" value="{e(m["mail"])}"></label></div>'
                f'<label class="tick"><input type="checkbox" name="include" value="1"{" checked" if m["include"] else ""}>'
                f'<span>{t("ask.include")}</span></label><details><summary>{t("ask.look")}</summary><pre>{e(self.attachment())}</pre></details>'
                f'<div class="foot"><a class="quiet" href="/">{t("back")}</a><div class="right">{save}'
                f'<button class="primary">{t("ask.send")}</button></div></div>')
        example = self.note("warn", t("demo.ask"), "alert") if self.wizard.backend.demo else ""
        return self.page(f'{title}<p class="sub">{t("ask.sub")}</p>{example}{error}{self.form("message", body)}')

    def day(self, iso):
        """2026-12-22T15:45:13Z -> 22-12-2026, 22.12.2026 or as it is."""
        m = re.match(r"(\d{4})-(\d\d)-(\d\d)", iso)
        sign = {"nl": "-", "de": "."}.get(self.t.lang)
        return sign.join(reversed(m.groups())) if m and sign else iso[:10]

    def about_page(self):
        t, check = self.t, ""
        if self.update.ending and not self.update.new:
            check = f'<p>{t(self.checked)}</p>' if self.checked else self.button("check", t("update.check"), "second")
        self.checked, data = "", rig_profiles.about()
        donate = (f'<p>{t("about.donate")} <a href="{e(DONATE)}" data-extern target="_blank" rel="noopener">{t("about.donate_link")}</a></p>'
                  if DONATE else "")
        return self.page(f'<h1>{t("about.title")}</h1><section class="card about"><img src="/rigready.svg" alt=""><div>'
                         f'<p><b>{t("about.version", version=self.version)}</b></p>{check}<p>{t("about.text")}</p><p>{t("about.makers")}</p>'
                         f'<p>{t("about.data", date=self.day(data["updated"]), n=data["version"]) if data["version"] else t("about.data_own")}</p>'
                         f'<p>{t("about.license")}</p><p><a href="{GITHUB}" data-extern target="_blank" rel="noopener">{t("about.code")}</a></p>{donate}'
                         f'</div></section><div class="foot"><a class="quiet" href="/">{t("back")}</a></div>')

    # -------------------------------------------------------------- actions

    def do(self, form):
        """Carry out an action. Returns the page to go to, or (file name, text) to download."""
        w, action = self.wizard, form.get("action", "")
        self.thanks = self.thanks if action == "unshared" else ""      # until the user goes on
        if action == "go" and form.get("step") in STEPS:
            if w.step == "link" and form.get("port") and w.via()[0] and not w.busy():
                w.choose_link(w.link, form["port"])
            w.go(form["step"])
        elif action == "goal" and form.get("goal") in programs.GOALS and not w.busy():
            w.choose_goal(form["goal"])
        elif action == "program" and form.get("program") in self.choices() and not w.busy():
            w.choose_program(form["program"])
        elif action == "link" and not w.busy() and self.link_possible(form.get("link")):
            w.choose_link(form["link"], form.get("port", ""))
        elif action == "lang" and form.get("lang") in rr_text.LANGUAGES:
            self.t = rr_text.Text(form["lang"])
            self.save(lang=form["lang"])
        elif action == "search" and w.step == "find":
            w.search()
        elif action == "enough":
            w.stop_search()
        elif action == "choose" and form.get("number", "").isdigit():
            w.choose(int(form["number"]))
        elif action == "nocat" and w.result:
            names = [k["name"] for k in self.known_without_cat()]
            if names and form.get("name") in names + [self.t.plain("find.digirig_other")]:
                w.choose_without_cat(form["name"])
        elif action == "digirig" and w.step == "find" and self.cable() == "digirig" and self.on_digirig():
            w.search_digirig(int(form["model"]) if form.get("model", "").isdigit() else cat.G90)
        elif action == "virtual" and w.step == "find" and w.result and form.get("port") in w.result.get("virtual", []):
            w.search_virtual(form["port"])
        elif action == "by_hand" and w.step == "find" and w.result and not w.rig and not w.via()[0]:
            w.search_by_hand(form.get("name", ""), form.get("port", ""))
        elif action == "name" and w.rig:
            w.choose_name(form.get("name", "").replace("other", ""))
        elif action == "card" and w.rig:
            w.choose_card(form.get("card", ""))
        elif action == "keying" and (form.get("answer") in ("yes", "no") or form.get("answer") == "rts" and form.get("port")):
            w.choose_keying(form["answer"] == "yes", form["port"] if form["answer"] == "rts" else "")
        elif action == "model" and form.get("model", "").isdigit():
            w.choose_model(int(form["model"]))
        elif action == "share" and self.may_share() and not w.tests.get("shared") and not w.busy():
            self.do_share(form.get("firmware", ""), form.get("call", ""))
        elif action == "again" and form.get("answer") in ("yes", "no"):
            self.do_again(form["answer"] == "yes")
        elif action == "unshared" and self.unshared and form.get("answer") in ("yes", "no"):
            self.do_unshared(form["answer"] == "yes", form.get("call", ""))
        elif action == "later" and self.update.new:
            self.update.later = self.update.new["version"]
        elif action == "update" and self.update.new:
            w.start("update", lambda: self.update.install(
                lambda part: w.tell("update.download" if part < 1 else "update.install", part if part < 1 else 0),
                lambda: w.tell("update.restart")))
        elif action == "check" and self.update.ending:
            try:
                self.checked = "" if self.update.check() else "update.none"
            except Exception as error:                     # no internet, or an answer we do not understand
                print(f"update check: {error}", flush=True)
                self.checked = "update.no_cert" if rig_https.is_certificate(error) else "update.no_check"
            return "/about"
        elif action == "restart" and not w.busy():
            w.reset()
        elif action == "real" and w.backend.demo and not w.busy():
            w.leave_example(rr_backend.Backend())
            self.start_background()
        elif w.rig and action == "menus":
            w.read_menus()
        elif w.rig and action == "control":
            w.test_control()
        elif w.rig and action == "hrd":
            w.test_hrd()
        elif w.rig and action == "sound" and form.get("direction") in ("in", "out"):      # "look" does nothing: the page reads the setting again
            w.backend.open_sound(w.rig, form["direction"])
        elif w.rig and action == "receive":
            w.test_receive()
        elif w.rig and action == "send":
            w.test_send(form.get("confirmed") == "1")
        elif action == "answer" and w.tests.get("send") and form.get("answer") in ("yes", "nopower", "no"):
            w.tests["answer"] = form["answer"]
            self.keep_unshared()
        elif action == "message":
            return self.do_message(form)
        return "/"

    def do_message(self, form):
        m = self.message = {"kind": form.get("kind") if form.get("kind") in report.KINDS else "problem",
                            "text": form.get("text", ""), "call": form.get("call", "")[:12],
                            "mail": form.get("mail", "").strip(), "include": form.get("include") == "1"}
        extra = self.attachment() if m["include"] else ""
        if form.get("save"):
            return "rigready.txt", report.full_text(m["kind"], m["text"], extra)
        self.sent = report.check(m["text"], m["mail"]) or None
        if not self.sent:
            ok, detail, self.reason = report.send(self.settings["installation"], self.version, self.t.lang, m["kind"], m["text"],
                                     m["call"], m["mail"], extra)
            print(f"message sent: {ok} {detail}", flush=True)
            self.sent = True if ok else "ask.failed"
            self.save(mail=m["mail"])
        return "/ask?result=1"

    def job(self):
        j = self.wizard.job
        text = self.t.plain(j["key"], **j["values"]) if j["key"] else ""
        found = self.wizard.found_so_far()
        return {"busy": bool(j["name"]), "text": text, "part": j["part"],
                "found": self.t.plain("find.so_far", name=found) if found else ""}


def make_server(app, port=0):
    class Handler(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass

        def host_ok(self):
            return self.headers.get("Host", "") in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}")

        def answer(self, body, kind="text/html; charset=utf-8", status=200, **headers):
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            scripts = "'self' 'unsafe-eval'" if app.window else "'self'"
            self.send_response(status)
            for k, v in {"Content-Type": kind, "Content-Length": str(len(data)), "Cache-Control": "no-store",
                         "X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
                         "Content-Security-Policy": f"default-src 'self'; script-src {scripts}; style-src 'self' 'unsafe-inline'; "
                                                    "frame-ancestors 'none'; form-action 'self'", **headers}.items():
                self.send_header(k.replace("_", "-"), v)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self.host_ok():
                return self.answer("", status=403)
            app.last_seen = time.time()
            url = urllib.parse.urlsplit(self.path)
            query = dict(urllib.parse.parse_qsl(url.query))
            name = url.path.lstrip("/")
            if name in FILES:
                with open(os.path.join(STATIC, name), "rb") as f:
                    return self.answer(f.read(), FILES[name])
            if name == "job.json":
                return self.answer(json.dumps(app.job()), "application/json")
            if name == "ping.json":
                return self.answer(json.dumps({"program": "RigReady", "update": app.update_note(app.wizard.step != "test")}), "application/json")
            if name == "ask":
                if "result" not in query:
                    app.sent = None
                    if query.get("kind") in report.KINDS:
                        app.message["kind"] = query["kind"]
                return self.answer(app.ask_page())
            if name == "about":
                return self.answer(app.about_page())
            if name == "":
                return self.answer(app.step_page())
            return self.answer("", status=404)

        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0)
            if size > 100000:
                self.close_connection = True
                return self.answer("", status=413)
            form = dict(urllib.parse.parse_qsl(self.rfile.read(size).decode("utf-8", errors="replace"), keep_blank_values=True))
            if self.path != "/do" or not self.host_ok() or not secrets.compare_digest(form.get("token", "").encode(), app.token.encode()):
                return self.answer("", status=403)
            app.last_seen = time.time()
            to = app.do(form)
            if isinstance(to, tuple):
                return self.answer(to[1], "text/plain; charset=utf-8", Content_Disposition=f'attachment; filename="{to[0]}"')
            return self.answer("", status=303, Location=to)

    class Server(http.server.ThreadingHTTPServer):
        daemon_threads = True

    return Server(("127.0.0.1", port), Handler)
