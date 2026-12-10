"""Whyforia ep. 001 (AI 2027) — original score, synthesised in code (numpy only).

Written for this episode, nothing reused from the sister channel. One continuous piece that follows the story:

  layers (each rendered for the whole episode, then shaped by a gain curve from the cue list)
    hum     machine hum: detuned saws on D, slow-moving low-pass, the datacenter breathing
    pulse   heartbeat kick + sub; its tempo rises with the story (70 -> 118 bpm)
    tick    clock tick on every beat (date cards, countdown feel)
    eye     glass/FM bell motif for the AI "eye": D-A-Eb-C# (a tritone inside), slow, uneasy
    data    quiet 16th-note plucks that speed up when the AI accelerates research
    warm    major pad, used once, ironically ("life has never been better")
    toy     light plucky ostinato in D major for the clumsy 2025 agents (the only bright moment)
  one-shots
    boom    sub drop on reveals, riser before the fork, "cut" = everything stops (silence is a cue too)

All functions take seconds and return float32 mono at SR.
"""
import numpy as np

SR = 44100
D2 = 73.416


def _t(n):
    return np.arange(n, dtype=np.float64) / SR


def hz(semi_from_d2):
    return D2 * 2 ** (semi_from_d2 / 12.0)


def lp_fast(x, cutoff_hz):
    """Fixed-cutoff low-pass via FFT (fast for long buffers)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff_hz) ** 4)
    return np.fft.irfft(X, len(x))


def saw(f, t, phase=0.0):
    p = (f * t + phase) % 1.0
    return 2 * p - 1


def env_ad(n, a, d):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    e[na:] = np.exp(-np.arange(n - na) / (d * SR))
    return e


# ---------------------------------------------------------------- layers
def hum(dur, seed=1):
    n = int(dur * SR)
    t = _t(n)
    rng = np.random.default_rng(seed)
    x = np.zeros(n)
    for semi, amp in ((0, 1.0), (7, 0.55), (12, 0.35), (-12, 0.6)):
        for det in (-0.11, 0.0, 0.13):
            x += amp * saw(hz(semi) * 2 ** (det / 12), t, rng.random())
    # slow breathing filter: 180..900 Hz, period ~11 s, applied in 4 bands blended by an LFO
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * t / 11.3)
    lo = lp_fast(x, 220)
    hi = lp_fast(x, 900)
    y = lo * (1 - lfo) + hi * lfo
    y += 0.25 * np.sin(2 * np.pi * hz(-12) * t)          # sub
    y *= 0.9 + 0.1 * np.sin(2 * np.pi * t * 0.31)        # slight amplitude wobble
    return (y / np.max(np.abs(y)) * 0.5).astype(np.float32)


def beat_times(dur, bpm_at):
    """Beat onsets for a tempo curve bpm_at(t)."""
    out, t = [], 0.0
    while t < dur:
        out.append(t)
        t += 60.0 / max(30.0, bpm_at(t))
    return np.array(out)


def kick(len_s=0.6, f0=110, f1=42):
    n = int(len_s * SR)
    t = _t(n)
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 7.5)).astype(np.float32)


def heartbeat(dur, beats):
    """lub-dub: two kicks per beat, the second softer and 0.22 s later."""
    n = int(dur * SR)
    y = np.zeros(n, np.float32)
    k1, k2 = kick(), kick(0.45, 95, 40) * 0.55
    for b in beats:
        for off, k in ((0.0, k1), (0.22, k2)):
            i = int((b + off) * SR)
            if i >= n:
                continue
            m = min(len(k), n - i)
            y[i:i + m] += k[:m]
    return y * 0.8


def tick(dur, beats, rng_seed=3):
    n = int(dur * SR)
    y = np.zeros(n, np.float32)
    rng = np.random.default_rng(rng_seed)
    cl = rng.standard_normal(int(0.012 * SR)) * np.exp(-np.arange(int(0.012 * SR)) / (0.0025 * SR))
    cl = np.diff(np.concatenate([[0], cl]))                # high-passed click
    tone = np.sin(2 * np.pi * 3100 * _t(len(cl))) * np.exp(-np.arange(len(cl)) / (0.003 * SR))
    c = (cl * 0.6 + tone * 0.4).astype(np.float32)
    for k, b in enumerate(beats):
        i = int(b * SR)
        if i + len(c) < n:
            y[i:i + len(c)] += c * (1.0 if k % 2 == 0 else 0.7)   # tick-tock
    return y * 0.5


def bell(f, len_s=3.5, index=2.2):
    n = int(len_s * SR)
    t = _t(n)
    mod = np.sin(2 * np.pi * f * 3.5 * t) * index * np.exp(-t * 1.8)
    x = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 1.1)
    x += 0.3 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 2.5)
    return x.astype(np.float32)


def eye(dur, every=2.4, octave=2):
    """The AI motif: D A Eb C# repeating, each note a glass bell; octave raises with each Agent."""
    n = int(dur * SR)
    y = np.zeros(n, np.float32)
    motif = [0, 7, 1, -1]
    notes = [bell(hz(12 * octave + s)) for s in motif]
    t, k = 0.0, 0
    while t < dur:
        b = notes[k % 4]
        i = int(t * SR)
        m = min(len(b), n - i)
        y[i:i + m] += b[:m] * (0.9 if k % 4 == 0 else 0.65)
        t += every
        k += 1
    # long dark reverb tail: simple multi-tap feedback delay
    out = y.copy()
    for d, g in ((0.37, 0.45), (0.53, 0.35), (0.79, 0.28), (1.13, 0.2)):
        s = int(d * SR)
        out[s:] += y[:-s] * g
    return out * 0.35


