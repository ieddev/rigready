"""The screens: texts in all languages, the whole wizard over HTTP, and above all: when it may and may not transmit."""

import hashlib
import http.client
import io
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.parse
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "app"), os.path.join(HERE, "..", "common")]
os.environ["RIGREADY_FOLDER"] = tempfile.mkdtemp()

import companions  # noqa: E402
import program_sstv as sstv  # noqa: E402
import program_wsjtx as wsjtx  # noqa: E402
import programs  # noqa: E402
import rig_cat as cat  # noqa: E402
import rr_backend  # noqa: E402
import rr_again  # noqa: E402
import rr_report as report  # noqa: E402
import rr_text  # noqa: E402
import rr_update  # noqa: E402
import rr_web  # noqa: E402
from rr_wizard import Wizard  # noqa: E402

rr_backend.Demo.pause = 0.01


class TestTexts(unittest.TestCase):
    def test_languages_are_complete(self):
        texts = {x: rr_text.load(x) for x in rr_text.LANGUAGES}
        for lang in ("en", "de"):
            self.assertEqual(set(texts[lang]), set(texts["nl"]), lang)
            for key, text in texts[lang].items():
                self.assertEqual(sorted(re.findall(r"{\w+}", text)), sorted(re.findall(r"{\w+}", texts["nl"][key])), f"{lang} {key}")
                self.assertEqual(text.count("**"), texts["nl"][key].count("**"), f"{lang} {key}")

    def test_used_texts_exist(self):
        texts = rr_text.load("nl")
        for file in ("rr_web.py", "rr_report.py", "rr_wizard.py"):
            with open(os.path.join(HERE, "..", "app", file), encoding="utf-8") as f:
                code = f.read()
            for key in re.findall(r'"((?:goal|link|find|busy|menus|test|card|hrd|ask|about|nav|update|crash|sstv|packet|flrig|with|share|again)\.[a-z_0-9]+)"(?! \+)', code):
                self.assertIn(key, texts, file)

    def test_values_are_escaped(self):
        self.assertIn("&lt;b&gt;", rr_text.Text("nl")("find.found", name="<b>"))
        self.assertEqual(rr_text.Text("de").mhz(144174000), "144,174 MHz")
        self.assertEqual(rr_text.Text("en").mhz(7000000), "7.000 MHz")


class Site(unittest.TestCase):
    demo = "ft991a"

    def setUp(self):
        self.wizard = Wizard(rr_backend.Demo(self.demo))
        self.app = rr_web.App(self.wizard, "0.0")
        self.app.t = rr_text.Text("nl")
        self.server = rr_web.make_server(self.app)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def request(self, method, path, body=None, host=None):
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            c.request(method, path, body, {"Host": host or f"127.0.0.1:{self.server.server_port}"})
            r = c.getresponse()
            return r.status, r.read().decode()
        finally:
            c.close()

    def page(self, path="/"):
        self.wait()
        status, text = self.request("GET", path)
        self.assertEqual(status, 200)
        return text

    def do(self, action, **fields):
        fields.setdefault("token", self.app.token)
        return self.request("POST", "/do", urllib.parse.urlencode({"action": action, **fields}))[0]

    def wait(self):
        end = time.time() + 5
        while self.wizard.busy() and time.time() < end:
            time.sleep(0.01)
        self.assertFalse(self.wizard.busy())

    def choose(self, program="wsjtx"):
        self.do("goal", goal=programs.PROGRAMS[program]["goal"])
        self.do("program", program=program)

    def until_test(self, program="wsjtx"):
        self.choose(program)
        self.do("go", step="link")
        self.do("go", step="find")
        self.do("search")
        self.wait()
        self.do("go", step="menus")
        self.wait()
        self.do("go", step="test")


class TestAudioEnhancements(Site):
    def test_warns_also_with_a_good_level(self):
        self.until_test()
        page = self.page()
        self.assertIn("Zet Audioverbeteringen van Windows uit", page)
        self.assertIn("zwakke signalen", page)
        self.do("receive")
        self.wait()
        self.assertIn("Het geluid komt goed binnen", self.page())
        self.assertIn("Audioverbeteringen van Windows uit", self.page())
        self.assertIn("Audio enhancements in Windows: in default, out default", self.app.attachment())
        self.do("sound", direction="in")                   # the demo then has it off
        self.assertIn("bij uitvoer (zenden)", self.page())
        self.assertNotIn("Invoer in Windows openen", self.page())
        self.do("sound", direction="out")
        page = self.page()
        self.assertNotIn("Audioverbeteringen van Windows uit", page)
        self.assertIn("Test ontvangen opnieuw", page)
        self.do("go", step="card")
        self.assertRegex(self.page(), "Nog niet getest: [^<]*ontvangen")
        self.do("go", step="test")
        self.do("receive")
        self.wait()
        self.assertNotIn("Test ontvangen opnieuw", self.page())

    def test_no_advice_about_the_level_before_it_is_off(self):
        self.until_test()
        backend = self.wizard.backend
        for state, result, there, not_there in (
                ("on", "soft", "Dit niveau zegt nog niets", "uitgangsniveau"), ("on", "loud", "Dit niveau zegt nog niets", "vervormd"),
                ("default", "soft", "Is er geen keuze Audioverbeteringen, dan geldt dit: Het geluid is zacht", "bij Systeem, Geluid ook"),
                ("off", "soft", "uitgangsniveau", "Audioverbeteringen"), (None, "soft", "Audioverbeteringen uit voor deze microfoon", "Dit niveau")):
            backend.enhanced = {"in": state, "out": "off"}
            backend.listen = lambda rig, progress, fm=False: {"result": result, "db": 5, "peak": 1}
            self.do("receive")
            self.wait()
            shown = re.search('<p class="outcome.*?</p>', self.page()).group()
            self.assertIn(there, shown, (state, result))
            self.assertNotIn(not_there, shown, (state, result))

    def test_card_of_the_output(self):
        self.until_test()
        self.wizard.backend.enhancements = lambda rig: {"in": "off", "out": "on"}
        page = self.page()
        self.assertIn("Ze staan nu aan bij uitvoer (zenden)", page)
        self.assertNotIn("zwakke signalen", page)


class TestLeaveExample(Site):
    """The example must not pass for a real search, and there is a way out of it."""
    def leave(self):
        with mock.patch.object(self.app, "start_background") as start, \
                mock.patch.object(rr_backend.Backend, "programs", return_value=[]):
            self.do("real")
            page = self.page()
        return start.call_count, page

    def test_to_the_search(self):
        self.until_test()
        self.assertIn("Dit is het voorbeeld", self.page())
        self.assertIn("Je zit in het voorbeeld", self.page("/ask"))
        self.assertTrue(self.app.attachment().startswith("EXAMPLE"))
        started, page = self.leave()
        self.assertEqual(started, 1)
        self.assertNotIn("voorbeeld", page.lower())
        self.assertEqual((self.wizard.step, self.wizard.rig, self.wizard.tests), ("find", None, {}))
        self.assertEqual(self.wizard.program, "wsjtx")
        self.assertFalse(self.wizard.may("menus"))
        self.assertIs(type(self.wizard.backend), rr_backend.Backend)
        self.assertNotIn("voorbeeld", self.page("/ask").lower())
        self.assertNotIn("EXAMPLE", self.app.attachment())
        self.assertEqual(self.leave()[0], 0, "only once")

    def test_without_a_program_first_the_goal(self):
        self.leave()
        self.assertEqual(self.wizard.step, "goal")

    def test_update_does_not_go_back_to_the_example(self):
        update = rr_update.Update("0.1")
        update.ending = ".deb"
        with mock.patch.object(update, "download", return_value="x.deb"), mock.patch.object(rr_update, "install_deb"), \
                mock.patch.object(rr_update.time, "sleep"), mock.patch.object(rr_update.os, "execv") as start, \
                mock.patch.object(sys, "argv", ["rigready", "--demo", "ft991a", "--browser"]):
            update.install(lambda part: None, lambda: None)
        self.assertEqual(start.call_args[0][1], ["/usr/bin/rigready", "--browser"])


class TestKnobs(Site):
    """The buttons outside the menu are only read in the mode that the goal needs."""
    def shown(self, goal, **found):
        self.wizard.goal, self.wizard.rig = goal, {"model": 1035, "name": "Yaesu FT-991A", "hz": found["hz"]}
        self.wizard.menus = {"known": True, "checked": [], "knobs": [], "error": "", "programs": [], "detail": "", **found}
        self.wizard.program, self.wizard.step, self.wizard.furthest = "wsjtx", "menus", 3
        return self.page()

    def test_other_mode(self):
        page = self.shown("FT8", mode="USB", hz=14074000)
        self.assertIn("nog niet uitgelezen", page)
        self.assertIn("Zet hem op DATA-USB", page)

    def test_not_for_fm_or_without_answer(self):
        self.assertNotIn("nog niet uitgelezen", self.shown("Packet", mode="PKTFM", hz=144925000))
        self.assertNotIn("nog niet uitgelezen", self.shown("FT8", mode="", hz=0))

    def test_ic9700_in_fm(self):
        self.shown("Packet", mode="PKTUSB", hz=144925000)
        self.wizard.rig.update(model=3081, name="Icom IC-9700")
        self.assertIn("Zet hem op FM-D", self.page())
        self.wizard.menus = self.wizard.backend.menus(self.wizard.rig, "Packet")
        page = self.page()
        for text in ("TSQL", "FIL1", "DUP"):
            self.assertIn(text, page)
        self.assertNotIn("FILTER (BW)", page)

    def test_not_shared(self):
        self.until_test()
        self.assertTrue(self.wizard.menus["knobs"])
        self.assertIn("DNF (BC0)", self.app.attachment())
        self.assertNotIn("BC0", self.app.to_share()["menus"], "the server only takes menus")


class TestWizard(Site):
    def test_whole_round(self):
        page = self.page()
        self.assertIn("Wat wil je gaan doen?", page)
        self.assertNotIn("WSJT-X", page, "the programs come after the goal")
        self.assertNotIn('"tile on"', page, "nothing is chosen beforehand")
        self.do("go", step="link")
        self.assertEqual(self.wizard.step, "goal", "not without a program")
        self.do("goal", goal="FT8")
        page = self.page()
        self.assertIn("WSJT-Z", page)
        self.assertIn('<button class="primary" disabled>', page)
        self.do("program", program="wsjtx")
        self.do("go", step="link")
        self.assertIn("We zien geen ander programma", self.page())
        self.do("go", step="find")
        self.assertIn("Sluit een antenne of dummyload aan", self.page())
        self.do("search")
        self.assertIn("Voorbeeld, geen echte set: Yaesu FT-991A", self.page())
        self.do("go", step="menus")
        page = self.page()
        self.assertIn("2 instellingen staan anders", page)
        self.assertLess(page.index("DNF"), page.index("WIDTH"), "also for the buttons")
        self.assertLess(page.index("070 DATA IN SELECT"), page.index("062 DATA MODE"), "what must change comes first")
        self.do("menus")
        self.assertIn("Alles staat goed", self.page())
        self.do("go", step="test")
        self.do("control")
        self.assertIn("14,074 MHz, DATA-USB", self.page())
        self.do("receive")
        self.assertIn("Het geluid komt goed binnen", self.page())
        self.do("send", confirmed="1")
        self.assertIn("Ging je set zenden?", self.page())
        self.do("answer", answer="yes")
        self.do("go", step="card")
        page = self.page()
        for text in ("Yaesu FT-991", "COM5", "38400", "Data/Pkt", "Fake It"):
            self.assertIn(f"<b>{text}</b>", page)
        self.assertNotIn("Nog niet getest", page)
        self.do("lang", lang="de")
        self.assertIn("Das trägst du in WSJT-X ein", self.page())

    def test_cannot_skip_the_search(self):
        for step in ("menus", "test", "card"):
            self.do("go", step=step)
        self.assertEqual(self.wizard.step, "goal")

    def test_card_says_what_was_not_tested(self):
        self.until_test()
        self.do("go", step="card")
        page = self.page()
        self.assertIn("Nog niet getest: besturing, ontvangen, zenden", page)
        self.assertIn("nog menu&#x27;s anders", page)


class TestBusy(Site):
    demo = "busy"

    def test_busy_then_found(self):
        self.choose("ws")
        self.do("go", step="link")
        page = self.page()
        self.assertIn("Nu open: Ham Radio Deluxe.", page)
        self.assertIn("Alleen WS<", page)
        self.do("go", step="find")
        self.do("search")
        page = self.page()
        self.assertIn("COM5 is bezet", page)
        self.assertIn("Waarschijnlijk door Ham Radio Deluxe", page)
        self.do("search")
        self.assertIn("Gevonden", self.page())


def release(tag, content=b"new", **more):
    names = (f"RigReady-setup-{tag[1:]}.exe", f"rigready_{tag[1:]}_all.deb")
    return {"tag_name": tag, "draft": False, "prerelease": True, "assets": [
        {"name": n, "size": len(content), "digest": "sha256:" + hashlib.sha256(content).hexdigest(),
         "browser_download_url": f"{rr_update.FILES}{tag}/{n}"} for n in names], **more}


class TestEnough(Site):
    def test_stop_waiting_for_an_interface_without_a_set(self):
        """The FT-991A answered; an SCU-17 beside it is still being tried."""
        step, stopped, real = threading.Event(), [], self.wizard.backend.find
        self.addCleanup(step.set)

        def find(attempts, progress):
            attempts.append({"port": "COM3", "model": 1040, "baud": 38400, "hz": None, "seconds": 4})
            progress("COM3", 1040, 38400)
            step.wait(5)
            step.clear()
            attempts.append({"port": "COM7", "model": 1040, "baud": 38400, "hz": 14074000, "seconds": 1, "name": "Yaesu FT-991A"})
            while not stopped:
                if progress("COM3", 1040, 19200):
                    stopped.append(True)
                step.wait(.02)
            return real([], lambda *a: None)
        self.choose()
        self.do("go", step="link")
        self.do("go", step="find")
        with mock.patch.object(self.wizard.backend, "find", find):
            self.do("search")
            self.assertIn("data-found hidden", self.request("GET", "/")[1])
            self.do("enough")                              # nothing found yet: go on searching
            self.assertFalse(self.wizard.enough)
            step.set()
            end = time.time() + 5
            while not self.wizard.found_so_far() and time.time() < end:
                time.sleep(.01)
            self.assertIn("FT-991A", json.loads(self.request("GET", "/job.json")[1])["found"])
            text = self.request("GET", "/")[1]
            self.assertNotIn("data-found hidden", text)
            self.assertIn('value="enough"', text)
            self.assertFalse(stopped)
            self.do("enough")
            self.wait()
        self.assertTrue(stopped)
        self.assertTrue(self.wizard.rig)
        self.assertEqual(self.app.job()["found"], "")


