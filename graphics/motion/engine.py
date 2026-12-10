"""Whyforia motion graphics: a tiny, dependency-light engine (pycairo + ffmpeg).

Why not HyperFrames/Chrome: the render box (any CI runner) may have no network to install Chrome;
pycairo + ffmpeg are enough for cards, numbers, charts, diagrams, puppets and kinetic type, and
everything stays deterministic and free.

A scene is a function draw(ctx, t, d, **params): t = seconds since the scene started,
d = scene duration. The renderer composes scenes over a timeline and pipes BGRA frames
into ffmpeg, in parallel over CPU cores.
"""
import math
import os
import subprocess
from multiprocessing import Pool

import cairo

W, H, FPS = 1920, 1080, 30   # layout coordinates (scenes are drawn in this space)
SCALE = int(os.environ.get("WHY_SCALE", "2"))   # 2 -> renders 3840x2160 (4K)
OW, OH = W * SCALE, H * SCALE

# --- base palette (flat cartoon) ---------------------------------------------------
# Warm cream paper, thick dark outlines, bright flat fills, red only for danger. Never a near-black
# background: it bands and blocks under video compression. Scene code that paints full frames
# (toon.py) brings its own vivid palette; these names are the engine-level defaults
# (ACCENT = "the accent"; AMBER is kept as an alias for older scene code).
BG = (0xFF / 255, 0xF3 / 255, 0xDC / 255)
ACCENT = (0xFF / 255, 0x8A / 255, 0x2B / 255)
AMBER = ACCENT
INK = (0x1C / 255, 0x1B / 255, 0x22 / 255)
GREY = (0x6E / 255, 0x67 / 255, 0x5C / 255)
DIM = (0xF2 / 255, 0xE2 / 255, 0xC2 / 255)
RED = (0xE8 / 255, 0x3F / 255, 0x4B / 255)
GREEN = (0x3D / 255, 0xD6 / 255, 0x8C / 255)
HEAD = os.environ.get("WHY_HEAD", "Fredoka")    # headline face (OFL, fonts/Fredoka.ttf)
MONO = os.environ.get("WHY_MONO", "Fredoka")    # data, labels
SERIF = os.environ.get("WHY_SERIF", "Fredoka")  # quotes

# --- per-episode theme ----------------------------------------------------------------
# WHY_THEME="" (default): scenes paint full frames themselves (toon.py backgrounds), nothing is drawn
#   under them. WHY_THEME=paper: a faint dot grid on the cream paper with three slow spinning coins
#   (backdrop_toon), for scenes that only draw a subject. An episode may add its own theme here:
#   one background colour, one accent, one backdrop motif.
THEME = os.environ.get("WHY_THEME", "")


# --- easing ------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def prog(t, start, dur):
    return clamp((t - start) / dur) if dur > 0 else float(t >= start)


def fade_io(t, d, fi=0.35, fo=0.35):
    return min(prog(t, 0, fi), 1 - prog(t, d - fo, fo))