def data(dur, rate_at, seed=5):
    """16th-note plucks on a D-minor cluster; rate_at(t) = notes per second."""
    n = int(dur * SR)
    y = np.zeros(n, np.float32)
    rng = np.random.default_rng(seed)
    scale = [12, 15, 19, 22, 24, 26, 27, 31]
    pl = {s: (np.sin(2 * np.pi * hz(12 + s) * _t(int(0.18 * SR))) * np.exp(-np.arange(int(0.18 * SR)) / (0.035 * SR))).astype(np.float32) for s in scale}
    t = 0.0
    while t < dur:
        r = rate_at(t)
        if r <= 0.1:
            t += 0.25
            continue
        p = pl[scale[rng.integers(len(scale))]]
        i = int(t * SR)
        m = min(len(p), n - i)
        y[i:i + m] += p[:m] * (0.6 + 0.4 * rng.random())
        t += 1.0 / r
    return y * 0.35


def warm(dur):
    """D major pad (D F# A + 9th), slow attack; the one 'too good to be true' moment."""
    n = int(dur * SR)
    t = _t(n)
    x = np.zeros(n)
    for semi in (12, 16, 19, 26, 24):
        for det in (-0.07, 0.07):
            x += np.sin(2 * np.pi * hz(semi) * 2 ** (det / 12) * t) + 0.3 * np.sin(2 * np.pi * hz(semi) * 2 * t)
    x *= 0.85 + 0.15 * np.sin(2 * np.pi * t * 0.2)
    return (x / np.max(np.abs(x)) * 0.45).astype(np.float32)


def toy(dur, bpm=104):
    """Light plucky ostinato in D major for the clumsy early agents (with a 'wrong note' stumble)."""
    n = int(dur * SR)
    y = np.zeros(n, np.float32)
    step = 60.0 / bpm / 2
    pat = [24, 28, 31, 28, 26, 30, 33, 29]   # the 29 is the stumble
    def pluck(f):
        m = int(0.22 * SR)
        tt = _t(m)
        return ((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 14)).astype(np.float32)
    plucks = {s: pluck(hz(s)) for s in set(pat)}
    t, k = 0.0, 0
    while t < dur:
        p = plucks[pat[k % len(pat)]]
        i = int(t * SR)
        m = min(len(p), n - i)
        y[i:i + m] += p[:m]
        t += step
        k += 1
    return y * 0.3


# ---------------------------------------------------------------- one-shots
def boom():
    n = int(3.2 * SR)
    t = _t(n)
    f = 30 + 55 * np.exp(-t * 3.0)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.3)
    noise = np.random.default_rng(9).standard_normal(n) * np.exp(-t * 18) * 0.25
    return (x + lp_fast(noise, 400)).astype(np.float32) * 0.9


def riser(len_s=4.0):
    n = int(len_s * SR)
    t = _t(n)
    noise = np.random.default_rng(11).standard_normal(n)
    a = lp_fast(noise, 600) * (t / len_s) ** 2
    b = (noise - lp_fast(noise, 2500)) * (t / len_s) ** 3 * 0.5
    tone = np.sin(2 * np.pi * np.cumsum(hz(12) * 2 ** (2 * t / len_s)) / SR) * (t / len_s) ** 2 * 0.4
    x = a + b + tone
    return (x / np.max(np.abs(x)) * 0.6).astype(np.float32)


def whoosh(len_s=0.7):
    n = int(len_s * SR)
    t = _t(n)
    noise = np.random.default_rng(13).standard_normal(n)
    e = np.sin(np.pi * t / len_s) ** 2
    return (lp_fast(noise, 1800) * e * 0.35).astype(np.float32)
