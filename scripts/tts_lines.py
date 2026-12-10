"""Whyforia narrator voice for a list of lines, on CPU: the official ZONOS3 ggml CLI + the voice preset.

Usage: python3 scripts/tts_lines.py <lines.json> <out_dir> [voice.json]
  lines.json: [{"id": "a1", "text": "...", "seed": 11 (optional)}, ...]  ->  <out_dir>/<id>.wav (44.1 kHz mono)
  voice.json: default voices/whyforia_narrator_v1.json (base embedding + Studio controls)
Env: ZONOS_DIR (default zonos), MODELS_DIR (default models), CHECK=0 to skip the ASR check.
Every line is checked (duration against the words, faster-whisper transcript, no talking past the text) and
re-rendered with another seed when it fails (3 tries). Writes report.json and report.md in out_dir.
A line ending in a dash or an ellipsis loses its last word in ZONOS: end every line with . ! or ?
"""
import json, os, re, subprocess, sys, time
import numpy as np
import soundfile as sf

lines_path, out = sys.argv[1], sys.argv[2]
voice_path = sys.argv[3] if len(sys.argv) > 3 else "voices/whyforia_narrator_v1.json"
zonos = os.environ.get("ZONOS_DIR", "zonos")
models = os.environ.get("MODELS_DIR", "models")
voice = json.load(open(voice_path))
cli = os.path.join(zonos, "servers/ggml/build/zonos3-cli")
backbone = os.path.join(models, "gguf/backbone-ptq.gguf")
emb = os.path.join(zonos, voice["base_embedding"])
wps = voice.get("words_per_second", 2.8)
os.makedirs(out, exist_ok=True)

asr = None
if os.environ.get("CHECK", "1") != "0":
    from faster_whisper import WhisperModel
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")

def words_of(s):
    return re.findall(r"[a-z0-9']+", s.lower())

def check(wav, text):
    a, sr = sf.read(wav, dtype="float32")
    if a.ndim > 1:
        a = a.mean(axis=1)
    dur = len(a) / sr
    ws = words_of(text)
    expect = max(1.0, len(ws) / wps)
    if asr is None:
        return True, dur, 1.0, ""
    x16 = np.interp(np.arange(0, len(a), sr / 16000.0), np.arange(len(a)), a).astype(np.float32)
    segs, _ = asr.transcribe(x16, language="en", beam_size=5)
    heard = " ".join(s.text for s in segs).strip()
    hw = words_of(heard)
    hit = sum(1 for w in ws if w in hw) / max(1, len(ws))
    extra = len(hw) / max(1, len(ws))
    ok = (0.55 * expect <= dur <= 1.9 * expect + 1.0) and hit >= 0.85 and extra <= 1.3
    return ok, dur, hit, heard

report = []
ALL = json.load(open(lines_path))
ONLY = [x for x in os.environ.get("ONLY", "").replace(",", " ").split() if x]
if ONLY:
    ALL = [l for l in ALL if l["id"] in ONLY]
PARTS, PART = int(os.environ.get("PARTS", "1")), int(os.environ.get("PART", "0"))
ALL = [l for i, l in enumerate(ALL) if i % PARTS == PART]
for ln in ALL:
    text = ln["text"].strip()
    if not re.search(r"[.!?]$", text):
        text += "."
    seed0 = int(ln.get("seed", 11))
    final = os.path.join(out, ln["id"] + ".wav")
    tries = []
    for k in range(3):
        seed = seed0 + 100 * k
        wav = os.path.join(out, f"{ln['id']}_s{seed}.wav")
        n_frames = int(max(450, len(words_of(text)) / wps * 2.2 * 25))
        cmd = [cli, backbone, "--tts", text, wav, "--speaker-embedding", emb, "--seed", str(seed), "--cpu",
               "--max", str(n_frames)]
        for c, v in voice["controls"].items():
            cmd += ["--control", f"{c}={v}"]
        t = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True)
        gen = round(time.time() - t, 1)
        if p.returncode != 0 or not os.path.exists(wav):
            err = (p.stderr.strip().splitlines() or ["cli error"])[-1][:200]
            tries.append({"seed": seed, "ok": False, "error": err, "gen_s": gen})
            print(ln["id"], seed, "CLI ERROR", err, flush=True)
            continue
        ok, dur, hit, heard = check(wav, text)
        tries.append({"seed": seed, "ok": ok, "dur_s": round(dur, 2), "words_heard": round(hit, 3),
                      "heard": heard, "gen_s": gen})
        print(ln["id"], seed, "ok" if ok else "BAD", f"{dur:.1f}s", f"{hit:.0%}", flush=True)
        if ok:
            os.replace(wav, final)
            break
    else:
        good = [t for t in tries if "dur_s" in t]
        if good:   # keep the best failed take so the run still produces audio; flagged in the report
            best = max(good, key=lambda t: t["words_heard"])
            os.replace(os.path.join(out, f"{ln['id']}_s{best['seed']}.wav"), final)
    for f in os.listdir(out):
        if re.match(re.escape(ln["id"]) + r"_s\d+\.wav$", f):
            os.remove(os.path.join(out, f))
    report.append({"id": ln["id"], "text": text, "ok": any(t["ok"] for t in tries), "tries": tries})

json.dump(report, open(os.path.join(out, f"report_{PART}.json"), "w"), indent=2)
rows = ["| line | ok | seed | duration | words heard | transcript |", "|---|---|---|---|---|---|"]
for r in report:
    t = r["tries"][-1]
    rows.append(f"| {r['id']} | {'yes' if r['ok'] else 'NO'} | {t['seed']} | {t.get('dur_s', 0)} s | "
                f"{t.get('words_heard', 0):.0%} | {t.get('heard', t.get('error', ''))} |")
open(os.path.join(out, f"report_{PART}.md"), "w").write("\n".join(rows) + "\n")
print("\n".join(rows))
bad = [r["id"] for r in report if not r["ok"]]
print("FAILED LINES:", bad if bad else "none")