class TestUpdate(Site):
    def setUp(self):
        super().setUp()
        self.releases, self.content = [release("v0.9"), release("v0.10"), release("v0.2"), release("v9.0", draft=True)], b"new"
        p = mock.patch.object(rr_update, "get", lambda url, timeout=0: io.BytesIO(
            json.dumps(self.releases).encode() if url == rr_update.RELEASES else self.content))
        p.start()
        self.addCleanup(p.stop)
        self.app.update = rr_update.Update("0.9", ".deb")

    def test_which_is_newer(self):
        """Also releases marked as test version count, and 0.10 comes after 0.9."""
        for version, newer in (("0.9", "0.10"), ("0.10", None), ("0.11-test.3", None), ("0.10-test.3", "0.10")):
            found = rr_update.Update(version, ".exe").check()
            self.assertEqual(found and found["version"], newer, version)
        self.assertTrue(rr_update.Update("0.9", ".exe").check()["name"].endswith(".exe"))

    def test_only_our_own_files_with_a_checksum(self):
        self.releases = [release("v0.10"), release("v0.11")]
        self.releases[0]["assets"][1]["browser_download_url"] = "https://example.org/rigready_0.10_all.deb"
        del self.releases[1]["assets"][1]["digest"]
        self.assertIsNone(self.app.update.check())

    def test_not_for_source_code(self):
        self.assertEqual(rr_update.kind(), "")
        self.app.update = rr_update.Update("0.9")
        self.assertNotIn("Controleren op updates", self.page("/about"))

    def test_popup_later_and_bar(self):
        self.assertNotIn("<dialog", self.page())
        self.do("check")
        self.assertIn("<dialog", self.page())
        self.assertIn("<dialog", json.loads(self.page("/ping.json"))["update"])
        self.assertNotIn("<dialog", self.page("/ask"))
        self.do("later")
        page = self.page()
        self.assertNotIn("<dialog", page)
        self.assertIn("RigReady 0.10 staat klaar", page)

    def test_about_says_up_to_date_or_no_internet(self):
        self.releases = []
        self.do("check")
        self.assertIn("Je hebt de nieuwste versie", self.page("/about"))
        with mock.patch.object(rr_update, "get", side_effect=OSError("offline")):
            self.do("check")
        self.assertIn("Controleren lukte niet", self.page("/about"))
        bad = urllib.error.URLError(ssl.SSLCertVerificationError(1, "certificate has expired"))
        with mock.patch.object(rr_update, "get", side_effect=bad):
            self.do("check")
        self.assertIn("certificaat", self.page("/about"))

    def test_donate(self):
        """Without an address nothing; with one a link that opens in the normal browser."""
        with mock.patch.object(rr_web, "DONATE", ""):
            self.assertNotIn("PayPal", self.page("/about"))
        with mock.patch.object(rr_web, "DONATE", "https://www.paypal.com/example?a=1&b=2"):
            page = self.page("/about")
        self.assertIn('<a href="https://www.paypal.com/example?a=1&amp;b=2" data-extern target="_blank" rel="noopener">Doneren via PayPal</a>', page)
        self.assertIn("blijft gratis", page)

    def update(self, code, pkexec="/usr/bin/pkexec"):
        self.do("check")
        ran = []

        def run(cmd, **_):
            with open(cmd[-1], "rb") as f:
                ran.append((cmd[:-1], f.read()))
            return mock.Mock(returncode=code, stdout="", stderr="")
        with mock.patch.object(rr_update.subprocess, "run", run), mock.patch.object(rr_update.shutil, "which", return_value=pkexec), \
                mock.patch.object(rr_update.time, "sleep"), mock.patch.object(rr_update.os, "execv") as start:
            self.do("update")
            page = self.page()
        return ran, start.called, page

    def test_install_and_start_again(self):
        ran, started, _ = self.update(0)
        self.assertEqual(ran, [(["pkexec", "apt-get", "install", "-y", "--no-remove"], b"new")])
        self.assertTrue(started)

    def test_password_cancelled_or_impossible(self):
        _, started, page = self.update(126)
        self.assertFalse(started)
        self.assertIn("Er is niets veranderd", page)
        for code, pkexec in ((127, "/usr/bin/pkexec"), (0, None)):
            _, started, page = self.update(code, pkexec)
            self.assertFalse(started)
            self.assertRegex(page, r"sudo apt install \S+rigready_0\.10_all\.deb")

    def test_wrong_file_is_never_installed(self):
        self.content = b"something else"
        ran, started, page = self.update(0)
        self.assertEqual((ran, started), ([], False))
        self.assertIn("klopt niet", page)


class TestMenus(Site):
    demo = "ic7300"

    def test_explanation_names_the_chosen_program(self):
        for program, name in (("jtdx", "JTDX"), ("mshv", "MSHV")):
            self.choose(program)
            for step in ("link", "find"):
                self.do("go", step=step)
            self.do("search")
            self.wait()
            self.do("go", step="menus")
            page = self.page()
            self.assertIn(f"{name} laat de set zenden via CAT", page)
            self.assertNotIn("WSJT-X", page)
            self.assertNotIn("{program}", page)
            self.wizard.reset()


class TestCrash(Site):
    def test_own_mistake_is_not_no_transceiver(self):
        find = self.wizard.backend.find
        self.wizard.backend.find = mock.Mock(side_effect=PermissionError(13, "Permission denied"))
        self.choose()
        self.do("go", step="link")
        self.do("go", step="find")
        with mock.patch("traceback.print_exc"):
            self.do("search")
            page = self.page()
        self.assertIn("Er ging iets mis in RigReady zelf", page)
        self.assertNotIn("Geen set gevonden", page)
        self.assertIn("PermissionError", self.page("/ask?kind=problem"))
        self.wizard.backend.find = find
        self.do("search")
        page = self.page()
        self.assertIn("Gevonden", page)
        self.assertNotIn("Er ging iets mis", page)


class TestSafety(Site):
    def test_only_with_token_and_own_host(self):
        self.until_test()
        with mock.patch.object(self.wizard.backend, "send") as send:
            self.assertEqual(self.do("send", confirmed="1", token="wrong"), 403)
            body = urllib.parse.urlencode({"action": "send", "confirmed": "1", "token": self.app.token})
            self.assertEqual(self.request("POST", "/do", body, host="evil.example")[0], 403)
            self.assertEqual(self.request("GET", "/", host="evil.example")[0], 403)
            self.assertEqual(self.request("GET", "/do?" + body)[0], 404)
            self.wait()
            send.assert_not_called()

    def refuse(self, expected, status=None, confirmed="1", card="USB Audio CODEC"):
        self.until_test()
        self.wizard.rig["card"] = card
        with mock.patch.object(self.wizard.backend, "send") as send, \
                mock.patch.object(self.wizard.backend, "status", return_value=status or {"hz": 14074000, "mode": "PKTUSB"}):
            self.do("send", confirmed=confirmed)
            self.assertIn(expected, self.page())
            send.assert_not_called()

    def test_not_without_tick(self):
        self.refuse("Zet eerst het vinkje", confirmed="")

    def test_not_in_another_mode(self):
        self.refuse("je set staat op FM. Zet hem op DATA-USB", {"hz": 14074000, "mode": "FM"})

    def test_not_outside_amateur_bands(self):
        self.refuse("27,235 MHz ligt niet in een amateurband", {"hz": 27235000, "mode": "PKTUSB"})

    def test_not_without_sound_card(self):
        self.refuse("geen geluidskaart gevonden", card="")

    def test_not_when_the_port_is_busy(self):
        self.refuse("COM5 is bezet", {"error": "port_busy", "programs": ["WSJT-X"], "detail": ""})

    def test_no_sound_no_transmission(self):
        with mock.patch.object(rr_backend.audio, "available", return_value=False), mock.patch.object(rr_backend.cat, "key") as key:
            self.assertEqual(rr_backend.Backend().send({"card": "x"})["error"], "unavailable")
            key.assert_not_called()

    def test_warns_if_it_may_still_transmit(self):
        for ok in (True, False):
            self.until_test()
            with mock.patch.object(self.wizard.backend, "send", return_value={"ok": ok, "off": False, "detail": ""}):
                self.do("send", confirmed="1")
                self.assertIn("Zendt hij nog, zet hem dan uit", self.page())


class TestSharing(Site):
    """Only after a real transmission that the user saw, only after a click, and nothing about the user."""

    def tested(self, answer="yes", program="wsjtx"):
        self.until_test(program)
        self.do("control")
        self.wait()
        self.do("send", confirmed="1")
        self.wait()
        self.assertNotIn("Deel mijn", self.page())
        self.do("answer", answer=answer)
        return self.page()

    def test_shows_the_power_meter(self):
        page = self.tested("nopower")                      # the ALC of the example moves, so it is not DT GAIN
        self.assertIn("ongeveer 10% aan", page)
        self.assertIn("op PO staat", page)
        self.assertNotIn("DT GAIN", page)
        self.assertNotIn("te weinig geluid", page)
        self.wizard.tests["send"]["meters"]["power"] = 0.0
        self.assertIn("bleef op nul", self.page())
        self.assertIn("te weinig geluid", self.page())

    def test_dt_gain_of_the_ft991(self):
        page = self.tested("nopower")
        self.assertEqual((self.wizard.rig["model"], self.wizard.tests["control"]["mode"]), (1035, "PKTUSB"))
        self.wizard.tests["send"]["meters"].update(alc=0.0, power=0.094)
        self.assertIn("DT GAIN", self.page())
        self.assertIn("ongeveer 9% aan", self.page())
        self.wizard.tests["send"].pop("meters")
        self.assertIn("DT GAIN", self.page())
        self.wizard.tests["control"]["mode"] = "PKTFM"
        self.assertNotIn("DT GAIN", self.page())
        self.wizard.tests["control"]["mode"], self.wizard.rig["model"] = "PKTUSB", 1037
        self.assertNotIn("DT GAIN", self.page())

    def test_not_if_it_did_not_work(self):
        for answer in ("no", "nopower"):
            self.assertNotIn("Deel mijn", self.tested(answer))
        with mock.patch.object(report, "share") as share:
            self.do("share")
        share.assert_not_called()

    def test_packet_is_reported_by_ax25chat(self):
        page = self.tested(program="ax25chat")
        self.assertNotIn("Deel mijn", page)
        self.assertIn("AX25Chat vraagt er vanzelf om", page)
        self.assertNotIn('value="share"', page)
        self.assertNotIn("vraagt er vanzelf om", self.tested("nopower", "ax25chat"))

    def test_example_sends_nothing(self):
        self.tested()
        with mock.patch.object(report.urllib.request, "urlopen") as urlopen:
            self.do("share")
        urlopen.assert_not_called()
        self.assertIn("Bedankt voor het delen", self.page())

    def test_what_is_sent(self):
        page = self.tested()
        self.assertIn("Deel mijn", page)
        self.wizard.backend.demo = ""
        self.wizard.rig.update(detail="ID0670")
        sent = []

        def urlopen(request, timeout):
            sent.append((request.full_url, json.loads(request.data)))
            answer = mock.MagicMock()
            answer.__enter__.return_value.read.return_value = b'{"ok": true}'
            return answer
        with mock.patch.object(report.urllib.request, "urlopen", side_effect=urllib.error.URLError("offline")):
            self.do("share")
        self.assertIn("Delen lukte niet", self.page())
        with mock.patch.object(report.urllib.request, "urlopen", side_effect=TimeoutError("timed out")):
            self.do("share")                               # sent, but the server was slow: it may have arrived (2 January 2027)
        self.assertNotIn("Delen lukte niet", self.page())
        self.assertIn("waarschijnlijk is het wel aangekomen", self.page())
        with mock.patch.object(report.urllib.request, "urlopen", urlopen):
            self.do("share", firmware=" 2.10 ")
            self.do("share")
        self.assertEqual(len(sent), 1, "once is enough")
        remembered = self.app.settings["shared"][-1]
        self.assertEqual((remembered["id"], remembered["goal"], remembered["program"]), ("0670", "FT8", "wsjtx"))
        self.assertIn("EX070", remembered["known"])
        url, body = sent[0]
        self.assertTrue(url.endswith("/melding"))
        self.assertEqual(body["profiel"], {"cat_model": 1035, "cat_baud": 38400, "cat_handshake": "", "ptt_methode": "CAT",
                                           "cat_mode": "PKTUSB", "modem": "", "geluid": "USB Audio CODEC"})
        self.assertEqual((body["toepassing"], body["doel"], body["uitkomst"], body["yaesu_id"], body["firmware"]),
                         ("ft8", "WSJT-X", "werkt", "0670", "2.10"))
        self.assertEqual(body["menus"]["EX070"], 0)
        self.assertEqual(set(body), {"installatie", "programma", "versie", "platform", "hamlib", "toepassing", "doel", "usb",
                                     "profiel", "uitkomst", "yaesu_id", "menus", "firmware"})
        self.assertIn("Bedankt voor het delen", self.page())
        self.assertIn("Bedankt voor het delen", (self.do("go", step="card"), self.page())[1])

    def test_back_to_normal_use_after_a_good_test(self):
        for answer, shown in (("yes", True), ("no", False)):
            with self.subTest(answer):
                self.tested(answer)
                page = (self.do("go", step="card"), self.page())[1]
                self.assertEqual("Test klaar? Zo ga je de lucht in" in page, shown)
                self.assertEqual("Kijk in WSJT-X of alles werkt" in page, shown)

    def test_call_sign_only_if_typed(self):
        page = self.tested()
        self.assertRegex(page, r'<input name="call"[^>]* value="">')
        self.wizard.backend.demo = ""
        with mock.patch.object(report, "share", return_value=(False, "offline", "")) as share:
            self.do("share", call="gert")
            share.assert_not_called()
            page = self.page()
            self.assertIn("Dat lijkt geen roepnaam", page)
            self.assertIn('value="gert"', page, "not typed for nothing")
            self.do("share", call=" pd3pam/p ")
            self.assertEqual(share.call_args.args[0]["roepnaam"], "PD3PAM")
            self.assertNotIn("Dat lijkt geen roepnaam", self.page())
            share.return_value = (True, "", "")
            self.do("share", call="pd3pam")
        self.assertIn("PD3PAM komt op de deelnemerslijst zodra", self.page())
        self.assertNotIn("PD3PAM", json.dumps(self.app.settings).upper(), "not stored on this computer")
        self.wizard.tests.pop("shared")
        with mock.patch.object(report, "share", return_value=(True, "", "")) as share:
            self.assertRegex(self.page(), r'<input name="call"[^>]* value="">')
            self.do("share", call=" ")
        self.assertNotIn("roepnaam", share.call_args.args[0])
        self.assertNotIn("komt op de deelnemerslijst zodra", self.page())

    def test_after_sharing_the_thanks_is_at_the_top_of_the_card(self):
        def above(text):
            page = self.page()
            return text in page and page.index(text) < page.index('class="sheet"')
        self.tested()                                      # control and receive not done: those tests are on step 5
        self.do("share")
        self.assertEqual(self.wizard.step, "test")
        self.wizard.tests.pop("shared")
        self.wizard.tests.update(control={"hz": 14074000, "mode": "PKTUSB"}, receive={"result": "good"})
        self.do("share", call="gert")
        self.assertEqual(self.wizard.step, "test", "not shared, so not finished")
        self.do("go", step="card")
        self.assertTrue(above("Dat lijkt geen roepnaam"))
        self.do("share", call="")
        self.assertEqual(self.wizard.step, "card")
        self.assertTrue(above("Bedankt voor het delen"))
        self.assertEqual(self.page().count("Bedankt voor het delen"), 1)
        self.wizard.tests.pop("shared")
        self.assertFalse(above("Deel mijn"), "not shared yet: below the card")
        self.do("go", step="test")
        self.do("share")
        self.assertEqual(self.wizard.step, "card", "everything tested and shared")
        self.assertTrue(above("Bedankt voor het delen"))

    def test_what_is_a_call_sign(self):
        for typed, call in (("pd3pam", "PD3PAM"), ("PA7HS/P", "PA7HS"), ("4x1 abc", "4X1ABC"), ("NL13494", "NL13494"),
                            ("gert", ""), ("12345", ""), ("a1", ""), ("PD3PAM<b>", ""), ("PD3PAM1234567", ""), ("", "")):
            self.assertEqual(report.callsign(typed), call, typed)

    def test_without_cat(self):
        self.wizard.backend.demo = "digirig"
        self.choose("qsstv")
        for step in ("link", "find"):
            self.do("go", step=step)
        self.do("search")
        self.wait()
        for name, may in (("Andere FM-set", False), ("Yaesu FTM-200D", True)):
            self.do("nocat", name=name)
            self.wizard.tests["answer"] = "yes"
            self.assertEqual(self.app.may_share(), may)
        body = self.app.to_share()
        self.assertEqual((body["set_naam"], body["toepassing"]), ("Yaesu FTM-200D", "sstv"))
        self.assertEqual((body["profiel"]["cat_model"], body["profiel"]["aansluiting"], body["profiel"]["ptt_methode"]), (0, "digirig", "RTS"))


