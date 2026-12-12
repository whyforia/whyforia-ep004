"""kit02 — the drawing kit for Whyforia ep. 002 (Gen Z dating). Made for this episode.

Look: flat 2D, thick rounded ink outlines, a WARM palette (dusk purple, lamp amber, coral, mint),
because this is a human story. Characters have full faces: eyes, brows AND a mouth that smiles, frowns,
talks, gasps. Base motion is always on (breathing, blinks, gaze drift, sway); actions sit on top.
Anything that travels faces where it goes (walk() derives facing from the direction).
"""
import math
import random

from engine import W, H, rgba, text, rrect, clamp, ease_in_out, ease_out, text_width
from kit27 import hexc, mix, line, circle, ellipse, fillstroke, outline, noise1, blink, pop, cam, TAU

INK = hexc("1F1B2E")
CREAM = hexc("FFF4E0")
WHITE = hexc("FFFDF8")
NIGHT = hexc("1E2247")
NIGHT2 = hexc("2E2A5C")
DUSK = hexc("5B4B8A")
PLUM = hexc("7A4E8C")
AMBER = hexc("FFC15E")
GOLD = hexc("FFD166")
CORAL = hexc("FF6B6B")
ROSE = hexc("FF8FA3")
MINT = hexc("3DDC97")
TEAL = hexc("2A9D8F")
SKYB = hexc("6EC1FF")
BLUE = hexc("4D7CFE")
SAND = hexc("F2C98A")
SAND2 = hexc("E0A866")
SWAMP = hexc("3F6B4F")
SWAMP2 = hexc("27473A")
GREY = hexc("8E8AA3")
PAPER = hexc("F7EEDC")
WOOD = hexc("B77B4B")
WOOD2 = hexc("8A5632")
BRICK = hexc("C8674B")


