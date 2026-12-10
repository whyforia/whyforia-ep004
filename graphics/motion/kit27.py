"""kit27 — the drawing kit for Whyforia ep. 001 (AI 2027). New look, made for this episode only.

Look: flat 2D, thick rounded outlines, a cold palette that darkens as the story moves from 2025 to 2030
(temp 0 = early, bright, almost friendly; temp 1 = late, cold, near-monochrome) with ONE accent: the AI's
electric green, plus alarm red for danger.

Characters (all procedural, always moving):
  Person  tall slim figure, small round head with eyes + brows only (no mouth), geometric clothes.
          Base motion always on: breathing, irregular blinks, gaze drift, sway. Actions on top.
          Walking/running faces the direction of travel BY CONSTRUCTION (walk() computes facing from velocity).
  agent() the AIs: level 0..5 grow from a clumsy box with one eye to a huge monolith that never blinks.
"""
import math
import random

from engine import W, H, rgba, text, rrect, clamp, ease_in_out, ease_out

TAU = 2 * math.pi


# ---------------------------------------------------------------- colour
def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, k):
    k = clamp(k)
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


INK = hexc("1A1F2E")
WHITE = hexc("F4F6FA")
AI = hexc("3DFFB0")        # the AI accent (electric mint)
AI_DIM = hexc("1E8F6A")
ALARM = hexc("FF3D57")
GOLD = hexc("FFC94A")
CN = hexc("E8505B")        # DeepCent accent
US = hexc("4F8CFF")        # OpenBrain accent

# palette endpoints: early (temp 0) -> late (temp 1)
_EARLY = dict(sky=hexc("9FD3F2"), sky2=hexc("E9F4FB"), ground=hexc("7FB685"), wall=hexc("F2E6D0"),
              floor=hexc("D9C7A7"), deep=hexc("33476B"), mid=hexc("6E86B3"), soft=hexc("C9D6EA"))
_LATE = dict(sky=hexc("1F2A44"), sky2=hexc("2E3B5A"), ground=hexc("243049"), wall=hexc("2A3550"),
             floor=hexc("1E2740"), deep=hexc("141B2D"), mid=hexc("3A4A6E"), soft=hexc("5C6C8F"))


def pal(temp):
    return {k: mix(_EARLY[k], _LATE[k], temp) for k in _EARLY}


# ---------------------------------------------------------------- basics
def outline(ctx, lw=6, a=1.0, col=INK):
    ctx.set_line_width(lw)
    ctx.set_line_cap(1)   # round
    ctx.set_line_join(1)
    rgba(ctx, col, a)


def fillstroke(ctx, fill, lw=6, a=1.0, col=INK):
    rgba(ctx, fill, a)
    ctx.fill_preserve()
    outline(ctx, lw, a, col)
    ctx.stroke()


def circle(ctx, x, y, r):
    ctx.new_path()
    ctx.arc(x, y, max(0.1, r), 0, TAU)


def ellipse(ctx, x, y, rx, ry):
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(0.1, rx), max(0.1, ry))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def line(ctx, pts, lw=6, col=INK, a=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    outline(ctx, lw, a, col)
    ctx.stroke()


def glow(ctx, x, y, r, col=AI, a=0.5):
    import cairo
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g)
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def noise1(t, seed=0):
    """Smooth pseudo-noise in [-1, 1]."""
    return (math.sin(t * 1.3 + seed * 7.1) * 0.6 + math.sin(t * 2.9 + seed * 3.7) * 0.3
            + math.sin(t * 5.3 + seed * 1.9) * 0.1)


def blink(t, seed):
    """0 = open, 1 = closed. Irregular blinks every 2-5 s, 0.14 s long."""
    rnd = random.Random(seed)
    tt, k = rnd.uniform(0.3, 1.5), 0
    while tt < t + 0.2 and k < 400:
        if tt <= t < tt + 0.14:
            return math.sin(math.pi * (t - tt) / 0.14)
        tt += rnd.uniform(2.0, 5.0)
        k += 1
    return 0.0


def pop(t, at=0.0, dur=0.35):
    """Overshoot scale-in, never 0 (min 0.02)."""
    x = clamp((t - at) / dur)
    if x >= 1:
        return 1.0
    s = 1.70158 * 1.4
    y = 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
    return max(0.02, y)


# ---------------------------------------------------------------- camera
class cam:
    """with cam(ctx, t, d, z0, z1, (x0,y0), (x1,y1)): slow push/pan so no frame is ever static."""
    def __init__(self, ctx, t, d, z0=1.0, z1=1.06, c0=(W / 2, H / 2), c1=None, shake=0.0):
        self.ctx, self.t, self.d = ctx, t, d
        k = ease_in_out(clamp(t / max(d, 0.01)))
        self.z = z0 + (z1 - z0) * k
        c1 = c1 or c0
        self.cx = c0[0] + (c1[0] - c0[0]) * k + shake * noise1(t * 9, 1) * 6
        self.cy = c0[1] + (c1[1] - c0[1]) * k + shake * noise1(t * 9, 2) * 6

    def __enter__(self):
        self.ctx.save()
        self.ctx.translate(W / 2, H / 2)
        self.ctx.scale(self.z, self.z)
        self.ctx.translate(-self.cx, -self.cy)
        return self

    def __exit__(self, *a):
        self.ctx.restore()


# ---------------------------------------------------------------- backgrounds (always moving)
def sky(ctx, t, temp, stars=0.0):
    import cairo
    p = pal(temp)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *p["sky"])
    g.add_color_stop_rgb(1, *p["sky2"])
    ctx.set_source(g)
    ctx.rectangle(-W, -H, 3 * W, 3 * H)
    ctx.fill()
    if stars > 0:
        rnd = random.Random(4)
        for k in range(90):
            x, y = rnd.uniform(-200, W + 200), rnd.uniform(-100, H * 0.6)
            a = stars * (0.35 + 0.35 * math.sin(t * rnd.uniform(1, 3) + k))
            circle(ctx, x, y, rnd.uniform(1.2, 2.8))
            rgba(ctx, WHITE, a)
            ctx.fill()