class TestAgain(Site):
    """Ask once to test again, and only if the new version reads more than what was shared."""

    def setUp(self):
        super().setUp()
        self.app.version, self.wizard.backend.demo = "0.20", ""
        self.app.settings["shared"] = []
        self.addCleanup(self.app.save, shared=[])

    def share(self, version="0.19", read=True, known=None):
        rig = {"model": 1049, "name": "Yaesu FT-710", "detail": "ID0800"}
        w = mock.Mock(rig=rig, goal="FT8", program="wsjtx", menus={"checked": [{"raw": 1 if read else None}]})
        shared = rr_again.remember(self.app.settings["shared"], w, version)
        if known is not None:
            shared[-1]["known"] = known
        self.app.save(shared=shared)

    def test_only_if_it_reads_more(self):
        self.assertNotIn("<dialog", self.page())
        self.share()
        self.assertNotIn("<dialog", self.page(), "the menus were already shared")
        self.share(read=False)
        self.assertEqual(len(self.app.settings["shared"]), 1, "the same transceiver replaces the old one")
        self.assertIn("je Yaesu FT-710 werkt", self.page())
        self.share(version="0.20", read=False)
        self.assertNotIn("<dialog", self.page(), "not in the same version")

    def test_yes_and_no_ask_once(self):
        for answer, program in (("no", ""), ("yes", "wsjtx")):
            self.share(known=["EX010414"])
            self.assertIn("<dialog", self.page())
            self.do("again", answer=answer)
            self.assertEqual(self.wizard.program, program)
            self.assertNotIn("<dialog", self.page())
            with open(self.app.settings_file, encoding="utf-8") as f:
                self.assertEqual(json.load(f)["shared"][0]["version"], "0.20", "also after starting again")
            self.app.version = "0.21"
            self.assertNotIn("<dialog", self.page(), "nothing new in the next version")
            self.app.version = "0.20"

    def test_yaesu_that_was_not_known_yet(self):
        entry = {"version": "0.17", "model": 1040, "id": "0682", "name": "Yaesu (ID0682)", "goal": "FT8", "program": "wsjtx", "known": []}
        self.assertEqual(rr_again.to_ask([entry], "0.20"), [entry])
        self.assertEqual(rr_again.to_ask([{**entry, "id": "9999"}], "0.20"), [])

    def test_nothing_to_read(self):
        for model, goal in ((1043, "FT8"), (0, "SSTV")):
            self.assertEqual(rr_again.to_ask([{"version": "0.19", "model": model, "id": "", "name": "x", "goal": goal, "program": "", "known": []}], "0.20"), [])

    def test_not_in_the_example_or_before_an_update(self):
        self.share(read=False)
        self.wizard.backend.demo = "ft991a"
        self.assertNotIn("<dialog", self.page())
        self.wizard.backend.demo = ""
        self.app.update.new = {"version": "0.21"}
        self.assertEqual(self.page().count("<dialog"), 1)
        self.assertNotIn("Nog eens testen", self.page())
        self.do("later")
        self.assertIn("Nog eens testen", self.page())

    def test_log_of_older_versions(self):
        path = os.path.join(tempfile.mkdtemp(), "rigready.log")
        self.assertEqual(rr_again.from_log(path), [])
        for version, asks in (("0.16", True), ("0.18", False)):
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"2026-12-23 10:00:00 RigReady {version} http://127.0.0.1:5000/\nresult shared: False offline\n"
                        "result shared: True {'ok': True}\n2026-12-24 10:00:00 RigReady 0.19 http://127.0.0.1:5000/\n")
            shared = rr_again.from_log(path)
            self.assertEqual(shared, [{"version": version}])
            self.assertEqual(bool(rr_again.to_ask(shared, "0.19")), asks)
            self.assertEqual(rr_again.answered(shared, "0.19"), [])
        self.app.save(shared=[{"version": "0.16"}])
        self.assertIn("Je hebt eerder gedeeld dat je set werkt", self.page())
        self.do("again", answer="yes")
        self.assertNotIn("<dialog", self.page())


class TestUnshared(Site):
    """What worked but was not shared: one question at the next start, and still nothing without a click."""

    def setUp(self):
        super().setUp()
        self.wizard.backend.demo = ""
        self.app.save(shared=[], unshared=None)
        self.addCleanup(self.app.save, shared=[], unshared=None)

    def test_and_answer(self, answer="yes"):
        self.until_test()
        self.do("send", confirmed="1")
        self.wait()
        self.do("answer", answer=answer)

    def start_again(self):
        self.wizard = Wizard(rr_backend.Demo("ft991a"))
        self.wizard.backend.demo = ""
        self.app = rr_web.App(self.wizard, "0.0")
        self.app.t = rr_text.Text("nl")
        server = rr_web.make_server(self.app)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.server = server
        return self.page()

    def test_asks_once_at_the_next_start(self):
        self.test_and_answer()
        self.do("restart")
        self.assertNotIn("<dialog", self.page(), "not in the same session")
        page = self.start_again()
        self.assertIn("Je Yaesu FT-991A werkte de vorige keer", page)
        self.assertIn("Je naam, e-mailadres en locatie gaan niet mee", page)
        self.assertRegex(page, r'<input name="call"[^>]* value="" form="late">')
        self.do("lang", lang="nl")
        self.assertIn("<dialog", self.page(), "it stays until the answer")
        self.assertNotIn("<dialog", self.start_again(), "but only in one start")

    def test_no_sends_nothing(self):
        self.test_and_answer()
        self.start_again()
        with mock.patch.object(report, "share") as share:
            self.do("unshared", answer="no")
            self.do("unshared", answer="yes")
        share.assert_not_called()
        self.assertNotIn("<dialog", self.page())

    def test_yes_sends_what_worked(self):
        self.test_and_answer()
        body = self.app.to_share()
        self.start_again()
        with mock.patch.object(report, "share", return_value=(False, "offline", "")):
            self.do("unshared", answer="yes")
        self.assertIn("Delen lukte niet", self.page())
        self.start_again()                                 # not lost if the internet was off
        with mock.patch.object(report, "share", return_value=(True, "", "")) as share:
            self.do("unshared", answer="yes")
            self.do("unshared", answer="yes")
        share.assert_called_once_with(body)
        self.assertEqual(self.app.settings["shared"][0]["name"], "Yaesu FT-991A")
        self.assertIn("Bedankt voor het delen", self.page())
        self.assertNotIn("Bedankt voor het delen", (self.do("goal", goal="FT8"), self.page())[1])
        self.test_and_answer()
        self.assertIsNone(self.app.settings["unshared"], "it was shared before")

    def test_late_with_call_sign(self):
        self.test_and_answer()
        body = self.app.to_share()
        self.start_again()
        with mock.patch.object(report, "share", return_value=(True, "", "")) as share:
            self.do("unshared", answer="yes", call="gert")
            share.assert_not_called()
            self.assertIn("Dat lijkt geen roepnaam", self.page())
            self.do("unshared", answer="yes", call="pd3pam")
        share.assert_called_once_with({**body, "roepnaam": "PD3PAM"})
        self.assertIn("PD3PAM komt op de deelnemerslijst zodra", self.page())
        self.assertNotIn("PD3PAM", json.dumps(self.app.settings).upper())

    def test_nothing_to_ask(self):
        for answer in ("no", "nopower"):
            self.test_and_answer(answer)
            self.assertIsNone(self.app.settings["unshared"])
        self.test_and_answer()
        with mock.patch.object(report, "share", return_value=(True, "", "")):
            self.do("share")
        self.assertIsNone(self.app.settings["unshared"])
        self.wizard.backend.demo = "ft991a"
        self.app.save(shared=[])
        self.test_and_answer()
        self.assertIsNone(self.app.settings["unshared"], "not for the example")

    def test_other_transceiver_and_bad_file(self):
        self.test_and_answer()
        kept = self.app.settings["unshared"]
        other = {**kept, "entry": {**kept["entry"], "name": "Icom IC-7300", "model": 3073}}
        self.assertEqual(rr_again.unshared(other, [], self.wizard, "0.0", None), other, "that one did work")
        self.assertIsNone(rr_again.unshared(kept, [], self.wizard, "0.0", None))
        for bad in ("x", {}, {"body": {}, "entry": {}}, {"entry": kept["entry"]}):
            self.assertIsNone(rr_again.kept(bad))

    def test_after_the_question_about_a_new_version(self):
        self.test_and_answer()
        self.start_again()                                 # shown: forgotten in the file
        self.app.save(unshared=self.app.unshared)
        self.app.update.new = {"version": "9.9"}
        page = self.page()
        self.assertEqual(page.count("<dialog"), 1)
        self.assertNotIn("werkte de vorige keer", page)
        self.assertIsNotNone(self.app.settings["unshared"], "not forgotten before it was shown")


class TestFamily(Site):
    demo = "ft897"

    def test_user_tells_which_one(self):
        self.choose()
        for step in ("link", "find"):
            self.do("go", step=step)
        self.do("search")
        page = self.page()
        self.assertIn("Welke set is het?", page)
        self.assertNotIn("Gevonden: Yaesu FT-818", page, "we do not know that")
        self.do("go", step="menus")
        self.assertEqual(self.wizard.step, "find", "first tell which one")
        for wrong in ("1035", "x", ""):
            self.do("model", model=wrong)
            self.assertTrue(self.wizard.rig["unsure"])
        self.do("model", model="1043")
        self.assertIn("Gekozen: Yaesu FT-897D", self.page())
        self.do("go", step="menus")
        page = self.page()
        for text in ("038 DIG MODE", "USER-U", "Loop deze instellingen zelf na", "uit de handleiding", "geeft zijn menu niet door"):
            self.assertIn(text, page)
        self.do("go", step="test")
        self.do("control")
        self.assertIn("14,074 MHz, DIG (USER-U)", self.page())
        self.do("send", confirmed="1")
        self.wait()
        self.do("answer", answer="yes")
        self.assertEqual(self.app.to_share()["profiel"]["cat_model"], 1043)
        self.assertNotIn("menus", self.app.to_share())
        self.do("go", step="card")
        self.assertIn("Yaesu FT-897D", self.page())

    def test_ft818(self):
        """Its menus were read from the screen of a real one; the FT-817 has the same numbers, from the manual."""
        for goal, model, wanted in (("ft8", 1041, ["26 DIG MODE", "25 DIG MIC", "24 DIG DISP", "27 DIG SHIFT"]),
                                    ("packet", 1020, ["26 DIG MODE", "25 DIG MIC", "24 DIG DISP", "27 DIG SHIFT", "40 PKT RATE", "39 PKT MIC"])):
            checks = rr_backend.menus.profile(model, goal)["checks"]
            self.assertEqual([c["name"] for c in checks], wanted)
            self.assertEqual({c["verified"] for c in checks}, {model == 1041})
        self.assertEqual([len(rr_backend.menus.profile(1041, "sstv", hz)["checks"]) for hz in (14230000, 144500000)], [4, 6])

    def test_pkt_is_fm(self):
        self.choose("qsstv")
        self.wizard.rig = {"model": 1041, "name": "Yaesu FT-818"}
        for mode, hz, told in (("FM", 144500000, True), ("PKTUSB", 144500000, True), ("PKTFM", 144500000, False), ("USB", 14230000, False)):
            self.assertEqual("dus kies daar PKT" in self.app.pkt_is_fm(mode, hz), told, (mode, hz))
        self.wizard.rig = {"model": 1035, "name": "Yaesu FT-991A"}
        self.assertEqual(self.app.pkt_is_fm("FM", 144500000), "")

    def test_flatpak_of_qsstv(self):
        self.choose("qsstv")
        self.wizard.step, self.wizard.backend.demo = "goal", ""
        with mock.patch.object(programs.os.path, "isdir", lambda path: path.endswith("net.qsl.QSSTV")):
            self.assertIn("flatpak uninstall net.qsl.QSSTV", self.page())
        with mock.patch.object(programs.os.path, "isdir", lambda path: False):
            self.assertNotIn("Flatpak", self.page())

    def test_pkt_rate_on_9600(self):
        self.choose("qsstv")
        self.wizard.rig = {"model": 1041, "name": "Yaesu FT-818", "port": "COM5", "baud": 38400, "hz": 144500000, "card": "x", "kind": "yaesu"}
        self.wizard.step, self.wizard.furthest = "test", 4
        self.wizard.tests["control"] = {"hz": 144500000, "mode": "PKTFM", "pkt_9600": True}
        self.assertIn("144,5 MHz, PKT. PKT RATE staat op 9600", self.page().replace("144,500", "144,5"))
        self.wizard.tests["control"] = {"hz": 144500000, "mode": ""}
        self.assertIn("onbekende mode. Zet je set voor SSTV op PKT", self.page())

    def test_question_also_on_the_card(self):
        self.choose()
        for step in ("link", "find"):
            self.do("go", step=step)
        self.do("search")
        self.wait()
        self.do("model", model="1041")
        for step in ("menus", "test"):
            self.do("go", step=step)
            self.wait()
        self.do("send", confirmed="1")
        self.wait()
        self.do("go", step="card")
        page = self.page()
        self.assertIn("Ging je set zenden?", page)
        self.assertNotIn("Deel mijn", page)
        self.do("answer", answer="yes")
        page = self.page()
        self.assertNotIn("Ging je set zenden?", page)
        self.assertIn("Deel mijn", page)
        self.assertFalse(rr_again.commands({"model": 1041, "goal": "FT8"}), "nothing to read, so never a question to test again")

    def test_sstv_below_10_mhz(self):
        self.choose("qsstv")
        self.wizard.rig = {"model": 1043, "name": "Yaesu FT-897D"}
        self.assertEqual(self.app.wanted(7165000), "DIG (USER-L)")
        self.assertEqual(self.app.wanted(144500000), "PKT of DIG (USER-U)")
        self.assertEqual(self.app.mode_name("RTTY"), "DIG (RTTY)", "menu 038 is still as it came from the factory")


