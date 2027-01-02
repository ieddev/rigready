"""
rr_wizard.py - where the user is and what was found so far. The slow work (searching, reading menus, testing) runs in a
background thread, one job at a time; the page asks for the progress.
"""

import threading
import traceback

import programs
import rig_cat as cat
import rig_usb as usb
import rig_via as via

STEPS = ("goal", "link", "find", "menus", "test", "card")


class Wizard:
    def __init__(self, backend):
        self.backend = backend
        self.lock = threading.Lock()
        self.job = {"name": "", "key": "", "values": {}, "part": 0.0}
        self.programs = []
        self.closing = False
        self.goal = self.program = ""                      # nothing chosen beforehand
        self.link = "direct"                               # or "hrd" or "flrig": the program goes through that one. One of VIA: that
        self.by_hand = ("", "")                            # what the user chose: (name of the transceiver, port)
        self.via_port = {}                                 # program controls the transceiver already, and we go through it too
        self.reset()

    def reset(self):
        """Another transceiver. The goal and the program stay as they were."""
        self.step, self.furthest = "goal", 0
        self.forget_rig()

    def leave_example(self, backend):
        """From the simulated transceiver to the real one: nothing that was found or tested counts any more."""
        self.backend = backend
        self.reset()
        if self.program:                                   # straight to the search; otherwise first choose the goal
            self.go("link")
            self.go("find")

    def forget_rig(self):
        self.result, self.rig, self.menus, self.tests, self.attempts, self.enough = None, None, None, {}, [], False

    def choose_goal(self, goal):
        if goal != self.goal:                              # other menus and another mode count
            self.goal, self.program, self.link = goal, "", "direct"
            if self.rig and cat.no_cat(self.rig):          # chosen from the list of that goal
                self.rig = None
            self.step, self.menus, self.tests, self.furthest = "goal", None, {}, min(self.furthest, STEPS.index("find"))
            self.check_via()

    def choose_program(self, program):
        self.program = program
        if self.link not in programs.links(program):
            self.link = "direct"
        self.check_via()

    def choose_link(self, link, port=""):
        """port: where that program listens, if the user changed it."""
        self.link = link
        if link in programs.VIA and str(port).isdigit() and 0 < int(port) < 65536:
            self.via_port[link] = int(port)
        self.check_via()

    def via(self):
        """(program, port) of the program that controls the transceiver already, or ("", 0)."""
        name = programs.VIA.get(self.link, "")
        return name, name and self.via_port.get(self.link, via.PORTS[name])

    def check_via(self):
        """A transceiver that was found another way than the user wants now does not count any more."""
        name, port = self.via()
        if self.result and self.result.get("via", ("", 0)) != (name, port):
            self.forget_rig()
            self.furthest = min(self.furthest, STEPS.index("link"))

    # ------------------------------------------------------------------ steps

    def may(self, step):
        """Can the user go to this step already?"""
        if step in ("menus", "test", "card") and not self.known():
            return False
        return STEPS.index(step) <= self.furthest

    def known(self):
        """Do we know which transceiver it is, and how it is keyed? Some answer the same way as another; then the user tells first."""
        return bool(self.rig) and not self.rig.get("unsure") and not (self.asks_keying() and self.rig.get("self_keying") is None)

    def asks_keying(self):
        """Could something else than CAT key the transceiver: the interface itself as soon as there is sound, like a SignaLink, or RTS on a
        second port, like a microHAM? Only with a separate cable for CAT; and nobody but the user can tell, because a SignaLink looks
        like any other sound card. Not for AX25Chat, which cannot use CAT for the frequency only."""
        return bool(self.rig and self.result and not self.rig.get("via") and self.program != "ax25chat" and (self.ptt_ports() or self.rig.get("guessed")
                    and self.rig["card"] in cat.loose_cards(self.result["groups"])))

    def ptt_ports(self):
        """The other virtual ports of a transceiver behind one: in the Router of microHAM PTT has a port of its own."""
        return [p for p in self.result.get("virtual", []) if p != self.rig["port"]] if self.rig.get("kind") == "virtual" else []

    def self_keying(self):
        return self.asks_keying() and bool(self.rig.get("self_keying"))

    def ptt_port(self):
        """The port on which RTS transmits, if that is another one than the port for CAT; otherwise ''."""
        return self.asks_keying() and self.rig.get("ptt_port") or ""

    def go(self, step):
        i = STEPS.index(step)
        if self.busy() or i > self.furthest + 1 or (i > 0 and not self.program) or (i > 2 and not self.known()):
            return
        self.step, self.furthest = step, max(i, self.furthest)
        if step == "link":
            self.programs = self.backend.programs()
        if step == "menus" and not self.menus:
            self.read_menus()

    # ------------------------------------------------------------------ jobs

    def busy(self):
        return bool(self.job["name"])

    def start(self, name, work):
        with self.lock:
            if self.busy():
                return False
            self.job = {"name": name, "key": "", "values": {}, "part": 0.0}

        def run():
            try:
                self.tests.pop("crash", None)
                work()
            except Exception:                              # never leave the page waiting
                traceback.print_exc()
                self.tests["crash"] = traceback.format_exc()[-1500:]
            finally:
                self.job = {"name": "", "key": "", "values": {}, "part": 0.0}
        self.thread = threading.Thread(target=run, name=name)     # not a daemon: a running test finishes properly
        self.thread.start()
        return True

    def tell(self, key="", part=0.0, **values):
        if self.closing:                                   # the program is being closed: stop searching or listening
            raise SystemExit
        self.job = dict(self.job, key=key, values=values, part=part)

    def search(self):
        def work():
            self.forget_rig()
            self.furthest = STEPS.index("find")
            self.tell("find.usb")
            self.programs = self.backend.programs()

            def progress(port, model, baud):
                self.tell("find.trying", port=usb.short_port(port), model=model, baud=baud)
                return self.enough
            name, port = self.via()
            result = self.backend.find_via(name, port, self.attempts, lambda *_: self.tell("find.via_busy", program=programs.VIA_NAMES[name])
                                           ) if name else self.backend.find(self.attempts, progress)
            self.result = dict(result, via=(name, port))
            if result["rigs"]:
                self.rig = result["rigs"][0]
        return self.start("find", work)

    def found_so_far(self):
        """Name of the transceiver that was found while the search goes on, or ''."""
        if self.job["name"] != "find" or self.result:      # with a result it is _search_more()
            return ""
        return next(("Yaesu" if a["model"] in cat.FAMILY else a["name"] for a in list(self.attempts) if a["hz"] and a.get("name")), "")

    def stop_search(self):
        """The user does not want to wait for the other ports."""
        self.enough = bool(self.found_so_far())

    def choose(self, number):
        if self.result and 0 <= number < len(self.result["rigs"]) and not self.busy():
            self.rig, self.menus, self.tests = self.result["rigs"][number], None, {}
            self.furthest = STEPS.index("find")

    def choose_model(self, model):
        """The user tells which of the transceivers that answer the same way it is."""
        if self.rig and self.rig["model"] in cat.FAMILY and model in cat.FAMILY and not self.busy():
            self.rig.update(model=model, name=cat.FAMILY[model], unsure=False)
            self.menus, self.tests = None, {}
            self.furthest = STEPS.index("find")

    def choose_name(self, name):
        """The user tells which transceiver the other program controls, because that does not tell itself. Name "": not in the list."""
        if self.rig and self.rig.get("via") and not self.busy() and (not name or name in via.models()):
            self.rig.update(model=via.models().get(name, 0), name=name or "Transceiver (CAT4OM)", unsure=False, card=via.likely_card(self.result["groups"], name))
            self.menus, self.tests = None, {}
            self.furthest = STEPS.index("find")

    def cards(self):
        """The sound cards to choose from, if nothing tells which one belongs to the transceiver."""
        if not self.rig or not self.rig.get("guessed"):
            return []
        return via.cards(self.result["groups"]) if self.rig.get("via") else cat.loose_cards(self.result["groups"])

    def choose_card(self, card):
        """The user tells which sound card belongs to a transceiver on a separate CAT cable."""
        if card in self.cards() and not self.busy():
            self.rig["card"] = card
            for test in ("receive", "send", "answer"):
                self.tests.pop(test, None)

    def choose_keying(self, by_itself, port=""):
        """The user tells whether the interface keys the transceiver by itself, or RTS on this port does. Menus and reception have
        nothing to do with that."""
        if self.asks_keying() and not self.busy() and (not port or port in self.ptt_ports()):
            self.rig.update(self_keying=by_itself, ptt_port=port)
            for test in ("send", "answer", "shared"):
                self.tests.pop(test, None)

    def search_digirig(self, model):
        """The user tells that a Xiegu G90, or an FT-817, 818, 857 or 897, hangs on the DigiRig: look for it there."""
        return self._search_more(lambda progress: self.backend.find_on_digirig(self.result, self.attempts, progress, model))

    def search_virtual(self, port):
        """The user tells which virtual port of another program (microHAM Router) leads to the CAT of the transceiver."""
        return self._search_more(lambda progress: self.backend.find_on_virtual(self.result, port, self.attempts, progress))

    def search_by_hand(self, name, port):
        """The user tells which transceiver it is and on which port, because the search found nothing."""
        self.by_hand = (name, port)
        return self._search_more(lambda progress: self.backend.find_by_hand(self.result, name, port, self.attempts, progress))

    def _search_more(self, find):
        def work():
            self.programs = self.backend.programs()
            rig = find(lambda port, model, baud: self.tell("find.trying", port=usb.short_port(port), model=model, baud=baud))
            if rig:
                self.rig, self.menus, self.tests, self.furthest = rig, None, {}, STEPS.index("find")
        return bool(self.result) and self.start("find", work)

    def choose_without_cat(self, name):
        """The user tells which transceiver hangs on the DigiRig or AIOC."""
        rig = cat.without_cat(self.result, name) if self.result and not self.busy() else None
        if rig:
            self.rig, self.menus, self.tests, self.link = rig, None, {}, "direct"      # nothing for HRD to control
            self.furthest = STEPS.index("find")

    def read_menus(self):
        def work():
            self.menus = self.backend.menus(self.rig, self.goal)
        return self.start("menus", work)

    def test_control(self):
        def work():
            self.tests["control"] = self.backend.status(self.rig)
        return self.start("control", work)

    def test_receive(self):
        def work():
            if not self.rig["card"]:
                self.tests["receive"] = {"result": "no_card"}
                return
            enhanced = self.backend.enhancements(self.rig)["in"]
            self.tests["receive"] = self.backend.listen(
                self.rig, lambda part, db: self.tell("test.level", part, db=round(db)), self._fm())
            if enhanced:                                   # the level only counts for this setting of Windows
                self.tests["receive"]["enhancements"] = enhanced
        return self.start("receive", work)

    def _fm(self):
        """Is the transceiver (meant to be) on FM? Without CAT it always is; otherwise the frequency tells."""
        hz = (self.tests.get("control") or {}).get("hz") or self.rig.get("hz") or 0
        return cat.no_cat(self.rig) or programs.modes(self.goal, hz)[0] == "PKTFM"

    def receive_outdated(self):
        """Was the sound tested with the Audio enhancements of Windows on, and are they off now? Then the level is another one."""
        return ((self.tests.get("receive") or {}).get("enhancements") in ("on", "default")
                and self.backend.enhancements(self.rig)["in"] == "off")

    def test_hrd(self):
        def work():
            self.programs = self.backend.programs()
            self.tests["hrd"] = self.backend.hrd(self.rig)
        return self.start("hrd", work)

    def test_send(self, confirmed):
        """Only after the tick, only in the right mode and only in an amateur band."""
        def work():
            self.tests.pop("answer", None)
            self.tests.pop("send", None)                   # no question about the previous time
            self.tell("test.sending")
            self.tests["send"] = self._send(confirmed)
        return self.start("send", work)

    def _send(self, confirmed):
        if not confirmed:
            return {"error": "need_confirm"}
        if not self.rig["card"]:
            return {"error": "no_card"}
        if cat.no_cat(self.rig):                           # we cannot see the frequency; the user ticked that it is right
            return self._sent()
        status = self.backend.status(self.rig)
        if "error" in status:
            return status
        self.tests["control"] = status
        if status["mode"] not in programs.modes(self.goal, status["hz"]):
            return {"error": "not_mode", "mode": status["mode"], "hz": status["hz"]}
        if not cat.in_band(status["hz"]):
            return {"error": "not_band", "hz": status["hz"]}
        return self._sent()

    def _sent(self):
        result = self.backend.send(self.rig, self.self_keying())
        if result.get("error"):
            return result
        # Uncertain whether it stopped is always worth a warning, also if the command itself seemed to fail
        return dict(result, error="" if result["ok"] and result["off"] else
                    "stuck" if not result["off"] else "lost" if result.get("lost") else "not_keyed")