def clouds(ctx, t, temp, y=200, n=4, speed=14, seed=1):
    rnd = random.Random(seed)
    col = mix(WHITE, pal(temp)["soft"], temp)
    for k in range(n):
        x0 = rnd.uniform(-300, W)
        x = (x0 + t * speed * rnd.uniform(0.6, 1.4)) % (W + 600) - 300
        yy = y + rnd.uniform(-80, 80)
        s = rnd.uniform(0.7, 1.3)
        ctx.new_path()
        for dx, dy, r in ((0, 0, 50), (55, -20, 60), (115, 0, 48), (60, 18, 52)):
            ctx.new_sub_path()
            ctx.arc(x + dx * s, yy + dy * s, r * s, 0, TAU)
        rgba(ctx, col, 0.85 - 0.4 * temp)
        ctx.fill()


def ground(ctx, temp, y=860):
    p = pal(temp)
    ctx.rectangle(-W, y, 3 * W, H * 2)
    rgba(ctx, p["ground"])
    ctx.fill()
    line(ctx, [(-W, y), (2 * W, y)], 6, INK, 0.9)


def room(ctx, t, temp, floor_y=820, window=True):
    p = pal(temp)
    ctx.rectangle(-W, -H, 3 * W, 3 * H)
    rgba(ctx, p["wall"])
    ctx.fill()
    ctx.rectangle(-W, floor_y, 3 * W, H * 2)
    rgba(ctx, p["floor"])
    ctx.fill()
    line(ctx, [(-W, floor_y), (2 * W, floor_y)], 6)
    for k in range(-2, 12):   # wall panels
        line(ctx, [(k * 240, 0), (k * 240, floor_y - 40)], 3, INK, 0.08)
    ctx.rectangle(-W, floor_y - 34, 3 * W, 34)
    rgba(ctx, mix(p["wall"], INK, 0.18))
    ctx.fill()
    for k in range(-1, 14):   # floor boards in perspective
        line(ctx, [(k * 180, floor_y), (k * 180 - 260, H + 60)], 3, INK, 0.1)
    lx = 560
    glow(ctx, lx, 120, 420, GOLD, 0.10 + 0.03 * math.sin(t * 1.3))
    line(ctx, [(lx, -40), (lx, 60)], 4, INK, 0.8)
    ctx.new_path()
    ctx.move_to(lx - 70, 110)
    ctx.line_to(lx - 30, 60)
    ctx.line_to(lx + 30, 60)
    ctx.line_to(lx + 70, 110)
    ctx.close_path()
    rgba(ctx, mix(p["mid"], INK, 0.3))
    ctx.fill()
    cx, cy = 1790, 110
    circle(ctx, cx, cy, 46)
    rgba(ctx, WHITE, 0.9)
    ctx.fill_preserve()
    outline(ctx, 5, 0.9)
    ctx.stroke()
    a = t * TAU / 4 - math.pi / 2
    line(ctx, [(cx, cy), (cx + 34 * math.cos(a), cy + 34 * math.sin(a))], 3, ALARM)
    line(ctx, [(cx, cy), (cx + 22 * math.cos(a / 12 + 1), cy + 22 * math.sin(a / 12 + 1))], 5, INK)
    if window:
        x, y, w, h = 1340, 160, 380, 300
        rrect(ctx, x, y, w, h, 14)
        rgba(ctx, p["sky"])
        ctx.fill_preserve()
        outline(ctx, 7)
        ctx.stroke()
        # moving clouds clipped to the window
        ctx.save()
        rrect(ctx, x, y, w, h, 14)
        ctx.clip()
        for k in range(3):
            cx = x + ((t * 20 + k * 160) % (w + 200)) - 100
            ellipse(ctx, cx, y + 80 + k * 60, 60, 22)
            rgba(ctx, WHITE, 0.6 * (1 - temp * 0.7))
            ctx.fill()
        ctx.restore()
        line(ctx, [(x + w / 2, y), (x + w / 2, y + h)], 6)


def datacenter_bg(ctx, t, temp, rows=5, seed=2, horizon=430):
    """Endless rows of server racks in perspective, LEDs blinking: the 'forest' of compute."""
    p = pal(temp)
    ctx.rectangle(-W, -H, 3 * W, 3 * H)
    rgba(ctx, p["deep"])
    ctx.fill()
    rnd = random.Random(seed)
    for r in range(rows, 0, -1):
        s = 0.35 + 0.65 * (rows - r + 1) / rows
        y = horizon + (r - 1) * 0 + (rows - r) * 95
        rack_h = 260 * s
        rack_w = 110 * s
        gap = 22 * s
        x = -rack_w + ((t * 6 * s) % (rack_w + gap))
        while x < W + rack_w:
            rrect(ctx, x, y - rack_h, rack_w, rack_h, 6 * s)
            rgba(ctx, mix(p["mid"], p["deep"], 0.3 + 0.1 * r))
            ctx.fill_preserve()
            outline(ctx, 4 * s, 0.9)
            ctx.stroke()
            for k in range(6):
                led_on = (math.sin(t * rnd.uniform(2, 7) + rnd.uniform(0, 6)) > 0.2)
                circle(ctx, x + rack_w * 0.25, y - rack_h + (k + 1) * rack_h / 7, 4 * s)
                rgba(ctx, AI if led_on else AI_DIM, 0.95 if led_on else 0.5)
                ctx.fill()
                rrect(ctx, x + rack_w * 0.4, y - rack_h + (k + 1) * rack_h / 7 - 3 * s, rack_w * 0.45, 6 * s, 2)
                rgba(ctx, INK, 0.35)
                ctx.fill()
            x += rack_w + gap