class TestMessage(Site):
    def test_sent_and_failed(self):
        self.until_test()
        sent = {}

        def urlopen(request, timeout):
            sent.update(json.loads(request.data))
            answer = mock.MagicMock()
            answer.__enter__.return_value.read.return_value = b'{"ok": true}'
            return answer
        fields = {"kind": "rig", "text": "Mijn <set> ontbreekt", "call": "pd3pam", "mail": "a@example.com", "include": "1"}
        with mock.patch.object(report.urllib.request, "urlopen", urlopen):
            self.do("message", **fields)
        self.assertIn("Verstuurd, dank je", self.page("/ask?result=1"))
        self.assertEqual((sent["programma"], sent["roepnaam"], sent["contact"]), ("RigReady", "PD3PAM", "a@example.com"))
        self.assertIn("Set ontbreekt", sent["omschrijving"])
        self.assertIn("070 DATA IN SELECT (EX070): MIC [0], wanted REAR", sent["bijlage"])
        self.assertNotIn(os.path.expanduser("~"), sent["bijlage"])
        with mock.patch.object(report.urllib.request, "urlopen", side_effect=OSError("offline")):
            self.do("message", **fields)
        page = self.page("/ask?result=1")
        self.assertIn("Versturen lukte niet", page)
        self.assertIn("Mijn &lt;set&gt; ontbreekt", page)
        self.assertIn('name="save"', page)
        self.assertNotIn("Antwoord van de server", page)
        refused = report.urllib.error.HTTPError("u", 400, "", {}, io.BytesIO(b'{"ok": false, "fout": "programma <onbekend>"}'))
        with mock.patch.object(report.urllib.request, "urlopen", side_effect=refused):
            self.do("message", **fields)
        self.assertIn("Antwoord van de server: programma &lt;onbekend&gt; (HTTP 400)", self.page("/ask?result=1"))

    def test_checks(self):
        self.assertEqual([report.check("hoi", ""), report.check("x" * 5000, ""), report.check("goed zo", "a@b"), report.check("goed zo", "")],
                         ["ask.short", "ask.long", "ask.bad_mail", ""])


class TestPrograms(unittest.TestCase):
    def test_version(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "install", "version.txt"), encoding="utf-8") as f:
            self.assertRegex(f.read(), r"^\d+\.\d+(\.\d+)?\n$", "the name of the release and of the packages")

    def test_which_program(self):
        for path, key in ((r"C:\WSJT\wsjtx\bin\wsjtx.exe", "wsjtx"), (r"C:\WSJT\wsjtz\bin\wsjtx.exe", "wsjtz"),
                          (r"C:\WS\3.2.1\bin\ws.exe", "ws"), (r"C:\WS\3.2.1\bin\wsmap.exe", ""), (r"C:\x\news.exe", ""),
                          (r"C:\JTDX64\2.2.159\bin\jtdx.exe", "jtdx"), (r"D:\MSHV\MSHV_WIN64.exe", "mshv"),
                          (r"D:\MSHV\uninstall.exe", ""), (r"C:\Program Files\JS8Call\JS8Call.exe", "js8call"),
                          (r"C:\Program Files\js8call\bin\js8call.exe", "js8call"), (r"C:\x\js8call-3.0.3-setup.exe", ""),
                          (r"C:\Program Files (x86)\fldigi-4.2.13\fldigi.exe", "fldigi"), (r"C:\Program Files (x86)\fldigi-4.2.13\flarq.exe", ""),
                          (r"C:\Program Files\KOGGE Chat\KOGGEChat.exe", "koggechat"), (r"C:\x\KOGGE-Chat-Setup-3.5.0.exe", "")):
            self.assertEqual(programs.kind(path), key, path)

    def test_running_ones_get_their_own_name(self):
        system = wsjtx.system
        paths = {1: r"C:\WSJT\wsjtz\bin\wsjtx.exe", 2: r"C:\WSJT\wsjtx\bin\wsjtx.exe"}
        with mock.patch.object(system.sys, "platform", "win32"), mock.patch.object(system, "_win_process_path", paths.get), \
                mock.patch.object(system, "_win_processes", return_value=[(1, "wsjtx"), (2, "wsjtx"), (3, "ws"), (4, "notepad"), (5, "MSHV_WIN64"),
                                                                          (6, "GridTracker2"), (7, "GridTracker2"), (8, "L4ONG"), (9, "KOGGEChat")]):
            self.assertEqual(system.running_programs(), ["WSJT-Z", "WSJT-X", "WS", "MSHV", "GridTracker2", "Log4OM", "KOGGE Chat"])

    @unittest.skipUnless(sys.platform == "win32", "reads the registry of Windows")
    def test_looks_in_the_real_registry(self):
        self.assertTrue(wsjtx.system.installed_programs(), "GitHub's Windows has installed programs")
        self.assertEqual(wsjtx.system._win_process_path(os.getpid()).lower(), sys.executable.lower())

    def test_without_handshake(self):
        rig = {"model": 1035, "port": "COM3", "baud": 38400, "handshake": "none", "card": ""}
        tabs = dict(programs.settings("wsjtx", rig))
        radio = dict(tabs["Radio"])
        self.assertEqual((radio["Rig"], radio["Handshake"], radio["Force Control Lines, RTS"]), ("Yaesu FT-991", "None", "High"))
        self.assertNotIn("Audio", tabs)
        self.assertEqual(dict(dict(programs.settings("jtdx", rig))["Radio"])["Port"], "COM3")

    def test_mshv_order(self):
        rig = {"model": 1035, "port": "COM3", "baud": 38400, "handshake": "", "card": "USB Audio CODEC"}
        (_, control), (_, sound) = programs.settings("mshv", rig)
        self.assertEqual([f for f, _ in control], ["RIG", "RIG Mode", "PTT Method", "Baud Rate", "Enable Read RTS ON", "Port"])
        self.assertEqual(len(sound), 2)
        self.assertNotIn("Enable Read RTS ON", dict(programs.settings("mshv", dict(rig, model=3073))[0][1]))

    def test_mshv_names(self):
        for model, name in ((1034, "Yaesu FT-DX1200"), (1037, "Yaesu FT-DX3000"), (1035, "Yaesu FT-991"), (1041, "Yaesu FT-817"), (3073, "Icom IC-7300")):
            rig = {"model": model, "port": "COM3", "baud": 38400, "handshake": "", "card": ""}
            self.assertEqual(dict(programs.settings("mshv", rig)[0][1])["RIG"], name)

    def test_mshv_next_to_its_uninstaller_or_running(self):
        folder = tempfile.mkdtemp()
        for name in ("uninstall.exe", "MSHV_WIN64.exe"):
            open(os.path.join(folder, name), "w").close()
        with mock.patch.object(programs.sys, "platform", "win32"), \
                mock.patch.object(programs.system, "installed_programs", return_value=[os.path.join(folder, "uninstall.exe")]):
            self.assertIn("mshv", programs.installed())
        self.assertIn("mshv", programs.installed(["MSHV"]))


class TestHrd(Site):
    def card(self, found=None, program="wsjtx"):
        self.until_test()
        self.do("program", program=program)
        self.do("link", link="hrd")
        self.do("go", step="card")
        if found is not None:
            with mock.patch.object(self.wizard.backend, "hrd", return_value=found):
                self.do("hrd")
                self.wait()
        return self.page()

    def test_choice_and_way_back(self):
        self.choose()
        self.do("go", step="link")
        self.assertNotIn("nog even dicht", self.page())
        self.do("link", link="hrd")
        self.assertIn("nog even dicht", self.page())
        self.do("link", link="nonsense")
        self.assertEqual(self.wizard.link, "hrd")
        self.do("link", link="direct")
        self.assertNotIn("nog even dicht", self.page())

    def test_only_on_windows(self):
        self.wizard.backend.demo = ""
        self.choose()
        for platform, link in (("linux", "direct"), ("win32", "hrd")):
            with mock.patch.object(rr_web.sys, "platform", platform):
                self.do("link", link="hrd")
            self.assertEqual(self.wizard.link, link)

    def test_not_confirmed_until_checked(self):
        page = self.card()
        for text in ("Nog niet bevestigd: de mode", "<td>Mode</td><td><b>None</b>", "127.0.0.1:7809", "<b>Ham Radio Deluxe</b>",
                     "alleen HRD mag de poort", "nog niet met een echte set getest"):
            self.assertIn(text, page)
        self.assertNotIn("Baud Rate", page)
        self.assertIn("<td>RIG Mode</td><td><b>None</b>", self.card(program="mshv"))

    def test_checked(self):
        found = self.wizard.backend.hrd({"hz": 14074000, "name": "Yaesu FT-991A", "kind": "yaesu"})
        page = self.card(found)
        self.assertIn("HRD ziet FT-991A: 14,074 MHz, DATA-USB", page)
        self.assertIn("<td>Mode</td><td><b>None</b>", page, "WSJT-X does not know the name DATA-USB")
        self.assertIn("'modes': ['LSB', 'USB'", self.app.attachment())
        known = dict(found, modes=["USB", "DATA-U"])
        self.assertIn("<td>Mode</td><td><b>Data/Pkt</b>", self.card(known))
        self.assertIn("<td>RIG Mode</td><td><b>DIGU</b>", self.card(known, "mshv"))
        page = self.card(dict(found, mode="USB", data=False, ptt=False, radio="IC-7300"))
        for text in ("Zet je set voor FT8 op DATA-USB", "geen knop TX", "een andere set dan de Yaesu FT-991A"):
            self.assertIn(text, page)

    def test_errors(self):
        for error, text in (("no_server", "Ham Radio Deluxe is niet open"), ("no_rig", "geen verbinding met een set"), ("no_answer", "geen antwoord dat we begrijpen")):
            page = self.card({"error": error, "detail": ""})
            self.assertIn(text, page)
            self.assertIn("Nog niet bevestigd", page)
        with mock.patch.object(self.wizard.backend, "programs", return_value=["Ham Radio Deluxe"]):
            self.assertIn("op poort 7809", self.card({"error": "no_server", "detail": ""}))


class TestCards(Site):
    def test_every_program_has_a_card(self):
        for key, p in programs.PROGRAMS.items():
            self.until_test(key)
            self.do("go", step="card")
            page = self.page()
            self.assertIn(p["name"], page)
            self.assertEqual("Interface Control" in page, key == "mshv")
            self.assertEqual("Test CAT" in page, key != "mshv" and p["goal"] in ("FT8", "JS8"))
            for name in ("GridTracker2", "DDAC Exporter"):
                self.assertEqual(name in page, p["goal"] == "FT8")
            self.assertEqual("FT8" in page, p["goal"] == "FT8")
            self.assertEqual("uit de broncode" in page, p["tested"] not in (True, "cat") and key != "koggechat")
            self.wizard.reset()


class TestJs8AndFldigi(Site):
    def rig(self, model, name="", **more):
        return {"model": model, "name": name or wsjtx.cat.MODEL_NAME[model], "port": "COM5", "baud": 38400, "handshake": "",
                "card": "USB Audio CODEC", **more}

    def test_same_menus_and_mode_as_ft8(self):
        for goal in ("JS8", "Digi"):
            self.assertEqual(programs.application(goal), "ft8")
            for hz in (3578000, 7080000, 14078000, 144178000):
                self.assertEqual(programs.modes(goal, hz), ("PKTUSB",))
        self.until_test("fldigi")
        self.assertTrue(self.wizard.menus["checked"])
        self.assertNotIn("Digi<", self.page())

    def test_shared_as_ft8_with_its_own_name(self):
        for key, name in (("js8call", "JS8Call"), ("fldigi", "Fldigi")):
            self.until_test(key)
            self.wizard.tests["answer"] = "yes"
            self.assertTrue(self.app.may_share())
            shared = self.app.to_share()
            self.assertEqual((shared["toepassing"], shared["doel"]), ("ft8", name))
            self.wizard.reset()

    def test_js8call_has_its_own_tabs(self):
        tabs = dict(programs.settings("js8call", self.rig(1035)))
        self.assertEqual(list(tabs), ["Radio", "Radio > CAT Control", "Radio > Rig Options", "Audio > Modulation Soundcard"])
        self.assertEqual(tabs["Radio"], [("Rig", "Yaesu FT-991")])
        self.assertEqual(dict(tabs["Radio > CAT Control"])["Port"], "COM5")
        self.assertEqual([f for f, _ in tabs["Radio > Rig Options"]], ["PTT Method", "Mode", "Split Operation"])
        hrd = dict(programs.settings("js8call", self.rig(1035), "hrd"))
        self.assertEqual((hrd["Radio > CAT Control"], hrd["Radio > Rig Options"][1]), ([("Network Server", "127.0.0.1:7809")], ("Mode", "None")))

    def test_fldigi_with_hamlib(self):
        page, sound = programs.settings("fldigi", self.rig(1035))
        self.assertEqual((page[1][0], page[1][-1]), (("Rig", "Yaesu FT-991"), ("Use Hamlib", "✓")))
        fields = dict(page[1])
        self.assertEqual((fields["Stopbits"], fields["RTS/CTS flow control"], fields["RTS +12"]), ("2", "✓", "☐"))
        self.assertEqual(sound[0], "Soundcard > Devices")
        fields = dict(programs.settings("fldigi", self.rig(1035, handshake="none"))[0][1])
        self.assertEqual((fields["RTS/CTS flow control"], fields["RTS +12"]), ("☐", "✓"))
        fields = dict(programs.settings("fldigi", self.rig(3073))[0][1])
        self.assertEqual((fields["Stopbits"], fields["RTS/CTS flow control"], fields["RTS +12"], fields["DTR +12"]), ("1", "☐", "☐", "☐"))

    def test_flrig(self):
        fields = dict(programs.settings("fldigi", self.rig(3081), "flrig")[0][1])
        self.assertEqual((fields["Rig"], fields["RTS +12 v"], fields["DTR +12 v"], fields["CI-V adr"]), ("IC-9700", "☐", "☐", "A2"),
                         "flrig itself turns both on, and then the IC-9700 may transmit all the time")
        fields = dict(programs.settings("fldigi", self.rig(1035, "Yaesu FT-991A"), "flrig")[0][1])
        self.assertEqual((fields["Rig"], fields["RTS/CTS"]), ("FT-991A", "✓"))
        self.assertNotIn("CI-V adr", fields)

    def test_flrig_only_with_fldigi(self):
        self.choose("fldigi")
        self.do("go", step="link")
        self.assertNotIn("flrig nog even dicht", self.page())
        self.do("link", link="hrd")
        self.assertEqual(self.wizard.link, "direct")
        self.do("link", link="flrig")
        self.assertEqual(self.wizard.link, "flrig")
        self.assertIn("flrig nog even dicht", self.page())
        self.do("goal", goal="FT8")
        self.do("program", program="wsjtx")
        self.do("link", link="flrig")
        self.assertEqual(self.wizard.link, "direct")

    def test_card_through_flrig(self):
        self.until_test("fldigi")
        self.do("link", link="flrig")
        self.do("go", step="card")
        page = self.page()
        for text in ("PTT-Generic", "Enable flrig xcvr control", "s voor VOX (zenden op je stem)", "Laat flrig open", "veld naast Update"):
            self.assertIn(text, page)
        self.assertNotIn("Ham Radio Deluxe</h2>", page)
        self.wizard.rig = self.rig(2035)
        self.assertIn("flrig kent de Kenwood TM-V71 niet", self.page())

    def test_found_next_to_the_uninstaller(self):
        for key, file in (("js8call", "JS8Call.exe"), ("fldigi", "fldigi.exe")):
            folder = tempfile.mkdtemp()
            for name in ("uninstall.exe", file):
                open(os.path.join(folder, name), "w").close()
            with mock.patch.object(programs.sys, "platform", "win32"), \
                    mock.patch.object(programs.system, "installed_programs", return_value=[os.path.join(folder, "uninstall.exe")]):
                self.assertIn(key, programs.installed())


