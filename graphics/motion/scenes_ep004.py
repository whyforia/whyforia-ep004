"""Whyforia ep. 004 (Why Gen Z isn't having kids) — every shot, keyed by the narrator line (and the piece of it).

Rules (checked in ep004.check() and by scripts/audit_frames.py): no shot over 5 s, every cut a NEW drawing
(no zoom repeats), every character has a mouth and never stands still, elbows only bend forward, anything that
travels faces where it goes, nothing over faces, heads never cut, no blank screens, no sources on screen.
Light warm palette (owner, 10 Dec 2026). Fixed series characters: Dan and Maya (brown ponytail, hair visible).
Visual plan: plans/ep004-visual.md.
"""
import math
import random

from engine import W, H, rgba, text, rrect, clamp, ease_in_out, ease_out, text_width
from kit02 import (INK, CREAM, WHITE, NIGHT, NIGHT2, DUSK, PLUM, AMBER, GOLD, CORAL, ROSE, MINT, TEAL, SKYB,
                   BLUE, SAND, GREY, PAPER, WOOD, WOOD2, BRICK, Char, walk, mini, label, big, count, chapter,
                   grad, glowc, stars, moon, night_sky, day_sky, skyline, room, sofa, cafe, steam, table, chair,
                   laptop, phone, bubble, coin, bars, ring, spotlight, confetti, bokeh, stamp, card, heart, bill_note)
from kit27 import hexc, mix, line, circle, ellipse, fillstroke, outline, noise1, pop, cam, TAU

SHOTS = {}


def shot(lid, part=0):
    def deco(fn):
        SHOTS[(lid, part)] = fn
        return fn
    return deco


DAN = Char("dan", seed=1, skin=hexc("F1C9A5"))
MAYA = Char("maya", seed=2, skin=hexc("B07A55"), hair=hexc("7A4528"), hair_style="pony")
MUM = Char("woman", seed=9, skin=hexc("B07A55"), body=hexc("9C6ADE"), hair=hexc("CFC9DA"), hair_style="bun",
           pants=hexc("4B3F72"))
DAD = Char("man", seed=4, skin=hexc("B07A55"), body=hexc("5C9EAD"), hair=hexc("D6D2DC"), hair_style="short")
AGENT = Char("banker", seed=7, skin=hexc("EAC6A0"), tie=GOLD)
DAN_S = Char("dan", seed=1, skin=hexc("F1C9A5"), scale=0.62)
MAYA_S = Char("maya", seed=2, skin=hexc("B07A55"), hair=hexc("7A4528"), hair_style="pony", scale=0.62)
KID = Char("man", seed=12, skin=hexc("D9A77F"), body=hexc("F4A261"), hair=hexc("5A3A22"), hair_style="short", scale=0.5)
YOUNG = [Char(k, seed=s, skin=Char.SKINS[s % 5], scale=0.55) for k, s in
         (("man", 11), ("woman", 12), ("dan", 13), ("maya", 14), ("man", 15), ("woman", 16))]

WALL = hexc("FFF1D6")
WALL2 = hexc("F7E3C4")
SKYW = hexc("CFE3FF")
LILAC = hexc("D9CCF2")
PEACH = hexc("FFD9B8")
NAVY = hexc("2E3466")
DOLLAR = hexc("2FB07A")


def k_(t, a, dur=0.5):
    return ease_out(clamp((t - a) / dur))


# ======================================================================== props
def cot(ctx, x, y, s=1.0, col=hexc("E9C46A"), blanket=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -230, -260, 460, 40, 10)
    fillstroke(ctx, col, 8)
    if blanket:
        rrect(ctx, -200, -110, 400, 70, 20)
        fillstroke(ctx, blanket, 6)
    rrect(ctx, -230, -40, 460, 40, 10)
    fillstroke(ctx, col, 8)
    for k in range(9):
        bx = -200 + k * 50
        line(ctx, [(bx, -220), (bx, -40)], 9, INK)
    line(ctx, [(-230, -280), (-230, 40)], 18, INK)
    line(ctx, [(230, -280), (230, 40)], 18, INK)
    ctx.restore()


def mobile(ctx, t, x, y, s=1.0, a=1.0):
    """Hanging mobile with four coloured balls, turning slowly (it always moves)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    line(ctx, [(0, -120), (0, 0)], 4, INK)
    for k, col in enumerate((CORAL, MINT, GOLD, SKYB)):
        an = t * 0.6 + k * math.pi / 2
        bx, depth = 130 * math.cos(an), math.sin(an)
        line(ctx, [(0, 0), (bx, 90 + 10 * depth)], 3, INK)
        circle(ctx, bx, 110 + 10 * depth, 20 + 4 * depth)
        fillstroke(ctx, col, 5, a)
    ctx.restore()


def nursery(ctx, t, light=1.0, night=False):
    """The little room (thumbnail T3): cream nursery panel, cot, mobile, warm lamp glow."""
    grad(ctx, hexc("9DB4E8") if not night else hexc("3A4170"), hexc("B9C9F0") if not night else hexc("2B3158"))
    ctx.rectangle(-200, 900, W + 400, 400)
    rgba(ctx, hexc("D9B98F") if not night else hexc("6E5B4A"))
    ctx.fill()
    rrect(ctx, 640, 120, 640, 760, 10)
    fillstroke(ctx, mix(hexc("FFF1D6"), NAVY, 0.0 if light > 0.5 else 0.55), 10)
    if light > 0:
        glowc(ctx, 960, 360, 560, hexc("FFE8A3"), 0.55 * light)
    cot(ctx, 960, 840, 1.0)
    mobile(ctx, t, 960, 320)


def stroller(ctx, x, y, s=1.0, col=None, t=0.0):
    col = col or hexc("7FB8E6")
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for wx in (-110, 110):
        ctx.new_path()
        ctx.arc(wx, 0, 52, 0, TAU)
        fillstroke(ctx, hexc("3A3F5C"), 9)
        ctx.save()
        ctx.translate(wx, 0)
        ctx.rotate(t * 3)
        line(ctx, [(-30, 0), (30, 0)], 5, CREAM)
        line(ctx, [(0, -30), (0, 30)], 5, CREAM)
        ctx.restore()
    line(ctx, [(-110, 0), (-40, -110), (110, 0)], 12, INK)
    line(ctx, [(150, -170), (210, -320)], 14, INK)
    line(ctx, [(190, -320), (250, -320)], 16, INK)
    ctx.new_path()
    ctx.move_to(-190, -260)
    ctx.line_to(170, -260)
    ctx.curve_to(170, -80, 80, -60, 0, -60)
    ctx.curve_to(-120, -60, -190, -120, -190, -260)
    ctx.close_path()
    fillstroke(ctx, col, 9)
    ctx.new_path()
    ctx.move_to(-190, -260)
    ctx.curve_to(-200, -420, -20, -440, 10, -260)
    ctx.close_path()
    fillstroke(ctx, CORAL, 9)
    ctx.restore()


def price_tag(ctx, x, y, s, rot=-0.12, sc=1.0, col=GOLD, size=96, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(sc, sc)
    w = text_width(ctx, s, face="Bebas Neue", size=size, bold=False) + 120
    ctx.new_path()
    ctx.move_to(-40, -70)
    ctx.line_to(w - 40, -70)
    ctx.line_to(w - 40, 70)
    ctx.line_to(-40, 70)
    ctx.line_to(-100, 0)
    ctx.close_path()
    fillstroke(ctx, col, 9, a)
    ctx.new_path()
    ctx.arc(-50, 0, 14, 0, TAU)
    fillstroke(ctx, CREAM, 6, a)
    text(ctx, s, (w - 80) / 2 + 10, 32, INK, a=a, align="center", face="Bebas Neue", size=size, bold=False)
    ctx.restore()


def dining(ctx, t, wall=WALL, sun=True):
    """Mum's dining room: warm wall, window with sun and a tree, a framed family photo."""
    ctx.rectangle(-200, -200, W + 400, 1100)
    rgba(ctx, wall)
    ctx.fill()
    ctx.rectangle(-200, 860, W + 400, 400)
    rgba(ctx, hexc("C99A6B"))
    ctx.fill()
    line(ctx, [(-200, 860), (W + 200, 860)], 8, INK)
    rrect(ctx, 1260, 140, 420, 420, 16)
    rgba(ctx, hexc("BFE6FF"))
    ctx.fill_preserve()
    outline(ctx, 10)
    ctx.stroke()
    ctx.save()
    rrect(ctx, 1260, 140, 420, 420, 16)
    ctx.clip()
    if sun:
        glowc(ctx, 1580, 240, 160, GOLD, 0.7)
        circle(ctx, 1580, 240, 46)
        fillstroke(ctx, GOLD, 5)
    sway = 8 * math.sin(t * 0.9)
    circle(ctx, 1380 + sway, 470, 110)
    fillstroke(ctx, hexc("6FBF73"), 6)
    ctx.restore()
    line(ctx, [(1470, 140), (1470, 560)], 8, INK)
    rrect(ctx, 260, 210, 260, 200, 10)
    fillstroke(ctx, hexc("C9A27A"), 8)
    rrect(ctx, 284, 234, 212, 152, 6)
    rgba(ctx, hexc("F6E7C8"))
    ctx.fill()
    for k, c in enumerate((CORAL, SKYB, GOLD)):
        circle(ctx, 330 + k * 60, 300, 20)
        fillstroke(ctx, c, 4)


def lunch_table(ctx, t, x, y, w=900, steam_on=True, plates=None, dish=True, dish_x=None):
    """plates: x of each diner (a plate right in front of each person); dish=False leaves the middle empty."""
    rrect(ctx, x - w / 2, y, w, 34, 12)
    fillstroke(ctx, hexc("F4E6CC"), 8)
    for lx in (x - w / 2 + 40, x + w / 2 - 60):
        line(ctx, [(lx, y + 34), (lx, y + 260)], 16, INK)
        line(ctx, [(lx, y + 34), (lx, y + 260)], 8, WOOD2)
    if dish:
        x0 = x
        x = dish_x if dish_x is not None else x
        ellipse(ctx, x, y - 10, 110, 30)
        fillstroke(ctx, WHITE, 6)
        for k in range(6):
            circle(ctx, x - 60 + k * 24, y - 30 - 8 * (k % 2), 18)
            fillstroke(ctx, hexc("E8C15A"), 4)
        if steam_on:
            steam(ctx, t, x - 20, y - 50, 0.8)
            steam(ctx, t + 0.5, x + 30, y - 50, 0.7)
        x = x0
    for px in (plates if plates is not None else (x - w / 2 + 130, x + w / 2 - 130)):
        ellipse(ctx, px, y - 4, 70, 18)
        fillstroke(ctx, WHITE, 5)


def checklist(ctx, t, x, y, items, ticks=(), empties=(), s=1.0, at=0.0, flicker=None, title="BEFORE A BABY"):
    """Clipboard with boxes. ticks: indices drawn ticked (animated in after `at`); flicker: index blinking."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -260, -60, 520, 120 + 78 * len(items), 22)
    fillstroke(ctx, hexc("C9965F"), 9)
    rrect(ctx, -230, -20, 460, 60 + 78 * len(items), 12)
    fillstroke(ctx, WHITE, 6)
    rrect(ctx, -80, -84, 160, 50, 12)
    fillstroke(ctx, GREY, 7)
    text(ctx, title, 0, 30, INK, align="center", face="Bebas Neue", size=48, bold=False)
    for k, it in enumerate(items):
        yy = 80 + k * 78
        a_box = 1.0
        if flicker == k:
            a_box = 0.45 + 0.55 * abs(math.sin(t * 5))
        rrect(ctx, -200, yy - 24, 44, 44, 8)
        fillstroke(ctx, WHITE, 6, a_box)
        text(ctx, it, -136, yy + 12, INK, face="Fredoka", size=34, bold=True)
        if k in ticks:
            g = k_(t, at + 0.25 * list(ticks).index(k), 0.35)
            if g > 0:
                ctx.new_path()
                ctx.move_to(-194, yy - 2)
                ctx.line_to(-180 + 6 * g, yy + 14 * g)
                ctx.line_to(-180 + 40 * g, yy - 34 * g)
                ctx.set_line_width(9)
                rgba(ctx, MINT)
                ctx.stroke()
        if k in empties:
            line(ctx, [(-196, yy - 20), (-160, yy + 16)], 7, CORAL)
            line(ctx, [(-160, yy - 20), (-196, yy + 16)], 7, CORAL)
    ctx.restore()


ITEMS = ["Money", "Stable job", "Feel ready", "A home", "A partner", "Childcare", "A future"]


def napkin(ctx, t, x, y, rows, s=1.0, rot=-0.04, overflow=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    rrect(ctx, -300, -260, 600, 520, 10)
    fillstroke(ctx, WHITE, 7)
    for k in range(4):
        line(ctx, [(-300 + 150 * k, -260), (-300 + 150 * k, -250)], 3, GREY)
    for k, (name, val, col) in enumerate(rows):
        yy = -190 + k * 74
        text(ctx, name, -250, yy, INK, face="Fredoka", size=40, bold=True)
        text(ctx, val, 250, yy, col, align="right", face="Bebas Neue", size=52, bold=False)
    if overflow > 0:
        yy = -190 + len(rows) * 74
        text(ctx, "BABY", -250, yy, CORAL, face="Fredoka", size=40, bold=True)
        ctx.save()
        rrect(ctx, -300, -260, 600 + 900 * overflow, 520, 10)
        ctx.clip()
        text(ctx, "-$1,4" + "0" * int(1 + 6 * overflow), 250 + 600 * overflow, yy, CORAL, align="right",
             face="Bebas Neue", size=56, bold=False)
        ctx.restore()
    ctx.restore()


def globe(ctx, t, x, y, r, pins=0, at=0.0):
    circle(ctx, x, y, r)
    fillstroke(ctx, hexc("7FC8F8"), 9)
    ctx.save()
    ctx.new_path()
    ctx.arc(x, y, r - 4, 0, TAU)
    ctx.clip()
    rnd = random.Random(7)
    off = (t * 40) % (2 * r)
    for k in range(7):
        cx = x - r + ((rnd.uniform(0, 2 * r) + off) % (2 * r))
        cy = y + rnd.uniform(-r * 0.7, r * 0.7)
        ellipse(ctx, cx, cy, rnd.uniform(40, 110) * r / 300, rnd.uniform(30, 70) * r / 300)
        fillstroke(ctx, hexc("8BD17C"), 5)
    ctx.restore()
    rnd = random.Random(3)
    for k in range(pins):
        g = k_(t, at + k * 0.03, 0.25)
        if g <= 0:
            continue
        an = rnd.uniform(0, TAU)
        rr = rnd.uniform(0.15, 0.9) * r
        px, py = x + rr * math.cos(an), y + rr * math.sin(an)
        circle(ctx, px, py - 14 * g, 9 * g)
        fillstroke(ctx, CORAL, 3)


def ai_eye(ctx, t, x, y, s=1.0, a=1.0, look=(0, 0)):
    """The AI eye from thumbnail T4: a mint eye that blinks and looks around."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    glowc(ctx, 0, 0, 340, MINT, 0.45 * a)
    bl = 0.12 if (t % 3.3) < 0.12 else 1.0
    ctx.save()
    ctx.scale(1.9, bl)
    ctx.new_path()
    ctx.arc(0, 0, 150, 0, TAU)
    ctx.restore()
    fillstroke(ctx, hexc("E8FFF6"), 10, a)
    if bl > 0.5:
        lx = 40 * math.sin(t * 0.7) + 30 * look[0]
        ly = 10 * math.sin(t * 1.1) + 20 * look[1]
        circle(ctx, lx, ly, 110)
        fillstroke(ctx, MINT, 8, a)
        circle(ctx, lx, ly, 45)
        rgba(ctx, INK, a)
        ctx.fill()
        circle(ctx, lx + 26, ly - 26, 14)
        rgba(ctx, WHITE, a)
        ctx.fill()
    ctx.restore()


def crowd(ctx, t, x0, y, n, cols, gap=90, s=1.0, mouths=None, raise_k=None, a=1.0):
    for k in range(n):
        mini(ctx, x0 + k * gap, y, s, cols[k % len(cols)], True, (mouths[k % len(mouths)] if mouths else 1), a,
             t, k)


def headline(ctx, t, s, x, y, rot, at, d, w=980, col=PAPER, tag="OPINION"):
    k = k_(t, at, 0.4)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot + 0.01 * math.sin(t))
    ctx.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
    card(ctx, 0, 0, w, 170, col, 18, a=k)
    rrect(ctx, -w / 2 + 14, -62, 120, 28, 8)
    rgba(ctx, CORAL, k)
    ctx.fill()
    text(ctx, tag, -w / 2 + 24, -41, WHITE, a=k, face="Bebas Neue", size=26, bold=False)
    text(ctx, s, 0, 46, INK, a=k, align="center", face="Bebas Neue", size=92, bold=False)
    ctx.restore()


def window_lights(ctx, t, n_cols=10, n_rows=5, x0=110, y0=150, cw=170, ch=150, seed=4):
    rnd = random.Random(seed)
    for r_ in range(n_rows):
        for c in range(n_cols):
            x, y = x0 + c * cw, y0 + r_ * ch
            on = rnd.random() < 0.85
            rrect(ctx, x, y, cw - 30, ch - 30, 8)
            fillstroke(ctx, hexc("FFE6A8") if on else hexc("4A4F7A"), 5)
            if on:
                ellipse(ctx, x + (cw - 30) / 2, y + ch - 56, 44, 10)
                rgba(ctx, WOOD2, 0.8)
                ctx.fill()
                for p in (-1, 1):
                    circle(ctx, x + (cw - 30) / 2 + p * 30, y + ch - 80 - 2 * math.sin(t * 2 + c + r_), 10)
                    rgba(ctx, INK, 0.65)
                    ctx.fill()


def calendar(ctx, x, y, year, s=1.0, col=CORAL, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -150, -150, 300, 300, 22)
    fillstroke(ctx, WHITE, 8, a)
    rrect(ctx, -150, -150, 300, 80, 22)
    fillstroke(ctx, col, 8, a)
    for k in (-80, 80):
        line(ctx, [(k, -172), (k, -128)], 12, INK)
    text(ctx, str(year), 0, 80, INK, a=a, align="center", face="Bebas Neue", size=110, bold=False)
    ctx.restore()


def graph_line(ctx, t, pts, x, y, w, h, col=CORAL, at=0.0, dur=1.4, lw=12, vmin=None, vmax=None):
    vs = [p[1] for p in pts]
    lo = vmin if vmin is not None else min(vs)
    hi = vmax if vmax is not None else max(vs)
    g = ease_out(clamp((t - at) / dur))
    n = len(pts)
    upto = 1 + (n - 1) * g
    xy = []
    for k in range(n):
        if k > upto:
            break
        px = x + w * k / (n - 1)
        py = y - h * (pts[k][1] - lo) / max(hi - lo, 1e-6)
        xy.append((px, py))
    if len(xy) > 1:
        line(ctx, xy, lw + 8, INK)
        line(ctx, xy, lw, col)
    return xy[-1] if xy else (x, y)