# ---------------------------------------------------------------- characters
class Char:
    """Tall slim figure with a full face. kind sets the look."""
    LOOKS = {
        "dan": dict(body=hexc("2A9D8F"), hair=hexc("4A2E1F"), h=1.0, hair_style="short", hood=True, pants=hexc("33415C")),
        "maya": dict(body=hexc("F4A52D"), hair=hexc("2B1D2E"), h=0.95, hair_style="long", pants=hexc("4B3F72")),
        "man": dict(body=hexc("5C7AEA"), hair=hexc("2A2A33"), h=1.0, hair_style="side", pants=hexc("2E3350")),
        "woman": dict(body=hexc("E76F9A"), hair=hexc("6B3E26"), h=0.94, hair_style="bob", pants=hexc("3A3560")),
        "judge": dict(body=hexc("26233A"), hair=hexc("EDEBE6"), h=1.02, hair_style="wig", pants=hexc("26233A"), collar=WHITE),
        "scientist": dict(body=hexc("F4F6FA"), hair=hexc("5B4636"), h=0.98, hair_style="bun", glasses=True, pants=hexc("4A5578"), collar=hexc("9AD1D4")),
        "barista": dict(body=hexc("D9D2C5"), hair=hexc("C0392B"), h=0.96, hair_style="pony", apron=hexc("3F6B4F"), pants=hexc("3A3560")),
        "banker": dict(body=hexc("34495E"), hair=hexc("B8B8C4"), h=1.0, hair_style="side", tie=CORAL, collar=WHITE, pants=hexc("2C3E50")),
        "eighties": dict(body=hexc("E94F8A"), hair=hexc("D9A441"), h=0.96, hair_style="big", pants=hexc("4D7CFE")),
        "eighties_m": dict(body=hexc("F2C037"), hair=hexc("5B3A1E"), h=1.0, hair_style="mullet", pants=hexc("6FA8DC")),
        "juror": dict(body=hexc("4A4468"), hair=hexc("1F1B2E"), h=0.96, hair_style="short", pants=hexc("2E2A4A")),
    }
    SKINS = [hexc("F1C9A5"), hexc("D9A77F"), hexc("B07A55"), hexc("8A5A3C"), hexc("EAC6A0")]

    def __init__(self, kind="man", seed=0, skin=None, scale=1.0, **over):
        self.kind, self.seed = kind, seed
        self.L = dict(self.LOOKS[kind])
        self.L.update(over)
        self.skin = skin if skin is not None else self.SKINS[seed % len(self.SKINS)]
        self.scale = scale
        self.hand = (0, 0)

    def draw(self, ctx, t, x, y, facing=1, action="idle", look=None, alpha=1.0, phase=0.0, fear=0.0,
             mouth="smile", brow=None, prop=None, hp=None, blush=0.0, glow=None, lean=0.0, talk=0.0, seat=False,
             stride=None, cycle=None, lift=0.0):
        """x, y = feet position (or the floor under a seated figure). facing +1 right / -1 left.
        action: idle, walk, run, sit, type, point, arms_up, cheer, head_hands, shrug, talk, hold, think,
                cower, phone, read, wave, reach, slump, chin
        mouth: smile, grin, flat, sad, open, oh, grit, smirk, talk (animated)   talk: 0..1 extra talking
        brow: None (neutral), up, down (angry), sad      prop: phone, book, cup, gavel
        hp: headphones True/False (None = the look's default)   glow: colour lighting the face (phone)"""
        L = self.L
        s = self.scale * L["h"] * 1.45
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(s * facing, s)
        sd = self.seed
        breathe = 1 + 0.015 * math.sin(t * 2.4 + sd)
        sway = 2.5 * noise1(t * 0.6, sd)
        bob = 0
        legA = legB = 0.0
        seated = seat or action == "sit"
        feet = None
        gait = "run" if action == "run" else ("walk" if action in ("walk", "balance") else None)
        if gait:
            # Ground-locked gait: the planted foot does not slide. The leg cycle is driven by the
            # distance actually travelled over the ground (stride, in screen px), never by the clock.
            # A walk/run with no stride given is a bug (feet would skate): treat it as standing still.
            run = gait == "run"
            if stride is None:
                raise ValueError("walk/run without stride: feet would skate. Use walk() or pass stride=")
            C = (cycle if cycle else (300.0 if run else 190.0) * s) / s   # one full cycle, local units
            dist = (stride or 0.0) / s
            p0 = dist / C + phase / TAU
            stance = 0.4 if run else 0.5
            reach = C / 2 * stance * 2 / 2            # stance foot travels C*stance; centred on the hip
            reach = C * stance / 2
            feet = []
            hips = []
            for q in (p0 % 1.0, (p0 + 0.5) % 1.0):
                if q < stance:                                   # planted: moves back linearly
                    fx, up = reach - 2 * reach * (q / stance), 0.0
                    hips.append(fx)
                else:                                            # swing: forward, lifted
                    u = (q - stance) / (1 - stance)
                    fx = -reach + 2 * reach * ease_in_out(u)
                    up = (34 if run else 20) * math.sin(math.pi * u) * min(1.0, C / 160)
                feet.append((fx, up))
            hx_ = hips[0] if hips else 0.0
            if hips:
                bob = (150 - math.sqrt(max(1.0, 148.5 ** 2 - hx_ ** 2)))
            else:                                                # run flight phase
                bob = -8
            if run:
                bob -= 6 * math.sin(2 * TAU * p0)
            legA, legB = (feet[0][0] / 75.0, feet[1][0] / 75.0)
        aF, aB = 0.12 * math.sin(t * 2.4 + sd), -0.1 * math.sin(t * 2.4 + sd)
        elbowF = elbowB = 0.15
        if action in ("walk", "run"):
            aF, aB = -legA * (0.9 if action == "walk" else 1.2), -legB * (0.9 if action == "walk" else 1.2)
            if action == "run":
                elbowF = elbowB = 1.3
        elif action == "balance":
            # tightrope: arms straight out to the sides, wobbling
            w = 0.18 * math.sin(t * 3.1 + sd)
            aF, aB, elbowF, elbowB = 1.55 + w, -1.55 + w, 0.1, 0.1
        elif action == "press":
            # front raise: from the waist to shoulder height, always in front of the chest, never over the face
            k2 = clamp(lift)
            aF = aB = 0.35 + 1.25 * k2
            elbowF = elbowB = 0.25 - 0.2 * k2
        elif action == "type":
            aF, aB, elbowF, elbowB = 1.0 + 0.06 * math.sin(t * 18), 0.9 + 0.06 * math.sin(t * 17 + 1), 0.8, 0.8
        elif action == "point":
            aF, elbowF = 1.75 + 0.05 * math.sin(t * 3), 0.05
        elif action in ("arms_up", "cheer"):
            w = 0.18 * math.sin(t * (6 if action == "cheer" else 2))
            aF, aB, elbowF, elbowB = 2.45 + w, -2.45 - w, 0.25, 0.25
        elif action == "head_hands":
            aF, aB, elbowF, elbowB = 2.5, 2.4, 2.2, 2.2
        elif action == "shrug":
            k2 = 0.5 + 0.5 * math.sin(t * 3)
            aF, aB, elbowF, elbowB = 0.35 + 0.15 * k2, -0.35 - 0.15 * k2, 1.45 + 0.2 * k2, 1.9 + 0.2 * k2
        elif action == "talk":
            aF, elbowF = 0.9 + 0.35 * math.sin(t * 4.5), 0.8 + 0.3 * math.sin(t * 3.1)
        elif action == "hold":
            aF, aB, elbowF, elbowB = 1.1, 1.0, 0.7, 0.7
        elif action in ("think", "chin"):
            aF, elbowF = 1.2, 2.6
        elif action == "cower":
            aF, aB, elbowF, elbowB = 2.2, 2.1, 2.4, 2.4
        elif action == "phone":
            aF, elbowF = 0.75 + 0.03 * math.sin(t * 2), 1.75 + 0.05 * math.sin(t * 7)
        elif action == "read":
            aF, aB, elbowF, elbowB = 0.8, 0.7, 1.5, 1.5
        elif action == "wave":
            aF, elbowF = 2.5, 0.35 + 0.3 * math.sin(t * 9)
        elif action == "reach":
            aF, elbowF = 1.5, 0.1
        elif action == "slump":
            aF, aB, elbowF, elbowB = 0.05, -0.05, 0.05, 0.05
        if prop == "plate":
            # carrying a dish: forearm level, hand under the plate (owner, 13 Dec 2026)
            aF, elbowF = 0.55, 1.05
        ctx.translate(sway * 0.3, bob)
        if seated:
            ctx.translate(0, 66)
        if lean:
            ctx.translate(0, -150)
            ctx.rotate(lean)
            ctx.translate(0, 150)
        cower = 1 - 0.12 * fear - (0.06 if action == "slump" else 0)
        body_h = 210 * breathe * cower
        pants = L.get("pants", mix(L["body"], INK, 0.45))
        for i_, (leg, shade) in enumerate(((legB, 0.75), (legA, 1.0))):
            hip = ((-11 if shade < 1 else 11) if not seated else (-4 if shade < 1 else 4), -150)
            if feet is not None and not seated:
                fx, up = feet[1 - i_]
                foot = (hip[0] + fx, -bob - up)
                dx, dy = foot[0] - hip[0], foot[1] - hip[1]
                D = min(149.5, math.hypot(dx, dy))
                ang = math.acos(D / 150.0)
                ux, uy = dx / max(D, 1e-6), dy / max(D, 1e-6)
                kx = ux * math.cos(-ang) - uy * math.sin(-ang)
                ky = ux * math.sin(-ang) + uy * math.cos(-ang)
                knee = (hip[0] + kx * 75, hip[1] + ky * 75)
                foot = (hip[0] + ux * D, hip[1] + uy * D)
            elif seated:
                knee = (hip[0] + 72, hip[1] + 6)
                foot = (knee[0] + 4 + (6 if shade < 1 else 0), knee[1] + 76)
            else:
                knee = (hip[0] + math.sin(leg) * 75, hip[1] + math.cos(leg) * 75)
                foot = (knee[0] + math.sin(leg * 0.5 - (0.3 if leg < 0 else 0)) * 75, knee[1] + 75)
            line(ctx, [hip, knee, foot], 21, INK, alpha)
            line(ctx, [hip, knee, foot], 13, mix(pants, INK, 0.3 * (1 - shade)), alpha)
            ellipse(ctx, foot[0] + 12, foot[1] - 2, 20, 9)
            rgba(ctx, INK, alpha)
            ctx.fill()
        top = -150 - body_h
        bar = prop if isinstance(prop, tuple) and prop and prop[0] == "dumbbell" else None
        if bar:
            prop = None
        hB = self._arm(ctx, (-4, top + 30), aB, elbowB, mix(L["body"], INK, 0.25), alpha, None, t)
        ctx.new_path()
        ctx.move_to(-34, top + 18)
        ctx.curve_to(-38, top, 38, top, 34, top + 18)
        ctx.line_to(42, -146)
        ctx.curve_to(40, -132, -40, -132, -42, -146)
        ctx.close_path()
        fillstroke(ctx, L["body"], 7, alpha)
        if L.get("collar"):
            ctx.new_path()
            ctx.move_to(-14, top + 6)
            ctx.line_to(0, top + 40)
            ctx.line_to(14, top + 6)
            ctx.close_path()
            fillstroke(ctx, L["collar"], 4, alpha)
        if L.get("tie"):
            ctx.new_path()
            ctx.move_to(-6, top + 22)
            ctx.line_to(6, top + 22)
            ctx.line_to(9, top + 100)
            ctx.line_to(0, top + 114)
            ctx.line_to(-9, top + 100)
            ctx.close_path()
            fillstroke(ctx, L["tie"], 4, alpha)
        if L.get("apron"):
            rrect(ctx, -30, top + 70, 60, 150, 10)
            fillstroke(ctx, L["apron"], 5, alpha)
            line(ctx, [(-20, top + 70), (-12, top + 12)], 5, L["apron"], alpha)
            line(ctx, [(20, top + 70), (12, top + 12)], 5, L["apron"], alpha)
        if L.get("hood"):
            line(ctx, [(-10, top + 26), (-8, top + 70)], 4, INK, alpha * 0.8)
            line(ctx, [(10, top + 26), (8, top + 70)], 4, INK, alpha * 0.8)
            rrect(ctx, -22, top + 120, 44, 34, 8)
            outline(ctx, 4, alpha * 0.7)
            ctx.stroke()
        # neck + head
        hx, hy = 2, top - 52
        hy += 2 * math.sin(t * 2.4 + sd)
        if action in ("phone", "read", "type", "slump"):
            hy += 5
        line(ctx, [(0, top + 4), (1, top - 14)], 14, INK, alpha)
        line(ctx, [(0, top + 4), (1, top - 14)], 7, self.skin, alpha)
        st = L["hair_style"]
        if st in ("long", "big", "mullet", "pony"):
            self._hair_back(ctx, hx, hy, L, alpha, t)
        circle(ctx, hx, hy, 46)
        fillstroke(ctx, self.skin, 7, alpha)
        if glow is not None:
            circle(ctx, hx + 6, hy + 4, 40)
            rgba(ctx, glow, 0.22 * alpha)
            ctx.fill()
        self._hair(ctx, hx, hy, L, alpha)
        # eyes
        gx = (look[0] if look else 0) * 5 + 3 * noise1(t * 0.7, sd + 3)
        gy = (look[1] if look else 0) * 4 + 2 * noise1(t * 0.5, sd + 9)
        b = blink(t, sd * 13 + 5)
        wide = 1 + 0.35 * fear + (0.25 if mouth == "oh" else 0)
        for ex in (-14, 18):
            ry = max(1.2, 9 * (1 - b) * wide)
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
        lift = 6 * fear + 2 * math.sin(t * 1.7 + sd) + (5 if brow == "up" else 0)
        for ex, tilt in ((-14, 1), (18, -1)):
            dy = 0.0
            if brow == "down":
                dy = -5 * tilt
            elif brow == "sad":
                dy = 5 * tilt
            y0 = hy - 18 - lift + tilt * 2 * fear - dy * 0.5
            y1 = hy - 20 - lift - tilt * 2 * fear + dy * 0.5
            if tilt < 0:
                y0, y1 = y1 - dy, y0 + dy
            line(ctx, [(hx + ex - 2, y0), (hx + ex + 14, y1)], 5, INK, alpha)
        if blush > 0:
            for ex in (-20, 30):
                ellipse(ctx, hx + ex + 6, hy + 12, 9, 5)
                rgba(ctx, CORAL, 0.55 * blush * alpha)
                ctx.fill()
        self._mouth(ctx, hx + 8, hy + 22, mouth, t, alpha, talk if mouth != "talk" else 1.0, fear)
        if L.get("glasses"):
            for ex in (-14, 18):
                circle(ctx, hx + ex + 6, hy - 2, 13)
                outline(ctx, 3.5, alpha)
                ctx.stroke()
            line(ctx, [(hx + 5, hy - 2), (hx + 11, hy - 2)], 3.5, INK, alpha)
        want_hp = L.get("hp", False) if hp is None else hp
        if want_hp:
            ctx.new_path()
            ctx.arc(hx, hy - 4, 52, math.pi * 1.08, math.pi * 1.92)
            outline(ctx, 9, alpha)
            ctx.stroke()
            for ex in (-48, 48):
                rrect(ctx, hx + ex - 11, hy - 16, 22, 36, 9)
                fillstroke(ctx, CORAL, 5, alpha)
        hF = self._arm(ctx, (8, top + 30), aF, elbowF, L["body"], alpha, prop, t)
        if bar:
            # one dumbbell held in both fists, drawn on top of the hands so it is clearly gripped
            mx_, my_ = (hB[0] + hF[0]) / 2 + 6, (hB[1] + hF[1]) / 2
            col_ = bar[1] if len(bar) > 1 else GREY
            word_ = bar[2] if len(bar) > 2 else None
            ctx.save()
            ctx.translate(mx_, my_)
            ctx.scale(facing, 1)
            ctx.scale(0.42, 0.42)
            rrect(ctx, -110, -12, 220, 24, 8)
            fillstroke(ctx, mix(GREY, WHITE, 0.3), 6, alpha)
            for sx in (-1, 1):
                rrect(ctx, sx * 110 - 26, -60, 52, 120, 12)
                fillstroke(ctx, col_, 7, alpha)
            if word_:
                text(ctx, word_, 0, -30, WHITE, align="center", face="Bebas Neue", size=50, bold=False)
            ctx.restore()
            for hh in (hB, hF):
                circle(ctx, hh[0], hh[1], 11)
                fillstroke(ctx, self.skin, 4, alpha)
        ctx.restore()

    def _mouth(self, ctx, mx, my, mouth, t, alpha, talk, fear):
        w = 15
        if talk > 0 and mouth not in ("oh", "open"):
            # animated speech: the mouth opens and closes irregularly
            op = talk * (0.25 + 0.75 * abs(math.sin(t * 11.0 + self.seed) * math.sin(t * 5.3 + 1.7)))
            ellipse(ctx, mx, my + 1, w * 0.72, max(2.2, 10 * op))
            rgba(ctx, hexc("5A1F2B"), alpha)
            ctx.fill_preserve()
            outline(ctx, 3.5, alpha)
            ctx.stroke()
            if op > 0.45:
                ellipse(ctx, mx, my + 5 * op + 1, w * 0.4, 3.2 * op)
                rgba(ctx, ROSE, alpha)
                ctx.fill()
            return
        ctx.new_path()
        if mouth in ("smile", "grin", "smirk"):
            k = {"smile": 7, "grin": 11, "smirk": 5}[mouth]
            x0 = mx - w + (6 if mouth == "smirk" else 0)
            ctx.move_to(x0, my - 2)
            ctx.curve_to(mx - w * 0.4, my + k, mx + w * 0.4, my + k, mx + w, my - 2 - (4 if mouth == "smirk" else 0))
            if mouth == "grin":
                ctx.close_path()
                rgba(ctx, WHITE, alpha)
                ctx.fill_preserve()
            outline(ctx, 4.5, alpha)
            ctx.stroke()
        elif mouth == "sad":
            ctx.move_to(mx - w, my + 5)
            ctx.curve_to(mx - w * 0.4, my - 5, mx + w * 0.4, my - 5, mx + w, my + 5)
            outline(ctx, 4.5, alpha)
            ctx.stroke()
        elif mouth == "flat":
            wob = 1.2 * math.sin(t * 3 + self.seed)
            ctx.move_to(mx - w * 0.8, my + 1)
            ctx.line_to(mx + w * 0.8, my + 1 + wob)
            outline(ctx, 4.5, alpha)
            ctx.stroke()
        elif mouth == "grit":
            rrect(ctx, mx - w, my - 5, w * 2, 11, 4)
            rgba(ctx, WHITE, alpha)
            ctx.fill_preserve()
            outline(ctx, 3.5, alpha)
            ctx.stroke()
            for k in (-0.5, 0, 0.5):
                line(ctx, [(mx + k * w, my - 5), (mx + k * w, my + 6)], 2.5, INK, alpha)
        elif mouth in ("oh", "open"):
            r = 7 + 2 * fear if mouth == "oh" else 9
            ellipse(ctx, mx, my + 2, r * (0.8 if mouth == "oh" else 1.3), r)
            rgba(ctx, hexc("5A1F2B"), alpha)
            ctx.fill_preserve()
            outline(ctx, 3.5, alpha)
            ctx.stroke()
        else:
            ctx.move_to(mx - w, my)
            ctx.line_to(mx + w, my)
            outline(ctx, 4.5, alpha)
            ctx.stroke()

    def _arm(self, ctx, sh, a, el, col, alpha, prop, t):
        # Elbows only flex (owner, 10 Dec 2026): the forearm never bends backwards past the straight line.
        el = max(0.0, min(2.7, el))
        ln = 68
        e = (sh[0] + math.sin(a) * ln, sh[1] + math.cos(a) * ln)
        a2 = a + el
        h = (e[0] + math.sin(a2) * ln * 0.95, e[1] + math.cos(a2) * ln * 0.95)
        line(ctx, [sh, e, h], 21, INK, alpha)
        line(ctx, [sh, e, h], 13, col, alpha)
        if prop == "phone":
            ctx.save()
            ctx.translate(h[0] + 6, h[1] - 16)
            ctx.rotate(-0.25)
            rrect(ctx, -13, -24, 26, 46, 6)
            fillstroke(ctx, INK, 4, alpha)
            rrect(ctx, -9, -19, 18, 34, 3)
            rgba(ctx, SKYB, alpha * (0.85 + 0.15 * math.sin(t * 6)))
            ctx.fill()
            ctx.restore()
        elif prop == "book":
            ctx.save()
            ctx.translate(h[0] + 10, h[1] - 14)
            ctx.rotate(-0.15)
            rrect(ctx, -26, -22, 52, 40, 4)
            fillstroke(ctx, CORAL, 5, alpha)
            line(ctx, [(0, -22), (0, 18)], 4, INK, alpha)
            ctx.restore()
        elif prop == "cup":
            rrect(ctx, h[0] - 4, h[1] - 30, 26, 32, 5)
            fillstroke(ctx, WHITE, 4, alpha)
            rrect(ctx, h[0] - 4, h[1] - 18, 26, 10, 2)
            rgba(ctx, WOOD, alpha)
            ctx.fill()
        elif prop == "plate":
            ctx.save()
            ctx.translate(h[0] + 34, h[1] - 10)
            ctx.new_path(); ctx.save(); ctx.scale(1, 0.27); ctx.arc(0, 0, 80, 0, 2 * math.pi); ctx.restore()
            fillstroke(ctx, WHITE, 5, alpha)
            for k_ in range(5):
                ctx.new_path(); ctx.arc(-36 + k_ * 18, -14, 13, 0, 2 * math.pi)
                fillstroke(ctx, hexc("E8C15A"), 3, alpha)
            ctx.restore()
        elif prop == "gavel":
            ctx.save()
            ctx.translate(h[0], h[1])
            ctx.rotate(-0.6)
            line(ctx, [(0, 0), (0, -70)], 9, WOOD2, alpha)
            rrect(ctx, -26, -92, 52, 28, 6)
            fillstroke(ctx, WOOD, 5, alpha)
            ctx.restore()
        circle(ctx, h[0], h[1], 11)
        fillstroke(ctx, self.skin, 4, alpha)
        return h

    def _hair_back(self, ctx, hx, hy, L, alpha, t):
        st, col = L["hair_style"], L["hair"]
        sw = 3 * math.sin(t * 1.6 + self.seed)
        ctx.new_path()
        if st == "long":
            ctx.move_to(hx - 50, hy - 6)
            ctx.curve_to(hx - 64, hy + 50, hx - 52 + sw, hy + 100, hx - 34 + sw, hy + 116)
            ctx.line_to(hx + 26 + sw, hy + 112)
            ctx.curve_to(hx + 48, hy + 80, hx + 54, hy + 30, hx + 48, hy - 6)
        elif st == "big":
            ctx.arc(hx - 4, hy - 4, 70, 0, TAU)
        elif st == "mullet":
            ctx.move_to(hx - 48, hy - 10)
            ctx.curve_to(hx - 70, hy + 30, hx - 60 + sw, hy + 70, hx - 44 + sw, hy + 80)
            ctx.line_to(hx - 10, hy + 40)
        elif st == "pony":
            ctx.move_to(hx - 40, hy - 20)
            ctx.curve_to(hx - 90, hy - 10, hx - 92 + sw, hy + 50, hx - 70 + sw, hy + 76)
            ctx.curve_to(hx - 60, hy + 40, hx - 56, hy + 10, hx - 36, hy)
        ctx.close_path()
        fillstroke(ctx, col, 6, alpha)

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
        elif st in ("long", "big", "pony"):
            ctx.arc(hx, hy, 49, math.pi * 0.98, math.pi * 2.02)
            ctx.curve_to(hx + 36, hy - 22, hx + 6, hy - 34, hx - 12, hy - 22)
            ctx.curve_to(hx - 26, hy - 14, hx - 40, hy - 6, hx - 49, hy + 3)
        elif st == "wig":
            ctx.arc(hx, hy - 2, 52, math.pi * 0.9, math.pi * 2.1)
            ctx.close_path()
            fillstroke(ctx, col, 6, alpha)
            for sx in (-1, 1):
                for k in range(3):
                    circle(ctx, hx + sx * 50, hy + 4 + k * 22, 13)
                    fillstroke(ctx, col, 5, alpha)
            return
        elif st == "mullet":
            ctx.arc(hx, hy, 48, math.pi * 1.0, math.pi * 1.98)
            ctx.curve_to(hx + 24, hy - 34, hx - 20, hy - 30, hx - 46, hy - 4)
        elif st == "bald":
            return
        else:  # short
            ctx.arc(hx, hy, 48, math.pi * 1.05, math.pi * 1.95)
            ctx.curve_to(hx + 30, hy - 30, hx - 30, hy - 36, hx - 46, hy - 14)
        ctx.close_path()
        fillstroke(ctx, col, 6, alpha)