class TestKogge(Site):
    RIG = {"model": 3073, "name": "Icom IC-7300", "port": "COM5", "baud": 115200, "handshake": "", "card": "USB Audio CODEC"}

    def test_fields(self):
        (_, radio), (_, sound) = programs.settings("koggechat", self.RIG)
        self.assertEqual([v for _, v in radio], ["Icom", "IC-7300", "COM5", "115200", "94", "@kogge.ptt_cat"])
        self.assertEqual(len(sound), 2)
        yaesu = programs.settings("koggechat", dict(self.RIG, model=1035, name="Yaesu FT-991A", card=""))
        self.assertEqual(len(yaesu), 1)
        self.assertEqual(dict(yaesu[0][1])["@kogge.model"], "FT-991A")
        self.assertNotIn("@kogge.address", dict(yaesu[0][1]))

    def test_names_in_the_language_of_the_user(self):
        self.until_test("koggechat")
        self.do("go", step="card")
        for lang, texts in (("nl", ("Instellingen &gt; Transceiver", "CAT-commando")), ("en", ("Settings &gt; Radio", "CAT command")),
                            ("de", ("Einstellungen &gt; Funkgerät", "CAT-Befehl"))):
            self.do("lang", lang=lang)
            page = self.page()
            for text in texts:
                self.assertIn(text, page)
            self.assertNotIn("@kogge", page)

    def test_data_mode_on_every_band(self):
        self.assertEqual(programs.application("Kogge"), "ft8")
        for hz in (3581000, 7051000, 14083000, 144180000, 432070000):
            self.assertEqual(programs.modes("Kogge", hz), ("PKTUSB",))

    def test_card_says_beta(self):
        self.do("goal", goal="Kogge")
        self.assertIn("Bèta", self.page())
        self.assertEqual(programs.PROGRAMS["koggechat"]["download"], "https://www.koggemode.org/chat.html", "the page, not an installer")
        self.until_test("koggechat")
        self.do("link", link="hrd")
        self.assertEqual(self.wizard.link, "direct")
        self.do("go", step="card")
        self.assertIn("is nog een bèta", self.page())

    @unittest.skipIf(sys.platform == "win32", "links like Wine makes them")
    def test_in_wine(self):
        self.wizard.backend.demo, folder = "", tempfile.mkdtemp()
        device = os.path.join(folder, "ttyUSB0")
        open(device, "w").close()
        os.makedirs(os.path.join(folder, "dosdevices"))
        os.makedirs(os.path.join(folder, "drive_c", "Program Files", "KOGGE Chat"))
        rig = dict(self.RIG, port=device, card="CODEC")
        with mock.patch.object(programs.sys, "platform", "linux"), mock.patch.dict(os.environ, {"WINEPREFIX": folder}):
            self.assertNotIn("koggechat", programs.installed())
            open(os.path.join(folder, "drive_c", "Program Files", "KOGGE Chat", "KOGGEChat.exe"), "w").close()
            self.assertIn("koggechat", programs.installed())
            self.do("goal", goal="Kogge")
            self.do("program", program="koggechat")
            self.assertIn("draait het in Wine", self.page())
            self.wizard.rig, self.wizard.step, self.wizard.furthest = rig, "card", 5
            self.assertIn("Wine kent", self.page())
            os.symlink("/dev/gone", os.path.join(folder, "dosdevices", "com1"))
            os.symlink(device, os.path.join(folder, "dosdevices", "com33"))
            page = self.page()
            self.assertIn("<td>COM-poort</td><td><b>COM33</b>", page)
            os.symlink(device, os.path.join(folder, "dosdevices", "com3"))
            self.assertIn("<td>COM-poort</td><td><b>COM3 / COM33</b>", self.page())
            self.assertIn("meer dan één nummer", self.page())
            self.assertNotIn("Wine kent", page)
            self.assertIn("In Wine kan de naam van de geluidskaart", page)              # no pactl for this card

    @unittest.skipIf(sys.platform == "win32", "PulseAudio and PipeWire")
    def test_sound_in_wine(self):
        self.wizard.backend.demo, folder = "", tempfile.mkdtemp()
        with open(os.path.join(folder, "cards"), "w") as f:
            f.write(" 1 [Device         ]: USB-Audio - USB Audio Device\n                      C-Media\n"
                    " 2 [CODEC          ]: USB-Audio - USB Audio CODEC\n                      Burr-Brown\n")
        dig = 'Description: USB Audio Device Pro\n\tMonitor of Sink: n/a\n\tProperties:\n\t\talsa.card = "1"\n'
        monitor = 'Description: Monitor of PCM2901\n\tMonitor of Sink: icom\n\tProperties:\n\t\talsa.card = "2"\n'
        icom = 'Description: PCM2901 Audio Codec Analog Stereo\n\tMonitor of Sink: n/a\n\tProperties:\n\t\tapi.alsa.pcm.card = "2"\n'
        answer = {"text": f"Source #1\n\t{dig}\nSource #2\n\t{monitor}",
                  "cards": 'Card #47\n\tProperties:\n\t\talsa.card = "2"\n\t\tdevice.description = "PCM2901 Audio Codec"\n\tActive Profile: off\n'
                           'Card #48\n\tProperties:\n\t\talsa.card = "0"\n\t\tdevice.description = "Compress-Offload"\n\tActive Profile: pro-audio\n'}
        self.do("goal", goal="Kogge")
        self.do("program", program="koggechat")
        self.wizard.rig, self.wizard.step, self.wizard.furthest = dict(self.RIG, port="/dev/ttyUSB1", card="CODEC"), "card", 5
        usb = programs.kogge.usb
        with mock.patch.object(programs.sys, "platform", "linux"), mock.patch.object(usb, "ASOUND_CARDS", os.path.join(folder, "cards")), \
                mock.patch.object(usb.system, "run", side_effect=lambda cmd, **_: subprocess.CompletedProcess(
                    cmd, 0, answer["cards" if cmd[-1] == "cards" else "text"], "")):
            self.assertEqual(usb.desktop_sound("CODEC"), {"in": "", "out": ""})
            page = self.page()                                                     # as on the computer of PD3PAM, 23-12-2026
            self.assertIn("Hij staat uit in de geluidsinstellingen", page)
            self.assertIn("<b>PCM2901 Audio Codec</b>", page)
            answer["cards"] = answer["cards"].replace("Profile: off", "Profile: input:analog-stereo")
            self.assertIn("tabblad Configuratie", self.page())
            with mock.patch.object(usb, "sound_users", return_value=["AX25Chat"]):
                self.assertIn("bezet door AX25Chat", self.page())
            answer["text"] += f"\nSource #3\n\t{icom}"
            page = self.page()
            self.assertEqual(page.count("<b>PCM2901 Audio Codec Analog Ster</b>"), 2)
            self.assertIn("geluidsinstellingen van Linux", page)

    @unittest.skipIf(sys.platform == "win32", "links like Wine makes them")
    def test_old_numbers_of_wine(self):
        folder = tempfile.mkdtemp()
        device, ports = os.path.join(folder, "ttyUSB0"), os.path.join(folder, "dosdevices")
        open(device, "w").close()
        os.makedirs(ports)

        os.makedirs(os.path.join(folder, "by-id"))
        fixed = os.path.join(folder, "by-id", "usb-Silicon_Labs")
        os.symlink(device, fixed)

        def link(name, age, to=device):
            os.symlink(to, os.path.join(ports, name))
            os.utime(os.path.join(ports, name), (time.time() - age,) * 2, follow_symlinks=False)
        with mock.patch.dict(os.environ, {"WINEPREFIX": folder}):
            self.assertEqual(programs.system.wine_ports(device), [])
            link("com1", 86400)                                                   # left from an earlier start
            self.assertEqual(programs.system.wine_ports(device), ["COM1"])
            link("com34", 60)
            self.assertEqual(programs.system.wine_ports(device), ["COM34"])
            link("com2", 60)                                                      # fixed in the registry of Wine, besides its number
            self.assertEqual(programs.system.wine_ports(device), ["COM2", "COM34"])
            link("com50", 60, fixed)
            self.assertEqual(programs.system.wine_ports(device), ["COM50"])

    def test_running_in_wine(self):
        self.assertEqual(programs.system._linux_known(1, "KOGGEChat.exe"), "KOGGE Chat")
        users = [(-1, "KOGGEChat.exe"), (-2, "wineserver64")]
        with mock.patch.object(programs.system.sys, "platform", "linux"), mock.patch.object(programs.system, "_linux_users", return_value=users):
            self.assertEqual(programs.system.port_busy("/dev/ttyUSB0"), ["KOGGE Chat"])

    def test_its_settings_are_never_opened(self):
        app = os.path.join(os.path.dirname(__file__), "..", "app")
        for name in os.listdir(app):
            if name.endswith(".py"):
                with open(os.path.join(app, name), encoding="utf-8") as f:
                    self.assertNotRegex(f.read(), r"(?i)koggechat[\\/]+config")


class TestSstv(Site):
    def rig(self, model, **more):
        return {"model": model, "name": wsjtx.cat.MODEL_NAME[model], "port": "COM5", "baud": 115200, "handshake": "", "card": "", **more}

    def test_goal_shows_its_own_programs(self):
        self.do("goal", goal="SSTV")
        page = self.page()
        self.assertIn("YONIQ", page)
        self.assertNotIn("WSJT-X", page)
        self.do("program", program="wsjtx")
        self.assertEqual(self.wizard.program, "", "not a program for SSTV")

    def test_programs_for_this_system(self):
        self.wizard.backend.demo = ""
        for platform, names in (("linux", ["qsstv"]), ("win32", ["mmsstv", "yoniq"])):
            with mock.patch.object(programs.sys, "platform", platform):
                self.assertEqual(list(programs.of_goal("SSTV")), names)
                self.assertEqual(len(programs.of_goal("FT8")), 5)
                self.do("goal", goal="SSTV")
                self.do("program", program="yoniq")
            self.assertEqual(self.wizard.program, "yoniq" if platform == "win32" else "")

    def test_other_goal_starts_the_checks_again(self):
        self.until_test()
        self.do("link", link="hrd")
        self.do("goal", goal="SSTV")
        self.assertEqual((self.wizard.program, self.wizard.link, self.wizard.menus), ("", "direct", None))
        self.assertTrue(self.wizard.rig, "the transceiver is still the same")
        self.do("go", step="test")
        self.assertEqual(self.wizard.step, "goal")

    def test_modes(self):
        for hz, wanted in ((3730000, ["PKTLSB"]), (7165000, ["PKTLSB"]), (14230000, ["PKTUSB"]), (28680000, ["PKTUSB", "PKTFM"]),
                           (144500000, ["PKTFM", "PKTUSB"])):
            self.assertEqual(list(programs.modes("SSTV", hz)), wanted)
            self.assertEqual(programs.modes("FT8", hz), ("PKTUSB",))

    def test_sends_only_in_the_mode_of_the_band(self):
        self.until_test("mmsstv")
        for hz, mode, sent in ((7165000, "PKTUSB", 0), (7165000, "PKTLSB", 1), (7165000, "LSB", 0), (144500000, "PKTFM", 1), (144500000, "FM", 0)):
            with mock.patch.object(self.wizard.backend, "status", return_value={"hz": hz, "mode": mode}), \
                    mock.patch.object(self.wizard.backend, "send", return_value={"ok": True, "off": True}) as send:
                self.do("send", confirmed="1")
                page = self.page()
                self.assertEqual(send.call_count, sent, (hz, mode))
                if hz == 7165000 and not sent:
                    self.assertIn("Zet hem op DATA-LSB", page)

    def test_control_lost_while_sending(self):
        self.until_test("mshv")
        for off, key in ((True, "test.lost"), (False, "test.stuck")):
            with mock.patch.object(self.wizard.backend, "status", return_value={"hz": 14074000, "mode": "PKTUSB"}), \
                    mock.patch.object(self.wizard.backend, "send", return_value={"ok": False, "off": off, "lost": True}):
                self.do("send", confirmed="1")
                page = self.page()
            self.assertIn(self.app.t(key), page)
            self.assertIn(self.app.t("test.lost_why"), page)
            self.assertNotIn(self.app.t("test.not_keyed"), page)

    def test_radio_command(self):
        for model, address in ((3073, "94"), (3081, "A2")):
            rows = sstv.radio_command(self.rig(model))
            self.assertEqual(rows[:3], [(sstv.LIST, sstv.ICOM), ("xx=", address), ("VFO polling", "ICOM CI-V")])
            self.assertEqual(dict(rows)["DTR/RTS: PTT"], "✓", "otherwise RTS is on all the time, and USB SEND may listen to it")
        yaesu = dict(sstv.radio_command(self.rig(1035)))
        self.assertEqual((yaesu["VFO polling"], yaesu["DTR/RTS: PTT"], yaesu["Stop"]), ("NONE", "☐", "2bits"))
        self.assertEqual(sstv.radio_command(self.rig(2035)), [])

    def test_speed_that_is_not_in_the_list_of_mmsstv(self):
        for program, baud, typed in (("mmsstv", 115200, True), ("mmsstv", 38400, True), ("mmsstv", 19200, False), ("yoniq", 115200, False)):
            self.until_test(program)
            self.wizard.rig = self.rig(3073, baud=baud)
            self.do("go", step="card")
            page = self.page()
            self.assertEqual("(zelf typen)" in page, typed, (program, baud))
            self.assertEqual(f"{baud} staat niet in de lijst" in page, typed, (program, baud))

    def test_every_transceiver_has_a_card(self):
        for model in wsjtx.cat.MODEL_NAME:
            for program in ("mmsstv", "yoniq", "qsstv"):
                self.assertTrue(programs.settings(program, self.rig(model)))

    def test_omnirig(self):
        rows = dict(programs.settings("yoniq", self.rig(3081))[0][1])
        self.assertEqual((rows["Rig type"], rows["Port"], rows["RTS"]), ("IC-9700", "COM 5", "Low"))
        self.assertEqual(dict(programs.settings("yoniq", self.rig(1035))[0][1])["Rig type"], "FT-991")

    def test_names_of_sound_cards_are_cut_off(self):
        with mock.patch.object(sstv.usb, "sound_names", return_value={"in": "Microfoon (2- USB Audio CODEC )", "out": "Luidsprekers (2- USB Audio CODEC )"}):
            rows = dict(programs.settings("mmsstv", self.rig(3073, card="x"))[-1][1])
        self.assertEqual(rows["Out"], "Luidsprekers (2- USB Audio CODE")

    def test_yoniq_not_through_hrd(self):
        self.choose("yoniq")
        self.do("go", step="link")
        self.do("link", link="hrd")
        self.assertEqual(self.wizard.link, "direct")
        self.assertIn("niet met YONIQ", self.page())
        self.do("program", program="wsjtx")
        self.do("goal", goal="SSTV")

    def test_mmsstv_through_hrd(self):
        self.until_test("mmsstv")
        self.do("link", link="hrd")
        self.do("go", step="card")
        page = self.page()
        for text in ("HRDPTT nodig, versie 0.60", "<b>HRDPTT</b>", "Zet je set zelf op DATA-USB", "MMTTY"):
            self.assertIn(text, page)
        self.assertNotIn("Nog niet bevestigd", page)
        self.do("hrd")
        self.assertIn("HRD ziet FT-991A", self.page())
        with mock.patch.object(self.wizard.backend, "hrd", return_value={"error": "no_rig", "detail": ""}):
            self.do("hrd")
            self.assertIn("geen verbinding met een set", self.page())

    def test_found_in_any_folder(self):
        folder = tempfile.mkdtemp()
        start = os.path.join(folder, "Microsoft", "Windows", "Start Menu", "Programs", "YONIQ")
        os.makedirs(start)
        system = programs.system
        target = r"D:\Radio\Yoniq vérsie\YONIQ.exe"
        for name, data in (("YONIQ.lnk", b"\x00\x01" + target.encode("cp1252") + b"\x00"), ("Other.lnk", rb"C:\x\other.exe"),
                           ("mmsstv.lnk", b"\x00\x01\x00" + r"E:\MMSSTV\MMSSTV.exe".encode("utf-16-le"))):
            with open(os.path.join(start, name), "wb") as f:
                f.write(data)
        with mock.patch.dict(os.environ, {"APPDATA": folder}, clear=True):
            self.assertEqual(sorted(system.shortcut_targets(programs.SHORTCUTS)), [target, r"E:\MMSSTV\MMSSTV.exe"])
        for file in ("unins000.exe", "YONIQ.exe"):
            open(os.path.join(folder, file), "w").close()
        with mock.patch.object(programs.sys, "platform", "win32"), mock.patch.object(system, "shortcut_targets", return_value=[]), \
                mock.patch.object(system, "installed_programs", return_value=[os.path.join(folder, "unins000.exe")]):
            self.assertIn("yoniq", programs.installed(), "next to its uninstaller")

    def test_yoniq_in_its_own_folder(self):
        drive = tempfile.mkdtemp()
        os.makedirs(os.path.join(drive, "Ham", "YONIQ"))
        for file in ("YONIQ.exe", "MMSSTV.exe"):
            path = os.path.join(drive, "Ham", "YONIQ", file)
            open(path, "w").close()
            with mock.patch.object(programs.sys, "platform", "win32"), mock.patch.object(programs.system, "shortcut_targets", return_value=[]), \
                    mock.patch.object(programs.system, "installed_programs", return_value=[]), mock.patch.dict(os.environ, {"SystemDrive": drive}):
                self.assertEqual(programs.installed(), {"yoniq"})
            os.remove(path)

    def test_yoniq_is_installed_over_mmsstv(self):
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "MMSSTV.exe")
        self.assertEqual(programs.kind(path), "mmsstv")
        with open(os.path.join(folder, "Config.cfg"), "w") as f:
            f.write("logconect=0\nomnirig=1\n")
        self.assertEqual(programs.kind(path), "yoniq")
        open(os.path.join(folder, "YONIQ.exe"), "w").close()
        self.assertEqual((programs.kind(path), programs.kind(os.path.join(folder, "YONIQ.exe"))), ("mmsstv", "yoniq"))
        system = wsjtx.system
        with mock.patch.object(system.sys, "platform", "win32"), mock.patch.object(system, "_win_process_path", return_value=path), \
                mock.patch.object(system, "_win_processes", return_value=[(1, "MMSSTV"), (2, "OmniRig")]):
            self.assertEqual(system.running_programs(), ["MMSSTV", "OmniRig"])


    def test_qsstv_on_an_scu17(self):
        cp2105 = "/dev/serial/by-id/usb-Silicon_Labs_CP2105_Dual_USB_to_UART_Bridge_Controller_01-if00-port0"
        for model, port, wanted in ((1041, cp2105, "✓"), (1041, "/dev/ttyS0", None), (1035, cp2105, None)):
            sound = dict(programs.settings("qsstv", self.rig(model, card="CODEC", port=port))[0][1])
            self.assertEqual(sound.get("Swap left and right channel"), wanted, (model, port))

    def test_qsstv_with_cat(self):
        sound, control = (dict(fields) for _, fields in programs.settings("qsstv", self.rig(3073, card="CODEC")))
        self.assertEqual(sound["Input Audio Device"], "hw:CARD=CODEC,DEV=0")
        self.assertEqual((control["Radio Model"], control["Handshake"], control["StopBits"], control["PTT Control via"]),
                         ("3073 Icom,IC-7300", "None", "1", "CAT (Voice port)"))
        for handshake, wanted in (("", "Hardware"), ("none", "None")):
            self.assertEqual(dict(programs.settings("qsstv", self.rig(1035, handshake=handshake))[0][1])["Handshake"], wanted)