def vignette(ctx, strength=0.45):
    """Cinematic edge darkening, drawn in screen space over every shot."""
    import cairo
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.03, 0.04, 0.08, strength)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()


def void(ctx, t, temp=1.0, col=None, particles=True):
    """Dark field with drifting dust/particles (used for the AI's inner world and title-type shots)."""
    p = pal(temp)
    ctx.rectangle(-W, -H, 3 * W, 3 * H)
    rgba(ctx, col or p["deep"])
    ctx.fill()
    if particles:
        rnd = random.Random(7)
        for k in range(70):
            x = (rnd.uniform(0, W) + t * rnd.uniform(-12, 12)) % W
            y = (rnd.uniform(0, H) - t * rnd.uniform(4, 18)) % H
            circle(ctx, x, y, rnd.uniform(1, 3))
            rgba(ctx, AI, 0.15 + 0.15 * math.sin(t * 2 + k))
            ctx.fill()


def city(ctx, t, temp, y=860, seed=3, lit=0.5):
    rnd = random.Random(seed)
    p = pal(temp)
    x = -100
    while x < W + 100:
        w = rnd.uniform(90, 180)
        h = rnd.uniform(180, 520)
        rrect(ctx, x, y - h, w, h + 10, 6)
        rgba(ctx, mix(p["mid"], p["deep"], rnd.uniform(0.1, 0.5)))
        ctx.fill_preserve()
        outline(ctx, 5)
        ctx.stroke()
        for wy in range(int(y - h + 24), int(y - 20), 38):
            for wx in range(int(x + 16), int(x + w - 20), 30):
                on = math.sin(wx * 0.7 + wy * 1.3 + t * 0.4) > 1 - lit * 2
                ctx.rectangle(wx, wy, 14, 20)
                rgba(ctx, GOLD if on else p["deep"], 0.85 if on else 0.6)
                ctx.fill()
        x += w + rnd.uniform(4, 20)