def walk(person, ctx, t, d, x0, x1, y, action="walk", ease=False, **kw):
    """Walk/run from x0 to x1 over the shot. Facing follows the direction of travel, always."""
    k = clamp(t / max(d, 0.01))
    if ease:
        k = ease_in_out(k)
    x = x0 + (x1 - x0) * k
    facing = 1 if x1 >= x0 else -1
    kw.setdefault("stride", abs(x - x0))
    kw.setdefault("cycle", gait_cycle(person, abs(x1 - x0), d, action))
    person.draw(ctx, t, x, y, facing=facing, action=action, **kw)
    return x


def gait_cycle(person, dist, dur, action="walk"):
    """Screen length of one full gait cycle so the legs step at a natural cadence for the speed.
    Slow movers take short steps (never fast tiny shuffles, never slow giant ones)."""
    s = person.scale * person.L["h"] * 1.45
    full = (300.0 if action == "run" else 190.0) * s
    if action == "balance":
        full *= 0.6                                    # small careful steps
    speed = dist / max(dur, 0.01)
    lo, hi = (1.2, 1.9) if action == "walk" else (2.0, 2.8)   # cadence range, cycles per second
    f = max(lo, min(hi, speed / (0.7 * full)))
    return max(0.45 * full, min(full, speed / f))