class TestG90(Site):
    demo = "g90"

    def test_choose_the_sound_card(self):
        self.choose("wsjtx")
        for step in ("link", "find"):
            self.do("go", step=step)
        self.do("search")
        self.wait()
        self.assertNotIn("Welke geluidskaart", self.page())
        rig = self.wizard.rig
        rig.update(card="A", guessed=True)
        self.wizard.result["groups"] = [{"card": c, "kind": "sound", "name": "", "guessed": False, "ports": []} for c in "AB"] + [
            {"card": "C", "kind": "icom", "name": "", "guessed": False, "ports": [("COM8", "icom")]}]
        self.assertIn("Welke geluidskaart", self.page())
        self.do("card", card="B")
        self.assertEqual(rig["card"], "B")
        for wrong in ("C", "x", ""):
            self.do("card", card=wrong)
            self.assertEqual(rig["card"], "B")

        self.wizard.result["groups"][1]["kind"] = "builtin"
        self.assertIn("geluidskaart van de computer zelf", self.page())
        self.assertIn("In de computer", self.page())

    def test_no_data_mode_for_fm(self):
        self.choose("qsstv")
        self.wizard.rig = {"model": 3088, "name": "Xiegu G90"}
        self.assertEqual((self.app.wanted(28680000), self.app.wanted(7165000)), ("U-D", "L-D"))

    def test_cards(self):
        rig = {"model": 3088, "name": "Xiegu G90", "port": "COM5", "baud": 19200, "handshake": "", "card": "", "kind": "serial", "civ": 0x88}
        self.assertNotIn("Force Control Lines, RTS", dict(programs.settings("wsjtx", rig)[0][1]))
        mshv = dict(programs.settings("mshv", rig)[0][1])
        self.assertEqual((mshv["RIG"], mshv["RIG Mode"]), ("Xiegu G90", "None"))
        flrig = dict(programs.settings("fldigi", rig, "flrig")[0][1])
        self.assertEqual((flrig["Rig"], flrig["CI-V adr"], flrig["1 Stop Bit"]), ("Xiegu-G90", "88", "✓"))
        self.assertEqual(dict(sstv.radio_command(rig))["xx="], "88")
        self.assertEqual(dict(sstv.omnirig(rig))["Rig type"], "Xiegu-G90")
        self.assertFalse(programs.ax25chat.knows(rig))
        self.assertEqual((programs.mode_name(rig, "PKTUSB"), programs.mode_name(rig, "PKTLSB"), programs.mode_name(rig, "USB")), ("U-D", "L-D", "USB"))