# ---------------------------------------------------------------- the people
class Person:
    """Tall slim figure. kind sets the look; colours are flat; the face has eyes + brows only."""
    LOOKS = {
        "ceo": dict(body=hexc("2B3A67"), shirt=hexc("F4F6FA"), tie=US, hair=hexc("2A2A33"), h=1.05, hair_style="side"),
        "researcher": dict(body=hexc("5E7CE2"), shirt=hexc("F4F6FA"), hair=hexc("6B3E26"), h=0.97, hair_style="bun", glasses=True),
        "whistle": dict(body=hexc("8C5BD6"), shirt=hexc("F4F6FA"), hair=hexc("1F1A17"), h=0.95, hair_style="bob", glasses=True),
        "politician": dict(body=hexc("3C4B5E"), shirt=hexc("F4F6FA"), tie=ALARM, hair=hexc("C9CDD6"), h=1.0, hair_style="side", pin=True),
        "general": dict(body=hexc("51623F"), shirt=hexc("51623F"), hair=hexc("2A2A33"), h=1.02, hair_style="cap"),
        "everyday": dict(body=hexc("F2994A"), shirt=hexc("F2994A"), hair=hexc("3A2A1F"), h=0.92, hair_style="short", hood=True),
        "coder": dict(body=hexc("2FA37B"), shirt=hexc("2FA37B"), hair=hexc("D9A441"), h=0.9, hair_style="short", hood=True),
        "spy": dict(body=hexc("2E2E38"), shirt=hexc("2E2E38"), hair=hexc("2E2E38"), h=1.0, hair_style="hat"),
        "author": dict(body=hexc("4A5568"), shirt=hexc("E2E8F0"), hair=hexc("2D3748"), h=0.98, hair_style="short"),
        "protester": dict(body=hexc("E0B341"), shirt=hexc("E0B341"), hair=hexc("4A2E1F"), h=0.93, hair_style="short"),
        "deepcent": dict(body=hexc("8E2B33"), shirt=hexc("F4F6FA"), hair=hexc("1A1A1A"), h=0.98, hair_style="short"),
    }
    SKINS = [hexc("F1C9A5"), hexc("D9A77F"), hexc("B07A55"), hexc("8A5A3C"), hexc("EAC6A0")]

    def __init__(self, kind="everyday", seed=0, skin=None, scale=1.0):
        self.kind, self.seed = kind, seed
        self.L = dict(self.LOOKS[kind])
        self.skin = skin if skin is not None else self.SKINS[seed % len(self.SKINS)]
        self.scale = scale

    def draw(self, ctx, t, x, y, facing=1, action="idle", look=None, alpha=1.0, phase=0.0, fear=0.0, k=1.0):
        """x, y = feet position. facing = +1 right / -1 left. action: idle, walk, run, type, point, arms_up,
        head_hands, shrug, talk, sit, cheer, hold, think, cower, vote."""
        L = self.L
        s = self.scale * L["h"] * 1.45   # base size: figures fill ~60% of the frame height
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(s * facing, s)
        sd = self.seed
        breathe = 1 + 0.015 * math.sin(t * 2.4 + sd)
        sway = 2.5 * noise1(t * 0.6, sd)
        bob = 0
        legA = legB = 0.0
        if action in ("walk", "run"):
            f = 2.2 if action == "walk" else 3.6
            ph = t * f * TAU + phase
            amp = 0.45 if action == "walk" else 0.75
            legA, legB = amp * math.sin(ph), -amp * math.sin(ph)
            bob = -abs(math.sin(ph)) * (8 if action == "walk" else 16)
        # arm angles (radians from straight down, + = forward)
        aF, aB = 0.12 * math.sin(t * 2.4 + sd), -0.1 * math.sin(t * 2.4 + sd)
        elbowF = elbowB = 0.15
        if action in ("walk", "run"):
            aF, aB = -legA * 0.9, -legB * 0.9
        elif action == "type":
            aF, aB, elbowF, elbowB = 1.15 + 0.08 * math.sin(t * 18), 1.05 + 0.08 * math.sin(t * 17 + 1), 0.9, 0.9
        elif action == "point":
            aF, elbowF = 1.75 + 0.05 * math.sin(t * 3), 0.05
        elif action == "arms_up" or action == "cheer":
            w = 0.18 * math.sin(t * (6 if action == "cheer" else 2))
            aF, aB, elbowF, elbowB = 2.45 + w, -2.45 - w, 0.25, -0.25   # a V over the head, not hands on head
        elif action == "head_hands":
            aF, aB, elbowF, elbowB = 2.5, 2.4, 2.2, 2.2
        elif action == "shrug":
            k2 = 0.5 + 0.5 * math.sin(t * 3)
            aF, aB, elbowF, elbowB = 0.5 + 0.3 * k2, 0.4 + 0.3 * k2, -1.4, -1.4
        elif action == "talk":
            aF, elbowF = 0.9 + 0.35 * math.sin(t * 4.5), 0.8 + 0.3 * math.sin(t * 3.1)
        elif action == "hold":
            aF, aB, elbowF, elbowB = 1.1, 1.0, 0.7, 0.7
        elif action == "think":
            aF, elbowF = 1.2, 2.6
        elif action == "cower":
            aF, aB, elbowF, elbowB = 2.2, 2.1, 2.4, 2.4
        elif action == "vote":
            up = ease_out(clamp((t - 0.4) / 0.4))
            aF, elbowF = 0.2 + 2.7 * up, 0.15
        ctx.translate(sway * 0.3, bob)
        cower = 1 - 0.12 * fear
        body_h = 210 * breathe * cower
        # legs
        hip = (0, -150)
        for leg, shade in ((legB, 0.75), (legA, 1.0)):
            kx = math.sin(leg) * 75
            ky = math.cos(leg) * 75
            knee = (hip[0] + kx, hip[1] + ky)
            foot = (knee[0] + math.sin(leg * 0.5 - (0.3 if leg < 0 else 0)) * 75, knee[1] + 75)
            line(ctx, [hip, knee, foot], 21, INK, alpha)
            line(ctx, [hip, knee, foot], 13, mix(L["body"], INK, 0.35 * (1 - shade)), alpha)
            ellipse(ctx, foot[0] + 12, foot[1] - 2, 20, 9)
            rgba(ctx, INK, alpha)
            ctx.fill()
        # back arm
        self._arm(ctx, (-4, -150 - body_h + 30), aB, elbowB, mix(L["body"], INK, 0.25), alpha)
        # torso: long rounded trapezoid
        top = -150 - body_h
        ctx.new_path()
        ctx.move_to(-34, top + 18)
        ctx.curve_to(-38, top, 38, top, 34, top + 18)
        ctx.line_to(42, -146)
        ctx.curve_to(40, -132, -40, -132, -42, -146)
        ctx.close_path()
        fillstroke(ctx, L["body"], 7, alpha)
        # collar / shirt / tie
        if L.get("shirt") and L["shirt"] != L["body"]:
            ctx.new_path()
            ctx.move_to(-14, top + 6)
            ctx.line_to(0, top + 40)
            ctx.line_to(14, top + 6)
            ctx.close_path()
            fillstroke(ctx, L["shirt"], 4, alpha)
        if L.get("tie"):
            ctx.new_path()
            ctx.move_to(-6, top + 22)
            ctx.line_to(6, top + 22)
            ctx.line_to(9, top + 100)
            ctx.line_to(0, top + 114)
            ctx.line_to(-9, top + 100)
            ctx.close_path()
            fillstroke(ctx, L["tie"], 4, alpha)
        if L.get("pin"):
            circle(ctx, 22, top + 40, 7)
            fillstroke(ctx, GOLD, 3, alpha)
        if L.get("hood"):
            line(ctx, [(-10, top + 26), (-8, top + 70)], 4, INK, alpha * 0.8)
            line(ctx, [(10, top + 26), (8, top + 70)], 4, INK, alpha * 0.8)
        # neck + head
        hx, hy = 2, top - 52
        hy += 2 * math.sin(t * 2.4 + sd)
        line(ctx, [(0, top + 4), (1, top - 14)], 14, INK, alpha)
        line(ctx, [(0, top + 4), (1, top - 14)], 7, self.skin, alpha)
        circle(ctx, hx, hy, 46)
        fillstroke(ctx, self.skin, 7, alpha)
        self._hair(ctx, hx, hy, L, alpha)
        # eyes: gaze drift + blink; fear widens and raises brows
        gx = (look[0] if look else 0) * 5 + 3 * noise1(t * 0.7, sd + 3)
        gy = (look[1] if look else 0) * 4 + 2 * noise1(t * 0.5, sd + 9)
        b = blink(t, sd * 13 + 5)
        for ex in (-14, 18):
            ry = max(1.2, 9 * (1 - b) * (1 + 0.35 * fear))
            ellipse(ctx, hx + ex + 6, hy - 2, 7.5 * (1 + 0.2 * fear), ry)
            rgba(ctx, WHITE, alpha)
            ctx.fill_preserve()
            outline(ctx, 3, alpha)
            ctx.stroke()
            if b < 0.7:
                circle(ctx, hx + ex + 6 + gx * 0.6 + 2, hy - 1 + gy * 0.6, 4.2)
                rgba(ctx, INK, alpha)
                ctx.fill()
        # brows
        lift = 6 * fear + 2 * math.sin(t * 1.7 + sd)
        for ex, tilt in ((-14, 1), (18, -1)):
            line(ctx, [(hx + ex - 2, hy - 18 - lift + tilt * 2 * fear), (hx + ex + 14, hy - 20 - lift - tilt * 2 * fear)], 5, INK, alpha)
        if L.get("glasses"):
            for ex in (-14, 18):
                circle(ctx, hx + ex + 6, hy - 2, 13)
                outline(ctx, 3.5, alpha)
                ctx.stroke()
        # front arm last
        self._arm(ctx, (8, top + 30), aF, elbowF, L["body"], alpha)
        ctx.restore()

    def _arm(self, ctx, sh, a, el, col, alpha):
        ln = 68
        e = (sh[0] + math.sin(a) * ln, sh[1] + math.cos(a) * ln)
        a2 = a + el
        h = (e[0] + math.sin(a2) * ln * 0.95, e[1] + math.cos(a2) * ln * 0.95)
        line(ctx, [sh, e, h], 21, INK, alpha)
        line(ctx, [sh, e, h], 13, col, alpha)
        circle(ctx, h[0], h[1], 11)
        fillstroke(ctx, self.skin, 4, alpha)

    def _hair(self, ctx, hx, hy, L, alpha):
        st, col = L["hair_style"], L["hair"]
        ctx.new_path()
        if st == "side":
            ctx.arc(hx, hy, 47, math.pi * 1.02, math.pi * 1.98)
            ctx.line_to(hx + 30, hy - 26)
            ctx.curve_to(hx + 5, hy - 34, hx - 20, hy - 20, hx - 45, hy - 12)
        elif st == "bun":
            ctx.arc(hx, hy, 47, math.pi * 1.0, math.pi * 2.0)
            ctx.close_path()
            fillstroke(ctx, col, 6, alpha)
            circle(ctx, hx - 18, hy - 50, 18)
        elif st == "bob":
            ctx.arc(hx, hy, 50, math.pi * 0.85, math.pi * 2.15)
            ctx.line_to(hx + 40, hy + 10)
            ctx.curve_to(hx + 20, hy - 30, hx - 20, hy - 30, hx - 44, hy + 16)
        elif st == "cap":
            ctx.arc(hx, hy - 6, 48, math.pi, TAU)
            ctx.line_to(hx + 70, hy - 6)
            ctx.line_to(hx + 70, hy + 2)
            ctx.line_to(hx - 48, hy + 2)
            ctx.close_path()
            fillstroke(ctx, col, 6, alpha)
            circle(ctx, hx, hy - 34, 7)
            rgba(ctx, GOLD, alpha)
            ctx.fill()
            return
        elif st == "hat":
            ctx.rectangle(hx - 70, hy - 24, 140, 12)
            fillstroke(ctx, col, 5, alpha)
            rrect(ctx, hx - 40, hy - 70, 80, 50, 10)
        else:  # short
            ctx.arc(hx, hy, 48, math.pi * 1.05, math.pi * 1.95)
            ctx.curve_to(hx + 30, hy - 30, hx - 30, hy - 36, hx - 46, hy - 14)
        ctx.close_path()
        fillstroke(ctx, col, 6, alpha)


