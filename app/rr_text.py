"""
rr_text.py - all texts of RigReady, one file per language in lang/.

t = Text("nl"); t("find.title") or t("busy.by", port="COM5", who="WSJT-X"). The result is safe HTML: values are escaped
and **text** becomes bold. t.plain() gives the bare text. A language that misses a text falls back to English, then Dutch.
"""

import html
import json
import locale
import os
import re
import sys

BASE = getattr(sys, "_MEIPASS", "") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LANG_DIR = os.path.join(BASE, "lang")
LANGUAGES = ("nl", "en", "de")
FALLBACK = ("en", "nl")


def load(lang):
    with open(os.path.join(LANG_DIR, lang + ".json"), encoding="utf-8") as f:
        return json.load(f)


_TEXTS = {lang: load(lang) for lang in LANGUAGES}


def system_language():
    """The language of Windows or Linux if RigReady speaks it, otherwise English."""
    code = ""
    if sys.platform == "win32":
        try:
            import ctypes
            code = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "")
        except (OSError, AttributeError):
            pass
    else:
        code = os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
    return code[:2].lower() if code[:2].lower() in LANGUAGES else "en"


class Text:
    def __init__(self, lang):
        self.lang = lang if lang in LANGUAGES else "en"

    def plain(self, key, **values):
        for lang in (self.lang, *FALLBACK):
            if key in _TEXTS[lang]:
                return _TEXTS[lang][key].format(**values)
        return key

    def has(self, key):
        return any(key in texts for texts in _TEXTS.values())

    def __call__(self, key, **values):
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(self.plain(key, **values)))

    def pick(self, per_language, program=""):
        """The right one of {nl, en, de} (explanations in common/data), escaped. {program} in it: the chosen program."""
        text = next((per_language[x] for x in (self.lang, *FALLBACK) if per_language.get(x)), "")
        return html.escape(text.replace("{program}", program))

    def names(self, names):
        """'WSJT-X', 'WSJT-X of JTDX' or 'A, B of C'."""
        return names[0] if len(names) == 1 else ", ".join(names[:-1]) + f" {self.plain('or')} " + names[-1]

    def mhz(self, hz):
        """14074000 -> '14,074 MHz' (nl, de) or '14.074 MHz' (en)."""
        text = f"{hz / 1e6:.6f}".rstrip("0")
        whole, _, part = text.partition(".")
        return f"{whole}{'.' if self.lang == 'en' else ','}{part.ljust(3, '0')} MHz"