def mini(ctx, x, y, s=1.0, col=GREY, on=True, mouth=1, a=1.0, t=0.0, seed=0):
    """Pictogram person for counts: round head, pill body, a tiny mouth (1 smile, 0 flat, -1 sad)."""
    bobv = 2 * math.sin(t * 2 + seed) if on else 0
    ctx.save()
    ctx.translate(x, y + bobv)
    ctx.scale(s, s)
    rrect(ctx, -22, -70, 44, 70, 20)
    fillstroke(ctx, col if on else mix(col, NIGHT, 0.55), 5, a)
    circle(ctx, 0, -96, 24)
    fillstroke(ctx, hexc("EAC6A0") if on else mix(hexc("EAC6A0"), NIGHT, 0.5), 5, a)
    for ex in (-8, 8):
        circle(ctx, ex, -99, 2.8)
        rgba(ctx, INK, a)
        ctx.fill()
    ctx.new_path()
    ctx.move_to(-7, -88)
    ctx.curve_to(-3, -88 + 5 * mouth, 3, -88 + 5 * mouth, 7, -88)
    outline(ctx, 2.6, a)
    ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- type
def label(ctx, s, x, y, size=64, col=WHITE, align="center", face="Fredoka", a=1.0, bold=True, shadow=True):
    if shadow:
        text(ctx, s, x + 3, y + 4, INK, a=a * 0.45, align=align, face=face, size=size, bold=bold)
    text(ctx, s, x, y, col, a=a, align=align, face=face, size=size, bold=bold)