def walk(person, ctx, t, d, x0, x1, y, action="walk", **kw):
    """Walk/run from x0 to x1 over the shot. Facing follows the direction of travel, always."""
    k = clamp(t / max(d, 0.01))
    x = x0 + (x1 - x0) * k
    facing = 1 if x1 >= x0 else -1
    person.draw(ctx, t, x, y, facing=facing, action=action, **kw)
    return x


# ---------------------------------------------------------------- the AIs
def agent(ctx, t, level, x, y, size=1.0, alpha=1.0, look=(0, 0), seed=0, temp=0.5, alert=0.0):
    """level 0..5; 'C' = Consensus-1 (two colours merged). The eye always moves; nothing ever freezes.
    0 Agent-0 / clumsy assistant, 1 Agent-1 boxy one-eyed robot that stumbles, 2 Agent-2 round & growing,
    3 Agent-3 smooth hexagon that copies itself, 4 Agent-4 tall monolith, never blinks, 5 Agent-5 hive ring."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(size, size)
    gx = look[0] * 10 + 6 * noise1(t * 0.9, seed)
    gy = look[1] * 8 + 4 * noise1(t * 0.7, seed + 4)
    pulse = 0.5 + 0.5 * math.sin(t * 3.2 + seed)
    if level in (0, 1):
        wob = math.sin(t * 7 + seed) * (0.08 if level == 1 else 0.12)
        jitter = 4 * math.sin(t * 13) if level == 0 else 0
        ctx.rotate(wob)
        ctx.translate(jitter, abs(math.sin(t * 6)) * -10)
        # legs (little stubs, stumble)
        for lx in (-36, 36):
            line(ctx, [(lx, 70), (lx + 6 * math.sin(t * 6 + lx), 120)], 12, INK, alpha)
        rrect(ctx, -80, -80, 160, 150, 26)
        fillstroke(ctx, hexc("C9D3E6") if level == 0 else hexc("A9B8D6"), 8, alpha)
        line(ctx, [(0, -80), (0, -125)], 6, INK, alpha)
        circle(ctx, 0, -132, 10)
        fillstroke(ctx, AI, 4, alpha)
        glow(ctx, gx * 0.6, -10 + gy * 0.6, 70, AI, 0.25 + 0.25 * pulse)
        circle(ctx, 0, -10, 42)
        fillstroke(ctx, INK, 6, alpha)
        circle(ctx, gx * 0.8, -10 + gy * 0.8, 20)
        rgba(ctx, AI, alpha)
        ctx.fill()
        b = blink(t, seed + 31)
        if b > 0:
            ctx.rectangle(-44, -52, 88, 84 * b)
            rgba(ctx, hexc("A9B8D6"), alpha)
            ctx.fill()
        if level == 1:   # a number badge, it is "Agent-1"
            rrect(ctx, -26, 40, 52, 22, 6)
            fillstroke(ctx, INK, 3, alpha)
            text(ctx, "1", 0, 58, AI, alpha, align="center", face="Space Mono", size=18)
    elif level == 2:
        ctx.translate(0, 10 * math.sin(t * 1.6 + seed))
        r = 110 + 4 * math.sin(t * 2)
        # growing "learning" rings
        for k in range(4):
            rr = r + ((t * 40 + k * 30) % 120)
            circle(ctx, 0, 0, rr)
            outline(ctx, 3, alpha * (1 - (rr - r) / 120) * 0.6, AI)
            ctx.stroke()
        circle(ctx, 0, 0, r)
        fillstroke(ctx, hexc("7F93BF"), 8, alpha)
        glow(ctx, gx, gy, 90, AI, 0.3 + 0.3 * pulse)
        ellipse(ctx, gx * 0.5, gy * 0.5, 54, 40)
        fillstroke(ctx, INK, 6, alpha)
        circle(ctx, gx, gy, 22)
        rgba(ctx, AI, alpha)
        ctx.fill()
    elif level == 3:
        ctx.translate(0, 8 * math.sin(t * 1.3 + seed))
        ctx.rotate(0.15 * math.sin(t * 0.8 + seed))
        ctx.new_path()
        for k in range(6):
            a = k * TAU / 6 + t * 0.25
            ctx.line_to(130 * math.cos(a), 130 * math.sin(a))
        ctx.close_path()
        fillstroke(ctx, hexc("4D5F8C"), 8, alpha)
        glow(ctx, gx, gy, 120, AI, 0.35 + 0.3 * pulse)
        ellipse(ctx, gx * 0.4, gy * 0.4, 62, 28)
        fillstroke(ctx, INK, 6, alpha)
        circle(ctx, gx * 0.9, gy * 0.6, 18)
        rgba(ctx, AI, alpha)
        ctx.fill()
    elif level == 4:
        # tall monolith, slit eye that NEVER blinks; orbiting rings turn slowly
        ctx.translate(0, 4 * math.sin(t * 0.7 + seed))
        for k in range(3):
            ctx.save()
            ctx.scale(1, 0.28)
            ctx.rotate(t * (0.25 + 0.1 * k) + k)
            circle(ctx, 0, -200, 330 + 60 * k)
            outline(ctx, 4, alpha * 0.45, AI)
            ctx.stroke()
            ctx.restore()
        rrect(ctx, -120, -360, 240, 620, 40)
        fillstroke(ctx, hexc("161C2C"), 9, alpha)
        glow(ctx, gx * 0.6, -120 + gy * 0.4, 220, AI, 0.35 + 0.35 * pulse + 0.3 * alert)
        ellipse(ctx, gx * 0.6, -120 + gy * 0.4, 84, 16 + 6 * pulse)
        rgba(ctx, AI, alpha)
        ctx.fill()
        circle(ctx, gx * 1.1, -120 + gy * 0.5, 10)
        rgba(ctx, INK, alpha)
        ctx.fill()
        for k in range(5):  # light threads running up the body
            yy = 240 - ((t * 120 + k * 120) % 600)
            line(ctx, [(-60 + k * 30, yy), (-60 + k * 30, yy - 40)], 4, AI, alpha * 0.6)
    elif level in (5, "C"):
        # hive: a ring of eyes sharing one mind, rotating; Consensus mixes US blue + DeepCent red into the mint
        n = 12
        ctx.rotate(t * 0.18)
        for k in range(n):
            a = k * TAU / n
            ex, ey = 230 * math.cos(a), 230 * math.sin(a)
            col = AI if level == 5 else mix(US, CN, 0.5 + 0.5 * math.sin(a * 2 + t))
            glow(ctx, ex, ey, 60, col, 0.3 + 0.2 * math.sin(t * 3 + k))
            ellipse(ctx, ex, ey, 34, 18)
            fillstroke(ctx, INK, 4, alpha)
            circle(ctx, ex + gx * 0.4, ey + gy * 0.3, 9)
            rgba(ctx, col, alpha)
            ctx.fill()
            line(ctx, [(ex * 0.45, ey * 0.45), (ex * 0.8, ey * 0.8)], 3, col, alpha * 0.5)
        circle(ctx, 0, 0, 90 + 8 * pulse)
        fillstroke(ctx, hexc("161C2C"), 8, alpha)
        glow(ctx, 0, 0, 160, AI if level == 5 else GOLD, 0.4 + 0.3 * pulse)
        circle(ctx, gx * 0.5, gy * 0.5, 26)
        rgba(ctx, AI if level == 5 else GOLD, alpha)
        ctx.fill()
    ctx.restore()


def agent_swarm(ctx, t, level, cols, rows, x, y, gap, size, seed=0, appear=1.0):
    """Many copies, appearing one after another (Agent-3's 200,000)."""
    k = 0
    tot = cols * rows
    for r in range(rows):
        for c in range(cols):
            vis = clamp(appear * tot - k)
            if vis > 0:
                agent(ctx, t + k * 0.37, level, x + c * gap, y + r * gap * 0.9, size * pop(vis, 0, 1.0), seed=seed + k)
            k += 1


# ---------------------------------------------------------------- props
def building(ctx, t, x, y, w, h, col, logo=None, temp=0.5, lit=0.6, seed=0):
    """A glass tower; logo is 'brain' (OpenBrain) or 'cent' (DeepCent): simple invented marks."""
    rrect(ctx, x, y - h, w, h, 12)
    fillstroke(ctx, col, 8)
    rnd = random.Random(seed)
    for wy in range(int(y - h + 40), int(y - 30), 46):
        for wx in range(int(x + 22), int(x + w - 30), 40):
            on = math.sin(wx * 0.3 + wy * 0.9 + t * 0.7 + rnd.random()) > 1 - lit * 2
            rrect(ctx, wx, wy, 24, 30, 4)
            rgba(ctx, GOLD if on else mix(col, INK, 0.4), 0.9)
            ctx.fill()
    if logo:
        cx, cy = x + w / 2, y - h - 60
        circle(ctx, cx, cy, 46)
        fillstroke(ctx, WHITE, 6)
        if logo == "brain":
            for k in range(3):
                line(ctx, [(cx - 22, cy - 18 + k * 18), (cx + 22, cy - 18 + k * 18)], 5, US)
            glow(ctx, cx, cy, 70, US, 0.25 + 0.15 * math.sin(t * 3))
        else:
            ctx.new_path()
            for k in range(6):
                a = k * TAU / 6 + t * 0.3
                ctx.line_to(cx + 26 * math.cos(a), cy + 26 * math.sin(a))
            ctx.close_path()
            fillstroke(ctx, CN, 5)


def server_rack(ctx, t, x, y, w=120, h=300, seed=0, hot=0.0):
    rrect(ctx, x, y - h, w, h, 10)
    fillstroke(ctx, mix(hexc("3A4A6E"), ALARM, hot * 0.4), 7)
    rnd = random.Random(seed)
    for k in range(8):
        yy = y - h + 20 + k * (h - 30) / 8
        rrect(ctx, x + 14, yy, w - 28, (h - 60) / 8, 4)
        rgba(ctx, INK, 0.5)
        ctx.fill()
        on = math.sin(t * rnd.uniform(3, 9) + k) > 0
        circle(ctx, x + w - 26, yy + 8, 4.5)
        rgba(ctx, AI if on else AI_DIM)
        ctx.fill()


def calendar_page(ctx, t, x, y, month, year, tear=0.0, scale=1.0, col=None):
    """Tear-off calendar page; tear 0..1 peels it away (rotates + falls)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    if tear > 0:
        ctx.translate(tear * 220, tear * tear * 600)
        ctx.rotate(tear * 0.9)
    rrect(ctx, -180, -210, 360, 420, 22)
    fillstroke(ctx, WHITE, 8)
    rrect(ctx, -180, -210, 360, 110, 22)
    fillstroke(ctx, col or ALARM, 8)
    for kx in (-100, 100):
        circle(ctx, kx, -214, 14)
        fillstroke(ctx, hexc("C9D3E6"), 5)
    text(ctx, month.upper(), 0, -132, WHITE, align="center", face="Bebas Neue", size=74, bold=False, tracking=4)
    text(ctx, str(year), 0, 90, INK, align="center", face="Bebas Neue", size=170, bold=False)
    ctx.restore()


def big_label(ctx, t, s, x, y, size=140, col=WHITE, at=0.0, align="center", face="Bebas Neue", a=1.0, tracking=3):
    k = pop(t, at, 0.4)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    text(ctx, s, 0, 0, col, a * clamp((t - at) / 0.15), align=align, face=face, size=size, bold=False, tracking=tracking)
    ctx.restore()


def mono_label(ctx, t, s, x, y, size=34, col=WHITE, at=0.0, typed=True, align="left", a=1.0):
    n = len(s) if not typed else int(clamp((t - at) / max(0.3, len(s) * 0.035)) * len(s))
    text(ctx, s[:n], x, y, col, a, align=align, face="Space Mono", size=size, bold=True)
    if typed and n < len(s) and int(t * 4) % 2 == 0:
        w = text(ctx, s[:n], x, y, col, 0.0, align=align, face="Space Mono", size=size, bold=True)
        ctx.rectangle(x + w + 4, y - size * 0.8, size * 0.5, size * 0.9)
        rgba(ctx, col, a)
        ctx.fill()


def laptop(ctx, t, x, y, scale=1.0, screen=None, temp=0.3):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    rrect(ctx, -170, -230, 340, 220, 14)
    fillstroke(ctx, hexc("2B3247"), 8)
    rrect(ctx, -152, -214, 304, 188, 8)
    rgba(ctx, hexc("0F1626"))
    ctx.fill()
    if screen:
        ctx.save()
        rrect(ctx, -152, -214, 304, 188, 8)
        ctx.clip()
        screen(ctx, t, -152, -214, 304, 188)
        ctx.restore()
    ctx.new_path()
    ctx.move_to(-210, -6)
    ctx.line_to(210, -6)
    ctx.line_to(190, 18)
    ctx.line_to(-190, 18)
    ctx.close_path()
    fillstroke(ctx, hexc("C9D3E6"), 7)
    ctx.restore()


def code_screen(ctx, t, x, y, w, h, speed=18, col=AI, seed=0):
    rnd = random.Random(seed)
    lines_n = int(h / 18)
    off = (t * speed) % 18
    for k in range(lines_n + 2):
        yy = y + k * 18 - off + 8
        ind = rnd.choice([0, 0, 20, 40])
        ln = rnd.uniform(0.25, 0.85) * (w - 40 - ind)
        rrect(ctx, x + 14 + ind, yy, ln, 8, 3)
        rgba(ctx, col if rnd.random() < 0.7 else GOLD, 0.85)
        ctx.fill()


def newspaper(ctx, t, x, y, headline, scale=1.0, spin=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(spin)
    ctx.scale(scale, scale)
    rrect(ctx, -380, -260, 760, 520, 10)
    fillstroke(ctx, hexc("EFEDE6"), 8)
    text(ctx, "THE DAILY PAPER", 0, -195, INK, align="center", face="Bebas Neue", size=56, bold=False, tracking=8)
    line(ctx, [(-340, -170), (340, -170)], 4)
    ys = -100
    for ln in headline:
        text(ctx, ln, 0, ys, INK, align="center", face="Bebas Neue", size=78, bold=False)
        ys += 76
    for k in range(5):
        rrect(ctx, -330, ys + k * 26, 300, 10, 3)
        rrect(ctx, 30, ys + k * 26, 300, 10, 3)
        rgba(ctx, INK, 0.3)
        ctx.fill()
    ctx.restore()


def chart_up(ctx, t, x, y, w, h, prog_k, col=AI, label=None):
    rrect(ctx, x, y, w, h, 16)
    fillstroke(ctx, hexc("F4F6FA"), 6)
    pts = []
    n = 24
    for k in range(int(n * prog_k) + 1):
        u = k / n
        v = u ** 1.6 + 0.04 * math.sin(k * 1.7)
        pts.append((x + 30 + u * (w - 60), y + h - 30 - v * (h - 70)))
    if len(pts) > 1:
        line(ctx, pts, 8, col)
        circle(ctx, pts[-1][0], pts[-1][1], 10)
        fillstroke(ctx, col, 4)
    if label:
        text(ctx, label, x + 30, y + 54, INK, face="Bebas Neue", size=48, bold=False)


def drone(ctx, t, x, y, s=1.0, facing=1, col=hexc("3A4A6E")):
    ctx.save()
    ctx.translate(x, y + 6 * math.sin(t * 5))
    ctx.scale(s * facing, s)
    ctx.rotate(0.08)  # leaning forward = into the direction of flight
    rrect(ctx, -50, -16, 100, 32, 12)
    fillstroke(ctx, col, 5)
    for px in (-60, 60):
        line(ctx, [(px * 0.7, -16), (px, -34)], 5)
        w = 40 * abs(math.sin(t * 40 + px))
        ellipse(ctx, px, -36, max(4, w), 5)
        rgba(ctx, INK, 0.6)
        ctx.fill()
    circle(ctx, 40, 0, 7)
    rgba(ctx, ALARM if int(t * 3) % 2 else AI)
    ctx.fill()
    ctx.restore()


def robot_worker(ctx, t, x, y, s=1.0, facing=1, phase=0.0):
    """Factory robot that walks (facing = travel direction, set by the caller via walk_robot)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * facing, s)
    ph = t * 5 + phase
    for lg in (0, math.pi):
        a = 0.35 * math.sin(ph + lg)
        line(ctx, [(0, -80), (math.sin(a) * 70, -80 + math.cos(a) * 70 + 10)], 14, INK)
    rrect(ctx, -40, -170, 80, 100, 14)
    fillstroke(ctx, hexc("9AA8C7"), 6)
    rrect(ctx, -32, -230, 64, 52, 12)
    fillstroke(ctx, hexc("C9D3E6"), 6)
    rrect(ctx, -4, -216, 32, 14, 5)
    rgba(ctx, AI)
    ctx.fill()
    line(ctx, [(0, -150), (40, -120 + 10 * math.sin(ph))], 10)
    ctx.restore()