class TestWithoutCat(Site):
    demo = "digirig"

    def search(self, program="qsstv"):
        self.choose(program)
        self.do("go", step="link")
        self.do("go", step="find")
        self.do("search")
        return self.page()

    def test_not_for_ft8(self):
        page = self.search("wsjtx")
        self.assertIn("Geen set gevonden", page)
        self.assertNotIn("FTM-200D", page)
        self.do("nocat", name="Yaesu FTM-200D")
        self.assertIsNone(self.wizard.rig)

    def test_whole_round(self):
        self.assertIn("Welke set hangt aan je DigiRig?", self.search())
        self.do("go", step="menus")
        self.assertEqual(self.wizard.step, "find", "first choose")
        for wrong in ("Baofeng UV-5R", "x", ""):
            self.do("nocat", name=wrong)
            self.assertIsNone(self.wizard.rig)
        self.do("nocat", name="Yaesu FTM-200D")
        page = self.page()
        self.assertIn("Gekozen: Yaesu FTM-200D", page)
        self.assertIn("RTS op", page)
        self.do("go", step="menus")
        page = self.page()
        self.assertIn("Loop deze instellingen zelf na", page)
        self.assertIn("67 DATA BAND", page)
        self.assertNotIn("Opnieuw uitlezen", page)
        self.do("go", step="test")
        page = self.page()
        self.assertIn("Twee korte tests", page)
        self.assertNotIn("Test besturing", page)
        with mock.patch.object(self.wizard.backend, "send", return_value={"ok": True, "off": True}) as send:
            self.do("send")
            self.wait()
            self.assertFalse(send.called, "not without the tick")
            self.do("send", confirmed="1")
            self.wait()
            self.assertTrue(send.called)
        self.assertIn("Ja, maar zonder toon", self.page())
        self.do("answer", answer="yes")
        self.do("level")
        self.wait()
        self.do("go", step="card")
        page = self.page()
        for text in ("PTT Serial Port", "Enable Hamlib Cat Interface", "hw:CARD=", "144,500"):
            self.assertIn(text, page)
        self.assertNotIn("Baudrate", page)
        self.assertNotIn("uit de broncode", page, "tried with the FTM-200D")

    def test_other_transceiver_and_other_goal(self):
        self.search()
        self.do("nocat", name="Andere FM-set")
        self.assertIn("Gekozen: Andere FM-set", self.page())
        for step in ("menus", "test", "card"):
            self.do("go", step=step)
            self.page()
            self.assertEqual(self.wizard.step, step)
        self.do("goal", goal="FT8")
        self.assertIsNone(self.wizard.rig)

    def test_cards_for_windows(self):
        rig = {"model": 0, "name": "x", "port": "COM6", "baud": 0, "handshake": "", "card": "", "ptt": "RTS"}
        self.assertEqual(programs.settings("mmsstv", rig)[0][1], [("Port", "COM6")])
        self.assertEqual(dict(programs.settings("yoniq", rig)[0][1]), {"Port": "COM6", "Omni-Rig": "☐"})

    def test_busy_port_is_not_keyed(self):
        rig = {"model": 0, "name": "x", "port": "/dev/ttyUSB0", "baud": 0, "handshake": "", "card": "Device", "ptt": "RTS"}
        with mock.patch.object(rr_backend.system, "port_busy", return_value=["QSSTV"]), mock.patch.object(rr_backend.cat, "key") as key:
            self.assertEqual(rr_backend.Backend().send(rig), {"error": "port_busy", "programs": ["QSSTV"]})
        self.assertFalse(key.called)

    def test_g90_on_the_digirig(self):
        page = self.search("wsjtx")
        self.assertIn("<b>Xiegu G90</b>", page)
        self.do("digirig")
        self.wait()
        page = self.page()
        self.assertIn("Voorbeeld, geen echte set: Xiegu G90", page)
        self.assertNotIn("DigiRig?", page)
        self.do("go", step="menus")
        self.assertIn("5 AUX IN Volum", self.page())
        for step in ("test", "card"):
            self.do("go", step=step)
        radio = dict(programs.settings("wsjtx", self.wizard.rig)[0][1])
        self.assertEqual([radio[x] for x in ("Rig", "Baud Rate", "Force Control Lines, RTS", "PTT Method", "Mode")], ["Xiegu G90", "19200", "Low", "CAT", "None"])
        self.assertIn("Force Control Lines, RTS", self.page())

    def test_ft857_on_the_digirig(self):
        self.assertIn("<b>Yaesu FT-817, 818, 857, 897</b>", self.search("wsjtx"))
        self.do("digirig", model="1041")
        self.wait()
        self.do("go", step="menus")
        self.assertEqual(self.wizard.step, "find", "first tell which one")
        self.do("model", model="1022")
        self.assertIn("Gekozen: Yaesu FT-857", self.page())
        self.do("go", step="menus")
        page = self.page()
        for name in ("036 DIG DISP", "037 DIG GAIN", "038 DIG MODE", "039 DIG SHIFT", "040 DIG VOX", "uit de handleiding"):
            self.assertIn(name, page)
        radio = dict(programs.settings("wsjtx", self.wizard.rig)[0][1])
        self.assertEqual([radio[x] for x in ("Rig", "Force Control Lines, RTS", "PTT Method", "Mode")], ["Yaesu FT-857", "Low", "CAT", "Data/Pkt"])

    def test_rts_stays_off_where_it_transmits(self):
        """On a DigiRig RTS keys the transceiver: with RTS on as for an SCU-17 it would transmit as soon as the program opens."""
        for kind, mm, omni, mshv in (("yaesu", "☐", "High", True), ("digirig", "✓", "Low", False), ("virtual", "✓", "Low", False)):
            rig = {"model": 1023, "name": "Yaesu FT-897", "port": "COM10", "baud": 38400, "handshake": "", "card": "", "kind": kind}
            values = lambda program: {k: v for _, fields in programs.settings(program, rig) for k, v in fields}      # noqa: E731
            self.assertEqual((values("mmsstv")["DTR/RTS: PTT"], values("yoniq")["RTS"], "Enable Read RTS ON" in values("mshv")), (mm, omni, mshv), kind)
        for program, text in (("wsjtx", "Houd RTS uit"), ("qsstv", "geen instelling voor RTS")):
            self.search(program)
            self.do("digirig", model="1041")
            self.wait()
            self.do("model", model="1023")
            for step in ("menus", "test", "card"):
                self.do("go", step=step)
                self.wait()
            self.assertIn(text, self.page())
            self.do("restart")

    def test_ft897_on_a_virtual_port(self):
        self.wizard.backend.demo = "microham"
        page = self.search("wsjtx")
        for text in ("Geen set gevonden", "Zit je set achter een virtuele poort?", "<b>COM10</b>", "<b>COM11</b>"):
            self.assertIn(text, page)
        self.do("virtual", port="COM3")
        self.wait()
        self.assertIsNone(self.wizard.rig, "only a port from the list")
        self.do("virtual", port="COM10")
        self.wait()
        self.do("model", model="1023")
        self.do("keying", answer="no")
        page = self.page()
        self.assertIn("Gekozen: Yaesu FT-897", page)
        self.assertIn("<details><summary>Zit je set achter een virtuele poort?", page, "now out of the way")
        self.assertNotIn("<b>COM10</b></button>", page)
        for step in ("menus", "test", "card"):
            self.do("go", step=step)
            self.wait()
            self.page()
            self.assertEqual(self.wizard.step, step)
        radio = dict(programs.settings("wsjtx", self.wizard.rig)[0][1])
        self.assertEqual([radio[x] for x in ("Rig", "Serial Port", "Force Control Lines, RTS", "PTT Method")], ["Yaesu FT-897", "COM10", "Low", "CAT"])

    def test_rts_on_the_second_virtual_port(self):
        """The Router of a microHAM: CAT on COM10, PTT by RTS on COM11."""
        self.wizard.backend.demo = "microham"
        self.search("wsjtx")
        self.do("virtual", port="COM10")
        self.wait()
        self.do("model", model="1023")
        self.assertFalse(self.wizard.known(), "first the question about PTT")
        page = self.page()
        for text in ("Waarmee gaat je set zenden?", "<b>RTS op COM11</b>", "Een opdracht via CAT"):
            self.assertIn(text, page)
        self.assertNotIn("RTS op COM10", page)
        for port in ("COM10", "COM3"):
            self.do("keying", answer="rts", port=port)
            self.assertFalse(self.wizard.known(), "only the other port")
        self.do("keying", answer="rts", port="COM11")
        self.assertIn("via RTS op COM11", self.page())
        for step in ("menus", "test"):
            self.do("go", step=step)
            self.wait()
        with mock.patch.object(self.wizard.backend, "send", return_value={"ok": False, "off": True, "detail": ""}):
            self.do("send", confirmed="1")
            self.wait()
        self.assertIn("Je set ging niet zenden via RTS op COM11", self.page())
        with mock.patch.object(self.wizard.backend, "send", return_value={"error": "port_busy", "port": "COM11", "programs": ["flrig"]}):
            self.do("send", confirmed="1")
            self.wait()
        self.assertIn("COM11", self.page())
        self.do("go", step="card")
        self.assertIn("Zenden gaat via RTS op COM11, niet op COM10", self.page())
        self.assertIn("Transmits by RTS on COM11", self.app.attachment())
        self.assertEqual(report.result("x", "0.49", self.wizard, "wsjtx")["profiel"]["ptt_methode"], "RTS")
        rig = self.wizard.rig
        for program, link, wanted, without in (
                ("wsjtx", "direct", {"PTT Method": "RTS", "PTT Method: Port": "COM11", "Serial Port": "COM10", "Force Control Lines, RTS": "Low"}, ()),
                ("wsjtx", "hrd", {"PTT Method": "RTS", "PTT Method: Port": "COM11"}, ()),
                ("js8call", "direct", {"PTT Method": "RTS", "PTT Method: Port": "COM11", "Port": "COM10"}, ()),
                ("mshv", "direct", {"PTT Method": "PTT OFF", "Port": "COM10", "Port 2: PTT Method": "PTT Via RTS", "Port 2: Port": "COM11"}, ()),
                ("yoniq", "direct", {"Port": "COM11", "Omni-Rig": "☐"}, ()),
                ("fldigi", "direct", {"PTT via Hamlib command": "☐", "Device": "COM11", "Use RTS": "✓", "RTS = +V": "☐"}, ()),
                ("fldigi", "flrig", {"PTT on CAT Serial Port: CAT": "OFF", "PTT control on Separate Serial Port: Port": "COM11", "RTS": "BOTH"}, ())):
            fields = dict(f for _, tab in programs.settings(program, rig, link) for f in tab)
            self.assertEqual({k: fields[k] for k in wanted}, wanted, (program, link))
        self.assertEqual([tab[0] for _, tab in programs.settings("mmsstv", rig)[:2]], [("Port", "COM11"), ("Port", "NONE")],
                         "its commands for CAT would transmit as well")
        self.do("go", step="find")
        self.do("keying", answer="no")
        self.assertEqual(self.wizard.ptt_port(), "")

    def test_through_flrig_that_stays_open(self):
        self.wizard.backend.programs = lambda: ["flrig"]
        self.do("goal", goal="FT8")
        self.do("program", program="wsjtx")
        self.do("go", step="link")
        page = self.page()
        for text in ("Via flrig, dat al werkt", "nu open", "Via CAT4OM, dat al werkt", "Nu open: flrig"):
            self.assertIn(text, page)
        self.do("link", link="via_flrig")
        page = self.page()
        self.assertIn("Houd flrig open", page)
        self.assertNotIn("Nu open: flrig", page)
        self.do("go", step="find")
        self.assertIn("open flrig", self.page())
        self.do("search")
        self.wait()
        page = self.page()
        for text in ("Yaesu FT-897D", "via flrig (127.0.0.1:12345)"):
            self.assertIn(text, page)
        self.assertNotIn("zoals een SignaLink", page)
        self.do("go", step="menus")
        self.wait()
        self.assertIn("kan RigReady de menu&#x27;s niet uitlezen", self.page())
        self.do("go", step="test")
        for result, text in (({"ok": False, "off": True, "detail": ""}, "PTT-Generic"), ({"ok": True, "off": True, "detail": ""}, "zie je alleen op de set zelf")):
            with mock.patch.object(self.wizard.backend, "send", return_value=result):
                self.do("send", confirmed="1")
                self.wait()
            self.assertIn(text, self.page())
        self.do("answer", answer="yes")
        self.assertFalse(self.app.may_share(), "the server wants the connection of the transceiver itself")
        self.do("go", step="card")
        page = self.page()
        for text in ("FLRig FLRig", "127.0.0.1:12345", "Laat flrig open", "nog niet met een echte set getest"):
            self.assertIn(text, page)
        self.assertIn("Controlled by another program: flrig", self.app.attachment())
        self.do("go", step="link")
        self.do("link", link="direct")
        self.assertIsNone(self.wizard.rig, "found through flrig, so that does not count any more")

    def test_by_hand_if_nothing_was_found(self):
        self.wizard.backend = rr_backend.Demo("none")
        names = {**{name: m for m, name in cat.MODEL_NAME.items()}, "Kenwood TS-590SG": 2037}
        self.addCleanup(lambda: [d.pop(2037, None) for d in (cat.MODEL_NAME, cat.SPEEDS)])
        with mock.patch.object(cat, "by_hand", lambda: names):
            self.do("goal", goal="FT8")
            self.do("program", program="wsjtx")
            self.do("go", step="link")
            self.do("go", step="find")
            self.do("search")
            self.wait()
            page = self.page()
            for text in ("Ik weet zelf welke set en poort het is", "Kenwood TS-590SG", "COM5", "probeer er dan niet zomaar een"):
                self.assertIn(text, page)
            self.assertNotIn("<details open><summary>Ik weet zelf", page)
            self.do("by_hand", name="Kenwood TS-590SG", port="COM9")
            self.wait()
            page = self.page()
            self.assertIn("Op COM9 antwoordt deze set niet", page)
            self.assertIn("<details open><summary>Ik weet zelf", page)
            self.assertIn('<option value="Kenwood TS-590SG" selected>', page)
            self.do("by_hand", name="Kenwood TS-590SG", port="COM5")
            self.wait()
            self.assertEqual(self.wizard.rig["model"], 2037)
            self.assertIn("Kenwood TS-590SG", self.page())
            self.do("keying", answer="no")
            for step in ("menus", "test", "card"):
                self.do("go", step=step)
                self.wait()
                page = self.page()
            self.assertEqual(self.wizard.step, "card")
            self.assertIn("nog niet met RigReady getest", page)
            for program in ("wsjtx", "jtdx", "mshv", "js8call", "fldigi", "qsstv", "mmsstv", "yoniq"):
                programs.settings(program, self.wizard.rig)

    def test_cards_without_data_mode_or_handshake(self):
        rig = {"model": 1034, "name": "Yaesu FTDX1200", "port": "COM6", "baud": 9600, "handshake": "off", "card": "x", "kind": "digirig", "data": False}
        fields = dict(programs.settings("wsjtx", rig)[0][1])
        self.assertEqual((fields["Mode"], fields["Handshake"], fields["Force Control Lines, RTS"]), ("None", "None", "Low"))
        self.assertEqual(programs.modes_of(rig, "FT8", 14074000), ("USB",))
        self.assertEqual(programs.modes_of(dict(rig, data=True), "FT8", 14074000), ("PKTUSB",))

    def test_through_cat4om(self):
        self.do("goal", goal="FT8")
        self.do("program", program="mshv")
        self.do("go", step="link")
        self.do("link", link="via_cat4om")
        self.assertIn('value="4532"', self.page())
        self.do("go", step="find", port="4540")
        self.do("search")
        self.wait()
        self.assertFalse(self.wizard.known(), "first tell which one it is")
        self.assertIn("CAT4OM vertelt niet welke set het is", self.page())
        self.do("name", name="Made up")
        self.assertFalse(self.wizard.known())
        self.do("name", name="other")
        self.assertTrue(self.wizard.known(), "not in the list")
        self.do("name", name="Icom IC-7300")
        self.assertIn("Gekozen: Icom IC-7300", self.page())
        for step in ("menus", "test", "card"):
            self.do("go", step=step)
            self.wait()
            self.page()
        self.assertEqual((self.wizard.step, self.wizard.rig["port"]), ("card", "127.0.0.1:4540"))

    def test_cards_through_another_program(self):
        rig = {"model": 1023, "name": "Yaesu FT-897", "port": "127.0.0.1:4532", "baud": 0, "handshake": "", "card": "x", "kind": "network"}
        for program, flrig, cat4om in (("wsjtx", "FLRig FLRig", "Hamlib NET rigctl"), ("js8call", "FLRig FLRig", "Hamlib NET rigctl"),
                                       ("mshv", "FLRig", "Hamlib NET rigctl")):
            for link, name in (("via_flrig", flrig), ("via_cat4om", cat4om)):
                fields = dict(f for _, tab in programs.settings(program, dict(rig, via=link[4:]), link) for f in tab)
                self.assertEqual(fields.get("Rig") or fields.get("RIG"), name, (program, link))
                self.assertIn(fields["PTT Method"], ("CAT", "PTT Via CAT COMMAND"))
        fields = dict(f for _, tab in programs.settings("fldigi", rig, "via_flrig") for f in tab)
        self.assertEqual((fields["Use Hamlib"], fields["Addr"], fields["Port"]), ("☐", "127.0.0.1", "4532"))
        self.assertEqual(dict(programs.settings("fldigi", rig, "via_cat4om")[0][1])["Device"], "127.0.0.1:4532")
        for program in ("ax25chat", "mmsstv", "yoniq", "koggechat", "qsstv"):
            self.assertFalse(set(programs.VIA) & set(programs.links(program)), program)

    def test_nothing_on_a_virtual_port(self):
        self.wizard.backend.demo = "microham"
        self.search("wsjtx")

        def nothing(result, port, attempts, progress):
            result["events"] = [{"code": "virtual_silent", "port": port}]
        with mock.patch.object(self.wizard.backend, "find_on_virtual", nothing):
            self.do("virtual", port="COM11")
            self.wait()
        page = self.page()
        self.assertIn("Op COM11 antwoordt geen Yaesu", page)
        self.assertIn("<b>COM10</b>", page, "try the other one")

    def test_no_g90_on_the_digirig(self):
        self.search("wsjtx")

        def nothing(result, attempts, progress, model):
            result["events"] = [{"code": "digirig_silent", "port": "/dev/ttyUSB0"}]
        with mock.patch.object(self.wizard.backend, "find_on_digirig", nothing):
            self.do("digirig")
            self.wait()
        self.assertIsNone(self.wizard.rig)
        page = self.page()
        self.assertIn("ttyUSB0 antwoordt geen Xiegu G90", page)
        self.assertIn("<b>Xiegu G90</b>", page, "try again")

    def test_next_to_a_transceiver_with_cat(self):
        self.wizard.backend.demo = "ic7300"
        page = self.search()
        self.assertNotIn("DigiRig?", page)
        self.wizard.result["groups"].append({"card": "Device", "kind": "digirig", "name": "", "guessed": False, "ports": [("/dev/ttyUSB0", "digirig")]})
        self.assertIn("DigiRig?", self.page())
        with mock.patch.dict(self.wizard.result["rigs"][0], port="/dev/ttyUSB0"):
            self.assertNotIn("DigiRig?", self.page(), "that one answers, so it has CAT")
        self.do("nocat", name="Yaesu FTM-200D")
        self.assertIn("Gekozen: Yaesu FTM-200D", self.page())
        self.do("choose", number="0")
        self.assertIn("Voorbeeld, geen echte set: Icom IC-7300", self.page())


class TestPacket(Site):
    def test_ic9700_on_fm_d(self):
        """Hamlib 4.6 and later say FM-D instead of PKTFM. That was refused with 'you are on FM-D, choose FM-D'."""
        self.until_test("ax25chat")
        self.wizard.rig.update(model=3081, name="Icom IC-9700", hz=144925000)
        heard, backend = [], self.wizard.backend
        backend.status = lambda rig: rr_backend.cat.status(rig)
        backend.listen = lambda rig, progress, fm=False: heard.append(fm) or {"result": "good", "db": 70, "peak": 15000}
        answer = subprocess.CompletedProcess([], 0, "144925000\nFM-D\n15000\n", "")
        with mock.patch.object(rr_backend.cat.system, "run", lambda *a, **k: answer), \
                mock.patch.object(rr_backend.cat.system, "port_busy", lambda port: None):
            for test in ("control", "receive"):
                self.do(test)
                self.wait()
            self.assertEqual(heard, [True])
            self.assertNotIn("Zet je set voor", self.page())
            self.do("send", confirmed="1")
            self.wait()
        self.assertEqual(self.wizard.tests["send"]["error"], "")

    def test_menus_of_fm_and_hf(self):
        """The simulated FT-991A is on 20 m, but the menus for 2 m must be there too."""
        self.choose("ax25chat")
        for step in ("link", "find"):
            self.do("go", step=step)
        self.assertIn("niet met AX25Chat", (self.do("go", step="link"), self.page())[1])
        self.do("go", step="find")
        self.do("search")
        self.wait()
        self.do("go", step="menus")
        self.wait()
        checked = {c["name"][:3]: c["status"] for c in self.wizard.menus["checked"]}
        self.assertEqual((checked["072"], checked["077"], checked["079"]), ("good", "change", "good"))

    def test_modes(self):
        for hz, wanted in ((14102500, "PKTUSB"), (27235000, "PKTUSB"), (50000000, "PKTFM"), (144800000, "PKTFM"), (438175000, "PKTFM")):
            self.assertEqual(programs.modes("Packet", hz), (wanted,))
        self.assertEqual(programs.mode_name({"model": 1041, "name": "Yaesu FT-818"}, "PKTFM"), "PKT")
        self.assertEqual(programs.mode_name({"model": 1035, "name": "Yaesu FT-991A"}, "PKTFM"), "DATA-FM")

    def test_card(self):
        rig = {"model": 1035, "name": "Yaesu FT-991A", "port": "/dev/serial/by-id/usb-Silicon_Labs_CP2105_Dual_USB_to_UART_Bridge_Controller_00B3C1D2-if00-port0",
               "baud": 38400, "handshake": "none", "card": "CODEC"}
        fields = dict(programs.settings("ax25chat", rig)[0][1])
        self.assertEqual(fields["CAT-poort"], "Silicon_Labs_CP2105_Dual_USB_to_UART_Bridge_Controller [poort A]")
        self.assertEqual((fields["Set"], fields["Snelheid"]), ("Yaesu FT-991 / FT-991A", "38400 baud"))
        self.assertIn("RTS aan", fields["Handshake"])
        self.assertEqual(dict(programs.settings("ax25chat", dict(rig, port="COM5"))[0][1])["CAT-poort"], "COM5")
        self.until_test("ax25chat")
        self.do("go", step="card")
        self.assertNotIn("nog niet, dus", self.page())
        self.wizard.rig = dict(rig, model=1036, name="Yaesu FT-891")
        self.assertIn("kent de Yaesu FT-891 nog niet", self.page())
        self.assertNotIn("CAT-poort", self.page())

    def test_without_cat(self):
        self.wizard.backend.demo = "digirig"
        self.choose("ax25chat")
        for step in ("link", "find"):
            self.do("go", step=step)
        self.do("search")
        page = self.page()
        for name in ("Yaesu FTM-200D", "Baofeng UV-5R", "Andere FM-set"):
            self.assertIn(name, page)
        self.do("nocat", name="Baofeng UV-5R")
        for step, text in (("menus", "5 WN"), ("test", "squelch open"), ("card", "Welke set hangt eraan?")):
            self.do("go", step=step)
            self.wait()
            self.assertIn(text, self.page())
        page = self.page()
        for text in ("350", "RTS: alleen PTT", "144,800"):
            self.assertIn(text, page)
        for text in ("plaatje", "SSTV", "CAT-poort"):
            self.assertNotIn(text, page)

    def test_aioc(self):
        self.wizard.backend.demo = "aioc"
        self.choose("ax25chat")
        for step in ("link", "find"):
            self.do("go", step=step)
        self.do("search")
        self.wait()
        page = self.page()
        self.assertIn("Welke set hangt aan je AIOC?", page)
        for name in ("Quansheng UV-K5", "Baofeng UV-5R", "Andere FM-set"):
            self.assertIn(name, page)
        for name in ("FTM-200D", "Xiegu G90"):
            self.assertNotIn(name, page, "no plug for that one")
        self.do("nocat", name="Quansheng UV-K5")
        self.assertIn("via de AIOC, DTR op", self.page())
        for step, text in (("menus", "RxMode"), ("test", "squelch open"), ("card", "Het vindt je AIOC")):
            self.do("go", step=step)
            self.wait()
            self.assertIn(text, self.page())
        self.assertIn("AIOC: alleen PTT (DTR aan, RTS uit)", self.page())
        self.assertEqual([c["verified"] for c in self.wizard.menus["checked"]], [False] * 9)
        profile = report.result("x", "0.31", self.wizard, "AX25Chat")["profiel"]
        self.assertEqual((profile["cat_model"], profile["aansluiting"], profile["ptt_methode"]), (0, "anders", "DTR"))

    def test_aioc_not_for_other_goals(self):
        self.wizard.backend.demo = "aioc"
        for program in ("wsjtx", "qsstv"):
            self.choose(program)
            for step in ("link", "find"):
                self.do("go", step=step)
            self.do("search")
            self.wait()
            page = self.page()
            self.assertIn("We zien je AIOC", page)
            self.assertNotIn("Xiegu", page)
            self.do("nocat", name="Quansheng UV-K5")
            self.assertIsNone(self.wizard.rig)

    def test_only_sets_for_this_goal(self):
        self.assertEqual([x["name"] for x in rr_web.rig_menus.without_cat("SSTV")], ["Yaesu FTM-200D"])

    def test_found(self):
        self.assertEqual(programs.kind(r"C:\Users\x\AppData\Local\Programs\AX25Chat\AX25Chat.exe"), "ax25chat")
        home = tempfile.mkdtemp()
        path = os.path.join(home, ".local", "bin", "ax25chat")
        os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.write("#!/bin/sh\n")
        os.chmod(path, 0o755)
        with mock.patch.object(programs.sys, "platform", "linux"), mock.patch.dict(os.environ, HOME=home, USERPROFILE=home):
            if os.name == "posix":
                self.assertIn("ax25chat", programs.installed())

    @unittest.skipUnless(sys.platform == "linux", "reads /proc")
    def test_running_on_linux(self):
        """AX25Chat runs as python3, and starts rigctld itself: that is not another program."""
        folder = tempfile.mkdtemp()
        script, tool = os.path.join(folder, "ax25chat_venster.py"), os.path.join(folder, "rigctld")
        shutil.copy(shutil.which("sleep"), tool)
        with open(script, "w") as f:
            f.write(f"import subprocess\np = subprocess.Popen([{tool!r}, '30'])\nprint(p.pid, flush=True)\np.wait()\n")
        with subprocess.Popen([sys.executable, script], stdout=subprocess.PIPE, text=True) as p:
            child = int(p.stdout.readline())
            try:
                self.assertEqual([programs.system._linux_known(x, n) for x, n in ((child, "rigctld"), (p.pid, "python3"))], ["AX25Chat"] * 2)
                self.assertEqual(programs.system._linux_known(os.getpid(), "rigctld"), "rigctld (Hamlib)")
            finally:
                os.kill(child, 9)