def big(ctx, t, s, x, y, size=220, col=WHITE, at=0.0, align="center", a=1.0, ink=10):
    """Big number / word in Bebas with an ink outline, popping in at `at`."""
    if t < at:
        return
    k = pop(t, at, 0.4)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    for j in range(12):
        an = j * TAU / 12
        text(ctx, s, ink * math.cos(an), ink * math.sin(an), INK, a=a, align=align, face="Bebas Neue", size=size, bold=False)
    text(ctx, s, 0, 0, col, a=a, align=align, face="Bebas Neue", size=size, bold=False)
    ctx.restore()


def count(t, at, dur, v0, v1):
    return v0 + (v1 - v0) * ease_out(clamp((t - at) / dur))


SCREEN_SCALE = [1.0]   # set by the montage to engine.SCALE (2.0 at 4K)


def chapter(ctx, t, d, n, title, col=CORAL):
    """Chapter stamp in the corner, drawn in screen space over a shot."""
    k = ease_out(clamp(t / 0.5))
    out = 1 - ease_in_out(clamp((t - (d - 0.5)) / 0.5)) if d > 1.5 else 1
    a = k * out
    ctx.save()
    ctx.identity_matrix()                      # screen space: a reframe cut-in never crops the stamp
    ctx.scale(SCREEN_SCALE[0], SCREEN_SCALE[0])
    ctx.translate(90 - 300 * (1 - k), 90)
    rrect(ctx, 0, 0, 110, 110, 24)
    fillstroke(ctx, col, 7, a)
    text(ctx, str(n), 55, 86, WHITE, a=a, align="center", face="Bebas Neue", size=96, bold=False)
    wdt = text_width(ctx, title, face="Bebas Neue", size=64, bold=False) + 56
    rrect(ctx, 126, 18, wdt, 76, 20)
    fillstroke(ctx, INK, 6, a)
    text(ctx, title, 154, 76, WHITE, a=a, align="left", face="Bebas Neue", size=64, bold=False)
    ctx.restore()


# ---------------------------------------------------------------- light and backgrounds
def grad(ctx, top, bot, y0=0, y1=H):
    import cairo
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.rectangle(-200, y0 - 200, W + 400, y1 - y0 + 400)
    ctx.set_source(g)
    ctx.fill()


def glowc(ctx, x, y, r, col=AMBER, a=0.5):
    import cairo
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def vignette(ctx, strength=0.4):
    import cairo
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.38, W / 2, H / 2, H * 1.05)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.07, 0.05, 0.14, strength)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()


def stars(ctx, t, n=60, seed=5, ymax=520, a=0.9):
    rnd = random.Random(seed)
    for k in range(n):
        x, y = rnd.uniform(-100, W + 100), rnd.uniform(0, ymax)
        tw = 0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + k)
        circle(ctx, x, y, rnd.uniform(1.5, 3.5))
        rgba(ctx, WHITE, a * (0.3 + 0.7 * tw))
        ctx.fill()


def moon(ctx, t, x, y, r=60):
    glowc(ctx, x, y, r * 3.2, CREAM, 0.25)
    circle(ctx, x, y, r)
    fillstroke(ctx, CREAM, 6)
    circle(ctx, x + r * 0.35, y - r * 0.2, r * 0.82)
    rgba(ctx, mix(NIGHT, NIGHT2, 0.5))
    ctx.fill()


def night_sky(ctx, t, top=NIGHT, bot=DUSK):
    grad(ctx, top, bot)
    stars(ctx, t)


def day_sky(ctx, t, top=hexc("8FD3FF"), bot=hexc("FFE9C7")):
    grad(ctx, top, bot)
    for k in range(4):
        x = (k * 560 + t * 16) % (W + 500) - 250
        y = 130 + 60 * math.sin(k * 2.3)
        for dx, r in ((0, 46), (50, 60), (104, 44), (150, 34)):
            circle(ctx, x + dx, y + (8 if dx in (0, 150) else 0), r)
            rgba(ctx, WHITE, 0.92)
            ctx.fill()


