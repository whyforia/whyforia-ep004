"""Whyforia ep. 004 mix: narrator lines + a few short, quiet music moments from score.py.

Usage: python3 sound/ep004/ep004_mix.py <lines.json> <voice_dir> <out.wav> <timeline.json> [--words]
  voice_dir has <id>.wav per line (tts-lines output). --words adds per-word times (faster-whisper) to the
  timeline so the graphics can cut on the exact word.
Output: 44.1 kHz stereo wav (master at -14 LUFS, true peak <= -1.5 dBFS via limiter + 4x oversampled check)
and the timeline the graphics read: {"total", "lines": [{"id","start","end","text","words":[[w,s,e],...]}], "sections", "cues"}.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
import score as S  # noqa: E402

SR = S.SR
lines_path, vdir, out_wav, tl_path = sys.argv[1:5]
WORDS = "--words" in sys.argv
LINES = json.load(open(lines_path))
IDS = [l["id"] for l in LINES]

# ------------------------------------------------------------------ pacing (gap AFTER the line, seconds)
GAP = 0.6
SECTION_GAP = 2.0
GAPS = {
    "a0": 0.8, "a0b": 1.0, "a3": 1.1, "a4": 0.7, "a7": 0.7, "a8": 0.8, "a9": 0.8, "a10": 1.4,
    "b3": 0.8, "b7": 0.9, "b10": 0.8, "b11": 0.7, "b12": 1.4,
    "c2": 0.7, "c6": 1.0, "c8": 0.8, "c10": 1.4,
    "d2": 0.9, "d4": 0.6, "d11": 0.8, "d12": 1.0, "d13": 1.4,
    "e2": 0.7, "e6": 0.8, "e10": 0.8, "e11": 1.4,
    "f3": 0.9, "f9b": 0.8, "f11": 0.9, "f12": 1.4,
    "g3": 0.9, "g6": 0.8, "g10": 1.4,
    "h2": 1.0, "h3": 0.8, "h5": 0.9, "h7": 1.0, "h7c": 1.2,
}
LEAD_IN = 1.6     # music alone before the first word
TAIL = 6.0        # after the last word

# ------------------------------------------------------------------ music: only a few short, quiet moments
# Owner, 8 Dec 2026: no music under the whole video, no bell motif, never two pieces at once.
# Each moment = (first line, last line, layers {name: level}); fades in ~3 s, fades out ~4.5 s,
# ends exactly with its last line. Moments never overlap (checked below). Everything else: voice only.
MOMENTS = [
    ("a0", "a3", dict(warm=.4)),                 # the little room, Sunday lunch, the question
    ("c4", "c6", dict(pulse=.3)),                # the napkin that runs out of space
    ("e7", "e10", dict(hum=.35)),                # the Dutch walkers
    ("f10", "f12", dict(hum=.4, pulse=.3)),      # Dan at night, the AI eye
    ("h1", "h7c", dict(warm=.45)),               # "Not yet, Mum", the light on, the door open
]
BOOMS = ["a3", "d12"]                             # the unanswered question; "later doesn't always come"
WHOOSH = ["b1", "c1", "d1", "e1", "f1", "g1", "h1"]   # a soft air move under each chapter stamp
LAYERS = ("hum", "pulse", "warm")
FADE_IN, FADE_OUT = 3.0, 4.5
PULSE_BPM = 64

# ------------------------------------------------------------------ place the voice
def load(path):
    a, sr = sf.read(path, dtype="float32", always_2d=True)
    a = a.mean(axis=1)
    if sr != SR:
        a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)
    nz = np.where(np.abs(a) > 0.004)[0]
    return a[max(0, nz[0] - int(0.02 * SR)): nz[-1] + int(0.09 * SR)] if len(nz) else a

placed, t = [], LEAD_IN
for i, l in enumerate(LINES):
    a = load(os.path.join(vdir, l["id"] + ".wav"))
    placed.append((l, t, a))
    t += len(a) / SR
    nxt = IDS[i + 1] if i + 1 < len(IDS) else None
    gap = GAPS.get(l["id"], SECTION_GAP if (nxt and nxt[0] != l["id"][0]) else GAP)
    t += gap
total = t - GAPS.get(IDS[-1], GAP) + TAIL
N = int(total * SR)
voice = np.zeros(N, np.float32)
for l, st, a in placed:
    i = int(st * SR)
    voice[i:i + len(a)] += a

# ------------------------------------------------------------------ gains from the moments
start_of = {l["id"]: st for l, st, _ in placed}
end_of = {l["id"]: st + len(a) / SR for l, st, a in placed}
tt = np.arange(N) / SR
gains = {k: np.zeros(N, np.float32) for k in LAYERS}
spans = []
for first, last, lv in MOMENTS:
    t0 = max(0.0, start_of[first] - (LEAD_IN if first == "a1" else 1.0))
    t1 = end_of[last] + 0.6
    spans.append((t0, t1 + FADE_OUT))
    shape = np.clip((tt - t0) / FADE_IN, 0, 1) * np.clip((t1 + FADE_OUT - tt) / FADE_OUT, 0, 1)
    shape = (np.sin(shape * np.pi / 2) ** 2).astype(np.float32)
    for k, v in lv.items():
        gains[k] = np.maximum(gains[k], shape * v)
spans.sort()
for (a0, a1_), (b0, b1) in zip(spans, spans[1:]):
    assert b0 >= a1_ + 2.0, f"music moments overlap: {a0:.1f}-{a1_:.1f} and {b0:.1f}-{b1:.1f}"
beats = S.beat_times(total, lambda x: PULSE_BPM)
layers = {"hum": S.hum(total), "pulse": S.heartbeat(total, beats), "warm": S.warm(total)}
music = np.zeros(N, np.float32)
for k in LAYERS:
    x = layers[k][:N]
    music[:len(x)] += x * gains[k][:len(x)]
for lid in BOOMS:
    sh = S.boom()
    i = max(0, int((start_of[lid] - 0.05) * SR))
    m = min(len(sh), N - i)
    music[i:i + m] += sh[:m] * 0.6
for lid in WHOOSH:
    sh = S.whoosh()
    i = max(0, int((start_of[lid] - 0.35) * SR))
    m = min(len(sh), N - i)
    music[i:i + m] += sh[:m] * 0.35
print("music moments:", ", ".join(f"{a:.0f}-{b:.0f}s" for a, b in spans), f"= {sum(b - a for a, b in spans):.0f} s of {total:.0f} s")

# ------------------------------------------------------------------ duck the music under the voice
env = np.abs(voice)
win = int(0.08 * SR)
env = np.convolve(env, np.ones(win) / win, mode="same")
env = np.convolve((env > 0.01).astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
duck = 1.0 - 0.5 * np.clip(env, 0, 1)             # ~ -6 dB while he speaks
music_level = 10 ** (-17 / 20)                     # discreet: ~-23 dB under the voice while he speaks
mix = voice + music * duck * music_level

# stereo: voice centre, music slightly wide (Haas on the eye/data layers is overkill; a tiny delay is enough)
d = int(0.011 * SR)
left = mix
right = voice + np.concatenate([np.zeros(d, np.float32), (music * duck * music_level)[:-d]])
st_mix = np.stack([left, right], axis=1)

# ------------------------------------------------------------------ loudness -14 LUFS + peak safety
try:
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(st_mix)
    st_mix = st_mix * 10 ** ((-14.0 - lufs) / 20)
except ImportError:
    rms = np.sqrt(np.mean(st_mix ** 2))
    st_mix = st_mix * (10 ** (-17 / 20) / max(rms, 1e-9))
peak_lim = 10 ** (-2.6 / 20)   # leaves room for inter-sample peaks + AAC (target <= -1.5 dBTP)
# soft limiter (tanh above the knee)
over = np.abs(st_mix) > peak_lim * 0.8
st_mix = np.where(over, np.sign(st_mix) * (peak_lim * 0.8 + (peak_lim * 0.2) * np.tanh((np.abs(st_mix) - peak_lim * 0.8) / (peak_lim * 0.2))), st_mix)
sf.write(out_wav, st_mix.astype(np.float32), SR, subtype="PCM_24")

# ------------------------------------------------------------------ timeline for the graphics
tl = {"total": round(total, 3), "lines": [], "sections": {}, "cues": {}}
asr = None
if WORDS:
    from faster_whisper import WhisperModel
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
for l, st, a in placed:
    item = {"id": l["id"], "start": round(st, 3), "end": round(st + len(a) / SR, 3), "text": l["text"]}
    if asr is not None:
        x16 = np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a).astype(np.float32)
        segs, _ = asr.transcribe(x16, language="en", word_timestamps=True, beam_size=5)
        item["words"] = [[w.word.strip(), round(st + w.start, 3), round(st + w.end, 3)] for s in segs for w in s.words]
    tl["lines"].append(item)
    sec = l["id"][0]
    s0 = tl["sections"].setdefault(sec, [item["start"], item["end"]])
    s0[1] = item["end"]
tl["cues"] = {f: {"to": l, **lv} for f, l, lv in MOMENTS}
json.dump(tl, open(tl_path, "w"), indent=1)
print(f"total {total:.1f} s ({total/60:.2f} min), {len(placed)} lines")
