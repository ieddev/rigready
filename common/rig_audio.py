"""
rig_audio.py - measure the sound coming from the transceiver and play a test tone to it.

Uses the package sounddevice (PortAudio; its Windows version brings everything along). Without it the rest of RigReady
still works: available() then says no. No texts for the user, only codes.
"""

import array
import math
import queue
import re
import sys

import rig_usb as usb

RATE = 48000
TONE_HZ = 1500
# Part of full scale, about -3 dB: as loud as Fldigi sends by default. With much less, some transceivers hardly show any power.
TONE_LEVEL = 0.7

# Level like the meter of WSJT-X: 20*log10(rms) of 16-bit samples, 0 to 90 dB. The WSJT-X guide advises about 30 dB
# with only background noise.
LEVEL_NOTHING = 3
LEVEL_SOFT = 15
LEVEL_HIGH = 70
# FM with the squelch open is all noise, much louder than the noise on SSB: a transceiver that is set right for AX25Chat gives
# about 70 dB.
LEVEL_HIGH_FM = 76
# Above that it still works, with little room left for strong stations. It is only too loud when samples are cut off all the
# time: with noise that starts around 80 dB. One click or lightning strike does not count.
LEVEL_LOUD = 80
CLIP = 32000
CLIPPED = 0.001              # part of the samples


def available():
    try:
        import sounddevice  # noqa: F401
        return True
    except (ImportError, OSError):          # OSError: the PortAudio library is missing (Linux)
        return False


def pick_device(devices, hostapis, card, direction):
    """Index of the PortAudio device that belongs to this sound card, or None. Windows: by name through MME, which
    converts the sample rate itself but cuts names off after 31 characters. Linux: by ALSA card number."""
    channels = "max_input_channels" if direction == "in" else "max_output_channels"
    if usb.WINDOWS:
        wanted = usb.sound_names(card)[direction]
        for i, d in enumerate(devices):
            if d[channels] > 0 and hostapis[d["hostapi"]]["name"] == "MME" and wanted and d["name"][:31] == wanted[:31]:
                return i
        return None
    number = ""
    try:
        with open(usb.ASOUND_CARDS, encoding="utf-8") as f:
            m = re.search(rf"^\s*(\d+)\s+\[{re.escape(card)}\s*\]", f.read(), re.M)
            number = m.group(1) if m else ""
    except OSError:
        pass
    return next((i for i, d in enumerate(devices) if number and d[channels] > 0 and f"(hw:{number}," in d["name"]), None)


def _device(card, direction):
    import sounddevice as sd
    sd._terminate()                          # look again: a transceiver may have been plugged in after the start
    sd._initialize()
    index = pick_device(sd.query_devices(), sd.query_hostapis(), card, direction)
    if index is None:
        raise LookupError(card)
    return sd, index


def level(samples):
    """(level in dB like WSJT-X, highest peak) of 16-bit samples; a constant offset does not count."""
    if not samples:
        return 0.0, 0
    mean = sum(samples) / len(samples)
    rms = math.sqrt(sum((s - mean) ** 2 for s in samples) / len(samples))
    return (20 * math.log10(rms) if rms > 1 else 0.0), max(abs(min(samples)), abs(max(samples)))


def clipped(samples):
    """How many samples are at the limit."""
    return sum(abs(s) >= CLIP for s in samples)


def judge(db, cut_off=0.0, fm=False):
    """'nothing', 'soft', 'good', 'high' (works, but little room left) or 'loud'. cut_off: part of the samples at the limit."""
    if cut_off > CLIPPED or db > LEVEL_LOUD:
        return "loud"
    if db > (LEVEL_HIGH_FM if fm else LEVEL_HIGH):
        return "high"
    return "nothing" if db < LEVEL_NOTHING else "soft" if db < LEVEL_SOFT else "good"


def listen(card, seconds=10, progress=None, fm=False):
    """Listen and judge; fm: the transceiver is on FM. Returns {result, db, peak, cut_off} or {result: 'unavailable' | 'no_device' | 'failed', detail}.
    progress(part 0..1, db) is called about twice a second."""
    if not available():
        return {"result": "unavailable", "detail": ""}
    try:
        sd, index = _device(card, "in")
        channels = 1 if usb.WINDOWS else min(2, sd.query_devices(index)["max_input_channels"])
        blocks, levels, peak, cut, total = queue.Queue(), [], 0, 0, 0
        with sd.RawInputStream(samplerate=RATE, device=index, channels=channels, dtype="int16", blocksize=RATE // 2,
                               callback=lambda data, *_: blocks.put(bytes(data))):
            for i in range(int(seconds * 2)):
                samples = array.array("h", blocks.get(timeout=5))[::channels]
                if i == 0:
                    continue                 # the first block often has a click from switching on
                db, top = level(samples)
                levels.append(db)
                peak = max(peak, top)
                cut, total = cut + clipped(samples), total + len(samples)
                if progress:
                    progress((i + 1) / (seconds * 2), db)
        levels.sort()
        db = levels[len(levels) // 2]        # the middle one: a single loud signal does not count
        part = cut / max(total, 1)
        return {"result": judge(db, part, fm), "db": round(db), "peak": peak, "cut_off": round(part, 5)}
    except LookupError:
        return {"result": "no_device", "detail": card}
    except Exception as error:               # PortAudioError, queue.Empty: sound card in use, unplugged, not allowed
        return {"result": "failed", "detail": f"{type(error).__name__}: {error}"}


class Tone:
    """'with Tone(card) as t:' plays a tone until the block ends, or t.quiet(), but never longer than seconds: an interface that
    keys on sound (SignaLink) transmits as long as it plays. t.error is '' or a code, t.detail the reason."""

    def __init__(self, card, seconds=8):
        self.left = int(seconds * RATE)                    # samples that may still sound
        self.card, self.stream, self.error, self.detail, self.phase = card, None, "", "", 0
        self.name, self.gaps = "", 0

    def quiet(self):
        """Silence from now on."""
        self.left = 0

    def about(self):
        """For the log: where the tone went, and how much of it the sound card really took."""
        return {"device": self.name, "channels": self.channels, "seconds": round(self.phase / RATE, 1), "gaps": self.gaps}

    def _fill(self, out, frames, _time=None, status=None):
        self.gaps += bool(status)                          # the sound card had to wait for us
        n = self.channels
        # 1500 Hz at 48000/s repeats every 32 samples, so a small table is exact
        block = array.array("h", bytes(2 * frames * n))
        loud = min(frames, self.left)
        for i in range(loud):
            block[i * n:i * n + n] = array.array("h", [self.table[(self.phase + i) % 32]] * n)
        self.phase += loud
        self.left = max(0, self.left - loud)
        out[:] = block.tobytes()

    def __enter__(self):
        self.table = [int(32767 * TONE_LEVEL * math.sin(2 * math.pi * i / (RATE // TONE_HZ))) for i in range(32)]
        if not available():
            self.error = "unavailable"
            return self
        try:
            sd, index = _device(self.card, "out")
            device = sd.query_devices(index)
            self.channels = min(2, device["max_output_channels"])
            self.name = f'{device["name"]} [{sd.query_hostapis(device["hostapi"])["name"]}]'
            self.stream = sd.RawOutputStream(samplerate=RATE, device=index, channels=self.channels, dtype="int16",
                                             callback=self._fill)
            self.stream.start()
        except LookupError:
            self.error, self.detail = "no_device", self.card
        except Exception as error:
            self.error, self.detail = "failed", f"{type(error).__name__}: {error}"
        return self

    def __exit__(self, *_):
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception as error:
                print(f"tone: {error}", file=sys.stderr, flush=True)