def skyline(ctx, t, y=760, seed=3, col=None, lit=0.45, hi=()):
    """A row of apartment blocks with lit windows. hi = [(building index, col, row, colour)] special windows."""
    rnd = random.Random(seed)
    col = col or mix(NIGHT, INK, 0.35)
    x, k = -60, 0
    boxes = []
    while x < W + 60:
        w = rnd.randint(170, 280)
        h = rnd.randint(260, 560)
        rrect(ctx, x, y - h, w, h + 400, 6)
        fillstroke(ctx, col, 6)
        cols, rows = max(2, w // 62), max(3, h // 84)
        for r in range(rows):
            for c in range(cols):
                wx, wy = x + 22 + c * ((w - 44) / cols), y - h + 30 + r * 80
                on = rnd.random() < lit
                fl = 0.75 + 0.25 * math.sin(t * rnd.uniform(0.5, 2) + c + r)
                rrect(ctx, wx, wy, 34, 46, 5)
                rgba(ctx, AMBER if on else mix(col, WHITE, 0.08), fl if on else 1)
                ctx.fill()
                boxes.append((k, c, r, wx, wy))
        x += w + rnd.randint(8, 30)
        k += 1
    for (bk, bc, br, colr) in hi:
        for k2, c, r, wx, wy in boxes:
            if (k2, c, r) == (bk, bc, br):
                glowc(ctx, wx + 17, wy + 23, 120, colr, 0.6)
                rrect(ctx, wx - 3, wy - 3, 40, 52, 6)
                fillstroke(ctx, colr, 5)
    return boxes


def room(ctx, t, wall=DUSK, floor=WOOD2, floor_y=840, window=True, wx=1380, night=True, lamp=None, poster=None):
    """A bedroom: wall, floor, window with moon or sun, optional lamp (x) and poster colours."""
    ctx.rectangle(-200, -200, W + 400, floor_y + 200)
    rgba(ctx, wall)
    ctx.fill()
    ctx.rectangle(-200, floor_y, W + 400, H - floor_y + 200)
    rgba(ctx, floor)
    ctx.fill()
    line(ctx, [(-200, floor_y), (W + 200, floor_y)], 8, INK)
    if window:
        rrect(ctx, wx, 170, 330, 380, 14)
        rgba(ctx, NIGHT if night else hexc("9FDCFF"))
        ctx.fill_preserve()
        outline(ctx, 10)
        ctx.stroke()
        if night:
            ctx.save()
            rrect(ctx, wx, 170, 330, 380, 14)
            ctx.clip()
            stars(ctx, t, 30, 8, 560, 0.8)
            moon(ctx, t, wx + 230, 270, 38)
            ctx.restore()
        line(ctx, [(wx + 165, 170), (wx + 165, 550)], 8, INK)
        line(ctx, [(wx, 360), (wx + 330, 360)], 8, INK)
        rrect(ctx, wx - 20, 548, 370, 24, 8)
        fillstroke(ctx, mix(wall, WHITE, 0.3), 6)
    if poster:
        for k, c in enumerate(poster):
            rrect(ctx, 150 + k * 250, 200 + 30 * (k % 2), 190, 250, 8)
            fillstroke(ctx, c, 7)
            circle(ctx, 245 + k * 250, 320 + 30 * (k % 2), 50)
            fillstroke(ctx, mix(c, WHITE, 0.5), 5)
    if lamp is not None:
        glowc(ctx, lamp, 470, 420, AMBER, 0.45)
        line(ctx, [(lamp, floor_y), (lamp, 520)], 10, INK)
        ctx.new_path()
        ctx.move_to(lamp - 70, 520)
        ctx.line_to(lamp + 70, 520)
        ctx.line_to(lamp + 44, 420)
        ctx.line_to(lamp - 44, 420)
        ctx.close_path()
        fillstroke(ctx, AMBER, 7)
        ellipse(ctx, lamp, floor_y, 60, 12)
        fillstroke(ctx, INK, 4)


def bed(ctx, x, y, w=520, col=BLUE):
    rrect(ctx, x, y - 70, w, 80, 18)
    fillstroke(ctx, col, 7)
    rrect(ctx, x - 20, y - 190, 40, 200, 12)
    fillstroke(ctx, WOOD, 7)
    rrect(ctx, x + 14, y - 112, 130, 52, 20)
    fillstroke(ctx, WHITE, 6)
    for lx in (x + 10, x + w - 30):
        rrect(ctx, lx, y + 6, 22, 34, 5)
        fillstroke(ctx, WOOD2, 5)


def sofa(ctx, x, y, w=460, col=CORAL):
    rrect(ctx, x, y - 190, w, 150, 30)
    fillstroke(ctx, mix(col, INK, 0.15), 7)
    rrect(ctx, x - 26, y - 120, 60, 130, 22)
    fillstroke(ctx, col, 7)
    rrect(ctx, x + w - 34, y - 120, 60, 130, 22)
    fillstroke(ctx, col, 7)
    rrect(ctx, x + 14, y - 84, w - 28, 70, 20)
    fillstroke(ctx, col, 7)


def cafe(ctx, t, day=True, floor_y=850, counter=True):
    """Coffee shop interior: warm wall, big window, hanging lamps, counter with a machine."""
    ctx.rectangle(-200, -200, W + 400, floor_y + 200)
    rgba(ctx, hexc("F3D9B1") if day else hexc("6E5A8A"))
    ctx.fill()
    ctx.rectangle(-200, floor_y, W + 400, 500)
    rgba(ctx, WOOD)
    ctx.fill()
    for k in range(-2, 12):
        line(ctx, [(k * 200 + 40, floor_y), (k * 200 - 60, H + 60)], 4, WOOD2, 0.6)
    line(ctx, [(-200, floor_y), (W + 200, floor_y)], 8, INK)
    # window
    rrect(ctx, 1180, 150, 620, 520, 18)
    if day:
        rgba(ctx, hexc("BFE6FF"))
    else:
        rgba(ctx, NIGHT)
    ctx.fill_preserve()
    outline(ctx, 12)
    ctx.stroke()
    ctx.save()
    rrect(ctx, 1180, 150, 620, 520, 18)
    ctx.clip()
    for k in range(5):
        x = 1160 + k * 150
        h = 180 + 70 * math.sin(k * 1.9)
        rrect(ctx, x, 670 - h, 120, h, 4)
        rgba(ctx, mix(hexc("9BB7D4"), WHITE, 0.3) if day else NIGHT2)
        ctx.fill()
    # a passer-by silhouette drifting past the glass
    px = 1180 + ((t * 70) % 800) - 80
    circle(ctx, px, 540, 22)
    rgba(ctx, mix(hexc("7C93AE"), INK, 0.2), 0.8)
    ctx.fill()
    rrect(ctx, px - 20, 562, 40, 120, 14)
    ctx.fill()
    ctx.restore()
    line(ctx, [(1490, 150), (1490, 670)], 10, INK)
    # lamps
    for k, lx in enumerate((360, 760, 1100)):
        sw = 10 * math.sin(t * 1.1 + k)
        line(ctx, [(lx, -10), (lx + sw, 150)], 5, INK)
        glowc(ctx, lx + sw, 200, 240, AMBER, 0.35)
        ctx.new_path()
        ctx.move_to(lx + sw - 50, 200)
        ctx.line_to(lx + sw + 50, 200)
        ctx.line_to(lx + sw + 26, 140)
        ctx.line_to(lx + sw - 26, 140)
        ctx.close_path()
        fillstroke(ctx, CORAL, 6)
    if counter:
        rrect(ctx, -40, 560, 520, 300, 12)
        fillstroke(ctx, WOOD2, 8)
        rrect(ctx, -60, 536, 560, 40, 10)
        fillstroke(ctx, hexc("EAD7B5"), 7)
        rrect(ctx, 80, 400, 170, 140, 14)
        fillstroke(ctx, GREY, 7)
        circle(ctx, 165, 450, 22)
        fillstroke(ctx, INK, 4)
        for k in range(3):
            steam(ctx, t + k, 130 + k * 30, 390, 0.7)
        # menu board
        rrect(ctx, 60, 130, 360, 180, 10)
        fillstroke(ctx, INK, 7)
        for k in range(4):
            line(ctx, [(90, 170 + k * 34), (90 + 180 + 60 * math.sin(k * 2.1), 170 + k * 34)], 6, CREAM, 0.8)
            line(ctx, [(350, 170 + k * 34), (392, 170 + k * 34)], 6, AMBER, 0.9)


def steam(ctx, t, x, y, s=1.0, col=WHITE):
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1
        yy = y - ph * 110 * s
        xx = x + 14 * s * math.sin(ph * 6 + k)
        circle(ctx, xx, yy, (8 + 10 * ph) * s)
        rgba(ctx, col, 0.5 * (1 - ph))
        ctx.fill()


def table(ctx, x, y, w=260, top=None):
    line(ctx, [(x, y), (x, y + 150)], 16, INK)
    line(ctx, [(x, y), (x, y + 150)], 8, WOOD2)
    ellipse(ctx, x, y + 150, 70, 12)
    fillstroke(ctx, WOOD2, 5)
    rrect(ctx, x - w / 2, y - 22, w, 30, 12)
    fillstroke(ctx, top or hexc("EAD7B5"), 7)


def chair(ctx, x, y, facing=1, col=WOOD2):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(facing, 1)
    line(ctx, [(-40, -150), (-40, 0)], 12, INK)
    line(ctx, [(-40, -150), (-40, 0)], 6, col)
    line(ctx, [(46, -84), (46, 0)], 12, INK)
    line(ctx, [(46, -84), (46, 0)], 6, col)
    rrect(ctx, -52, -96, 110, 22, 8)
    fillstroke(ctx, col, 6)
    rrect(ctx, -54, -250, 24, 160, 8)
    fillstroke(ctx, col, 6)
    ctx.restore()


def laptop(ctx, t, x, y, s=1.0, facing=1, sticker=None, screen=SKYB):
    """Open laptop on a surface; (x, y) = centre of its base. sticker = colour of the lid sticker."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * facing, s)
    rrect(ctx, -90, -8, 180, 16, 6)
    fillstroke(ctx, GREY, 6)
    ctx.new_path()
    ctx.move_to(-80, -8)
    ctx.line_to(-104, -130)
    ctx.line_to(60, -130)
    ctx.line_to(84, -8)
    ctx.close_path()
    fillstroke(ctx, mix(GREY, WHITE, 0.3), 7)
    if sticker is not None:
        circle(ctx, -14, -72, 26)
        fillstroke(ctx, sticker, 5)
        ctx.new_path()
        ctx.move_to(-26, -72)
        for k in range(1, 9):
            ctx.line_to(-26 + k * 3, -72 + (10 if k % 2 else -10))
        outline(ctx, 3.5)
        ctx.stroke()
    ctx.restore()


def phone(ctx, x, y, s=1.0, rot=0.0, body=INK, screen=None):
    """A big phone; returns nothing. Draw the screen content yourself inside screen_clip()."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    rrect(ctx, -170, -340, 340, 680, 46)
    fillstroke(ctx, body, 10)
    rrect(ctx, -150, -316, 300, 632, 30)
    rgba(ctx, screen or WHITE)
    ctx.fill()
    rrect(ctx, -44, -310, 88, 22, 11)
    rgba(ctx, body)
    ctx.fill()
    ctx.restore()


class screen_clip:
    """with screen_clip(ctx, x, y, s, rot): draw in phone-screen space, origin at the screen centre,
    the screen is 300 x 632 units."""
    def __init__(self, ctx, x, y, s=1.0, rot=0.0):
        self.ctx, self.a = ctx, (x, y, s, rot)

    def __enter__(self):
        x, y, s, rot = self.a
        self.ctx.save()
        self.ctx.translate(x, y)
        self.ctx.rotate(rot)
        self.ctx.scale(s, s)
        rrect(self.ctx, -150, -316, 300, 632, 30)
        self.ctx.clip()
        return self

    def __exit__(self, *a):
        self.ctx.restore()


def face_icon(ctx, x, y, r, skin, hair, mouth=1, seed=0, a=1.0, long_hair=False):
    """Profile-picture face for cards and feeds."""
    if long_hair:
        rrect(ctx, x - r * 1.05, y - r * 0.6, r * 2.1, r * 2.0, r * 0.5)
        rgba(ctx, hair, a)
        ctx.fill()
    circle(ctx, x, y, r)
    fillstroke(ctx, skin, max(3, r * 0.12), a)
    ctx.new_path()
    ctx.arc(x, y, r * 1.02, math.pi * 1.03, math.pi * 1.97)
    ctx.curve_to(x + r * 0.5, y - r * 0.6, x - r * 0.5, y - r * 0.7, x - r, y - r * 0.2)
    ctx.close_path()
    fillstroke(ctx, hair, max(3, r * 0.1), a)
    for ex in (-0.35, 0.35):
        circle(ctx, x + ex * r, y - r * 0.05, r * 0.09)
        rgba(ctx, INK, a)
        ctx.fill()
    ctx.new_path()
    ctx.move_to(x - r * 0.3, y + r * 0.38)
    ctx.curve_to(x - r * 0.1, y + r * (0.38 + 0.25 * mouth), x + r * 0.1, y + r * (0.38 + 0.25 * mouth), x + r * 0.3, y + r * 0.38)
    outline(ctx, max(2.5, r * 0.09), a)
    ctx.stroke()


def heart(ctx, x, y, s=1.0, col=CORAL, a=1.0, lw=6, broken=False):
    if s < 0.02:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(0, 30)
    ctx.curve_to(-70, -20, -40, -70, 0, -34)
    ctx.curve_to(40, -70, 70, -20, 0, 30)
    ctx.close_path()
    fillstroke(ctx, col, lw / s if s else lw, a)
    if broken:
        line(ctx, [(0, -34), (-12, -12), (8, 2), (-4, 18), (0, 30)], 5 / s, INK, a)
    ctx.restore()


def bubble(ctx, x, y, w, h, col=WHITE, tail=-1, a=1.0, lw=6):
    """Speech bubble with its tail on the left (-1) or right (+1) bottom."""
    rrect(ctx, x - w / 2, y - h / 2, w, h, min(h / 2, 34))
    fillstroke(ctx, col, lw, a)
    ctx.new_path()
    tx = x + tail * (w / 2 - 50)
    ctx.move_to(tx - 16, y + h / 2 - 3)
    ctx.line_to(tx + tail * 26, y + h / 2 + 30)
    ctx.line_to(tx + 16, y + h / 2 - 3)
    ctx.close_path()
    rgba(ctx, col, a)
    ctx.fill()
    line(ctx, [(tx - 16, y + h / 2), (tx + tail * 26, y + h / 2 + 30), (tx + 16, y + h / 2)], lw, INK, a)


def coin(ctx, x, y, r=34, a=1.0, spin=0.0):
    k = abs(math.cos(spin)) * 0.85 + 0.15
    ellipse(ctx, x, y, r * k, r)
    fillstroke(ctx, GOLD, 5, a)
    text(ctx, "$", x, y + r * 0.38, mix(GOLD, INK, 0.5), a=a * k, align="center", face="Bebas Neue", size=r * 1.2, bold=False)


def bill_note(ctx, x, y, s=1.0, rot=0.0, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    rrect(ctx, -70, -34, 140, 68, 8)
    fillstroke(ctx, MINT, 5, a)
    circle(ctx, 0, 0, 20)
    fillstroke(ctx, mix(MINT, WHITE, 0.4), 4, a)
    text(ctx, "$", 0, 13, TEAL, a=a, align="center", face="Bebas Neue", size=38, bold=False)
    ctx.restore()


def bars(ctx, t, vals, x, y, w, h, cols, labels=None, at=0.0, gap=40, unit="%", size=64, vmax=100):
    """Rising bars with their values on top. vals = list of numbers."""
    n = len(vals)
    bw = (w - gap * (n - 1)) / n
    for k, v in enumerate(vals):
        g = ease_out(clamp((t - at - k * 0.25) / 0.8))
        bh = h * v / vmax * g
        bx = x + k * (bw + gap)
        rrect(ctx, bx, y - bh, bw, bh + 6, 12)
        fillstroke(ctx, cols[k % len(cols)], 7)
        if g > 0.02:
            label(ctx, f"{v * g:.0f}{unit}", bx + bw / 2, y - bh - 22, size, WHITE, face="Bebas Neue", bold=False)
        if labels:
            label(ctx, labels[k], bx + bw / 2, y + 64, 40, WHITE)


def ring(ctx, t, x, y, r, frac, col=CORAL, back=None, at=0.0, lw=44):
    g = ease_out(clamp((t - at) / 1.0))
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw + 12)
    rgba(ctx, INK)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw)
    rgba(ctx, back or mix(NIGHT, WHITE, 0.15))
    ctx.stroke()
    ctx.new_path()
    ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + TAU * frac * g)
    ctx.set_line_width(lw)
    ctx.set_line_cap(1)
    rgba(ctx, col)
    ctx.stroke()
    return g