# --- drawing helpers ---------------------------------------------------------
def rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def font(ctx, face=HEAD, size=60, bold=True, italic=False):
    ctx.select_font_face(face, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def text(ctx, s, x, y, color=INK, a=1.0, align="left", face=HEAD, size=60, bold=True,
         italic=False, tracking=0.0):
    """Draw s with its baseline at y. align: left|center|right. Returns width."""
    font(ctx, face, size, bold, italic)
    if tracking:
        widths = [ctx.text_extents(ch).x_advance + tracking for ch in s]
        w = sum(widths) - tracking
    else:
        w = ctx.text_extents(s).x_advance
    x0 = x - w / 2 if align == "center" else x - w if align == "right" else x
    rgba(ctx, color, a)
    if tracking:
        cx = x0
        for ch, cw in zip(s, widths):
            ctx.move_to(cx, y)
            ctx.show_text(ch)
            cx += cw
    else:
        ctx.move_to(x0, y)
        ctx.show_text(s)
    return w


def text_width(ctx, s, face=HEAD, size=60, bold=True):
    font(ctx, face, size, bold)
    return ctx.text_extents(s).x_advance


def wrap(ctx, s, max_w, face=HEAD, size=60, bold=True):
    font(ctx, face, size, bold)
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if ctx.text_extents(trial).x_advance > max_w and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def source_tag(ctx, s, a=1.0):
    """Small source reference, bottom-left (editorial policy: every claim sourced)."""
    text(ctx, s, 80, H - 60, GREY, 0.85 * a, face=MONO, size=24, bold=False)


# --- finishing layer (fine dither), built once per process ---------------------
_FINISH = {}


def _finish_layers():
    """Fine full-resolution dither (±1-2 levels): keeps gradients smooth (no banding) after
    compression; far too fine to read as grain."""
    if _FINISH:
        return _FINISH
    import numpy as np
    dith = []
    for k in range(1):  # one static pattern: smooth gradients without costing bitrate every frame
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, OW, OH)
        stride = s.get_stride()
        rng = np.random.default_rng(k)
        white = rng.random((OH, OW)) < 0.5
        al = 5  # premultiplied: white at alpha 5 or black at alpha 5 -> about ±1 level
        arr = np.zeros((OH, stride // 4, 4), dtype=np.uint8)
        arr[:, :OW, 0] = arr[:, :OW, 1] = arr[:, :OW, 2] = np.where(white, al, 0)
        arr[:, :OW, 3] = al
        s.get_data()[:] = arr.tobytes()
        s.mark_dirty()
        dith.append(s)
    _FINISH["dither"] = dith
    return _FINISH


def finish(ctx, frame_idx):
    f = _finish_layers()
    ctx.save()
    ctx.identity_matrix()
    # no vignette: the look is bright flat cartoon paper; only the fine dither is applied
    ctx.set_source_surface(f["dither"][frame_idx % len(f["dither"])], 0, 0)
    ctx.paint()
    ctx.restore()


def backdrop_toon(ctx, t):
    """WHY_THEME=paper backdrop: faint dot grid on cream paper and three small coins spinning slowly in the margins."""
    ctx.save()
    rgba(ctx, DIM, 1.0)
    for y in range(30, H, 60):
        for x in range(30 + (30 if (y // 60) % 2 else 0), W, 60):
            ctx.arc(x, y, 3.2, 0, 2 * math.pi)
            ctx.fill()
    for k, (cx, cy, r, sp) in enumerate(((140, 160, 34, 0.7), (1790, 930, 40, 0.55), (1760, 140, 26, 0.9))):
        sx = abs(math.cos(t * sp * 2 + k))
        cy2 = cy + 10 * math.sin(t * 0.8 + k * 2)
        ctx.save()
        ctx.translate(cx, cy2)
        ctx.scale(max(sx, 0.08), 1)
        ctx.arc(0, 0, r, 0, 2 * math.pi)
        ctx.set_source_rgba(1.0, 0.79, 0.24, 0.35)
        ctx.fill_preserve()
        ctx.restore()
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.18)
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()


# --- rendering ---------------------------------------------------------------
_TIMELINE = None


def _render_frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, OW, OH)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    ctx.scale(SCALE, SCALE)
    rgba(ctx, BG)
    ctx.paint()
    if THEME == "paper":
        backdrop_toon(ctx, t)
    for start, end, fn, params in _TIMELINE:
        if start <= t < end:
            ctx.save()
            ctx.new_path()
            fn(ctx, t - start, end - start, **params)
            ctx.restore()
    finish(ctx, i)
    surf.flush()
    return bytes(surf.get_data())


def _init(timeline):
    global _TIMELINE
    _TIMELINE = timeline
    _finish_layers()


def _render_segment(job):
    """One worker renders a contiguous frame range straight into its own MP4 (low memory)."""
    a, b, path = job
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
           # 10-bit H.264 (High 10): no banding in dark gradients; YouTube accepts it.
           # BT.709 tags so Macs/Retina show the intended colours and gamma.
           "-vf", "scale=out_color_matrix=bt709:out_range=tv",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p10le",
           "-profile:v", "high10", "-colorspace", "bt709", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-color_range", "tv", "-threads", "2", path]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(a, b):
        ff.stdin.write(_render_frame(i))
    ff.stdin.close()
    ff.wait()
    return path


def render(timeline, total, out_path, audio=None, workers=None, frames=None, seg_seconds=10):
    """timeline: list of (start, end, draw_fn, params). Writes an H.264 MP4 (with audio if given).
    Frames are rendered in ~10 s segments in parallel, then concatenated without re-encoding."""
    n = int(round(total * FPS))
    a0, b0 = (frames.start, frames.stop) if frames is not None else (0, n)
    import tempfile
    tmp = tempfile.mkdtemp(prefix="why_parts_")  # outside the project folder
    step = seg_seconds * FPS
    jobs = [(a, min(a + step, b0), os.path.join(tmp, f"seg_{k:04d}.mp4"))
            for k, a in enumerate(range(a0, b0, step))]
    default_workers = 2 if SCALE >= 2 else max(1, (os.cpu_count() or 2) - 1)  # 4K frames need RAM
    with Pool(workers or default_workers, initializer=_init,
              initargs=(timeline,)) as pool:
        parts = pool.map(_render_segment, jobs, chunksize=1)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst]
    if audio:
        cmd += ["-ss", str(a0 / FPS), "-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac",
                "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "copy", "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
    for p in parts:
        os.remove(p)
    os.remove(lst)
    os.rmdir(tmp)
    return out_path


def still(timeline, t, png_path):
    _init(timeline)
    data = _render_frame(int(t * FPS))
    surf = cairo.ImageSurface.create_for_data(bytearray(data), cairo.FORMAT_ARGB32, OW, OH)
    surf.write_to_png(png_path)
    return png_path