def sun_clouds(ctx, t, top=hexc("9FD3FF"), bot=hexc("FFEBD0")):
    grad(ctx, top, bot)
    glowc(ctx, 1600, 180, 220, GOLD, 0.6)
    circle(ctx, 1600, 180, 70)
    fillstroke(ctx, GOLD, 6)
    for k in range(4):
        cx = (k * 520 + t * 25) % (W + 400) - 200
        for j in range(3):
            circle(ctx, cx + j * 60, 260 + 70 * (k % 2) - 20 * (j == 1), 50)
            fillstroke(ctx, WHITE, 5)


def fig(ch, ctx, t, x, y, sc=1.0, facing=1, action="idle", **kw):
    """Draw a character scaled about its feet (sc on top of its own scale)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(sc, sc)
    ch.draw(ctx, t, 0, 0, facing, action, **kw)
    ctx.restore()


def bars(ctx, t, vals, x, y, w, h, cols, labels=None, at=0.0, gap=40, unit="%", size=64, vmax=100, ink=INK):
    """kit02.bars with dark value labels (our backgrounds are light)."""
    n = len(vals)
    bw = (w - gap * (n - 1)) / n
    for k, v in enumerate(vals):
        g = ease_out(clamp((t - at - k * 0.25) / 0.8))
        bh = h * v / vmax * g
        bx = x + k * (bw + gap)
        rrect(ctx, bx, y - bh, bw, bh + 6, 12)
        fillstroke(ctx, cols[k % len(cols)], 7)
        if g > 0.02:
            label(ctx, f"{v * g:.0f}{unit}", bx + bw / 2, y - bh - 22, size, ink, face="Bebas Neue", bold=False, shadow=False)
        if labels:
            label(ctx, labels[k], bx + bw / 2, y + 64, 44 if len(labels) < 4 else 38, ink, shadow=False)


def title(ctx, t, s, x=960, y=150, size=110, col=WHITE, at=0.2, a=1.0):
    label(ctx, s, x, y, size, col, face="Bebas Neue", bold=False, a=a * k_(t, at))


def floor_room(ctx, wall=WALL, floor=hexc("D9B98F"), fy=900):
    ctx.rectangle(-200, -200, W + 400, fy + 200)
    rgba(ctx, wall)
    ctx.fill()
    ctx.rectangle(-200, fy, W + 400, 600)
    rgba(ctx, floor)
    ctx.fill()
    line(ctx, [(-200, fy), (W + 200, fy)], 8, INK)


def doorway(ctx, x, y, w=330, h=600, col=hexc("C9965F")):
    """Door frame seen from the hallway (the opening is drawn by the caller behind it)."""
    for side in (-1, 1):
        rrect(ctx, x + side * (w / 2 + 20) - 20, y - h - 20, 40, h + 20, 8)
        fillstroke(ctx, col, 8)
    rrect(ctx, x - w / 2 - 40, y - h - 40, w + 80, 40, 8)
    fillstroke(ctx, col, 8)


# ======================================================================== A  cold open
@shot("a0")
def a0(ctx, t, d):
    # = thumbnail T3: the little room, Dan and Maya in the doorway, not going in
    with cam(ctx, t, d, 1.0, 1.06, (960, 560), (960, 540)):
        nursery(ctx, t)
        fig(DAN, ctx, t, 470, 1080, 1.15, 1, "idle", look=(1, 0), mouth="flat")
        fig(MAYA, ctx, t, 1450, 1080, 1.15, -1, "chin", look=(-1, 0), mouth="sad", brow="up")


@shot("a0", 1)
def a0b_(ctx, t, d):
    # from inside the room: the cot in front, the two of them small in the bright doorway, hesitating
    grad(ctx, hexc("FFF1D6"), hexc("F2DDB8"))
    ctx.rectangle(-200, 900, W + 400, 400)
    rgba(ctx, hexc("D9B98F"))
    ctx.fill()
    rrect(ctx, 760, 280, 400, 620, 8)
    rgba(ctx, hexc("FFFBEF"))
    ctx.fill()
    glowc(ctx, 960, 600, 420, WHITE, 0.6)
    doorway(ctx, 960, 900, 400, 620)
    fig(DAN, ctx, t, 890, 900, 0.75, 1, "idle", look=(1, 0.1), mouth="flat")
    fig(MAYA, ctx, t, 1040, 900, 0.75, -1, "idle", look=(-1, 0.1), mouth="sad", brow="sad")
    mobile(ctx, t, 400, 140, 0.9)
    cot(ctx, 420, 1130, 1.3, blanket=hexc("FFB4A2"))


@shot("a0b")
def a0b(ctx, t, d):
    # rewind: a calendar flips backwards to SUNDAY
    bokeh(ctx, t, hexc("FFE3C2"), hexc("FFD0A8"), 3, col=WHITE, a=0.25)
    days = ["THURSDAY", "WEDNESDAY", "TUESDAY", "MONDAY", "SUNDAY"]
    k = int(clamp(t / max(d * 0.7, 0.1)) * (len(days) - 1) + 0.0001)
    for j in range(3):
        circle(ctx, 960, 520, 300 + j * 40 + 10 * math.sin(t * 3 + j))
        ctx.set_line_width(6)
        rgba(ctx, CORAL, 0.25)
        ctx.stroke()
    ctx.save()
    ctx.translate(960, 520)
    ctx.rotate(-0.05 + 0.03 * math.sin(t * 6) * (1 - clamp(t / d)))
    card(ctx, 0, 0, 640, 360, WHITE, 26)
    rrect(ctx, -320, -180, 640, 100, 26)
    fillstroke(ctx, CORAL, 7)
    text(ctx, "LAST WEEK", 0, -110, WHITE, align="center", face="Bebas Neue", size=64, bold=False)
    text(ctx, days[k], 0, 110, INK, align="center", face="Bebas Neue", size=150, bold=False)
    ctx.restore()
    for j in range(3):
        an = -t * 2.4 + j * TAU / 3
        line(ctx, [(960 + 420 * math.cos(an), 520 + 420 * math.sin(an)),
                   (960 + 470 * math.cos(an + 0.15), 520 + 470 * math.sin(an + 0.15))], 14, CORAL)


@shot("a1")
def a1(ctx, t, d):
    # Sunday lunch, wide: mum, Dan, Maya at the table, steam rising
    with cam(ctx, t, d, 1.0, 1.05, (960, 540), (980, 540)):
        dining(ctx, t)
        fig(DAN, ctx, t, 520, 1060, 0.95, 1, "sit", look=(1, 0), mouth="smile", seat=True)
        fig(MAYA, ctx, t, 1400, 1060, 0.95, -1, "sit", look=(-1, 0), mouth="smile", seat=True)
        lunch_table(ctx, t, 960, 760, 1100, plates=(520, 1400))
    title(ctx, t, "SUNDAY LUNCH", 960, 130, 100, INK, at=0.3)


@shot("a1", 1)
def a1b(ctx, t, d):
    # mum walks in with the potatoes; Dan and Maya are already seated, a plate in front of each
    dining(ctx, t, wall=WALL2)
    fig(DAN, ctx, t, 1020, 1060, 0.95, -1, "sit", look=(-1, 0), mouth="smile", seat=True)
    fig(MAYA, ctx, t, 1560, 1060, 0.95, -1, "sit", look=(-1, 0), mouth="smile", seat=True)
    lunch_table(ctx, t, 1180, 760, 1000, steam_on=False, plates=(1020, 1560), dish=False)
    x = walk(MUM, ctx, t, d * 0.6, 120, 560, 1040, "walk", prop="plate", look=(1, 0), mouth="smile") if t < d * 0.6 else None
    if x is None:
        MUM.draw(ctx, t, 560, 1040, 1, "reach", look=(1, 0.3), mouth="grin")
        # the dish now sits on the table, between the two of them, the hand just let go of it
        dish_x, dish_y = 780, 745
        ellipse(ctx, dish_x, dish_y, 110, 30)
        fillstroke(ctx, WHITE, 6)
        for k in range(5):
            circle(ctx, dish_x - 50 + k * 25, dish_y - 22, 18)
            fillstroke(ctx, hexc("E8C15A"), 4)
        steam(ctx, t, dish_x, dish_y - 40, 0.9)


@shot("a2")
def a2(ctx, t, d):
    # close on mum, leaning in, eyebrows up, the question in a bubble
    grad(ctx, WALL, WALL2)
    glowc(ctx, 700, 400, 500, GOLD, 0.25)
    fig(MUM, ctx, t, 640, 1500, 1.9, 1, "talk", look=(1, 0), mouth="talk", brow="up", talk=1.0, lean=0.1)
    if t > 0.25:
        bubble(ctx, 1380, 400, 760, 300, WHITE, -1, a=k_(t, 0.25))
        label(ctx, "So... when?", 1380, 380, 84, INK, shadow=False, a=k_(t, 0.3))
        label(ctx, "a grandchild!", 1380, 470, 60, CORAL, shadow=False, a=k_(t, 0.9))


@shot("a3")
def a3(ctx, t, d):
    # Dan looks down at his plate; a single pea rolls
    grad(ctx, WALL2, hexc("F0D2A8"))
    fig(DAN, ctx, t, 760, 1420, 1.6, 1, "sit", look=(0.4, 1), mouth="flat", brow="sad", seat=True)
    rrect(ctx, -100, 860, W + 200, 300, 0)
    fillstroke(ctx, hexc("F4E6CC"), 8)
    ellipse(ctx, 1160, 900, 220, 52)
    fillstroke(ctx, WHITE, 7)
    px = 1080 + 140 * math.sin(t * 1.4)
    circle(ctx, px, 890, 16)
    fillstroke(ctx, MINT, 4)


@shot("a3", 1)
def a3b(ctx, t, d):
    # Maya laughs too loud, Dan stays quiet, mum stands at the table and waits; a clock ticks
    grad(ctx, WALL, hexc("F6DDB8"))
    fig(MAYA, ctx, t, 520, 1150, 1.15, 1, "sit", look=(1, -0.2), mouth="grin", brow="up", seat=True, blush=0.6)
    fig(DAN, ctx, t, 1000, 1150, 1.15, 1, "sit", look=(0.5, 1), mouth="flat", brow="sad", seat=True)
    fig(MUM, ctx, t, 1500, 1150, 1.15, -1, "idle", look=(-1, 0.3), mouth="flat", brow="up")
    rrect(ctx, -100, 820, W + 200, 300, 0)
    fillstroke(ctx, hexc("F4E6CC"), 8)
    for px in (520, 1000):
        ellipse(ctx, px, 836, 120, 26)
        fillstroke(ctx, WHITE, 6)
    circle(ctx, 1760, 170, 80)
    fillstroke(ctx, WHITE, 8)
    an = -math.pi / 2 + t * 1.5
    line(ctx, [(1760, 170), (1760 + 60 * math.cos(an), 170 + 60 * math.sin(an))], 7, INK)
    for k in range(3):
        a_ = (t * 0.8 + k / 3) % 1
        label(ctx, ".", 760 + (k - 1) * 70, 300 - 40 * a_, 120, GREY, shadow=False, a=1 - a_)


@shot("a4")
def a4(ctx, t, d):
    # pull up from one table to a grid of lit windows, every one a family table
    grad(ctx, hexc("F7C99A"), hexc("D99B7B"))
    with cam(ctx, t, d, 1.35, 1.0, (960, 520), (960, 540)):
        window_lights(ctx, t)
    title(ctx, t, "MILLIONS OF TABLES", 960, 1030, 90, WHITE, at=0.6)


@shot("a4", 1)
def a4b(ctx, t, d):
    # the US birth rate line hits a record low
    bokeh(ctx, t, hexc("A9C8F5"), hexc("DDE8FF"), 5)
    pts = [(0, 69.3), (1, 66.7), (2, 64.1), (3, 62.5), (4, 60.2), (5, 58.3), (6, 56.6), (7, 54.6), (8, 53.1)]
    end = graph_line(ctx, t, pts, 260, 820, 1400, 520, CORAL, 0.1, d * 0.6, vmin=50, vmax=70)
    line(ctx, [(240, 830), (1700, 830)], 8, INK)
    if t > d * 0.65:
        circle(ctx, end[0], end[1], 26 + 6 * math.sin(t * 6))
        fillstroke(ctx, GOLD, 6)
        stamp(ctx, t, "RECORD LOW", 1300, 280, d * 0.65, CORAL, 100)
    title(ctx, t, "U.S. BIRTH RATE", 560, 160, 90, NAVY, at=0.1)


@shot("a5")
def a5(ctx, t, d):
    # the easy explanation: a finger-pointing hand and the word SELFISH slams down
    bokeh(ctx, t, hexc("FFD6E0"), hexc("FFB8C8"), 8)
    headline(ctx, t, "YOUNG PEOPLE ARE SELFISH", 960, 520, -0.03, 0.4, d, 1300)
    fig(DAN_S, ctx, t, 1640, 1060, 1.0, -1, "shrug", look=(-1, -0.2), mouth="oh", brow="up")


@shot("a6")
def a6(ctx, t, d):
    # the myth in pictures: suitcase, brunch, beach umbrella float by
    sun_clouds(ctx, t, hexc("A8E0FF"), hexc("FFF0D8"))
    labels = [("TRAVEL", 380), ("BRUNCH", 960), ("FREEDOM", 1540)]
    for k, (s, x) in enumerate(labels):
        g = k_(t, 0.3 + k * 0.45, 0.4)
        y = 560 + 18 * math.sin(t * 1.6 + k)
        card(ctx, x, y, 420, 300, WHITE, 30, a=g)
        if k == 0:
            rrect(ctx, x - 90, y - 80, 180, 130, 16)
            fillstroke(ctx, CORAL, 6, g)
            line(ctx, [(x - 40, y - 80), (x - 40, y - 110), (x + 40, y - 110), (x + 40, y - 80)], 6, INK, g)
        elif k == 1:
            ellipse(ctx, x, y - 10, 110, 34)
            fillstroke(ctx, WHITE, 6, g)
            circle(ctx, x - 20, y - 30, 30)
            fillstroke(ctx, GOLD, 5, g)
            circle(ctx, x + 40, y - 34, 22)
            fillstroke(ctx, CORAL, 5, g)
        else:
            ctx.new_path()
            ctx.arc(x, y - 30, 110, math.pi, 0)
            ctx.close_path()
            fillstroke(ctx, MINT, 6, g)
            line(ctx, [(x, y - 30), (x + 20, y + 60)], 7, INK, g)
        text(ctx, s, x, y + 120, INK, a=g, align="center", face="Bebas Neue", size=64, bold=False)
    label(ctx, "NOT NAPPIES", 960, 960, 80, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.7))


@shot("a7")
def a7(ctx, t, d):
    # a microphone asks a row of young people; most hands go up
    day_sky(ctx, t, hexc("BFE3FF"), hexc("FFF3DE"))
    ctx.rectangle(-200, 900, W + 400, 300)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    for k, ch in enumerate(YOUNG):
        up = k in (0, 1, 3, 4) and t > 0.6 + k * 0.15
        fig(ch, ctx, t, 420 + k * 230, 960, 1.0, 1 if k < 3 else -1, "arms_up" if up else "idle",
            look=(0, -0.2), mouth="smile" if up else "flat")
    title(ctx, t, "DO YOU WANT KIDS?", 960, 170, 110, NAVY, at=0.1)


@shot("a8")
def a8(ctx, t, d):
    # a big question mark spins over an empty cot
    grad(ctx, hexc("FFF4E0"), hexc("FFE0BE"))
    cot(ctx, 960, 1000, 0.9)
    ctx.save()
    ctx.translate(960, 380)
    ctx.scale(math.cos(t * 2.2), 1)
    big(ctx, t, "?", 0, 120, 380, CORAL, 0.0)
    ctx.restore()


@shot("a9")
def a9(ctx, t, d):
    # the map of the episode: four signposts along a road
    sun_clouds(ctx, t)
    ctx.rectangle(-200, 820, W + 400, 400)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    ctx.new_path()
    ctx.move_to(-100, 1080)
    ctx.curve_to(500, 820, 1300, 900, 2100, 780)
    ctx.set_line_width(110)
    rgba(ctx, hexc("E8D2A6"))
    ctx.stroke()
    for k, (s, col) in enumerate((("THE PRICE", GOLD), ("THE CHECKLIST", MINT))):
        x = 520 + k * 640
        g = k_(t, 0.3 + k * 0.9, 0.4)
        line(ctx, [(x, 860), (x, 560)], 14, INK, g)
        card(ctx, x, 520, 460, 120, col, 20, a=g, rot=-0.04 + 0.02 * k)
        text(ctx, s, x, 546, INK, a=g, align="center", face="Bebas Neue", size=70, bold=False)
    walk(DAN_S, ctx, t, d, 120, 380, 1010, "walk", look=(1, 0), mouth="smile")


@shot("a9", 1)
def a9b(ctx, t, d):
    # ...further down the road: THE FEAR, and a sign still covered with a sheet
    grad(ctx, hexc("B8C7F0"), hexc("FFE2C4"))
    ctx.rectangle(-200, 840, W + 400, 400)
    rgba(ctx, hexc("98C482"))
    ctx.fill()
    line(ctx, [(560, 880), (560, 560)], 14, INK)
    card(ctx, 560, 520, 420, 120, CORAL, 20, rot=0.03)
    text(ctx, "THE FEAR", 560, 546, WHITE, align="center", face="Bebas Neue", size=74, bold=False)
    x = 1320
    line(ctx, [(x, 880), (x, 560)], 14, INK)
    wob = 6 * math.sin(t * 3)
    ctx.new_path()
    ctx.move_to(x - 240, 440 + wob)
    ctx.curve_to(x - 80, 420, x + 80, 460, x + 240, 440 - wob)
    ctx.line_to(x + 220, 640)
    ctx.curve_to(x + 60, 610, x - 80, 650, x - 220, 630)
    ctx.close_path()
    fillstroke(ctx, WHITE, 8)
    big(ctx, t, "?", x, 590, 150, MINT, 0.3)
    label(ctx, "NO SURVEY YET", x, 330, 64, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.4))


@shot("a10")
def a10(ctx, t, d):
    # start with what they want: a big heart-shaped thought over Maya
    bokeh(ctx, t, hexc("FFE2EA"), hexc("FFF4E0"), 2, col=ROSE, a=0.12)
    fig(MAYA, ctx, t, 760, 1100, 1.1, 1, "think", look=(1, -0.5), mouth="smile")
    for k in range(3):
        circle(ctx, 1000 + k * 60, 520 - k * 70, 14 + k * 8)
        fillstroke(ctx, WHITE, 5)
    circle(ctx, 1380, 300, 190)
    fillstroke(ctx, WHITE, 7)
    heart(ctx, 1380, 300, 1.6 + 0.08 * math.sin(t * 5), CORAL)


# ======================================================================== B  what they want
@shot("b1")
def b1(ctx, t, d):
    bokeh(ctx, t, hexc("CFE8FF"), hexc("EAF4FF"), 4, col=WHITE, a=0.4)
    ctx.save()
    ctx.translate(0, 0)
    card(ctx, 960, 560, 900, 560, WHITE, 30)
    rrect(ctx, 510, 280, 900, 110, 30)
    fillstroke(ctx, NAVY, 7)
    text(ctx, "SURVEY", 960, 360, WHITE, align="center", face="Bebas Neue", size=80, bold=False)
    text(ctx, "Ages 18-34", 600, 480, INK, face="Fredoka", size=54)
    text(ctx, "No children (yet)", 600, 570, INK, face="Fredoka", size=54)
    g = k_(t, 0.6, 0.4)
    rrect(ctx, 600, 640, 720 * g, 30, 12)
    rgba(ctx, MINT)
    ctx.fill()
    ctx.restore()
    title(ctx, t, "PEW RESEARCH", 960, 1010, 70, NAVY, at=0.3)
    chapter(ctx, t, d, 1, "WHAT THEY WANT", MINT)


@shot("b1", 1)
def b1b(ctx, t, d):
    # a pen hovers over the one question
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FF"))
    card(ctx, 960, 560, 1300, 360, PAPER, 26, rot=-0.02)
    text(ctx, "Do you want kids one day?", 960, 540, INK, align="center", face="Fredoka", size=84)
    for k, s in enumerate(("YES", "NOT SURE", "NO")):
        x = 640 + k * 320
        rrect(ctx, x - 20, 600, 40, 40, 8)
        fillstroke(ctx, WHITE, 6)
        text(ctx, s, x + 34, 634, INK, face="Bebas Neue", size=44, bold=False)
    px = 960 + 300 * math.sin(t * 1.2)
    ctx.save()
    ctx.translate(px, 780 + 10 * math.sin(t * 4))
    ctx.rotate(-0.6)
    rrect(ctx, -14, -160, 28, 200, 10)
    fillstroke(ctx, GOLD, 6)
    ctx.restore()


@shot("b2")
def b2(ctx, t, d):
    # ten figures: about half light up mint
    grad(ctx, hexc("FFF6E6"), hexc("FFE6C8"))
    title(ctx, t, "WANT KIDS ONE DAY?", 960, 170, 100, NAVY, at=0.1)
    for k in range(10):
        on = k < 5 and t > 0.4 + k * 0.12
        mini(ctx, 300 + k * 146, 760, 1.6, MINT if on else GREY, True, 1 if on else 0, 1.0, t, k)
    big(ctx, t, "ABOUT HALF: YES", 960, 960, 100, MINT, d * 0.5)


@shot("b2", 1)
def b2b(ctx, t, d):
    # three in ten: not sure, a shrug in a row
    bokeh(ctx, t, hexc("FFF0C8"), hexc("FFE0A0"), 6)
    for k in range(10):
        ns = k in (2, 5, 8)
        mini(ctx, 300 + k * 146, 700, 1.5, GOLD if ns else mix(GREY, WHITE, 0.4), True, 0 if ns else 1, 1.0, t, k)
        if ns and t > 0.3:
            label(ctx, "?", 300 + k * 146, 480 - 10 * math.sin(t * 3 + k), 90, CORAL, face="Bebas Neue", bold=False)
    big(ctx, t, "3 IN 10: NOT SURE", 960, 960, 100, GOLD, 0.4)


@shot("b3")
def b3(ctx, t, d):
    # only one in five: a clear no, a calm figure with crossed arms
    grad(ctx, hexc("EDE6FF"), hexc("D9CCF2"))
    for k in range(5):
        on = k == 2
        mini(ctx, 560 + k * 200, 760, 2.0, CORAL if on else mix(GREY, WHITE, 0.5), True, 0, 1.0, t, k)
    big(ctx, t, "1 IN 5", 960, 300, 200, CORAL, 0.2)
    label(ctx, "a clear no", 960, 960, 64, NAVY, shadow=False, a=k_(t, 0.6))


@shot("b3b")
def b3b(ctx, t, d):
    # surprise: young men vs young women
    bokeh(ctx, t, hexc("E4F1FF"), hexc("FFE9F0"), 9)
    fig(DAN, ctx, t, 480, 1040, 0.95, 1, "arms_up" if t > 0.8 else "idle", look=(1, -0.2), mouth="grin")
    fig(MAYA, ctx, t, 1440, 1040, 0.95, -1, "shrug" if t > 1.2 else "idle", look=(-1, -0.2), mouth="smirk", brow="up")
    big(ctx, t, "SURPRISE", 960, 240, 160, GOLD, 0.2)


@shot("b3b", 1)
def b3b2(ctx, t, d):
    # bars: 57% men vs 45% women
    grad(ctx, hexc("F4F8FF"), hexc("DDE9FF"))
    bars(ctx, t, [57, 45], 560, 880, 800, 600, [SKYB, ROSE], ["YOUNG MEN", "YOUNG WOMEN"], 0.2, 120, size=110)
    title(ctx, t, "SAY YES TO KIDS", 960, 150, 90, NAVY, at=0.1)


@shot("b4")
def b4(ctx, t, d):
    # the UN went bigger: a globe with 73 pins
    grad(ctx, hexc("D6ECFF"), hexc("A9D2FF"))
    globe(ctx, t, 960, 560, 330, 73, 0.3)
    title(ctx, t, "THE UNITED NATIONS", 960, 130, 96, NAVY, at=0.1)


@shot("b4", 1)
def b4b(ctx, t, d):
    # 108,926 young adults: a counter over a crowd
    bokeh(ctx, t, hexc("BCE0FF"), hexc("E8F3FF"), 11)
    n = int(count(t, 0.1, d * 0.6, 0, 108926))
    big(ctx, t, f"{n:,}", 960, 360, 220, WHITE, 0.0)
    label(ctx, "young adults, 73 countries", 960, 470, 64, NAVY, shadow=False, a=k_(t, 0.4))
    cols = [CORAL, MINT, GOLD, SKYB, ROSE, PLUM]
    for r_ in range(3):
        crowd(ctx, t, 140 + r_ * 50, 740 + r_ * 120, 18, cols[r_:] + cols[:r_], 96, 1.0 + 0.15 * r_)


@shot("b5")
def b5(ctx, t, d):
    # two kids, the ideal: a family photo frame with two children
    bokeh(ctx, t, hexc("FFF1D6"), hexc("FFE2B8"), 13)
    card(ctx, 860, 560, 980, 640, hexc("C9965F"), 18)
    rrect(ctx, 410, 280, 900, 560, 10)
    rgba(ctx, SKYW)
    ctx.fill()
    for k, (x, sc, col) in enumerate(((580, 1.7, TEAL), (1140, 1.7, hexc("F4A52D")), (780, 1.1, CORAL), (940, 1.1, MINT))):
        mini(ctx, x, 820, sc, col, True, 1, 1.0, t, k)
    big(ctx, t, "2", 1640, 640, 260, CORAL, 0.4)


@shot("b6")
def b6(ctx, t, d):
    # three doors stay shut: DUTY, ECONOMY, GOVERNMENT
    floor_room(ctx, hexc("E9E2F5"), hexc("BFB2D8"), 940)
    for k, s in enumerate(("DUTY", "ECONOMY", "GOVERNMENT")):
        x = 420 + k * 540
        rrect(ctx, x - 170, 360, 340, 580, 10)
        fillstroke(ctx, hexc("8A7FA8"), 9)
        circle(ctx, x + 120, 660, 14)
        fillstroke(ctx, GOLD, 4)
        card(ctx, x, 300, 400, 90, INK, 16)
        text(ctx, s, x, 326, WHITE, align="center", face="Bebas Neue", size=60, bold=False)
        if t > 0.5 + k * 0.6:
            lab = k_(t, 0.5 + k * 0.6, 0.3)
            line(ctx, [(x - 80, 560), (x + 80, 720)], 14, CORAL, lab)
            line(ctx, [(x + 80, 560), (x - 80, 720)], 14, CORAL, lab)


@shot("b6", 1)
def b6b(ctx, t, d):
    # a fourth door at the end of the hall glows
    floor_room(ctx, hexc("F3EAD8"), hexc("D7C2A0"), 940)
    x = 1300
    rrect(ctx, x - 190, 340, 380, 600, 10)
    rgba(ctx, hexc("FFF6D8"))
    ctx.fill()
    glowc(ctx, x, 640, 520, GOLD, 0.35 + 0.1 * math.sin(t * 3))
    k = k_(t, 0.3, 1.2)
    rrect(ctx, x - 190, 340, 380 * (1 - 0.8 * k), 600, 10)
    fillstroke(ctx, hexc("E0A866"), 9)
    walk(MAYA_S, ctx, t, d, 260, 820, 1000, "walk", look=(1, 0), mouth="smile")


@shot("b7")
def b7(ctx, t, d):
    # joy: the door wide open, warm light and confetti
    grad(ctx, hexc("FFE9A8"), hexc("FFC98A"))
    glowc(ctx, 960, 540, 800, WHITE, 0.5)
    confetti(ctx, t, 50, 4)
    big(ctx, t, "8 IN 10: JOY", 960, 560, 200, CORAL, 0.1)


@shot("b8")
def b8(ctx, t, d):
    # ages 35-39, no kids yet: a birthday cake with candles, still smiling
    bokeh(ctx, t, hexc("FFE4EC"), hexc("FFF4E0"), 14)
    rrect(ctx, 760, 620, 400, 220, 30)
    fillstroke(ctx, hexc("FFB4C2"), 8)
    rrect(ctx, 720, 820, 480, 50, 20)
    fillstroke(ctx, WHITE, 7)
    for k in range(5):
        x = 800 + k * 80
        rrect(ctx, x - 10, 540, 20, 80, 6)
        fillstroke(ctx, SKYB, 5)
        fl = 1 + 0.2 * math.sin(t * 9 + k)
        ellipse(ctx, x, 520, 12 * fl, 22 * fl)
        fillstroke(ctx, GOLD, 4)
    big(ctx, t, "AGES 35-39", 960, 280, 150, NAVY, 0.2)


@shot("b8", 1)
def b8b_(ctx, t, d):
    # most still want to be parents: rows of figures, most with a little heart
    grad(ctx, hexc("FFF6EA"), hexc("FFE5CE"))
    for k in range(10):
        x = 260 + k * 156
        mini(ctx, x, 740, 1.5, TEAL if k % 2 else ROSE, True, 1, 1.0, t, k)
        if k < 7 or k == 8:
            heart(ctx, x, 520 - 10 * math.sin(t * 3 + k), 0.6, CORAL)
    big(ctx, t, "MOST STILL WANT KIDS", 960, 950, 100, CORAL, 0.3)


@shot("b8b")
def b8b0(ctx, t, d):
    # what changes: a clock and a number
    bokeh(ctx, t, hexc("E2EEFF"), hexc("CFE0FF"), 15)
    circle(ctx, 640, 540, 220)
    fillstroke(ctx, WHITE, 10)
    for h_ in range(12):
        an = h_ * TAU / 12
        line(ctx, [(640 + 180 * math.cos(an), 540 + 180 * math.sin(an)),
                   (640 + 205 * math.cos(an), 540 + 205 * math.sin(an))], 7, INK)
    an = -math.pi / 2 + t * 2.0
    line(ctx, [(640, 540), (640 + 160 * math.cos(an), 540 + 160 * math.sin(an))], 12, CORAL)
    line(ctx, [(640, 540), (640 + 100 * math.cos(an / 12), 540 + 100 * math.sin(an / 12))], 14, INK)
    label(ctx, "TIMING", 640, 880, 90, NAVY, face="Bebas Neue", bold=False, shadow=False)
    big(ctx, t, "#", 1320, 620, 360, GOLD, 0.6)
    label(ctx, "NUMBER", 1320, 880, 90, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.8))


@shot("b8b", 1)
def b8b1(ctx, t, d):
    # under fifty, no kids: "probably never" share rises
    grad(ctx, hexc("F6F0FF"), hexc("E2D8F8"))
    title(ctx, t, "'PROBABLY NEVER'", 960, 150, 100, PLUM, at=0.1)
    bars(ctx, t, [37, 47], 600, 900, 720, 560, [GREY, PLUM], ["2018", "2023"], 0.3, 120, size=110)


@shot("b8b", 2)
def b8b2(ctx, t, d):
    # in five years: a calendar flips five pages, an arrow climbs
    bokeh(ctx, t, hexc("FFEFF3"), hexc("F8D9E6"), 16)
    yr = 2018 + int(clamp(t / max(d * 0.7, 0.1)) * 5)
    calendar(ctx, 620, 540, yr, 1.4, PLUM)
    g = k_(t, 0.2, d * 0.7)
    line(ctx, [(1000, 800), (1000 + 560 * g, 800 - 420 * g)], 26, INK)
    line(ctx, [(1000, 800), (1000 + 560 * g, 800 - 420 * g)], 16, CORAL)
    label(ctx, "ALMOST HALF", 1340, 920, 90, PLUM, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.6))


@shot("b9")
def b9(ctx, t, d):
    # plans shrinking: a family frame with 2.3 kids
    grad(ctx, hexc("FFF4E0"), hexc("FFE4C4"))
    title(ctx, t, "A DECADE AGO", 960, 140, 90, NAVY, at=0.1)
    card(ctx, 960, 580, 1100, 560, hexc("C9965F"), 18)
    rrect(ctx, 450, 340, 1020, 480, 10)
    rgba(ctx, hexc("FFF8E8"))
    ctx.fill()
    for k, (x, sc) in enumerate(((600, 1.6), (1320, 1.6), (820, 1.0), (980, 1.0), (1120, 1.0))):
        mini(ctx, x, 770, sc, [TEAL, hexc("F4A52D"), CORAL, MINT, GOLD][k], True, 1, 1.0 if k < 4 else 0.35, t, k)


@shot("b9", 1)
def b9b(ctx, t, d):
    bokeh(ctx, t, hexc("E8F7EF"), hexc("CDEEDB"), 17)
    big(ctx, t, "2.3", 960, 600, 360, MINT, 0.1)
    label(ctx, "kids planned", 960, 760, 72, NAVY, shadow=False, a=k_(t, 0.5))


@shot("b10")
def b10(ctx, t, d):
    # now 1.8: the third child fades out of the frame
    grad(ctx, hexc("FFE9E4"), hexc("FFD3CA"))
    card(ctx, 700, 580, 900, 520, hexc("C9965F"), 18)
    rrect(ctx, 280, 350, 840, 460, 10)
    rgba(ctx, hexc("FFF8E8"))
    ctx.fill()
    fade = 1 - k_(t, 0.6, 1.2)
    for k, (x, sc, a) in enumerate(((420, 1.4, 1), (980, 1.4, 1), (620, 0.9, 1), (790, 0.9, fade))):
        if a > 0.03:
            mini(ctx, x, 760, sc, [TEAL, hexc("F4A52D"), CORAL, MINT][k], True, 1, a, t, k)
    big(ctx, t, "1.8", 1500, 560, 260, CORAL, 0.4)
    label(ctx, "fewer, later, not none", 1500, 760, 54, NAVY, shadow=False, a=k_(t, d * 0.6))


@shot("b11")
def b11(ctx, t, d):
    # a queue of couples with numbered tickets, the display stuck
    floor_room(ctx, hexc("E3EEF9"), hexc("BCC9DA"), 930)
    card(ctx, 1560, 220, 420, 180, INK, 20)
    text(ctx, "NOW SERVING", 1560, 180, MINT, align="center", face="Bebas Neue", size=50, bold=False)
    blinkon = (t % 1.0) < 0.6
    text(ctx, "047" if blinkon else "", 1560, 280, GOLD, align="center", face="Bebas Neue", size=110, bold=False)
    for k in range(5):
        x = 1280 - k * 260
        a, b = YOUNG[(2 * k) % 6], YOUNG[(2 * k + 1) % 6]
        fig(a, ctx, t, x - 50, 990, 1.0, 1, "idle", look=(1, -0.2), mouth="flat")
        fig(b, ctx, t, x + 50, 990, 1.0, 1, "phone" if k % 2 else "idle", look=(1, 0), mouth="flat")
    label(ctx, "WAITING", 400, 200, 120, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.5))


@shot("b12")
def b12(ctx, t, d):
    # Dan and Maya in the queue look at each other: waiting for what?
    grad(ctx, hexc("F1F6FF"), hexc("DCE6F7"))
    fig(DAN, ctx, t, 720, 1250, 1.45, 1, "idle", look=(1, 0), mouth="flat", brow="up")
    fig(MAYA, ctx, t, 1200, 1250, 1.45, -1, "shrug", look=(-1, 0), mouth="oh", brow="up")
    title(ctx, t, "WAITING FOR WHAT?", 960, 140, 110, CORAL, at=0.3)


# ======================================================================== C  the price
def growing_kid(ctx, t, x, y, age):
    """A child figure that grows with age 0..18 (mini pictogram scaled)."""
    sc = 0.7 + 1.5 * age / 18
    mini(ctx, x, y, sc, CORAL if age < 6 else (MINT if age < 12 else BLUE), True, 1, 1.0, t, 3)


@shot("c1")
def c1(ctx, t, d):
    # the bill: a long receipt unrolls from a printer
    bokeh(ctx, t, hexc("E9F6EE"), hexc("D2EEDD"), 21)
    rrect(ctx, 660, 160, 600, 170, 24)
    fillstroke(ctx, GREY, 8)
    g = k_(t, 0.2, d * 0.8)
    rrect(ctx, 720, 300, 480, 40 + 640 * g, 4)
    fillstroke(ctx, WHITE, 6)
    for k in range(int(9 * g)):
        line(ctx, [(760, 380 + k * 66), (1000 - 40 * (k % 3), 380 + k * 66)], 8, GREY)
        text(ctx, "$", 1140, 392 + k * 66, DOLLAR, align="right", face="Bebas Neue", size=44, bold=False)
    chapter(ctx, t, d, 2, "THE PRICE", GOLD)


@shot("c1", 1)
def c1b(ctx, t, d):
    # a kid grows from 0 to 18 while the price tag counts up
    grad(ctx, hexc("FFF4DE"), hexc("FFE3B5"))
    age = clamp(t / max(d * 0.85, 0.1)) * 18
    growing_kid(ctx, t, 560, 900, age)
    label(ctx, f"AGE {int(age)}", 560, 980, 70, NAVY, face="Bebas Neue", bold=False, shadow=False)
    v = int(count(t, 0.0, d * 0.85, 0, 303418))
    price_tag(ctx, 1080, 460, f"${v:,}", -0.1, 1.1)


@shot("c2")
def c2(ctx, t, d):
    # ...before college: a graduation cap lands on top, NOT INCLUDED
    grad(ctx, hexc("E6EEFF"), hexc("D0DCF6"))
    y = 300 + 240 * k_(t, 0.0, 0.6)
    ctx.save()
    ctx.translate(960, y)
    ctx.rotate(0.15 * math.sin(t * 4))
    ctx.new_path()
    ctx.move_to(-200, 0)
    ctx.line_to(0, -90)
    ctx.line_to(200, 0)
    ctx.line_to(0, 90)
    ctx.close_path()
    fillstroke(ctx, INK, 6)
    line(ctx, [(120, 20), (160, 130)], 8, GOLD)
    ctx.restore()
    stamp(ctx, t, "NOT INCLUDED", 960, 880, 0.6, CORAL, 100, 0.05)


@shot("c3")
def c3(ctx, t, d):
    # childcare: a tiny backpack keeps filling with banknotes
    sun_clouds(ctx, t, hexc("CDEBFF"), hexc("FFF3DF"))
    rrect(ctx, 760, 480, 400, 440, 70)
    fillstroke(ctx, SKYB, 9)
    rrect(ctx, 820, 640, 280, 160, 30)
    fillstroke(ctx, mix(SKYB, WHITE, 0.4), 7)
    for k in range(int(t * 4) % 14):
        bill_note(ctx, 860 + (k * 37) % 200, 480 - (k % 5) * 18, 0.7, -0.4 + 0.12 * k)
    for k in range(3):
        ph = (t * 0.9 + k / 3) % 1
        bill_note(ctx, 960 + 180 * math.sin(k * 2.3), 120 + ph * 380, 0.8, ph * 3 + k)
    label(ctx, "$17,264 A YEAR", 1500, 940, 80, DOLLAR, face="Bebas Neue", bold=False, a=k_(t, 0.4))
    label(ctx, "CHILDCARE", 420, 940, 80, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.2))


@shot("c3b")
def c3b_(ctx, t, d):
    # the price tag stretches like elastic: +25%
    bokeh(ctx, t, hexc("FFEFD8"), hexc("FFDAB0"), 22)
    st = 1.0 + 0.25 * k_(t, 0.3, d * 0.6) + 0.02 * math.sin(t * 9)
    ctx.save()
    ctx.translate(500, 540)
    ctx.scale(st, 1.0)
    price_tag(ctx, 0, 0, "$303,418", -0.05, 1.1)
    ctx.restore()
    big(ctx, t, "+25%", 1520, 360, 180, CORAL, 0.6)
    label(ctx, "in two years", 1520, 460, 54, NAVY, shadow=False, a=k_(t, 0.9))


@shot("c3c")
def c3c(ctx, t, d):
    # a pie: more than a fifth of income goes to the kids
    grad(ctx, hexc("F3FFF7"), hexc("D9F4E4"))
    ring(ctx, t, 640, 560, 250, 0.226, CORAL, hexc("BDE6CF"), 0.2, 90)
    big(ctx, t, "1/5+", 640, 600, 150, CORAL, 0.5)
    label(ctx, "of income", 1300, 480, 90, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.4))
    label(ctx, "parents of young kids", 1300, 580, 56, GREY, shadow=False, a=k_(t, 0.8))
    for k in range(4):
        coin(ctx, 1150 + k * 110, 760 - 6 * math.sin(t * 3 + k), 36)


@shot("c4")
def c4(ctx, t, d):
    # KEY: Dan and Maya at the kitchen table, Dan writes on a napkin
    floor_room(ctx, hexc("FFEBD2"), hexc("D9B98F"), 900)
    glowc(ctx, 960, 200, 600, GOLD, 0.3)
    line(ctx, [(960, -10), (960, 130)], 5, INK)
    ctx.new_path()
    ctx.move_to(900, 190)
    ctx.line_to(1020, 190)
    ctx.line_to(990, 130)
    ctx.line_to(930, 130)
    ctx.close_path()
    fillstroke(ctx, CORAL, 6)
    fig(DAN, ctx, t, 640, 1000, 1.05, 1, "type", look=(1, 0.6), mouth="flat", seat=True)
    fig(MAYA, ctx, t, 1280, 1000, 1.05, -1, "chin", look=(-1, 0.6), mouth="flat", seat=True)
    table(ctx, 960, 700, 820)
    napkin(ctx, t, 960, 640, [], 0.25, 0.08)


@shot("c4", 1)
def c4b(ctx, t, d):
    # the napkin itself, lines appearing one by one
    grad(ctx, hexc("E9C8A0"), hexc("D9B386"))
    rows = [("Rent", "-$1,850", CORAL), ("Student loans", "-$640", CORAL), ("Two salaries", "+$5,900", DOLLAR),
            ("One car", "-$520", CORAL)]
    n = min(len(rows), int(t / max(d / 4.3, 0.1)) + 1)
    napkin(ctx, t, 960, 560, rows[:n], 1.25, -0.03)
    ctx.save()
    ctx.translate(1420 - 40 * math.sin(t * 3), 380 + 74 * 1.25 * (n - 1))
    ctx.rotate(-0.7)
    rrect(ctx, -12, -170, 24, 200, 8)
    fillstroke(ctx, GOLD, 6)
    ctx.restore()


@shot("c5")
def c5(ctx, t, d):
    # Maya draws a new column: BABY
    grad(ctx, hexc("E3C29A"), hexc("CFA676"))
    rows = [("Rent", "-$1,850", CORAL), ("Loans", "-$640", CORAL), ("Salaries", "+$5,900", DOLLAR),
            ("Car", "-$520", CORAL)]
    napkin(ctx, t, 760, 560, rows, 1.05, 0.04, overflow=0.001)
    line(ctx, [(1160, 200), (1160, 940)], 10, CORAL, k_(t, 0.2))
    label(ctx, "BABY", 1400, 360, 140, CORAL, face="Bebas Neue", bold=False, a=k_(t, 0.4))
    heart(ctx, 1400, 560, 1.4 + 0.1 * math.sin(t * 6), ROSE)


@shot("c6")
def c6(ctx, t, d):
    # the napkin runs out of space: the baby line runs off the edge, off the table
    grad(ctx, hexc("D8B285"), hexc("C49A6A"))
    rows = [("Rent", "-$1,850", CORAL), ("Loans", "-$640", CORAL), ("Salaries", "+$5,900", DOLLAR),
            ("Car", "-$520", CORAL)]
    napkin(ctx, t, 620, 560, rows, 1.0, -0.02, overflow=k_(t, 0.1, d * 0.9))
    fig(DAN_S, ctx, t, 1620, 1080, 1.0, -1, "head_hands", look=(-1, 0.3), mouth="oh", brow="sad")


@shot("c7")
def c7(ctx, t, d):
    # they're not unusual: fourteen tiny flags in a row
    bokeh(ctx, t, hexc("E4F0FF"), hexc("CBDDFA"), 23)
    cols = [CORAL, MINT, GOLD, SKYB, ROSE, PLUM, TEAL]
    for k in range(14):
        x = 180 + k * 112
        g = k_(t, 0.2 + k * 0.08, 0.3)
        line(ctx, [(x, 820), (x, 520)], 8, INK, g)
        wave = 10 * math.sin(t * 4 + k)
        ctx.new_path()
        ctx.move_to(x, 520)
        ctx.curve_to(x + 30, 510 + wave, x + 60, 530 - wave, x + 90, 520)
        ctx.line_to(x + 90, 590)
        ctx.curve_to(x + 60, 600 - wave, x + 30, 580 + wave, x, 590)
        ctx.close_path()
        fillstroke(ctx, cols[k % 7], 5, g)
    title(ctx, t, "14 COUNTRIES", 960, 240, 120, NAVY, at=0.3)


@shot("c7", 1)
def c7b(ctx, t, d):
    # a scale: DESIRE floats up empty-handed
    grad(ctx, hexc("F7F1FF"), hexc("E2D9F7"))
    tilt = -0.25 * k_(t, 0.3, 1.2)
    ctx.save()
    ctx.translate(960, 420)
    line(ctx, [(0, 0), (0, 480)], 18, INK)
    ctx.rotate(tilt)
    line(ctx, [(-460, 0), (460, 0)], 18, INK)
    for side, s, col in ((-1, "DESIRE", ROSE), (1, "?", GREY)):
        x = side * 440
        line(ctx, [(x, 0), (x - 120, 200), (x + 120, 200), (x, 0)], 5, INK)
        ellipse(ctx, x, 210, 150, 30)
        fillstroke(ctx, col, 6)
        if side < 0:
            heart(ctx, x, 150, 1.0, ROSE)
    ctx.restore()
    title(ctx, t, "THE TOP BARRIER WASN'T DESIRE", 960, 960, 76, PLUM, at=0.5)


@shot("c8")
def c8(ctx, t, d):
    # it was money: a sack of coins drops on the other pan
    grad(ctx, hexc("EFFAF3"), hexc("D2EEDD"))
    tilt = 0.28 * k_(t, 0.3, 0.5)
    ctx.save()
    ctx.translate(960, 400)
    line(ctx, [(0, 0), (0, 500)], 18, INK)
    ctx.rotate(tilt)
    line(ctx, [(-460, 0), (460, 0)], 18, INK)
    for side in (-1, 1):
        x = side * 440
        line(ctx, [(x, 0), (x - 120, 200), (x + 120, 200), (x, 0)], 5, INK)
        ellipse(ctx, x, 210, 150, 30)
        fillstroke(ctx, ROSE if side < 0 else DOLLAR, 6)
    sy = -300 + 400 * k_(t, 0.0, 0.4)
    circle(ctx, 440, min(sy, 120), 90)
    fillstroke(ctx, hexc("C9A27A"), 8)
    text(ctx, "$", 440, min(sy, 120) + 34, INK, align="center", face="Bebas Neue", size=110, bold=False)
    ctx.restore()
    big(ctx, t, "MONEY", 960, 220, 150, DOLLAR, 0.4)


@shot("c8", 1)
def c8b(ctx, t, d):
    # almost four in ten: ten figures, four hold empty pockets
    bokeh(ctx, t, hexc("FFF4E0"), hexc("FFE0B8"), 24)
    for k in range(10):
        poor = k in (1, 4, 6, 9)
        mini(ctx, 260 + k * 156, 760, 1.6, CORAL if poor else mix(GREY, WHITE, 0.45), True, -1 if poor else 0, 1.0, t, k)
        if poor:
            ellipse(ctx, 260 + k * 156 + 34, 700, 18, 24)
            fillstroke(ctx, WHITE, 5)
    big(ctx, t, "ALMOST 4 IN 10", 960, 300, 150, CORAL, 0.3)
    label(ctx, "cost keeps them from the family they want", 960, 960, 52, NAVY, shadow=False, a=k_(t, 0.8))


@shot("c9")
def c9(ctx, t, d):
    # the newest UN survey: a fresh report lands on a desk
    grad(ctx, hexc("DDEBFF"), hexc("C5DAF7"))
    y = -200 + 760 * k_(t, 0.0, 0.6)
    card(ctx, 960, y, 640, 760, WHITE, 18, rot=0.03)
    rrect(ctx, 640, y - 380, 640, 140, 18)
    fillstroke(ctx, SKYB, 7)
    text(ctx, "UN 2026", 960, y - 290, WHITE, align="center", face="Bebas Neue", size=80, bold=False)
    for k in range(6):
        line(ctx, [(720, y - 160 + k * 70), (1200 - 60 * (k % 2), y - 160 + k * 70)], 10, mix(GREY, WHITE, 0.4))


@shot("c9", 1)
def c9b(ctx, t, d):
    # seven in ten: money AND housing, a house and a coin on the same chain
    sun_clouds(ctx, t, hexc("B6DCFF"), hexc("FFF1DC"))
    for k in range(10):
        mini(ctx, 260 + k * 156, 980, 1.0, CORAL if k < 7 else GREY, True, -1 if k < 7 else 1, 1.0, t, k)
    ctx.save()
    ctx.translate(960, 480)
    ctx.rotate(0.03 * math.sin(t * 2))
    ctx.new_path()
    ctx.move_to(-240, 0)
    ctx.line_to(0, -200)
    ctx.line_to(240, 0)
    ctx.close_path()
    fillstroke(ctx, BRICK, 8)
    rrect(ctx, -190, 0, 380, 260, 6)
    fillstroke(ctx, WALL, 8)
    rrect(ctx, -50, 110, 100, 150, 6)
    fillstroke(ctx, WOOD, 6)
    ctx.restore()
    big(ctx, t, "7 IN 10", 1560, 360, 140, CORAL, 0.3)
    label(ctx, "money + housing", 1560, 450, 50, NAVY, shadow=False, a=k_(t, 0.6))


@shot("c10")
def c10(ctx, t, d):
    # the second problem: a cot stuck in a doorway, Dan pushing
    floor_room(ctx, hexc("F5E6CF"), hexc("CDAE85"), 920)
    rrect(ctx, 1040, 360, 300, 560, 6)
    rgba(ctx, hexc("FFFBEF"))
    ctx.fill()
    doorway(ctx, 1190, 920, 300, 560)
    jig = 6 * math.sin(t * 14)
    cot(ctx, 1000 + jig, 920, 0.95)
    fig(DAN, ctx, t, 560, 940, 0.9, 1, "reach", look=(1, 0), mouth="grit", brow="down", lean=0.2)
    chapter(ctx, t, d, 3, "THE CHECKLIST", MINT)


@shot("c10", 1)
def c10b(ctx, t, d):
    # where would the baby even sleep? a little bed floats around rooms of a tiny floor plan
    grad(ctx, hexc("F3F0FF"), hexc("E0D8F5"))
    rrect(ctx, 460, 220, 1000, 680, 8)
    fillstroke(ctx, WHITE, 10)
    line(ctx, [(960, 220), (960, 900)], 10, INK)
    line(ctx, [(460, 560), (960, 560)], 10, INK)
    for s, x, y in (("BED", 710, 400), ("KITCHEN", 710, 740), ("LIVING", 1210, 560)):
        text(ctx, s, x, y, GREY, align="center", face="Bebas Neue", size=56, bold=False)
    an = t * 1.3
    bx, by = 960 + 330 * math.cos(an), 560 + 230 * math.sin(an)
    rrect(ctx, bx - 60, by - 30, 120, 60, 14)
    fillstroke(ctx, ROSE, 6)
    big(ctx, t, "?", 1640, 400, 220, CORAL, 0.4)


# ======================================================================== D  the checklist
@shot("d1")
def d1(ctx, t, d):
    # KEY: the estate agent opens the door of a two-bedroom flat, too cheerful
    floor_room(ctx, hexc("EAF3EC"), hexc("C6B293"), 930)
    rrect(ctx, 180, 300, 320, 630, 6)
    fillstroke(ctx, hexc("B5D9C0"), 8)
    fig(AGENT, ctx, t, 760, 960, 1.0, 1, "wave", look=(1, -0.1), mouth="grin", brow="up", talk=0.6)
    walk(DAN, ctx, t, d, 1680, 1220, 960, "walk", look=(-1, 0), mouth="smile")
    walk(MAYA, ctx, t, d, 1830, 1460, 960, "walk", look=(-1, 0), mouth="smile")
    title(ctx, t, "2 BEDROOMS", 1300, 160, 100, TEAL, at=0.2)


@shot("d1", 1)
def d1b(ctx, t, d):
    # "cosy!": the second room is a cupboard-sized box
    grad(ctx, hexc("FFF7E8"), hexc("F3E2C4"))
    rrect(ctx, 760, 300, 400, 620, 6)
    fillstroke(ctx, hexc("F8EBD2"), 10)
    circle(ctx, 960, 300, 30)
    fillstroke(ctx, GOLD, 5)
    fig(AGENT, ctx, t, 520, 1000, 1.0, 1, "point", look=(1, 0), mouth="talk", talk=1.0, brow="up")
    bubble(ctx, 520, 200, 380, 150, WHITE, 1, a=k_(t, 0.3))
    label(ctx, "Cosy!", 520, 224, 80, CORAL, shadow=False, a=k_(t, 0.35))
    fig(MAYA, ctx, t, 1460, 1000, 0.95, -1, "idle", look=(-1, 0), mouth="flat", brow="up")


@shot("d2")
def d2(ctx, t, d):
    # the cot fits only with the door open; the door bumps the cot
    floor_room(ctx, hexc("FFF4E2"), hexc("D9BE95"), 920)
    rrect(ctx, 560, 300, 800, 620, 6)
    fillstroke(ctx, hexc("FBE9CC"), 10)
    cot(ctx, 900, 920, 0.9)
    sw = 0.5 + 0.5 * math.sin(t * 2.4)
    rrect(ctx, 1360 - 250 * (1 - sw), 320, 250 * (1 - sw) + 8, 600, 6)
    fillstroke(ctx, WOOD, 8)
    price_tag(ctx, 1040, 170, "RENT: ~HALF THEIR PAY", -0.04, 0.75, CORAL, 80)


@shot("d3")
def d3(ctx, t, d):
    # ask young adults what they need: not a bigger TV (the TV gets crossed out)
    bokeh(ctx, t, hexc("E7F2FF"), hexc("D0E2FA"), 25)
    rrect(ctx, 560, 280, 800, 460, 20)
    fillstroke(ctx, INK, 10)
    rrect(ctx, 590, 310, 740, 400, 10)
    rgba(ctx, hexc("6EC1FF"))
    ctx.fill()
    for k in range(4):
        circle(ctx, 700 + k * 160, 510 + 30 * math.sin(t * 2 + k), 40)
        rgba(ctx, WHITE, 0.4)
        ctx.fill()
    line(ctx, [(960, 740), (960, 840)], 16, INK)
    g = k_(t, d * 0.5, 0.3)
    line(ctx, [(520, 260), (1400, 800)], 24, CORAL, g)
    label(ctx, "A BIGGER TV?", 960, 960, 90, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.2))


@shot("d4")
def d4(ctx, t, d):
    # they give you a checklist: the clipboard flies in, empty
    grad(ctx, hexc("E8F8EF"), hexc("CDEEDA"))
    y = 1500 - 1000 * k_(t, 0.0, 0.5)
    checklist(ctx, t, 960, y - 300, ITEMS, s=0.95)


@shot("d5")
def d5(ctx, t, d):
    # the first three boxes get ticked with their numbers
    grad(ctx, hexc("F2FBF5"), hexc("D7F0E1"))
    checklist(ctx, t, 640, 200, ITEMS[:3], ticks=(0, 1, 2), s=1.2, at=0.4)
    for k, (v, s) in enumerate(((88, "financial security"),)):
        big(ctx, t, f"{v}%", 1400, 480, 220, DOLLAR, 0.4)
        label(ctx, s, 1400, 580, 56, NAVY, shadow=False, a=k_(t, 0.6))


@shot("d5", 1)
def d5b(ctx, t, d):
    # 87 and 85 as two rings
    bokeh(ctx, t, hexc("FFF6E6"), hexc("FFE6C8"), 26)
    ring(ctx, t, 620, 500, 200, 0.87, TEAL, hexc("E6D7BF"), 0.1)
    big(ctx, t, "87%", 620, 540, 120, TEAL, 0.3)
    label(ctx, "a stable job", 620, 820, 60, NAVY, shadow=False, a=k_(t, 0.3))
    ring(ctx, t, 1300, 500, 200, 0.85, ROSE, hexc("E6D7BF"), d * 0.45)
    big(ctx, t, "85%", 1300, 540, 120, ROSE, d * 0.5)
    label(ctx, "feeling ready", 1300, 820, 60, NAVY, shadow=False, a=k_(t, d * 0.5))


@shot("d6")
def d6(ctx, t, d):
    # the list grows: home, partner, childcare appear (unticked)
    grad(ctx, hexc("FFF4E3"), hexc("FCE3C1"))
    checklist(ctx, t, 760, 160, ITEMS[:6], ticks=(0, 1, 2), s=1.0, at=-5)
    for k, s in enumerate(("A home", "A partner", "Childcare")):
        g = k_(t, 0.3 + k * 0.6, 0.4)
        card(ctx, 1450, 340 + k * 200, 460, 130, [SKYB, ROSE, GOLD][k], 24, a=g, rot=0.04 - 0.03 * k)
        text(ctx, s, 1450, 362 + k * 200, INK, a=g, align="center", face="Fredoka", size=56)


@shot("d6", 1)
def d6c(ctx, t, d):
    # childcare they can afford: a nursery-school door with a price sign
    sun_clouds(ctx, t, hexc("C8E6FF"), hexc("FFF3E0"))
    ctx.rectangle(-200, 900, W + 400, 300)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    rrect(ctx, 560, 420, 800, 480, 10)
    fillstroke(ctx, hexc("FFD9A8"), 9)
    ctx.new_path()
    ctx.move_to(520, 430)
    ctx.line_to(960, 220)
    ctx.line_to(1400, 430)
    ctx.close_path()
    fillstroke(ctx, CORAL, 9)
    rrect(ctx, 880, 680, 160, 220, 8)
    fillstroke(ctx, SKYB, 7)
    for k, col in enumerate((MINT, GOLD, ROSE)):
        circle(ctx, 680 + k * 90, 560, 34 + 4 * math.sin(t * 3 + k))
        fillstroke(ctx, col, 5)
    price_tag(ctx, 1280, 560, "WAITLIST", 0.1, 0.55, GOLD, 70)


@shot("d6b")
def d6b(ctx, t, d):
    # box number five: "A partner" pulses on the list
    grad(ctx, hexc("FFEFF4"), hexc("FBD9E5"))
    checklist(ctx, t, 960, 160, ITEMS[:6], ticks=(0, 1, 2), s=1.0, at=-5, flicker=4)
    big(ctx, t, "#5", 1560, 600, 200, ROSE, 0.2)


@shot("d6b", 1)
def d6b2(ctx, t, d):
    # callback to the dating video: Dan with flowers under a spotlight, a GUILTY OF TRYING stamp
    grad(ctx, hexc("4B3F72"), hexc("2E2A5C"))
    spotlight(ctx, 760, 1010, 360, (760, -60), CREAM, 0.25)
    fig(DAN, ctx, t, 760, 1010, 1.0, 1, "hold", look=(1, -0.1), mouth="smile", prop="book", brow="up")
    stamp(ctx, t, "GUILTY OF TRYING", 1380, 420, 0.5, CORAL, 90, 0.08)
    label(ctx, "OUR DATING VIDEO", 1380, 820, 60, GOLD, face="Bebas Neue", bold=False, a=k_(t, 0.3))


@shot("d7")
def d7(ctx, t, d):
    # the boxes aren't new, the time is: each tick takes a calendar year to land
    bokeh(ctx, t, hexc("EEF6FF"), hexc("D6E5FA"), 27)
    checklist(ctx, t, 560, 220, ITEMS[:4], ticks=(0,), s=1.0, at=d * 0.7)
    for k in range(3):
        g = clamp(t / max(d, 0.1))
        yr = 2020 + int(g * 6) + k
        calendar(ctx, 1240 + k * 140, 560 + k * 40, yr, 0.6 + 0.08 * k, [CORAL, GOLD, MINT][k])
    label(ctx, "how long each one takes", 1380, 900, 56, NAVY, shadow=False, a=k_(t, 0.3))


@shot("d8")
def d8(ctx, t, d):
    # 1970: a sepia family photo, mother at 21
    grad(ctx, hexc("F1E1C0"), hexc("E2C99A"))
    card(ctx, 960, 540, 760, 620, hexc("F7EAD0"), 10, rot=-0.03)
    rrect(ctx, 620, 280, 680, 460, 4)
    rgba(ctx, hexc("D8BE8C"))
    ctx.fill()
    mini(ctx, 860, 700, 2.4, hexc("A9724A"), True, 1, 1.0, t, 1)
    mini(ctx, 1040, 700, 1.3, hexc("C58C5C"), True, 1, 1.0, t, 2)
    label(ctx, "1970", 960, 830, 90, INK, face="Bebas Neue", bold=False, shadow=False)
    big(ctx, t, "21", 1560, 540, 240, CORAL, 0.4)


@shot("d9")
def d9(ctx, t, d):
    # now: 27.5; big cities 28.5 (two counters climb)
    grad(ctx, hexc("E8F0FF"), hexc("D1DEF7"))
    with cam(ctx, t, d, 1.0, 1.0, (960, 540), (960, 540)):
        ctx.translate(0, 260)
        skyline(ctx, t, 1060 - 260, 4, col=hexc("9DB4E8"), lit=0.6)
    v = count(t, 0.0, d * 0.5, 21, 27.5)
    big(ctx, t, f"{v:.1f}", 620, 330, 220, TEAL, 0.0)
    label(ctx, "average first birth", 620, 420, 56, NAVY, shadow=False)
    v2 = count(t, d * 0.4, d * 0.4, 24.8, 28.5)
    big(ctx, t, f"{v2:.1f}", 1360, 330, 200, PLUM, d * 0.4)
    label(ctx, "big cities", 1360, 420, 56, NAVY, shadow=False, a=k_(t, d * 0.45))


@shot("d10")
def d10(ctx, t, d):
    # last year: births in their twenties fall (arrow down)
    bokeh(ctx, t, hexc("FFF0EA"), hexc("FCD8CC"), 28)
    g = k_(t, 0.2, 1.0)
    line(ctx, [(760, 300), (760, 300 + 420 * g)], 40, INK)
    line(ctx, [(760, 300), (760, 300 + 420 * g)], 26, CORAL)
    if g > 0.9:
        ctx.new_path()
        ctx.move_to(680, 720)
        ctx.line_to(840, 720)
        ctx.line_to(760, 840)
        ctx.close_path()
        fillstroke(ctx, CORAL, 8)
    big(ctx, t, "20s", 1280, 520, 220, CORAL, 0.4)
    label(ctx, "births fell", 1280, 640, 64, NAVY, shadow=False, a=k_(t, 0.6))


@shot("d10", 1)
def d10b(ctx, t, d):
    # early thirties: arrow up, both side by side
    bokeh(ctx, t, hexc("EAFBF1"), hexc("D0F0DE"), 29)
    for k, (s, up, col, x) in enumerate((("20s", False, CORAL, 640), ("EARLY 30s", True, MINT, 1280))):
        g = k_(t, 0.1 + 0.4 * k, 0.8)
        y0, y1 = (330, 330 + 380 * g) if not up else (760, 760 - 380 * g)
        line(ctx, [(x, y0), (x, y1)], 40, INK)
        line(ctx, [(x, y0), (x, y1)], 26, col)
        label(ctx, s, x, 900, 90, col, face="Bebas Neue", bold=False)


@shot("d11")
def d11(ctx, t, d):
    # not no: LATER — a NO sign spins round to LATER
    grad(ctx, hexc("FFF7E0"), hexc("FFE8B0"))
    ph = clamp(t / max(d * 0.5, 0.1))
    ctx.save()
    ctx.translate(960, 520)
    ctx.scale(max(0.03, abs(math.cos(ph * math.pi))), 1)
    card(ctx, 0, 0, 700, 300, CORAL if ph < 0.5 else MINT, 30)
    text(ctx, "NO" if ph < 0.5 else "LATER", 0, 60, WHITE, align="center", face="Bebas Neue", size=200, bold=False)
    ctx.restore()


@shot("d12")
def d12(ctx, t, d):
    # later doesn't always come: a LATER door slides further down a corridor; the little room goes dark
    grad(ctx, hexc("D9CCF2"), hexc("B9A8E0"))
    van = (960, 480)
    for side in (-1, 1):
        ctx.new_path()
        ctx.move_to(960 + side * 1100, -100)
        ctx.line_to(van[0] + side * 120, van[1] - 120)
        ctx.line_to(van[0] + side * 120, van[1] + 120)
        ctx.line_to(960 + side * 1100, 1200)
        ctx.close_path()
        rgba(ctx, hexc("E9E1F8") if side < 0 else hexc("CFC2EE"))
        ctx.fill()
    dist = 0.25 + 0.75 * clamp(t / max(d, 0.1))
    sc = 1.3 * (1 - dist) + 0.15
    rrect(ctx, 960 - 160 * sc, 480 - 260 * sc, 320 * sc, 520 * sc, 8 * sc)
    fillstroke(ctx, WOOD, max(2, 8 * sc))
    card(ctx, 960, 480 - 300 * sc, 380 * sc, 90 * sc, GOLD, 12 * sc, lw=max(2, 6 * sc))
    text(ctx, "LATER", 960, 480 - 300 * sc + 22 * sc, INK, align="center", face="Bebas Neue", size=max(10, 70 * sc), bold=False)
    walk(MAYA_S, ctx, t, d, 300, 560, 1060, "walk", look=(1, -0.2), mouth="sad")


@shot("d13")
def d13(ctx, t, d):
    # the next box: "A future" — its tick pen hesitates
    grad(ctx, hexc("E6ECF8"), hexc("CBD5EA"))
    checklist(ctx, t, 760, 120, ITEMS, ticks=(0, 1, 2), s=0.9, at=-5, flicker=6)
    ctx.save()
    ctx.translate(1380 + 30 * math.sin(t * 2), 720)
    ctx.rotate(-0.6)
    rrect(ctx, -14, -180, 28, 210, 10)
    fillstroke(ctx, GOLD, 6)
    ctx.restore()
    label(ctx, "not about money", 1500, 300, 64, NAVY, shadow=False, a=k_(t, 0.5))


# ======================================================================== E  the fear
def storm_window(ctx, t, x, y, w, h, storm=1.0):
    rrect(ctx, x, y, w, h, 14)
    rgba(ctx, mix(hexc("BFE6FF"), hexc("4A4F7A"), storm))
    ctx.fill_preserve()
    outline(ctx, 10)
    ctx.stroke()
    ctx.save()
    rrect(ctx, x, y, w, h, 14)
    ctx.clip()
    for k in range(3):
        cx = x + ((k * 230 + t * 60) % (w + 300)) - 150
        for j in range(3):
            circle(ctx, cx + j * 60, y + 80 + 20 * (j == 1), 55)
            rgba(ctx, mix(WHITE, hexc("5B5E7E"), storm))
            ctx.fill()
    for k in range(int(14 * storm)):
        rx = x + (k * 61 + t * 500) % w
        ry = y + (k * 97 + t * 900) % h
        line(ctx, [(rx, ry), (rx - 10, ry + 30)], 3, SKYB, 0.8)
    if storm > 0.5 and (t % 2.2) < 0.12:
        rgba(ctx, WHITE, 0.6)
        ctx.paint()
    ctx.restore()
    line(ctx, [(x + w / 2, y), (x + w / 2, y + h)], 8, INK)


def kid_in_bed(ctx, t, x, y):
    """A small child sitting up in bed (legs under the blanket, drawn after), smiling and pointing at the window."""
    bob = 4 * math.sin(t * 3)
    rrect(ctx, x - 70, y - 130 + bob, 140, 150, 40)
    fillstroke(ctx, hexc("F4A261"), 7)
    # arm raised forward towards the window (elbow bends forward), waving a little
    sh = (x + 50, y - 100 + bob)
    el = (x + 120, y - 150 + bob)
    hd = (x + 150 + 12 * math.sin(t * 5), y - 240 + bob)
    line(ctx, [sh, el, hd], 22, INK)
    line(ctx, [sh, el, hd], 12, hexc("F4A261"))
    circle(ctx, hd[0], hd[1], 18)
    fillstroke(ctx, hexc("D9A77F"), 5)
    hx, hy = x + 10, y - 210 + bob
    circle(ctx, hx, hy, 82)
    fillstroke(ctx, hexc("D9A77F"), 7)
    ctx.new_path()
    ctx.arc(hx, hy, 82, math.pi * 1.05, math.pi * 1.95)
    ctx.close_path()
    fillstroke(ctx, hexc("5A3A22"), 6)
    for ex in (16, 52):
        circle(ctx, hx + ex, hy - 4, 13)
        fillstroke(ctx, WHITE, 4)
        circle(ctx, hx + ex + 4, hy - 9, 6)
        rgba(ctx, INK)
        ctx.fill()
    ctx.new_path()
    ctx.arc(hx + 34, hy + 22, 26, 0.15 * math.pi, 0.85 * math.pi)
    ctx.set_line_width(7)
    rgba(ctx, INK)
    ctx.stroke()
    circle(ctx, hx + 70, hy + 22, 12)
    rgba(ctx, CORAL, 0.35)
    ctx.fill()


@shot("e1")
def e1(ctx, t, d):
    # the question to the viewer: the little room's window, the sky turning
    grad(ctx, hexc("FFF1D6"), hexc("F2DDB8"))
    storm_window(ctx, t, 560, 160, 800, 560, 0.15 * k_(t, 0.2, d))
    glowc(ctx, 1200, 260, 160, GOLD, 0.5)
    rrect(ctx, -100, 1000, W + 200, 200, 0)
    fillstroke(ctx, hexc("E2C49A"), 7)
    # a small bed under the window; the child sits up in it, legs under the blanket, smiling at the sky
    rrect(ctx, 600, 820, 760, 120, 24)
    fillstroke(ctx, hexc("8FB8E0"), 7)
    for lx in (620, 1320):
        rrect(ctx, lx, 940, 24, 70, 6)
        fillstroke(ctx, WOOD2, 5)
    rrect(ctx, 590, 700, 40, 260, 12)
    fillstroke(ctx, WOOD, 7)
    rrect(ctx, 640, 770, 150, 60, 24)
    fillstroke(ctx, WHITE, 6)
    kid_in_bed(ctx, t, 830, 800)
    rrect(ctx, 720, 800, 640, 90, 30)
    fillstroke(ctx, hexc("F7C6D9"), 7)
    for k in range(5):
        circle(ctx, 790 + k * 120, 845, 14)
        fillstroke(ctx, WHITE, 3)
    chapter(ctx, t, d, 4, "THE FEAR", CORAL)


@shot("e2")
def e2(ctx, t, d):
    # climate, wars, pandemics, prices: four tiles pop in
    bokeh(ctx, t, hexc("E9E4F7"), hexc("D2CBEE"), 31)
    words = [("CLIMATE", hexc("F4A261")), ("WARS", CORAL), ("PANDEMICS", MINT), ("PRICES UP", GOLD)]
    for k, (s, col) in enumerate(words):
        x, y = 560 + (k % 2) * 800, 360 + (k // 2) * 360
        g = k_(t, 0.2 + k * 0.7, 0.35)
        card(ctx, x, y + 10 * math.sin(t * 2 + k), 660, 260, col, 28, a=g, rot=(-0.04 if k % 2 else 0.04))
        text(ctx, s, x, y + 40 + 10 * math.sin(t * 2 + k), INK, a=g, align="center", face="Bebas Neue", size=110, bold=False)


@shot("e3")
def e3(ctx, t, d):
    # 14 countries: a news ticker scrolls under a darkening sky
    grad(ctx, hexc("C7CDE8"), hexc("9EA6CE"))
    for k in range(3):
        cx = (k * 700 + t * 40) % (W + 600) - 300
        for j in range(4):
            circle(ctx, cx + j * 80, 260 + 30 * (j % 2), 90)
            fillstroke(ctx, hexc("8A8FB5"), 6)
    rrect(ctx, -20, 820, W + 40, 120, 0)
    rgba(ctx, NAVY)
    ctx.fill()
    s = "  FEARS ABOUT THE FUTURE  ·  14 COUNTRIES  ·  UN SURVEY  ·"
    off = (t * 260) % 1700
    for k in range(3):
        text(ctx, s, 1920 - off + k * 1700 - 1700, 905, GOLD, face="Bebas Neue", size=70, bold=False)
    title(ctx, t, "ABOUT 1 IN 5", 960, 620, 150, WHITE, at=0.4)


@shot("e3", 1)
def e3b(ctx, t, d):
    # one in five holds an umbrella against a cloud: a smaller family
    grad(ctx, hexc("E4E9FA"), hexc("CBD3F0"))
    for k in range(5):
        x = 400 + k * 280
        scared = k == 3
        mini(ctx, x, 880, 2.0, CORAL if scared else mix(GREY, WHITE, 0.4), True, -1 if scared else 1, 1.0, t, k)
        if scared:
            for j in range(3):
                circle(ctx, x - 70 + j * 70, 360, 70)
                fillstroke(ctx, hexc("7C82A8"), 6)
            for j in range(5):
                ry = 440 + ((t * 300 + j * 60) % 200)
                line(ctx, [(x - 80 + j * 40, ry), (x - 86 + j * 40, ry + 24)], 4, SKYB)
    label(ctx, "would cut their family short", 960, 1010, 56, NAVY, shadow=False, a=k_(t, 0.3))


@shot("e4")
def e4(ctx, t, d):
    # under fifty, no plans for kids: a world map card spins on a desk
    bokeh(ctx, t, hexc("E2F1FF"), hexc("C7E1FA"), 32)
    globe(ctx, t, 960, 520, 300)
    for k in range(6):
        an = t * 0.8 + k * TAU / 6
        circle(ctx, 960 + 380 * math.cos(an), 520 + 120 * math.sin(an), 22)
        fillstroke(ctx, CORAL, 5)
    title(ctx, t, "THE STATE OF THE WORLD", 960, 960, 100, NAVY, at=0.3)


@shot("e4", 1)
def e4b(ctx, t, d):
    # almost four in ten: 10 figures, 4 looking at the globe with worried faces
    grad(ctx, hexc("F6F2FF"), hexc("E3DAF5"))
    for k in range(10):
        worried = k in (0, 3, 5, 8)
        mini(ctx, 260 + k * 156, 820, 1.6, PLUM if worried else mix(GREY, WHITE, 0.5), True, -1 if worried else 1, 1.0, t, k)
    big(ctx, t, "ALMOST 4 IN 10", 960, 360, 170, PLUM, 0.2)


@shot("e5")
def e5(ctx, t, d):
    # one in four named the climate: a thermometer rising
    grad(ctx, hexc("FFF0E0"), hexc("FFD8B0"))
    rrect(ctx, 520, 200, 120, 600, 60)
    fillstroke(ctx, WHITE, 9)
    circle(ctx, 580, 830, 110)
    fillstroke(ctx, CORAL, 9)
    lv = 0.3 + 0.6 * k_(t, 0.1, d * 0.8)
    rrect(ctx, 545, 800 - 560 * lv, 70, 560 * lv + 20, 30)
    rgba(ctx, CORAL)
    ctx.fill()
    big(ctx, t, "1 IN 4", 1260, 540, 220, CORAL, 0.3)
    label(ctx, "named the climate", 1260, 650, 60, NAVY, shadow=False, a=k_(t, 0.6))


@shot("e5b")
def e5b(ctx, t, d):
    # ten thousand young people, ten countries: ten flags over a big crowd
    sun_clouds(ctx, t, hexc("BDE4FF"), hexc("FFF0DA"))
    cols = [CORAL, MINT, GOLD, SKYB, ROSE, PLUM, TEAL, BLUE, hexc("F4A261"), hexc("8BD17C")]
    for k in range(10):
        x = 210 + k * 166
        line(ctx, [(x, 560), (x, 320)], 7, INK)
        w_ = 8 * math.sin(t * 4 + k)
        ctx.new_path()
        ctx.move_to(x, 320)
        ctx.curve_to(x + 30, 310 + w_, x + 60, 330 - w_, x + 90, 320)
        ctx.line_to(x + 90, 380)
        ctx.curve_to(x + 60, 390 - w_, x + 30, 370 + w_, x, 380)
        ctx.close_path()
        fillstroke(ctx, cols[k], 5)
    for r_ in range(2):
        crowd(ctx, t, 120 + r_ * 60, 860 + r_ * 130, 19, cols, 92, 1.0 + 0.2 * r_)
    big(ctx, t, "10,000", 960, 200, 130, NAVY, 0.2)


@shot("e5b", 1)
def e5b2(ctx, t, d):
    # almost four in ten hesitant: a melting ice cube, figures watching it
    grad(ctx, hexc("E8F6FF"), hexc("CDE8FA"))
    m = k_(t, 0.0, d)
    sz = 260 * (1 - 0.35 * m)
    rrect(ctx, 960 - sz / 2, 640 - sz, sz, sz, 30)
    fillstroke(ctx, hexc("D8F1FF"), 9)
    ellipse(ctx, 960, 660, 200 + 160 * m, 30 + 10 * m)
    rgba(ctx, SKYB, 0.6)
    ctx.fill()
    for k in range(10):
        hes = k in (1, 3, 6, 8)
        x = 180 + k * 172 if k < 5 else 880 + k * 104
        mini(ctx, x, 980, 1.3, SKYB if hes else mix(GREY, WHITE, 0.5), True, -1 if hes else 0, 1.0, t, k)
    big(ctx, t, "ALMOST 4 IN 10", 960, 220, 140, BLUE, 0.3)
    label(ctx, "hesitant to have children", 960, 300, 54, NAVY, shadow=False, a=k_(t, 0.6))


@shot("e5c")
def e5c0(ctx, t, d):
    # three out of four
    bokeh(ctx, t, hexc("F1EAFF"), hexc("DCCFF5"), 33)
    for k in range(4):
        on = k < 3
        mini(ctx, 520 + k * 300, 760, 2.4, PLUM if on else mix(GREY, WHITE, 0.5), True, -1 if on else 1, 1.0, t, k)
    big(ctx, t, "3 OUT OF 4", 960, 280, 180, PLUM, 0.2)


@shot("e5c", 1)
def e5c1(ctx, t, d):
    # "The future is frightening." written on a wall in big type, a figure reading it
    grad(ctx, hexc("2E2A5C"), hexc("4B3F72"))
    stars(ctx, t, 40, 9, 1000, 0.6)
    s = "THE FUTURE IS FRIGHTENING."
    n = int(len(s) * clamp(t / max(d * 0.7, 0.1)))
    label(ctx, s[:n], 960, 460, 110, WHITE, face="Bebas Neue", bold=False)
    fig(MAYA_S, ctx, t, 960, 1060, 1.0, 1, "idle", look=(0, -1), mouth="flat", brow="sad")


@shot("e6")
def e6(ctx, t, d):
    # "just talk": speech bubbles float up from a survey form and pop
    bokeh(ctx, t, hexc("FFF7E8"), hexc("F7E6C8"), 34)
    card(ctx, 960, 820, 600, 300, WHITE, 20)
    for k in range(4):
        line(ctx, [(720, 740 + k * 56), (1180 - 50 * (k % 2), 740 + k * 56)], 8, mix(GREY, WHITE, 0.4))
    for k in range(5):
        ph = (t * 0.5 + k / 5) % 1
        x = 600 + k * 180
        if ph < 0.85:
            bubble(ctx, x, 620 - ph * 520, 150, 90, WHITE, -1, a=1 - ph)
            text(ctx, "blah", x, 632 - ph * 520, GREY, a=1 - ph, align="center", face="Fredoka", size=36)
    fig(DAN_S, ctx, t, 1640, 1080, 1.0, -1, "shrug", look=(-1, -0.2), mouth="smirk", brow="up")


@shot("e7")
def e7(ctx, t, d):
    # KEY: the Netherlands — windmill, tulips, researchers with clipboards
    sun_clouds(ctx, t, hexc("A8D8FF"), hexc("FFF2DE"))
    ctx.rectangle(-200, 820, W + 400, 400)
    rgba(ctx, hexc("98C482"))
    ctx.fill()
    for k in range(18):
        x = 60 + k * 106
        line(ctx, [(x, 940), (x, 880)], 6, hexc("4E8A3E"))
        circle(ctx, x, 872, 18)
        fillstroke(ctx, [CORAL, GOLD, ROSE][k % 3], 4)
    rrect(ctx, 1400, 360, 160, 470, 10)
    fillstroke(ctx, hexc("D6B489"), 8)
    ctx.save()
    ctx.translate(1480, 380)
    ctx.rotate(t * 1.2)
    for k in range(4):
        ctx.rotate(math.pi / 2)
        rrect(ctx, -22, -300, 44, 280, 8)
        fillstroke(ctx, WHITE, 6)
    ctx.restore()
    circle(ctx, 1480, 380, 20)
    fillstroke(ctx, INK, 4)
    title(ctx, t, "THE NETHERLANDS", 600, 200, 110, NAVY, at=0.2)


@shot("e7", 1)
def e7b(ctx, t, d):
    # followed for years: a calendar with pages blowing away, year by year
    bokeh(ctx, t, hexc("E6F4FF"), hexc("CCE5FA"), 35)
    yr = 2005 + int(clamp(t / max(d * 0.9, 0.1)) * 15)
    calendar(ctx, 960, 520, yr, 1.6, TEAL)
    for k in range(5):
        ph = (t * 0.8 + k / 5) % 1
        ctx.save()
        ctx.translate(1100 + ph * 900, 420 - ph * 300 + 40 * math.sin(ph * 8))
        ctx.rotate(ph * 6)
        rrect(ctx, -60, -60, 120, 120, 10)
        fillstroke(ctx, WHITE, 5, 1 - ph)
        ctx.restore()
    label(ctx, "who actually had a child?", 960, 960, 64, NAVY, shadow=False, a=k_(t, 0.5))


@shot("e8")
def e8(ctx, t, d):
    # two walkers on a long road: one looks at a dark sign ("WORSE") and keeps walking alone
    grad(ctx, hexc("C9D0EC"), hexc("F2E6D2"))
    ctx.rectangle(-200, 840, W + 400, 400)
    rgba(ctx, hexc("A8C48E"))
    ctx.fill()
    rrect(ctx, -100, 900, W + 200, 90, 30)
    rgba(ctx, hexc("E8D2A6"))
    ctx.fill()
    line(ctx, [(1300, 900), (1300, 620)], 12, INK)
    card(ctx, 1300, 560, 520, 130, hexc("5B5E7E"), 18, rot=0.04)
    text(ctx, "NEXT GEN: WORSE", 1300, 584, WHITE, align="center", face="Bebas Neue", size=62, bold=False)
    for j in range(3):
        circle(ctx, 1240 + j * 60, 380, 60)
        fillstroke(ctx, hexc("7C82A8"), 5)
    walk(DAN_S, ctx, t, d, 200, 900, 960, "walk", look=(1, -0.3), mouth="sad", brow="sad")


@shot("e8", 1)
def e8b(ctx, t, d):
    # the other walker sees a sunny sign and picks up a baby carrier
    grad(ctx, hexc("BFE3FF"), hexc("FFF0D6"))
    glowc(ctx, 1500, 200, 260, GOLD, 0.6)
    ctx.rectangle(-200, 840, W + 400, 400)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    line(ctx, [(560, 900), (560, 620)], 12, INK)
    card(ctx, 560, 560, 500, 130, GOLD, 18, rot=-0.03)
    text(ctx, "NEXT GEN: OK", 560, 584, INK, align="center", face="Bebas Neue", size=62, bold=False)
    fig(MAYA, ctx, t, 1180, 960, 0.8, -1, "hold", look=(-1, 0.2), mouth="smile")
    stroller(ctx, 1500, 950, 0.7, t=0.0)


@shot("e9")
def e9(ctx, t, d):
    # even after their own money and jobs: two weights taken off the scale, still tilted
    grad(ctx, hexc("F0F4FF"), hexc("D8E0F5"))
    ctx.save()
    ctx.translate(960, 420)
    line(ctx, [(0, 0), (0, 480)], 18, INK)
    ctx.rotate(0.18)
    line(ctx, [(-460, 0), (460, 0)], 18, INK)
    for side in (-1, 1):
        x = side * 440
        line(ctx, [(x, 0), (x - 120, 200), (x + 120, 200), (x, 0)], 5, INK)
        ellipse(ctx, x, 210, 150, 30)
        fillstroke(ctx, hexc("5B5E7E") if side > 0 else GOLD, 6)
    ctx.restore()
    for k, s in enumerate(("MONEY", "JOB")):
        g = k_(t, 0.3 + 0.5 * k, 0.8)
        card(ctx, 1640 - 400 * (1 - g), 200 + k * 160, 300, 110, DOLLAR if k == 0 else TEAL, 18, a=g)
        text(ctx, s, 1640 - 400 * (1 - g), 224 + k * 160, WHITE, a=g, align="center", face="Bebas Neue", size=60, bold=False)
    label(ctx, "accounted for", 1640, 560, 52, NAVY, shadow=False, a=k_(t, 1.2))


@shot("e10")
def e10(ctx, t, d):
    # just a darker picture of tomorrow: a postcard of TOMORROW slowly turning grey
    g = k_(t, 0.0, d)
    grad(ctx, mix(hexc("FFE9C7"), hexc("8A8FB5"), g), mix(hexc("FFD6A0"), hexc("5B5E7E"), g))
    card(ctx, 960, 520, 900, 560, WHITE, 16, rot=-0.02)
    rrect(ctx, 540, 270, 840, 420, 8)
    rgba(ctx, mix(hexc("9FD3FF"), hexc("6A6F92"), g))
    ctx.fill()
    circle(ctx, 1200, 380, 60)
    fillstroke(ctx, mix(GOLD, GREY, g), 5)
    text(ctx, "TOMORROW", 960, 760, INK, align="center", face="Bebas Neue", size=80, bold=False)


@shot("e11")
def e11(ctx, t, d):
    # fear doesn't stay in the head: a thought cloud rains down into a falling graph
    grad(ctx, hexc("F1ECFF"), hexc("DDD3F5"))
    fig(DAN_S, ctx, t, 300, 1060, 1.0, 1, "think", look=(1, -0.6), mouth="flat", brow="sad")
    for j in range(4):
        circle(ctx, 560 + j * 90, 260 + 20 * (j % 2), 80)
        fillstroke(ctx, hexc("B9B2D8"), 6)
    for k in range(6):
        ry = 360 + ((t * 260 + k * 70) % 260)
        line(ctx, [(540 + k * 60, ry), (534 + k * 60, ry + 26)], 5, PLUM)
    pts = [(0, 60), (1, 59), (2, 57.5), (3, 56), (4, 54.6), (5, 53.1)]
    graph_line(ctx, t, pts, 900, 900, 840, 360, PLUM, 0.3, d * 0.7, vmin=50, vmax=62)
    line(ctx, [(880, 920), (1760, 920)], 8, INK)
    label(ctx, "BIRTHS", 1320, 980, 64, NAVY, face="Bebas Neue", bold=False, shadow=False)


@shot("e11", 1)
def e11b(ctx, t, d):
    # it shows up in the numbers: a stamp on the chart
    bokeh(ctx, t, hexc("FFEFF0"), hexc("FAD5D8"), 36)
    pts = [(0, 62), (1, 60), (2, 58), (3, 57), (4, 55), (5, 53.1)]
    graph_line(ctx, t + 10, pts, 300, 860, 1300, 520, CORAL, 0.0, 0.1, vmin=50, vmax=63)
    line(ctx, [(280, 880), (1620, 880)], 8, INK)
    stamp(ctx, t, "IN THE NUMBERS", 1100, 340, 0.3, PLUM, 100, 0.06)


# ======================================================================== F  the new fear (AI)
@shot("f1")
def f1(ctx, t, d):
    # a fear their parents never had: an old 1990s family photo next to a glowing AI eye
    grad(ctx, hexc("1E2247"), hexc("2E3466"))
    card(ctx, 600, 520, 520, 400, hexc("F1E1C0"), 10, rot=-0.06)
    rrect(ctx, 380, 360, 440, 280, 4)
    rgba(ctx, hexc("D8BE8C"))
    ctx.fill()
    mini(ctx, 520, 600, 1.4, hexc("A9724A"), True, 1, 1.0, t, 1)
    mini(ctx, 680, 600, 1.4, hexc("C58C5C"), True, 1, 1.0, t, 2)
    text(ctx, "1995", 600, 690, INK, align="center", face="Bebas Neue", size=56, bold=False)
    ai_eye(ctx, t, 1360, 520, 0.8 * k_(t, 0.6, 0.8) + 0.02)
    chapter(ctx, t, d, 5, "THE NEW FEAR", MINT)


@shot("f2")
def f2(ctx, t, d):
    # the honest part first: a hand on heart sign "HONEST PART"
    bokeh(ctx, t, hexc("FFF6E6"), hexc("FCE5C0"), 41)
    fig(MAYA, ctx, t, 600, 1100, 1.1, 1, "talk", look=(1, 0), mouth="talk", talk=0.8)
    card(ctx, 1320, 480, 700, 220, GOLD, 30, rot=0.03)
    text(ctx, "THE HONEST PART", 1320, 510, INK, align="center", face="Bebas Neue", size=100, bold=False)


@shot("f2", 1)
def f2b(ctx, t, d):
    # no big survey yet: an empty stack of survey forms, a magnifier finds nothing
    grad(ctx, hexc("EEF3FF"), hexc("D6DFF5"))
    for k in range(4):
        card(ctx, 900 + k * 16, 560 - k * 16, 640, 520, WHITE, 16, rot=-0.04 + 0.02 * k)
    text(ctx, "AI + KIDS?", 948, 420, GREY, align="center", face="Bebas Neue", size=80, bold=False)
    text(ctx, "no data", 948, 560, mix(GREY, WHITE, 0.4), align="center", face="Fredoka", size=56)
    mx, my = 1400 + 120 * math.sin(t * 1.3), 700 + 60 * math.cos(t * 1.7)
    circle(ctx, mx, my, 110)
    rgba(ctx, WHITE, 0.3)
    ctx.fill_preserve()
    outline(ctx, 12)
    ctx.stroke()
    line(ctx, [(mx + 80, my + 80), (mx + 180, my + 180)], 24, INK)


@shot("f3")
def f3(ctx, t, d):
    # the question nobody asked yet, typed on a blank form
    grad(ctx, hexc("E8FFF6"), hexc("C9F2E1"))
    card(ctx, 960, 540, 1400, 420, WHITE, 26)
    s = "Does AI make you want to wait on kids?"
    n = int(len(s) * clamp(t / max(d * 0.7, 0.1)))
    text(ctx, s[:n], 320, 520, INK, face="Fredoka", size=64)
    for k, o in enumerate(("YES", "NO", "NOT SURE")):
        rrect(ctx, 340 + k * 360, 590, 44, 44, 8)
        fillstroke(ctx, WHITE, 6)
        text(ctx, o, 400 + k * 360, 626, GREY, face="Bebas Neue", size=44, bold=False)


@shot("f4")
def f4(ctx, t, d):
    # what we do know: a flashlight beam sweeps over three folders
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    bx = 960 + 520 * math.sin(t * 1.4)
    spotlight(ctx, bx, 900, 260, (960, -60), GOLD, 0.25)
    for k, s in enumerate(("GALLUP", "PEW", "OUR LAST VIDEO")):
        x = 440 + k * 520
        lit = abs(bx - x) < 260
        rrect(ctx, x - 190, 640, 380, 260, 16)
        fillstroke(ctx, GOLD if lit else hexc("6E6A9A"), 7)
        text(ctx, s, x, 800, INK if lit else hexc("2E2A5C"), align="center", face="Bebas Neue", size=56, bold=False)


@shot("f5")
def f5(ctx, t, d):
    # Gallup asked Gen Z how AI makes them feel: a phone with four feeling buttons
    bokeh(ctx, t, hexc("FFF1E0"), hexc("FFE0C2"), 42)
    phone(ctx, 960, 580, 0.9, 0.04 * math.sin(t))
    for k, (s, col) in enumerate((("ANXIOUS", PLUM), ("EXCITED", GOLD), ("HOPEFUL", MINT), ("ANGRY", CORAL))):
        g = k_(t, 0.3 + k * 0.25, 0.3)
        card(ctx, 360 if k < 2 else 1560, 380 + (k % 2) * 280, 400, 140, col, 30, a=g)
        text(ctx, s, 360 if k < 2 else 1560, 406 + (k % 2) * 280, WHITE, a=g, align="center", face="Bebas Neue", size=70, bold=False)
    title(ctx, t, "GALLUP · GEN Z", 960, 120, 80, NAVY, at=0.1)


@shot("f5", 1)
def f5b(ctx, t, d):
    # four in ten anxious: a big ring
    grad(ctx, hexc("F3ECFF"), hexc("DED2F6"))
    ring(ctx, t, 760, 540, 260, 0.42, PLUM, hexc("D2C8EA"), 0.1, 80)
    big(ctx, t, "42%", 760, 590, 170, PLUM, 0.3)
    label(ctx, "ANXIOUS", 1400, 560, 140, PLUM, face="Bebas Neue", bold=False, a=k_(t, 0.4))


@shot("f6")
def f6(ctx, t, d):
    # excitement falls to about one in five: a deflating balloon
    sun_clouds(ctx, t, hexc("CFEBFF"), hexc("FFF2DE"))
    sc = 1.0 - 0.45 * k_(t, 0.2, d * 0.8)
    ctx.save()
    ctx.translate(700, 480 + 120 * (1 - sc))
    ctx.scale(sc, sc)
    ellipse(ctx, 0, 0, 200, 240)
    fillstroke(ctx, GOLD, 9)
    text(ctx, "EXCITED", 0, 20, INK, align="center", face="Bebas Neue", size=70, bold=False)
    ctx.restore()
    line(ctx, [(700, 480 + 240 * sc + 120 * (1 - sc)), (720, 1000)], 5, INK)
    big(ctx, t, "22%", 1360, 520, 200, GOLD, 0.4)


@shot("f6", 1)
def f6c(ctx, t, d):
    # anger goes up to about three in ten: a red bar climbs, steam puffs
    grad(ctx, hexc("FFECE8"), hexc("FFD2C8"))
    bars(ctx, t, [31], 760, 900, 400, 900, [CORAL], ["ANGRY"], 0.1, 0, size=120)
    for k in range(3):
        steam(ctx, t + k * 0.3, 1400 + k * 80, 500, 1.6, CORAL)
    big(ctx, t, "UP", 1460, 760, 160, CORAL, 0.5)


@shot("f6b")
def f6b0(ctx, t, d):
    # not just the young: a crowd of all ages
    bokeh(ctx, t, hexc("E9F0FF"), hexc("D2DEF8"), 43)
    ages = [("woman", 21), ("man", 22), ("maya", 23), ("dan", 24), ("woman", 25), ("man", 26)]
    for k, (kind, sd) in enumerate(ages):
        ch = Char(kind, seed=sd, skin=Char.SKINS[sd % 5], scale=0.6,
                  hair=hexc("CFC9DA") if k % 3 == 0 else Char.LOOKS[kind]["hair"])
        fig(ch, ctx, t, 340 + k * 250, 1000, 1.0, 1 if k < 3 else -1, "idle", look=(0, -0.2), mouth="flat")
    title(ctx, t, "ALL AMERICANS", 960, 170, 120, NAVY, at=0.2)


@shot("f6b", 1)
def f6b1(ctx, t, d):
    # worry vs excitement: a third in 2021 -> half now
    grad(ctx, hexc("F6F1FF"), hexc("E2D9F5"))
    title(ctx, t, "MORE WORRIED THAN EXCITED", 960, 140, 90, PLUM, at=0.1)
    bars(ctx, t, [37, 50], 600, 900, 720, 600, [GREY, PLUM], ["2021", "NOW"], 0.3, 120, size=110)


@shot("f7")
def f7(ctx, t, d):
    # worse at real relationships: two figures reaching, a phone screen slides between them
    grad(ctx, hexc("FFEFF4"), hexc("F7D6E2"))
    fig(DAN, ctx, t, 560, 1060, 1.0, 1, "reach", look=(1, 0), mouth="sad")
    fig(MAYA, ctx, t, 1360, 1060, 1.0, -1, "reach", look=(-1, 0), mouth="sad")
    y = -400 + 900 * k_(t, 0.3, 0.9)
    ctx.save()
    ctx.translate(960, y)
    rrect(ctx, -140, -240, 280, 480, 34)
    fillstroke(ctx, INK, 8)
    rrect(ctx, -118, -210, 236, 420, 20)
    rgba(ctx, MINT)
    ctx.fill()
    ctx.restore()
    label(ctx, "UNDER 30", 960, 980, 70, PLUM, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.5))


@shot("f8")
def f8(ctx, t, d):
    # the checklist again: box two, stable job, flickers
    grad(ctx, hexc("EAF8F2"), hexc("D0EEE0"))
    checklist(ctx, t, 760, 160, ITEMS[:5], ticks=(0, 2), s=1.0, at=-5, flicker=1)
    big(ctx, t, "#2", 1500, 580, 220, TEAL, 0.2)


@shot("f9")
def f9(ctx, t, d):
    # callback: the ladder from our last video, bottom rungs missing
    grad(ctx, hexc("FFD9A8"), hexc("FFF0D6"))
    ctx.rectangle(-200, 960, W + 400, 300)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    x, y0, y1, rungs, gone = 760, 60, 960, 9, 3
    line(ctx, [(x - 120, y0), (x - 120, y1)], 24, hexc("8A5632"))
    line(ctx, [(x + 120, y0), (x + 120, y1)], 24, hexc("8A5632"))
    gap = (y1 - y0) / (rungs + 0.5)
    for k in range(rungs):
        yy = y1 - gap * (k + 0.7)
        if k < gone:
            continue
        line(ctx, [(x - 120, yy), (x + 120, yy)], 20, hexc("8A5632"))
    label(ctx, "OUR LAST VIDEO", 1380, 300, 80, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.2))
    fig(DAN_S, ctx, t, 1260, 970, 1.0, -1, "point", look=(-1, 0.3), mouth="flat")


@shot("f9", 1)
def f9c(ctx, t, d):
    # where AI hits first: a robot hand pulls out the bottom rung
    grad(ctx, hexc("E2F7EE"), hexc("C7EEDB"))
    line(ctx, [(840, 80), (840, 1000)], 24, hexc("8A5632"))
    line(ctx, [(1080, 80), (1080, 1000)], 24, hexc("8A5632"))
    for k in range(6):
        line(ctx, [(840, 220 + k * 120), (1080, 220 + k * 120)], 20, hexc("8A5632"))
    g = k_(t, 0.3, d * 0.6)
    rx = 960 + 700 * g
    line(ctx, [(rx - 120, 920), (rx + 120, 920)], 20, hexc("8A5632"))
    rrect(ctx, rx + 120, 880, 500, 80, 30)
    fillstroke(ctx, hexc("A9B7C9"), 7)
    circle(ctx, rx + 140, 920, 40)
    fillstroke(ctx, MINT, 6)
    label(ctx, "THE FIRST JOB", 480, 920, 70, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.5))


@shot("f9b")
def f9b(ctx, t, d):
    # house of cards on a wobbly bottom card
    grad(ctx, hexc("FFF4E0"), hexc("FFE4C0"))
    wob = 0.06 * math.sin(t * 3.2)
    ctx.save()
    ctx.translate(960, 900)
    ctx.rotate(wob)
    labels = ["FIRST JOB", "HOME", "MORTGAGE", "FAMILY"]
    for lvl in range(4):
        y = -lvl * 190
        ctx.save()
        ctx.translate(0, y)
        ctx.rotate(wob * lvl * 0.6)
        for side in (-1, 1):
            ctx.save()
            ctx.translate(side * 70, -80)
            ctx.rotate(side * 0.35)
            rrect(ctx, -40, -95, 80, 190, 8)
            fillstroke(ctx, WHITE, 6)
            ctx.restore()
        card(ctx, 0, -20, 380, 50, [CORAL, SKYB, GOLD, ROSE][lvl], 10)
        text(ctx, labels[lvl], 0, -4, INK, align="center", face="Bebas Neue", size=40, bold=False)
        ctx.restore()
    ctx.restore()


@shot("f9b", 1)
def f9b2(ctx, t, d):
    # it all feels shaky: the cards tilt and Maya steadies them with both hands
    grad(ctx, hexc("FDEBEB"), hexc("F7D4D4"))
    wob = 0.12 * math.sin(t * 4.0)
    for k, s in enumerate(("A HOME", "A MORTGAGE", "A FAMILY")):
        ctx.save()
        ctx.translate(1240, 820 - k * 200)
        ctx.rotate(wob * (k + 1) * 0.5)
        card(ctx, 0, 0, 440, 150, [SKYB, GOLD, ROSE][k], 18)
        text(ctx, s, 0, 26, INK, align="center", face="Bebas Neue", size=74, bold=False)
        ctx.restore()
    fig(MAYA, ctx, t, 620, 1060, 1.0, 1, "reach", look=(1, -0.3), mouth="grit", brow="up")


@shot("f10")
def f10(ctx, t, d):
    # KEY: late one night, the kitchen, laptop glow, the AI eye in the window
    grad(ctx, hexc("2B2D5A"), hexc("1E2247"))
    rrect(ctx, 1160, 150, 540, 460, 14)
    rgba(ctx, hexc("141734"))
    ctx.fill_preserve()
    outline(ctx, 10)
    ctx.stroke()
    ctx.save()
    rrect(ctx, 1160, 150, 540, 460, 14)
    ctx.clip()
    stars(ctx, t, 20, 12, 600, 0.7)
    ai_eye(ctx, t, 1430, 380, 0.45, 0.35 + 0.15 * math.sin(t * 2), look=(-1, 0.4))
    ctx.restore()
    line(ctx, [(1430, 150), (1430, 610)], 8, INK)
    glowc(ctx, 700, 520, 420, SKYB, 0.3)
    fig(DAN, ctx, t, 560, 1040, 1.0, 1, "type", look=(1, 0.5), mouth="flat", brow="sad", seat=True, glow=SKYB)
    table(ctx, 820, 760, 520)
    laptop(ctx, t, 800, 740, 0.9, facing=-1)
    clk = "1:13 AM"
    card(ctx, 380, 180, 300, 110, INK, 20)
    label(ctx, clk, 380, 206, 70, GOLD, face="Bebas Neue", bold=False, shadow=False)


@shot("f10", 1)
def f10b(ctx, t, d):
    # Dan says it out loud, close, laptop light on his face
    grad(ctx, hexc("1E2247"), hexc("2E3466"))
    glowc(ctx, 900, 500, 520, SKYB, 0.35)
    fig(DAN, ctx, t, 640, 1600, 2.0, 1, "talk", look=(1, 0), mouth="talk", talk=1.0, brow="sad", glow=SKYB)
    bubble(ctx, 1420, 380, 760, 340, WHITE, -1, a=k_(t, 0.2))
    label(ctx, "If a machine can do", 1420, 330, 56, INK, shadow=False, a=k_(t, 0.25))
    label(ctx, "my job in five years...", 1420, 400, 56, INK, shadow=False, a=k_(t, 0.5))
    label(ctx, "what can I promise a kid?", 1420, 480, 56, CORAL, shadow=False, a=k_(t, d * 0.55))


@shot("f11")
def f11(ctx, t, d):
    # Maya in the doorway in her pyjamas, arms crossed, the question underneath
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    rrect(ctx, 1080, 160, 420, 860, 6)
    rgba(ctx, hexc("FFE6A8"))
    ctx.fill()
    glowc(ctx, 1290, 600, 520, GOLD, 0.4)
    doorway(ctx, 1290, 1020, 420, 860, hexc("6E5A8A"))
    fig(MAYA, ctx, t, 1290, 1060, 1.15, -1, "chin", look=(-1, 0), mouth="flat", brow="sad")
    ctx.save()
    ctx.translate(520, 1060)
    ctx.scale(1.15, 1.15)
    chair(ctx, -40, 0, 1)
    ctx.restore()
    fig(DAN, ctx, t, 520, 1060, 1.15, 1, "sit", look=(1, -0.2), mouth="flat", seat=True, glow=SKYB)


@shot("f11", 1)
def f11b(ctx, t, d):
    # "what job will our kid even have?": a little stroller under a sky of question marks and job icons
    grad(ctx, hexc("1E2247"), hexc("3A3F78"))
    stars(ctx, t, 50, 13, 1000, 0.7)
    for k, s in enumerate(("DOCTOR?", "CODER?", "DRIVER?", "ARTIST?", "???")):
        x = 260 + k * 350
        y = 220 + 60 * math.sin(t * 1.3 + k)
        card(ctx, x, y, 290, 90, hexc("4B4F8A"), 20, a=0.9)
        text(ctx, s, x, y + 22, GOLD, align="center", face="Bebas Neue", size=56, bold=False)
    stroller(ctx, 960, 920, 1.0, t=0)
    label(ctx, "our kid", 960, 1030, 50, WHITE, shadow=False, a=k_(t, 0.3))


@shot("f12")
def f12(ctx, t, d):
    # nobody knows: a fog rolls over a road into the future
    g = k_(t, 0.0, d)
    grad(ctx, hexc("C9CDE6"), hexc("ECECF4"))
    ctx.new_path()
    ctx.move_to(700, 1100)
    ctx.line_to(920, 420)
    ctx.line_to(1000, 420)
    ctx.line_to(1220, 1100)
    ctx.close_path()
    rgba(ctx, hexc("9A9AB0"))
    ctx.fill()
    for k in range(6):
        x = (k * 380 + t * 60) % (W + 600) - 300
        ellipse(ctx, x, 460 + 30 * (k % 3), 340, 90)
        rgba(ctx, WHITE, 0.55 + 0.3 * g)
        ctx.fill()
    big(ctx, t, "NOBODY KNOWS", 960, 220, 150, NAVY, 0.3)


@shot("f12", 1)
def f12b(ctx, t, d):
    # ...and that future makes people wait: Dan and Maya sit on a bench at the edge of the fog
    grad(ctx, hexc("D7DAEE"), hexc("F2EEF6"))
    for k in range(5):
        x = (k * 460 - t * 40) % (W + 600) - 300
        ellipse(ctx, x, 520, 380, 110)
        rgba(ctx, WHITE, 0.7)
        ctx.fill()
    # seat at hip height so they sit ON the bench, not below it (owner, 13 Dec 2026)
    for lx in (660, 1260):
        line(ctx, [(lx, 900), (lx, 962)], 14, INK)
    rrect(ctx, 600, 872, 720, 32, 12)
    fillstroke(ctx, WOOD, 7)
    fig(DAN, ctx, t, 820, 960, 0.85, 1, "sit", look=(1, -0.3), mouth="flat", seat=True)
    fig(MAYA, ctx, t, 1100, 960, 0.85, 1, "sit", look=(1, -0.3), mouth="flat", seat=True)
    label(ctx, "WAIT", 960, 220, 160, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.4))


# ======================================================================== G  the part nobody tells you
@shot("g1")
def g1(ctx, t, d):
    # to be fair: a balance with two equal pans, gently levelling
    bokeh(ctx, t, hexc("F4F8EC"), hexc("E2EDD0"), 51)
    tilt = 0.15 * math.exp(-t * 1.2) * math.cos(t * 5)
    ctx.save()
    ctx.translate(960, 380)
    line(ctx, [(0, 0), (0, 520)], 18, INK)
    ctx.rotate(tilt)
    line(ctx, [(-420, 0), (420, 0)], 18, INK)
    for side in (-1, 1):
        x = side * 400
        line(ctx, [(x, 0), (x - 110, 190), (x + 110, 190), (x, 0)], 5, INK)
        ellipse(ctx, x, 200, 140, 28)
        fillstroke(ctx, MINT if side < 0 else GOLD, 6)
    ctx.restore()
    chapter(ctx, t, d, 6, "THE PART NOBODY TELLS YOU", ROSE)


@shot("g2")
def g2(ctx, t, d):
    # some simply don't want children: a woman walks happily with a dog and a backpack
    sun_clouds(ctx, t, hexc("B8E2FF"), hexc("FFF2DC"))
    ctx.rectangle(-200, 900, W + 400, 300)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    W2 = Char("woman", seed=17, skin=hexc("D9A77F"), scale=0.9, hair=hexc("2B1D2E"), hair_style="pony")
    x = walk(W2, ctx, t, d, 300, 1100, 960, "walk", look=(1, -0.1), mouth="smile")
    dx = x + 220
    ellipse(ctx, dx, 900, 70, 40)
    fillstroke(ctx, hexc("C98B5A"), 6)
    circle(ctx, dx + 70, 860 - 6 * abs(math.sin(t * 8)), 34)
    fillstroke(ctx, hexc("C98B5A"), 6)
    for lx in (-40, 40):
        line(ctx, [(dx + lx, 930), (dx + lx + 10 * math.sin(t * 10 + lx), 960)], 10, INK)
    line(ctx, [(x + 60, 700), (dx + 40, 860)], 4, INK)


@shot("g2", 1)
def g2b(ctx, t, d):
    # among those who don't plan to: the top reason is "just don't want to" (57%)
    grad(ctx, hexc("F2FBF5"), hexc("D7F0E1"))
    bars(ctx, t, [57, 44, 38, 36], 300, 900, 1320, 560, [MINT, SKYB, PLUM, GOLD],
         ["DON'T WANT", "OTHER PLANS", "THE WORLD", "CAN'T AFFORD"], 0.2, 80, size=80)
    title(ctx, t, "THE TOP REASON", 960, 130, 90, NAVY, at=0.1)


@shot("g3")
def g3(ctx, t, d):
    # a real choice: two signposts, both fine
    sun_clouds(ctx, t, hexc("CCE9FF"), hexc("FFF3E0"))
    ctx.rectangle(-200, 900, W + 400, 300)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    line(ctx, [(960, 940), (960, 360)], 16, INK)
    for k, (s, side, col) in enumerate((("KIDS", -1, ROSE), ("NO KIDS", 1, SKYB))):
        ctx.save()
        ctx.translate(960, 440 + k * 150)
        ctx.rotate(0.03 * math.sin(t * 2 + k))
        ctx.new_path()
        ctx.move_to(0, -50)
        ctx.line_to(side * 380, -50)
        ctx.line_to(side * 440, 0)
        ctx.line_to(side * 380, 50)
        ctx.line_to(0, 50)
        ctx.close_path()
        fillstroke(ctx, col, 8)
        text(ctx, s, side * 200, 22, INK, align="center", face="Bebas Neue", size=70, bold=False)
        ctx.restore()
    label(ctx, "A CHOICE. A REAL ONE.", 960, 1010, 90, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.5))


@shot("g4")
def g4(ctx, t, d):
    # births falling for almost twenty years
    bokeh(ctx, t, hexc("EEF3FF"), hexc("D6E1F7"), 52)
    pts = [(k, 69.3 - k * 0.95 + 0.6 * math.sin(k)) for k in range(18)]
    graph_line(ctx, t, pts, 240, 820, 1440, 520, BLUE, 0.1, d * 0.7)
    line(ctx, [(220, 840), (1700, 840)], 8, INK)
    label(ctx, "2007", 260, 910, 60, NAVY, face="Bebas Neue", bold=False, shadow=False)
    label(ctx, "NOW", 1660, 910, 60, NAVY, face="Bebas Neue", bold=False, shadow=False)
    title(ctx, t, "FALLING FOR ~20 YEARS", 960, 150, 100, BLUE, at=0.2)


@shot("g4", 1)
def g4b(ctx, t, d):
    # long before Gen Z could decide: a toddler Gen Z in 2007 with a rattle
    grad(ctx, hexc("FFF4E0"), hexc("FFE4C0"))
    calendar(ctx, 560, 480, 2007, 1.5, BLUE)
    growing_kid(ctx, t, 1300, 860, 2 + math.sin(t * 2) * 0.3)
    circle(ctx, 1380, 640 + 10 * math.sin(t * 7), 30)
    fillstroke(ctx, GOLD, 6)
    label(ctx, "GEN Z, AGE 2-10", 1300, 960, 70, CORAL, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.4))


@shot("g5")
def g5(ctx, t, d):
    # part of the drop is teen pregnancies
    bokeh(ctx, t, hexc("FFEFF4"), hexc("F7D8E3"), 53)
    title(ctx, t, "TEEN BIRTHS", 960, 160, 120, ROSE, at=0.1)
    for k in range(10):
        mini(ctx, 300 + k * 146, 760, 1.5, ROSE, True, 1, 1.0, t, k)


@shot("g5", 1)
def g5b(ctx, t, d):
    # down more than 70% since 2007: seven of ten figures fade
    bokeh(ctx, t, hexc("F2FAF5"), hexc("D8F0E2"), 54)
    for k in range(10):
        a = 1.0 if k >= 7 else 1.0 - 0.85 * k_(t, 0.2 + k * 0.1, 0.4)
        mini(ctx, 300 + k * 146, 760, 1.5, ROSE, True, 1, a, t, k)
    big(ctx, t, "-72%", 960, 360, 220, MINT, 0.4)


@shot("g6")
def g6(ctx, t, d):
    # good news: a thumbs-up card and confetti
    grad(ctx, hexc("FFF6D8"), hexc("FFE8A0"))
    confetti(ctx, t, 36, 7)
    big(ctx, t, "GOOD NEWS", 960, 580, 220, MINT, 0.1)


@shot("g7")
def g7(ctx, t, d):
    # South Korea had the lowest birth rate on Earth: a line hits the floor
    grad(ctx, hexc("EAF2FF"), hexc("D2E2FA"))
    pts = [(0, 1.24), (1, 1.17), (2, 1.05), (3, 0.98), (4, 0.92), (5, 0.84), (6, 0.81), (7, 0.78), (8, 0.72)]
    graph_line(ctx, t, pts, 300, 860, 1300, 520, CORAL, 0.1, d * 0.7, vmin=0.6, vmax=1.3)
    line(ctx, [(280, 880), (1640, 880)], 8, INK)
    title(ctx, t, "SOUTH KOREA", 960, 150, 120, NAVY, at=0.1)
    label(ctx, "LOWEST ON EARTH", 1360, 960, 70, CORAL, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.6))


@shot("g8")
def g8(ctx, t, d):
    # two years of more weddings: confetti over a couple
    grad(ctx, hexc("FFF1F4"), hexc("FFE0E8"))
    confetti(ctx, t, 40, 9, (ROSE, GOLD, WHITE, MINT))
    M2 = Char("man", seed=31, skin=hexc("EAC6A0"), body=INK, tie=WHITE)
    W2 = Char("woman", seed=32, skin=hexc("D9A77F"), body=WHITE, hair=hexc("2B1D2E"), hair_style="bob")
    fig(M2, ctx, t, 820, 1040, 1.0, 1, "wave", look=(1, -0.2), mouth="grin")
    fig(W2, ctx, t, 1100, 1040, 0.95, -1, "cheer", look=(-1, -0.2), mouth="grin")
    title(ctx, t, "MORE WEDDINGS", 960, 140, 100, ROSE, at=0.2)


@shot("g8", 1)
def g8c(ctx, t, d):
    # it's rising again, as of the date this video was made: the curve turns up, date stamp
    grad(ctx, hexc("EFFBF4"), hexc("D2F0DF"))
    pts = [(0, 0.98), (1, 0.92), (2, 0.84), (3, 0.81), (4, 0.78), (5, 0.72), (6, 0.75), (7, 0.80)]
    graph_line(ctx, t, pts, 300, 860, 1300, 520, MINT, 0.0, d * 0.6, vmin=0.6, vmax=1.0)
    line(ctx, [(280, 880), (1640, 880)], 8, INK)
    card(ctx, 1500, 200, 480, 110, INK, 20)
    label(ctx, "AS OF DEC 2026", 1500, 226, 64, GOLD, face="Bebas Neue", bold=False, shadow=False)


@shot("g8b")
def g8b0(ctx, t, d):
    # 0.72 in 2023
    bokeh(ctx, t, hexc("FFF0EE"), hexc("FCD9D4"), 55)
    big(ctx, t, "0.72", 960, 560, 300, CORAL, 0.1)
    label(ctx, "children per woman, 2023", 960, 700, 64, NAVY, shadow=False, a=k_(t, 0.4))


@shot("g8b", 1)
def g8b1(ctx, t, d):
    # to 0.80 last year: the number ticks up, a small arrow
    bokeh(ctx, t, hexc("EEFBF3"), hexc("D2F2DF"), 56)
    v = count(t, 0.1, d * 0.6, 0.72, 0.80)
    big(ctx, t, f"{v:.2f}", 860, 560, 300, MINT, 0.0)
    g = k_(t, 0.2, 0.6)
    line(ctx, [(1340, 720), (1340, 720 - 300 * g)], 30, INK)
    line(ctx, [(1340, 720), (1340, 720 - 300 * g)], 18, MINT)
    label(ctx, "last year", 960, 720, 64, NAVY, shadow=False, a=k_(t, 0.4))


@shot("g9")
def g9(ctx, t, d):
    # far from what a country needs, but not a one-way street: a two-way road sign
    sun_clouds(ctx, t, hexc("CDEBFF"), hexc("FFF4E2"))
    ctx.rectangle(-200, 900, W + 400, 300)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    line(ctx, [(960, 900), (960, 560)], 16, INK)
    card(ctx, 960, 420, 640, 260, WHITE, 26)
    for side in (-1, 1):
        ctx.new_path()
        ctx.move_to(960 + side * 40, 420 - side * 60)
        ctx.line_to(960 + side * 220, 420 - side * 60)
        ctx.set_line_width(26)
        rgba(ctx, MINT if side > 0 else CORAL)
        ctx.stroke()
        ctx.new_path()
        ctx.move_to(960 + side * 260, 420 - side * 60)
        ctx.line_to(960 + side * 200, 420 - side * 60 - 40)
        ctx.line_to(960 + side * 200, 420 - side * 60 + 40)
        ctx.close_path()
        rgba(ctx, MINT if side > 0 else CORAL)
        ctx.fill()
    label(ctx, "NOT A ONE-WAY STREET", 960, 1010, 90, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.5))


@shot("g10")
def g10(ctx, t, d):
    # even the UN: a report cover with a highlighter
    grad(ctx, hexc("E6F1FF"), hexc("CCE0FA"))
    card(ctx, 960, 540, 1300, 500, WHITE, 18, rot=-0.01)
    text(ctx, "The real crisis isn't that people", 960, 470, INK, align="center", face="Fredoka", size=60)
    text(ctx, "don't want children.", 960, 560, INK, align="center", face="Fredoka", size=60)
    g = k_(t, 0.4, d * 0.6)
    rrect(ctx, 650, 515, 620 * g, 60, 10)
    rgba(ctx, GOLD, 0.45)
    ctx.fill()
    title(ctx, t, "THE UNITED NATIONS", 960, 180, 90, NAVY, at=0.1)


@shot("g10", 1)
def g10b(ctx, t, d):
    # it's that so many can't: a CAN'T sign turns into CAN
    bokeh(ctx, t, hexc("FFF6E2"), hexc("FFE6B8"), 57)
    ph = k_(t, d * 0.45, 0.6)
    card(ctx, 960, 480, 760, 280, CORAL if ph < 0.5 else MINT, 30)
    s = "CAN'T" if ph < 0.5 else "CAN"
    text(ctx, s, 960, 560, WHITE, align="center", face="Bebas Neue", size=220, bold=False)
    label(ctx, "have the families they want", 960, 840, 70, NAVY, shadow=False, a=k_(t, 0.3))


# ======================================================================== H  not yet
@shot("h1")
def h1(ctx, t, d):
    # KEY: back at Sunday lunch, the table again, mum waiting
    with cam(ctx, t, d, 1.04, 1.0, (960, 540), (960, 540)):
        dining(ctx, t, wall=hexc("FFE9C9"))
        fig(MUM, ctx, t, 960, 1060, 0.95, 1, "sit", look=(1, 0), mouth="flat", brow="up", seat=True)
        fig(DAN, ctx, t, 420, 1060, 0.95, 1, "sit", look=(1, 0), mouth="flat", seat=True)
        fig(MAYA, ctx, t, 1500, 1060, 0.95, -1, "sit", look=(-1, 0), mouth="flat", seat=True)
        lunch_table(ctx, t, 960, 780, 1500, plates=(420, 960, 1500), dish_x=690)
    chapter(ctx, t, d, 7, "SUNDAY, AGAIN", GOLD)


@shot("h2")
def h2(ctx, t, d):
    # "Not yet, Mum." Maya, close, calm
    grad(ctx, hexc("FFF1D6"), hexc("FFDFB8"))
    glowc(ctx, 900, 480, 520, GOLD, 0.3)
    fig(MAYA, ctx, t, 740, 1600, 2.0, 1, "talk", look=(1, 0), mouth="talk", talk=1.0)
    bubble(ctx, 1450, 380, 560, 220, WHITE, -1, a=k_(t, 0.1))
    label(ctx, "Not yet, Mum.", 1450, 404, 80, INK, shadow=False, a=k_(t, 0.15))


@shot("h3")
def h3(ctx, t, d):
    # her mum hears NO
    grad(ctx, hexc("FFE9E4"), hexc("FBD2C8"))
    fig(MUM, ctx, t, 640, 1500, 1.8, 1, "idle", look=(1, 0), mouth="sad", brow="sad")
    big(ctx, t, "NO", 1380, 520, 300, CORAL, 0.2)
    label(ctx, "what she heard", 1380, 660, 60, NAVY, shadow=False, a=k_(t, 0.5))


@shot("h4")
def h4(ctx, t, d):
    # she said NOT YET: the NO card gets two words slid in front
    bokeh(ctx, t, hexc("FFF4DE"), hexc("FFE3B8"), 61)
    g = k_(t, 0.2, 0.6)
    card(ctx, 960, 520, 1100, 300, MINT, 30)
    text(ctx, "NOT YET", 960, 600, WHITE, align="center", face="Bebas Neue", size=230, bold=False, a=g)
    text(ctx, "NO", 960, 600, WHITE, align="center", face="Bebas Neue", size=230, bold=False, a=1 - g)
    label(ctx, "what she said", 960, 820, 64, NAVY, shadow=False, a=k_(t, 0.6))


@shot("h4", 1)
def h4b(ctx, t, d):
    # not yet = when the boxes are ticked: the checklist with ticks arriving
    grad(ctx, hexc("EFFAF4"), hexc("D5F1E2"))
    checklist(ctx, t, 700, 140, ITEMS, ticks=(0, 1, 2), s=0.9, at=0.3)
    fig(MAYA_S, ctx, t, 1480, 1060, 1.0, -1, "point", look=(-1, -0.2), mouth="smile")


@shot("h5")
def h5(ctx, t, d):
    # a home: a little house with the lights on
    sun_clouds(ctx, t, hexc("C2E4FF"), hexc("FFF0D8"))
    ctx.rectangle(-200, 900, W + 400, 300)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    ctx.new_path()
    ctx.move_to(660, 520)
    ctx.line_to(960, 280)
    ctx.line_to(1260, 520)
    ctx.close_path()
    fillstroke(ctx, BRICK, 9)
    rrect(ctx, 720, 520, 480, 380, 6)
    fillstroke(ctx, WALL, 9)
    rrect(ctx, 900, 700, 120, 200, 8)
    fillstroke(ctx, WOOD, 7)
    rrect(ctx, 760, 580, 110, 100, 6)
    fillstroke(ctx, hexc("FFE6A8"), 6)
    rrect(ctx, 1050, 580, 110, 100, 6)
    fillstroke(ctx, hexc("FFE6A8"), 6)
    label(ctx, "A HOME", 480, 300, 110, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.2))


@shot("h5", 1)
def h5b(ctx, t, d):
    # a job that won't vanish, a future that will still be there: two cards stay solid
    bokeh(ctx, t, hexc("F0F5FF"), hexc("D8E2F8"), 62)
    for k, (s, col) in enumerate((("A JOB THAT WON'T VANISH", TEAL), ("A FUTURE THAT STAYS", GOLD))):
        g = k_(t, 0.2 + k * 0.9, 0.4)
        card(ctx, 960, 380 + k * 300, 1200, 200, col, 30, a=g, rot=0.02 - 0.04 * k)
        text(ctx, s, 960, 412 + k * 300, INK, a=g, align="center", face="Bebas Neue", size=100, bold=False)


@shot("h6")
def h6(ctx, t, d):
    # next time someone calls Gen Z selfish: the SELFISH headline again
    bokeh(ctx, t, hexc("FFE0E8"), hexc("FFC8D6"), 63)
    headline(ctx, t, "GEN Z IS SELFISH", 960, 460, 0.03, 0.2, d, 1100)
    fig(DAN_S, ctx, t, 300, 1060, 1.0, 1, "idle", look=(1, -0.3), mouth="flat", brow="up")


@shot("h6", 1)
def h6b(ctx, t, d):
    # show them the checklist: Maya holds it up, in front of the headline
    grad(ctx, hexc("FFF3E0"), hexc("FFE0C0"))
    fig(MAYA, ctx, t, 520, 1080, 1.0, 1, "arms_up" if t > 0.4 else "idle", look=(1, -0.3), mouth="smile")
    checklist(ctx, t, 1260, 160, ITEMS, ticks=(0, 1, 2), empties=(), s=0.9, at=-5)


@shot("h7")
def h7(ctx, t, d):
    # not refusing families: a family photo frame waiting with empty spaces outlined
    grad(ctx, hexc("FFF6E8"), hexc("F8E4C4"))
    card(ctx, 960, 540, 1100, 680, hexc("C9965F"), 18)
    rrect(ctx, 450, 240, 1020, 600, 10)
    rgba(ctx, hexc("FFF8E8"))
    ctx.fill()
    mini(ctx, 760, 780, 2.2, TEAL, True, 1, 1.0, t, 1)
    mini(ctx, 1160, 780, 2.2, hexc("F4A52D"), True, 1, 1.0, t, 2)
    ctx.set_dash([16, 12])
    rrect(ctx, 920, 560, 80, 220, 30)
    outline(ctx, 6, 0.6)
    ctx.stroke()
    ctx.set_dash([])


@shot("h7", 1)
def h7c_(ctx, t, d):
    # waiting for a world that makes room: a door in a wall slowly opening onto a sunny world
    floor_room(ctx, hexc("E9E2F5"), hexc("BFB2D8"), 940)
    k = k_(t, 0.2, d * 0.8)
    rrect(ctx, 760, 340, 400, 600, 8)
    rgba(ctx, hexc("BFE6FF"))
    ctx.fill()
    ctx.save()
    rrect(ctx, 760, 340, 400, 600, 8)
    ctx.clip()
    glowc(ctx, 1040, 460, 200, GOLD, 0.8)
    ctx.rectangle(760, 800, 400, 140)
    rgba(ctx, hexc("A8D08D"))
    ctx.fill()
    ctx.restore()
    rrect(ctx, 760, 340, 400 * (1 - 0.8 * k), 600, 8)
    fillstroke(ctx, WOOD, 9)
    glowc(ctx, 960, 900, 600, GOLD, 0.3 * k)
    label(ctx, "MAKE ROOM", 960, 200, 110, NAVY, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.4))


@shot("h7b")
def h7b(ctx, t, d):
    # KEY: that evening, Maya at the door of the little room, dark inside
    grad(ctx, hexc("3A4170"), hexc("2B3158"))
    rrect(ctx, 720, 260, 480, 700, 6)
    rgba(ctx, hexc("1E2247"))
    ctx.fill()
    cot(ctx, 960, 960, 0.6)
    doorway(ctx, 960, 960, 480, 700, hexc("8A7FA8"))
    walk(MAYA, ctx, t, d, 1700, 1300, 1040, "walk", look=(-1, 0), mouth="flat", brow="sad")


@shot("h7b", 1)
def h7b2(ctx, t, d):
    # she switches on the light: warm light floods the room
    on = k_(t, d * 0.3, 0.4)
    nursery(ctx, t, light=on, night=on < 0.5)
    rrect(ctx, 1380, 520, 60, 100, 10)
    fillstroke(ctx, WHITE, 6)
    circle(ctx, 1410, 570 - 18 * (1 if on > 0.5 else -1), 14)
    fillstroke(ctx, GOLD if on > 0.5 else GREY, 4)
    fig(MAYA, ctx, t, 1560, 1080, 1.0, -1, "reach", look=(-1, -0.2), mouth="smile" if on > 0.5 else "flat")


@shot("h7c")
def h7c(ctx, t, d):
    # still empty, but the door stays open: wide, both in the doorway, light spilling into the hall
    grad(ctx, hexc("9DB4E8"), hexc("B9C9F0"))
    ctx.rectangle(-200, 900, W + 400, 400)
    rgba(ctx, hexc("D9B98F"))
    ctx.fill()
    rrect(ctx, 640, 120, 640, 780, 10)
    fillstroke(ctx, hexc("FFF1D6"), 10)
    glowc(ctx, 960, 420, 700, hexc("FFE8A3"), 0.6)
    cot(ctx, 960, 860, 0.85)
    mobile(ctx, t, 960, 320, 0.9)
    ctx.new_path()
    ctx.move_to(640, 900)
    ctx.line_to(1280, 900)
    ctx.line_to(1500, 1100)
    ctx.line_to(420, 1100)
    ctx.close_path()
    rgba(ctx, hexc("FFE8A3"), 0.35)
    ctx.fill()
    fig(MAYA, ctx, t, 1460, 1080, 1.1, -1, "idle", look=(-1, -0.1), mouth="smile")
    fig(DAN, ctx, t, 460, 1080, 1.1, 1, "idle", look=(1, -0.1), mouth="smile")


@shot("h8")
def h8(ctx, t, d):
    # tell us in the comments: the checklist with one empty box, a cursor blinks
    grad(ctx, hexc("EFF5FF"), hexc("D6E2F8"))
    checklist(ctx, t, 640, 160, ITEMS, ticks=(0, 1, 2, 3, 4), s=0.9, at=-5, flicker=6)
    card(ctx, 1380, 560, 640, 200, WHITE, 26)
    text(ctx, "My box: " + ("|" if (t % 1) < 0.5 else ""), 1100, 580, INK, face="Fredoka", size=56)


@shot("h8", 1)
def h8b(ctx, t, d):
    # comment bubbles pop up with boxes people are waiting to tick
    bokeh(ctx, t, hexc("FFF5E6"), hexc("FFE4C4"), 64)
    for k, s in enumerate(("A home", "A stable job", "A partner", "Childcare", "A future")):
        g = k_(t, 0.2 + k * 0.4, 0.3)
        x = 400 + (k % 3) * 560
        y = 300 + (k // 3) * 320 + 14 * math.sin(t * 2 + k)
        bubble(ctx, x, y, 440, 150, WHITE, -1 if k % 2 else 1, a=g)
        text(ctx, s, x, y + 18, INK, a=g, align="center", face="Fredoka", size=52)
    label(ctx, "TELL US IN THE COMMENTS", 960, 1000, 80, CORAL, face="Bebas Neue", bold=False, a=k_(t, 0.3))


@shot("end")
def end(ctx, t, d):
    # end screen (YouTube end-screen elements sit on top): the little room's light, the name, the line
    grad(ctx, hexc("FFF1D6"), hexc("F7DDB0"))
    glowc(ctx, 960, 400, 700, hexc("FFE8A3"), 0.5)
    mobile(ctx, t, 960, 160, 0.6, a=0.6)
    g = k_(t, 0.3, 0.8)
    label(ctx, "WHYFORIA", 960, 480, 220, NAVY, face="Bebas Neue", bold=False, a=g)
    label(ctx, "data, not blame", 960, 570, 54, CORAL, a=k_(t, 0.9))


@shot("f7", 1)
def f7b(ctx, t, d):
    # worse at forming real relationships: two hearts on two phones, a crack runs between them
    bokeh(ctx, t, hexc("F3EEFF"), hexc("DDD2F5"), 44)
    for k, x in enumerate((640, 1280)):
        ctx.save()
        ctx.translate(x, 540)
        ctx.rotate((-0.08 if k == 0 else 0.08) + 0.02 * math.sin(t * 2))
        rrect(ctx, -150, -260, 300, 520, 36)
        fillstroke(ctx, INK, 8)
        rrect(ctx, -126, -228, 252, 456, 20)
        rgba(ctx, hexc("FFE4EC"))
        ctx.fill()
        heart(ctx, 0, -20, 1.4, CORAL, broken=k_(t, 0.6, 0.3) > 0.5)
        ctx.restore()
    label(ctx, "REAL RELATIONSHIPS", 960, 960, 90, PLUM, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.3))