def spotlight(ctx, x, y, w=300, top=(None, -60), col=CREAM, a=0.22):
    tx = top[0] if top[0] is not None else x
    ctx.new_path()
    ctx.move_to(tx - 30, top[1])
    ctx.line_to(tx + 30, top[1])
    ctx.line_to(x + w, y)
    ctx.line_to(x - w, y)
    ctx.close_path()
    rgba(ctx, col, a)
    ctx.fill()
    ellipse(ctx, x, y, w, w * 0.16)
    rgba(ctx, col, a * 1.2)
    ctx.fill()


def confetti(ctx, t, n=60, seed=2, cols=(CORAL, MINT, GOLD, SKYB, ROSE)):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.uniform(0, W)
        sp = rnd.uniform(140, 320)
        y = (rnd.uniform(0, H) + t * sp) % (H + 60) - 30
        ctx.save()
        ctx.translate(x + 30 * math.sin(t * 2 + k), y)
        ctx.rotate(t * rnd.uniform(1, 4) + k)
        rrect(ctx, -9, -5, 18, 10, 3)
        rgba(ctx, cols[k % len(cols)], 0.9)
        ctx.fill()
        ctx.restore()


def bokeh(ctx, t, c1, c2, seed=1, n=14, col=WHITE, a=0.07):
    """Gradient background with slow drifting soft circles, so a stat shot is never still."""
    grad(ctx, c1, c2)
    rnd = random.Random(seed)
    for k in range(n):
        x = (rnd.uniform(0, W) + t * rnd.uniform(-18, 18)) % (W + 300) - 150
        y = (rnd.uniform(0, H) + t * rnd.uniform(-10, 10)) % (H + 300) - 150
        circle(ctx, x, y, rnd.uniform(40, 150))
        rgba(ctx, col, a)
        ctx.fill()


def stamp(ctx, t, s, x, y, at=0.0, col=CORAL, size=120, rot=-0.12):
    if t < at:
        return
    k = pop(t, at, 0.3)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(1 + (1 - k) * 1.5 if k < 1 else 1, 1 + (1 - k) * 1.5 if k < 1 else 1)
    wdt = text_width(ctx, s, face="Bebas Neue", size=size, bold=False) + 60
    rrect(ctx, -wdt / 2, -size * 0.62, wdt, size * 1.1, 16)
    rgba(ctx, WHITE, 0.92)
    ctx.fill_preserve()
    ctx.set_line_width(12)
    rgba(ctx, col)
    ctx.stroke()
    text(ctx, s, 0, size * 0.3, col, align="center", face="Bebas Neue", size=size, bold=False)
    ctx.restore()


def card(ctx, x, y, w, h, col=WHITE, r=24, a=1.0, lw=7, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    rrect(ctx, -w / 2 + 8, -h / 2 + 10, w, h, r)
    rgba(ctx, INK, 0.25 * a)
    ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, r)
    fillstroke(ctx, col, lw, a)
    ctx.restore()