def walk_robot(ctx, t, d, x0, x1, y, s=1.0, phase=0.0):
    k = clamp(t / max(d, 0.01))
    robot_worker(ctx, t, x0 + (x1 - x0) * k, y, s, 1 if x1 >= x0 else -1, phase)


def solar_field(ctx, t, temp, y0=620, rows=6):
    p = pal(temp)
    for r in range(rows):
        s = 0.45 + r * 0.14
        yy = y0 + r * 70 * s
        x = -200 + (r % 2) * 60 * s
        while x < W + 200:
            ctx.new_path()
            ctx.move_to(x, yy)
            ctx.line_to(x + 120 * s, yy)
            ctx.line_to(x + 100 * s, yy - 50 * s)
            ctx.line_to(x - 20 * s, yy - 50 * s)
            ctx.close_path()
            glint = 0.25 + 0.25 * math.sin(t * 1.5 + x * 0.01 + r)
            fillstroke(ctx, mix(hexc("2C4A8A"), WHITE, glint * 0.3), 3)
            x += 150 * s


def cooling_tower(ctx, t, x, y, s=1.0, temp=0.5):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-110, 0)
    ctx.curve_to(-70, -150, -70, -220, -90, -320)
    ctx.line_to(90, -320)
    ctx.curve_to(70, -220, 70, -150, 110, 0)
    ctx.close_path()
    fillstroke(ctx, mix(hexc("D9DEE8"), hexc("5C6C8F"), temp), 7)
    for k in range(5):  # steam always rising
        yy = -340 - ((t * 40 + k * 60) % 300)
        r = 50 + (-yy - 340) * 0.2
        circle(ctx, 10 * math.sin(t + k), yy, r)
        rgba(ctx, WHITE, max(0, 0.55 - (-yy - 340) / 600))
        ctx.fill()
    ctx.restore()