class TestDownloadButton(Site):
    def test_only_for_what_is_missing(self):
        self.do("goal", goal="FT8")
        self.assertNotIn('class="download"', self.page(), "the example has every program")
        self.wizard.backend.demo = ""
        with mock.patch.object(programs, "installed", lambda running: {"wsjtx"}):
            page = self.page()
            self.assertEqual(page.count('class="download"'), 4)
            self.assertIn('href="https://sourceforge.net/projects/jtdx/" aria-label="JTDX downloaden"', page)
            self.assertNotIn("WSJT-X downloaden", page)
            self.do("program", program="jtdx")           # it can still be chosen
            self.assertIn('class="tile offer on"', self.page())


class TestWindow(unittest.TestCase):
    def test_fits_and_is_in_the_middle(self):
        import rigready
        self.assertEqual(rigready.fit((0, 0, 1920, 1040)), {"width": 1280, "height": 940, "x": 320, "y": 30})
        for work in ((0, 0, 1366, 728), (1920, 27, 1280, 773), (0, 0, 1024, 600)):
            p = rigready.fit(work)
            self.assertGreaterEqual(p["x"], work[0])
            self.assertGreaterEqual(p["y"], work[1])
            self.assertLessEqual(p["x"] + p["width"], work[0] + work[2])
            self.assertLessEqual(p["y"] + p["height"] + rigready.TITLE, work[1] + work[3])


class TestHandy(Site):
    def test_ddac_exporter_with_its_days(self):
        self.until_test()
        self.do("go", step="card")
        page = self.page()
        self.assertIn("ied.nl/ddac-exporter", page)
        self.assertIn("woensdagavond", page)
        for lang in ("en", "de"):                          # the contest and the program are Dutch
            self.do("lang", lang=lang)
            page = self.page()
            self.assertNotIn("DDAC", page)
            self.assertIn("GridTracker2", page)
        self.do("lang", lang="nl")

    def test_found_or_download(self):
        with mock.patch.object(programs.sys, "platform", "linux"), \
                mock.patch.object(programs, "command", lambda name: name == "ddac-exporter"):
            self.assertEqual([(x[1], x[3]) for x in companions.handy([])], [("GridTracker2", False), ("DDAC Exporter", True)])
            self.assertTrue(companions.handy(["GridTracker2"])[0][3])
        with mock.patch.object(programs.sys, "platform", "win32"), \
                mock.patch.object(programs, "windows_programs", lambda: [r"C:\Program Files\DDAC Exporter\DDAC_Exporter.exe"]):
            self.assertEqual([x[3] for x in companions.handy(["Log4OM"])], [False, True, True])


class TestWine(Site):
    def test_points_to_the_linux_version(self):
        self.assertNotIn("Naar de Linux-versie", self.page())      # also on real Windows, see tests.yml
        self.app.wine = True
        self.assertIn("Naar de Linux-versie", self.page())
        self.assertIn("releases", self.page("/ask"))

    def test_only_wine_has_the_function(self):
        system = wsjtx.system
        for ntdll, wine in ((mock.Mock(spec=["wine_get_version"]), True), (mock.Mock(spec=[]), False)):
            with mock.patch.object(system.sys, "platform", "win32"), mock.patch("ctypes.WinDLL", return_value=ntdll, create=True):
                self.assertEqual(system.in_wine(), wine)


class TestCompanions(Site):
    def test_gridtracker_may_stay_open(self):
        self.wizard.backend.programs = lambda: ["GridTracker2"]
        self.choose()
        self.do("go", step="link")
        page = self.page()
        self.assertIn("GridTracker2 is ook open", page)
        self.assertNotIn("Nu open", page)
        self.wizard.backend.programs = lambda: ["Log4OM", "GridTracker2"]
        self.do("go", step="goal")
        self.do("go", step="link")
        self.assertIn("Nu open: Log4OM.", self.page())

    def test_card_unfolds_what_is_open(self):
        self.until_test()
        self.do("go", step="card")
        for running, key in (([], ""), (["GridTracker2"], "gridtracker"), (["Log4OM"], "log4om"), (["GridTracker2", "Log4OM"], "both")):
            self.wizard.programs = running
            page = self.page()
            self.assertEqual(companions.in_use(running), key)
            self.assertEqual(page.count("<details open>"), 1 if key else 0)
            if key:
                self.assertIn(f"<details open><summary>{self.app.t('with.' + key)}", page)

    def test_one_receiver_per_port(self):
        for key, parts in companions.SETUPS.items():
            receivers = [dict(rows).get("Port") or dict(rows).get("UDP Inbound, Port") for place, rows in parts
                         if "Receive" in place or "Connections" in place]
            self.assertEqual(len(receivers), len(set(receivers)), key)
            self.assertIn(dict(companions.sender("wsjtx")[1])["UDP Server port number"], receivers)


class TestSignalink(Site):
    """An FTDX1200 on COM1 with a SignaLink: the interface may key the transceiver by itself, and only the user can tell."""
    demo = "ftdx1200"

    def find(self, program="mshv"):
        self.choose(program=program)
        for step in ("link", "find"):
            self.do("go", step=step)
        self.do("search")
        self.wait()

    def test_answer_first(self):
        self.find()
        self.assertIn(self.app.t("find.self"), self.page())
        self.assertNotIn("<td>via CAT</td>", self.page())
        self.do("go", step="menus")
        self.assertEqual(self.wizard.step, "find")
        self.do("keying", answer="x")
        self.assertIsNone(self.wizard.rig.get("self_keying"))
        self.assertIn("not told yet", self.app.attachment())
        self.do("keying", answer="no")
        self.assertIn("<td>via CAT</td>", self.page())
        self.do("go", step="menus")
        self.assertEqual(self.wizard.step, "menus")

    def test_no_question_with_its_own_sound_card(self):
        self.wizard.backend = rr_backend.Demo("ft991a")
        self.find()
        self.assertNotIn(self.app.t("find.self"), self.page())
        self.do("keying", answer="yes")
        self.assertNotIn("self_keying", self.wizard.rig)

    def test_not_for_ax25chat(self):
        """It cannot use CAT for the frequency only, so there everything stays as it was."""
        self.find()
        self.do("keying", answer="yes")
        self.assertTrue(self.wizard.self_keying())
        self.do("goal", goal="Packet")
        self.do("program", program="ax25chat")
        self.assertFalse(self.wizard.self_keying())
        self.assertTrue(self.wizard.known())

    def test_round(self):
        self.find()
        self.do("keying", answer="yes")
        self.assertIn(self.app.t("find.via_self"), self.page())
        self.do("go", step="menus")
        self.wait()
        self.do("go", step="test")
        with mock.patch.object(self.wizard.backend, "send", return_value={"ok": True, "off": True}) as send:
            self.do("send", confirmed="1")
            self.wait()
        send.assert_called_once_with(self.wizard.rig, True)
        self.assertIn("De toon is afgespeeld", self.page())
        for answer, text in (("no", "PTT-lampje"), ("nopower", "TX-knop")):
            self.wizard.tests.pop("answer", None)
            self.do("answer", answer=answer)
            self.assertIn(text, self.page())
        self.do("answer", answer="yes")
        body = report.result("x", "0.47", self.wizard, "MSHV")
        self.assertEqual((body["profiel"]["ptt_methode"], body["profiel"]["cat_baud"]), ("VOX", 38400))
        self.assertIn("by itself when there is sound: yes", self.app.attachment())
        self.do("go", step="card")
        page = self.page()
        self.assertIn("PTT OFF", page)
        self.assertNotIn("PTT Via CAT COMMAND", page)
        self.assertNotIn("START PTT TEST", page)
        # Another answer: the test of transmitting counts no more
        self.do("go", step="find")
        self.do("keying", answer="no")
        self.assertNotIn("send", self.wizard.tests)
        self.assertNotIn("answer", self.wizard.tests)

    def test_lost_points_to_the_question(self):
        self.find()
        self.do("keying", answer="no")
        self.do("go", step="menus")
        self.wait()
        self.do("go", step="test")
        with mock.patch.object(self.wizard.backend, "send", return_value={"ok": False, "off": True, "lost": True}):
            self.do("send", confirmed="1")
            self.wait()
        self.assertIn(self.app.t("test.lost_self"), self.page())

    def test_cards(self):
        rig = {"model": 1035, "name": "Yaesu FT-991A", "port": "COM5", "baud": 38400, "handshake": "", "card": "USB Audio CODEC", "kind": "com"}
        for program, link, field, by_cat, by_sound in (
                ("wsjtx", "direct", "PTT Method", "CAT", "VOX"), ("jtdx", "direct", "PTT Method", "CAT", "VOX"),
                ("js8call", "direct", "PTT Method", "CAT", "VOX"), ("wsjtx", "hrd", "PTT Method", "CAT", "VOX"),
                ("mshv", "direct", "PTT Method", "PTT Via CAT COMMAND", "PTT OFF"), ("mshv", "hrd", "PTT Method", "PTT Via CAT COMMAND", "PTT OFF"),
                ("fldigi", "direct", "PTT via Hamlib command", "✓", "☐"), ("fldigi", "flrig", "PTT on CAT Serial Port: CAT", "BOTH", "OFF"),
                ("koggechat", "direct", "@kogge.ptt", "@kogge.ptt_cat", "VOX"), ("qsstv", "direct", "PTT Control via", "CAT (Voice port)", "None"),
                ("yoniq", "direct", "Omni-Rig", "✓", "☐")):
            for by_itself, wanted in ((None, by_cat), (False, by_cat), (True, by_sound)):
                fields = [f for _, tab in programs.settings(program, dict(rig, self_keying=by_itself), link) for f in tab]
                self.assertEqual([v for k, v in fields if k == field], [wanted], (program, link))
        for link in ("direct", "hrd"):
            tabs = programs.settings("mmsstv", dict(rig, self_keying=True), link)
            self.assertEqual([v for _, tab in tabs for k, v in tab if k == "Port"], ["NONE", "NONE"])

    def test_only_sound(self):
        """No command to transmit goes to the transceiver; afterwards we do ask whether it stopped."""
        tone = mock.MagicMock()
        tone.__enter__.return_value = mock.Mock(error="", about=lambda: {})
        for on, off in ((False, True), (None, True), (True, False)):
            with mock.patch.object(rr_backend.audio, "Tone", return_value=tone), mock.patch.object(rr_backend.time, "sleep"), \
                    mock.patch.object(rr_backend.cat, "key") as key, mock.patch.object(rr_backend.cat, "still_on", return_value=on), \
                    mock.patch.object(rr_backend.cat, "no_cat", return_value=False):
                result = rr_backend.Backend().send({"card": "x"}, True)
            key.assert_not_called()
            self.assertEqual((result["ok"], result["off"]), (True, off))


class TestDigirig(Site):
    def test_only_a_sound_card(self):
        """A SignaLink: it is not true that nothing was seen, and the program can do without CAT."""
        group = {"card": "USB Audio CODEC", "kind": "sound", "name": "", "guessed": False, "ports": []}
        com = {"card": "", "kind": "com", "name": "", "guessed": False, "ports": [("COM1", "com")]}
        for program, wanted in (("mshv", "PTT OFF"), ("wsjtx", "VOX,")):
            for groups in ([group], [group, com]):
                self.wizard.backend.find = lambda *_, g=groups: {"rigs": [], "groups": g, "events": []}
                self.choose(program=program)
                self.do("go", step="link")
                self.do("go", step="find")
                self.do("search")
                self.wait()
                page = self.page()
                self.assertIn(self.app.t("find.none_sound"), page)
                self.assertIn(wanted, page)
                self.assertNotIn("geen enkele set", page)
                self.assertEqual("Ook op COM1" in page, com in groups)

    def test_says_what_it_sees(self):
        name = "usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_9855-if00-port0"
        group = {"card": "Device", "kind": "digirig", "name": "", "guessed": False, "ports": [("/dev/serial/by-id/" + name, "digirig")]}
        self.wizard.backend.find = lambda *_: {"rigs": [], "groups": [group], "events": []}
        self.choose()
        self.do("go", step="link")
        self.do("go", step="find")
        self.do("search")
        self.wait()
        page = self.page()
        self.assertIn("We zien je DigiRig", page)
        self.assertIn("Bekijk wat we geprobeerd hebben", page)
        self.assertNotIn("geen enkele set", page)
        self.assertNotIn(self.app.t("find.none_driver"), page)      # the driver is not the problem


if __name__ == "__main__":
    unittest.main()
