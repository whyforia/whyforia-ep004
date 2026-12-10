"""Whyforia ep. 003 montage: shots from scenes_ep004.SHOTS placed on the voice timeline.

Usage (same CLI as the render workflow):
  python3 ep002.py <timeline.json> none <out.mp4> [--from A --to B]
  python3 ep002.py <timeline.json> none x.mp4 --still t1 png1 [t2 png2 ...]
  python3 ep002.py <timeline.json> --list          (prints the shot list + runs check())
Cutting: a line has one or more designed pieces (@shot(id, part)). Pieces are cut on word starts: on the
cue word in CUES when given, otherwise on the sentence start nearest to an even split. A piece that would
still be longer than MAX gets a re-framed second half of the same drawing (never a repeat of the frame).
"""
import json
import math
import re
import sys

import engine
from scenes_ep004 import SHOTS

MAX = 4.95     # the owner's rule: no shot over 5 s
MIN = 1.0      # no flash shots

# (line, part) -> the spoken word that piece starts on (first match after the previous cut)
CUES = {}


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def parts_of(lid):
    n = 0
    while (lid, n) in SHOTS:
        n += 1
    return n


def cut(l, a, b):
    """-> [(start, end, part, reframe)]"""
    lid = l["id"]
    P = parts_of(lid)
    words = l.get("words", [])
    edges = [a]
    for k in range(1, P):
        prev = edges[-1]
        cue = CUES.get((lid, k))
        c = None
        if cue:
            hits = [w[1] for i, w in enumerate(words) if norm(w[0]) == norm(cue) and w[1] - prev >= MIN and b - w[1] >= MIN and i > 0]
            if k == 1 and lid in ("d4", "d19", "g7", "g5"):
                hits = hits[-1:] if lid != "d19" else hits
            c = hits[0] if hits else None
            if lid == "d4" and words:
                ex = [w[1] for w in words if norm(w[0]) == "exhibit"]
                c = ex[1] if len(ex) > 1 else c
        if c is None:
            sent = [words[i + 1][1] for i in range(len(words) - 1) if re.search(r"[.?!,]$", words[i][0])]
            target = a + (b - a) * k / P
            rest = (P - k) * MAX                       # what the remaining pieces can hold
            ok = lambda s: MIN <= s - prev <= MAX and b - s >= MIN and b - s <= rest
            cand = [s for s in sent if ok(s)]
            if not cand:                               # no sentence start fits: nearest word start
                cand = [w[1] for w in words[1:] if ok(w[1])]
            if not cand and ok(target):                # words missing from the alignment: even split
                cand = [target]
            c = min(cand, key=lambda s: abs(s - target)) if cand else None
        if c is None:
            break
        edges.append(c)
    edges.append(b)
    out = []
    for k, (x0, x1) in enumerate(zip(edges[:-1], edges[1:])):
        if x1 - x0 <= MAX:
            out.append((x0, x1, k, 0))
            continue
        n = math.ceil((x1 - x0) / (MAX - 0.2))
        starts = [w[1] for w in words if x0 + MIN < w[1] < x1 - MIN]
        cuts, prev = [], x0
        for j in range(1, n):
            target = x0 + (x1 - x0) * j / n
            cand = [s for s in starts if MIN <= s - prev <= MAX and abs(s - target) < 1.3]
            cc = min(cand, key=lambda s: abs(s - target)) if cand else target
            cuts.append(cc)
            prev = cc
        e2 = [x0] + cuts + [x1]
        out += [(y0, y1, k, j) for j, (y0, y1) in enumerate(zip(e2[:-1], e2[1:]))]
    return out


def plan(tl):
    lines = tl["lines"]
    total = tl["total"]
    out = []
    for i, l in enumerate(lines):
        a = 0.0 if i == 0 else l["start"]
        if i + 1 == len(lines):
            out_end = min(total - 3.0, l["end"] + 2.4)
            out += [(x0, x1, l["id"], k, r) for x0, x1, k, r in cut(l, a, out_end)]
            out.append((out_end, total, "end", 0, 0))
            break
        b = lines[i + 1]["start"]
        out += [(x0, x1, l["id"], k, r) for x0, x1, k, r in cut(l, a, b)]
    return out


