"""Voice QA for every narrator line: two ASR models + timing checks. Flags what a human would hear as wrong.

Usage: python3 scripts/voice_qa.py <lines.json> <voice_dir> <out.json>   (env PARTS/PART to split the work)
Per line it reports:
  - words of the script that BOTH models miss or mishear (the real problems; one model alone = ASR noise)
  - extra words both models hear (talking past the text, repeats)
  - closed: the last two script words are heard at the end by both models (sentence finished, not cut)
  - pause_max: longest silence between words (a broken sentence shows as a long gap)
  - tail_cut: energy in the last 40 ms is high (the last syllable was chopped)
  - wps: words per second (pace outliers)
"""
import difflib
import json
import os
import re
import sys

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from num2words import num2words

lines_path, vdir, out = sys.argv[1:4]
PARTS, PART = int(os.environ.get("PARTS", "1")), int(os.environ.get("PART", "0"))
L = [l for i, l in enumerate(json.load(open(lines_path))) if i % PARTS == PART]
ONLY = [x for x in os.environ.get("ONLY", "").replace(",", " ").split() if x]
if ONLY:
    L = [l for l in L if l["id"] in ONLY]


def num_words(tok):
    t = tok.replace(",", "")
    try:
        if re.fullmatch(r"(19|20)\d\d", t):
            return num2words(int(t), to="year")
        if re.fullmatch(r"\d+(\.\d+)?", t):
            return num2words(float(t) if "." in t else int(t))
        if re.fullmatch(r"\d+(st|nd|rd|th)", t):
            return num2words(int(t[:-2]), to="ordinal")
    except Exception:
        pass
    return tok


def norm(s):
    s = s.lower().replace("’", "'").replace("%", " percent")
    s = re.sub(r"(\d),(\d)", r"\1\2", s)
    toks = re.findall(r"[a-z0-9.']+", s)
    toks = [num_words(t.strip(".")) for t in toks]
    s = " ".join(toks).replace("-", " ")
    s = re.sub(r"[^a-z' ]", " ", s)
    w = s.split()
    fix = {"recognize": "recognise", "civilization": "civilisation", "datacentres": "datacenters",
           "datacentre": "datacenter"}
    out = []
    for x in w:
        out.append(fix.get(x, x))
    return " ".join(out).replace("data centers", "datacenters").replace("data center", "datacenter").replace(
        "open brain", "openbrain").replace("deep cent", "deepcent").replace("deep sent", "deepcent").split()


models = {"large-v3": WhisperModel("large-v3", device="cpu", compute_type="int8"),
          "medium.en": WhisperModel("medium.en", device="cpu", compute_type="int8")}
res = []
for l in L:
    p = os.path.join(vdir, l["id"] + ".wav")
    if not os.path.exists(p):
        res.append({"id": l["id"], "missing": True})
        continue
    a, sr = sf.read(p, dtype="float32", always_2d=True)
    a = a.mean(axis=1)
    x16 = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
    ref = norm(l["text"])
    r = {"id": l["id"], "text": l["text"], "dur": round(len(a) / sr, 2)}
    misses, extras, heard, closed, pauses = [], [], {}, [], []
    for name, m in models.items():
        segs, _ = m.transcribe(x16, language="en", beam_size=5, word_timestamps=True,
                               initial_prompt="OpenBrain, DeepCent, Agent One, Kokotajlo, datacenters.")
        segs = list(segs)
        words = [w for s in segs for w in s.words]
        hyp = norm(" ".join(w.word for w in words))
        heard[name] = " ".join(hyp)
        sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
        miss, extra = set(), []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op in ("replace", "delete"):
                miss |= set(range(i1, i2))
            if op in ("replace", "insert"):
                extra += hyp[j1:j2]
        misses.append(miss)
        extras.append(extra)
        closed.append(len(ref) < 2 or (ref[-1] in hyp[-3:]))
        gaps = [round(b.start - a_.end, 2) for a_, b in zip(words, words[1:])]
        pauses.append(max(gaps) if gaps else 0.0)
    both = sorted(misses[0] & misses[1])
    r["both_missed"] = [ref[i] for i in both]
    r["extra_both"] = sorted(set(extras[0]) & set(extras[1]))
    r["closed"] = bool(all(closed))
    r["pause_max"] = float(max(pauses))
    tail = a[-int(0.04 * sr):]
    r["tail_cut"] = bool(np.sqrt(np.mean(tail ** 2)) > 0.05)
    r["wps"] = round(len(ref) / max(0.5, r["dur"]), 2)
    r["heard"] = heard
    r["ok"] = bool((not r["both_missed"]) and (not r["extra_both"]) and r["closed"] and r["pause_max"] < 1.0 and not r["tail_cut"])
    res.append(r)
    print(l["id"], "OK" if r["ok"] else "CHECK", r["both_missed"], r["extra_both"], r["closed"], r["pause_max"], r["wps"], flush=True)
json.dump(res, open(out, "w"), indent=1)