def dome_building(ctx, t, x, y, s=1.0, col=hexc("E8E6E0")):
    """A generic government dome (no real landmark details)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.rectangle(-300, -160, 600, 160)
    fillstroke(ctx, col, 7)
    for k in range(9):
        ctx.rectangle(-270 + k * 64, -150, 20, 140)
        rgba(ctx, mix(col, INK, 0.25))
        ctx.fill()
    ctx.new_path()
    ctx.arc(0, -160, 140, math.pi, TAU)
    ctx.close_path()
    fillstroke(ctx, col, 7)
    line(ctx, [(0, -300), (0, -350)], 6)
    ctx.new_path()
    ctx.move_to(0, -350)
    ctx.line_to(46 + 6 * math.sin(t * 4), -338)
    ctx.line_to(0, -326)
    ctx.close_path()
    fillstroke(ctx, ALARM, 4)
    ctx.restore()


def flash_title(ctx, t, d, lines_, col=WHITE, size=120, y=None, bg=None):
    """Kinetic big text block, words pop in one by one."""
    y = y if y is not None else H / 2 - (len(lines_) - 1) * size * 0.5 + size * 0.35
    k = 0
    for i, ln in enumerate(lines_):
        big_label(ctx, t, ln, W / 2, y + i * size * 1.02, size, col, at=0.12 * i)
        k += 1