def wrap(fn, reframe, t_off=0.0, d_all=None):
    """reframe 0 = the shot as designed. A long single-design line is ONE continuous animation of length
    d_all; its later pieces are cut-ins: the same action carries on (t_off) from a tighter, shifted frame."""
    from kit02 import vignette
    off = {0: (0, 0), 1: (-26, 12), 2: (30, -8), 3: (0, 14)}.get(reframe, (0, 0))
    z0 = 1.0 if reframe == 0 else 1.07

    def shot_fn(ctx, t, d):
        import kit02
        kit02.SCREEN_SCALE[0] = engine.SCALE
        ctx.save()
        if reframe:
            ctx.translate(engine.W / 2, engine.H / 2)
            z = z0 + 0.02 * t / max(d, 0.1)
            ctx.scale(z, z)
            ctx.translate(-engine.W / 2 + off[0], -engine.H / 2 + off[1])
        fn(ctx, t + t_off, d_all if d_all else d)
        ctx.restore()
        ctx.identity_matrix()
        ctx.scale(engine.SCALE, engine.SCALE)
        vignette(ctx)
    return shot_fn


def check(p, tl):
    errs = []
    ids = [l["id"] for l in tl["lines"]]
    for lid in ids:
        if (lid, 0) not in SHOTS:
            errs.append(f"no shot for line {lid}")
    used = set()
    for x0, x1, lid, k, r in p:
        used.add((lid, k))
        if x1 - x0 > 5.0 + 1e-6:
            errs.append(f"{lid}/{k}: {x1 - x0:.2f} s > 5 s")
        if x1 - x0 < MIN - 1e-6:
            errs.append(f"{lid}/{k}: {x1 - x0:.2f} s flash")
    for (a0, a1, *_), (b0, *_x) in zip(p, p[1:]):
        if abs(a1 - b0) > 1e-6:
            errs.append(f"gap/overlap at {a1:.2f}")
    for x0, x1, lid, k, r in p:
        if r:
            errs.append(f"{lid}/{k}: re-framed repeat of the same drawing (owner rule 10 Dec 2026: every cut is a new design)")
    fns = list(SHOTS.values())
    if len(set(fns)) != len(fns):
        errs.append("a shot function is registered twice")
    missing = [k for k in SHOTS if k not in used]
    if errs:
        raise SystemExit("check failed:\n" + "\n".join(errs))
    return missing


def timeline(tl):
    p = plan(tl)
    missing = check(p, tl)
    # group the pieces of one design: they share one clock
    span = {}
    for x0, x1, lid, k, r in p:
        a, b = span.get((lid, k), (x0, x1))
        span[(lid, k)] = (min(a, x0), max(b, x1))
    out = []
    for x0, x1, lid, k, r in p:
        a, b = span[(lid, k)]
        out.append((x0, x1, wrap(SHOTS[(lid, k)], r, x0 - a, b - a), {}))
    return out, p, missing


if __name__ == "__main__":
    tl = json.load(open(sys.argv[1]))
    TL, p, missing = timeline(tl)
    if "--list" in sys.argv:
        for x0, x1, lid, k, r in p:
            print(f"{x0:7.2f} {x1:7.2f} {x1 - x0:5.2f}  {lid}/{k}{' reframe' + str(r) if r else ''}")
        print(f"{len(p)} shots, total {tl['total']:.1f} s, longest {max(b - a for a, b, *_ in p):.2f} s, "
              f"reframes {sum(1 for x in p if x[4])}, unused designs {missing}")
        sys.exit(0)
    out = sys.argv[3]
    if "--still" in sys.argv:
        args = sys.argv[sys.argv.index("--still") + 1:]
        for t, png in zip(args[::2], args[1::2]):
            engine.still(TL, float(t), png)
        sys.exit(0)
    a = float(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 0.0
    b = float(sys.argv[sys.argv.index("--to") + 1]) if "--to" in sys.argv else tl["total"]
    b = min(b, tl["total"])
    engine.render(TL, tl["total"], out, frames=range(int(round(a * engine.FPS)), int(round(b * engine.FPS))))
