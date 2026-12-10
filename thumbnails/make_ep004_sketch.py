"""Ep. 004 (Why Gen Z isn't having kids) — packaging sketches BEFORE the script.
T1 NOT YET.     one big face (Maya) and an empty stroller with a huge price tag
T2 NO ROOM.     Dan and Maya in a tiny studio, a crib that does not fit through the door
T3 MAYBE NEVER? an empty nursery at night, a mobile turning, the couple in the doorway from behind
T4 AI + baby    (owner's angle: fear of the future) Maya holding a baby's sock, a giant AI eye in the window, "WHAT FUTURE?"
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "graphics", "motion"))
os.environ.setdefault("WHY_SCALE", "1")
import cairo
from engine import text, rrect
from kit02 import (INK, WHITE, CORAL, MINT, SKYB, GOLD, CREAM, NIGHT, NIGHT2, hexc, line, circle,
                   fillstroke, rgba, glowc, Char)

OUT = os.path.join(os.path.dirname(__file__), "ep004")
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
T = 1.7
DAN = Char("dan", seed=1, skin=hexc("F1C9A5"))
MAYA = Char("maya", seed=2, skin=hexc("B07A55"), hair=hexc("7A4528"), hair_style="pony")


def canvas():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720)
    c = cairo.Context(s)
    c.scale(1280 / W, 1280 / W)
    return s, c


def stroke_text(c, s, x, y, size, col, align="center", ink=14):
    for k in range(16):
        a = k * math.pi / 8
        text(c, s, x + ink * math.cos(a), y + ink * math.sin(a), INK, align=align, face="Bebas Neue", size=size, bold=False)
    text(c, s, x, y, col, align=align, face="Bebas Neue", size=size, bold=False)


def big_char(c, ch, x, y, s, **kw):
    c.save(); c.translate(x, y); c.scale(s, s); ch.draw(c, T, 0, 0, **kw); c.restore()


def stroller(c, x, y, s=1.0, col=None):
    col = col or hexc("7FB8E6")
    c.save(); c.translate(x, y); c.scale(s, s)
    # wheels
    for wx in (-110, 110):
        c.new_path(); c.arc(wx, 0, 52, 0, 2 * math.pi); fillstroke(c, hexc("3A3F5C"), 9)
        c.new_path(); c.arc(wx, 0, 16, 0, 2 * math.pi); fillstroke(c, CREAM, 6)
    # frame
    line(c, [(-110, 0), (-40, -110), (110, 0)], 12, INK)
    line(c, [(150, -170), (210, -320)], 14, INK)              # handle
    line(c, [(190, -320), (250, -320)], 16, INK)
    # basket
    c.new_path(); c.move_to(-190, -260); c.line_to(170, -260); c.curve_to(170, -80, 80, -60, 0, -60)
    c.curve_to(-120, -60, -190, -120, -190, -260); c.close_path(); fillstroke(c, col, 9)
    # hood
    c.new_path(); c.move_to(-190, -260); c.curve_to(-200, -420, -20, -440, 10, -260); c.close_path()
    fillstroke(c, CORAL, 9)
    for k in range(3):
        a = -190 + k * 60
        line(c, [(a + 20, -262), (a + 40, -390 + k * 25)], 5, INK)
    c.restore()


def price_tag(c, x, y, txt, ang=-0.12, s=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.new_path(); c.move_to(-40, -70); c.line_to(300, -70); c.line_to(300, 70); c.line_to(-40, 70); c.line_to(-100, 0)
    c.close_path(); fillstroke(c, GOLD, 9)
    c.new_path(); c.arc(-50, 0, 14, 0, 2 * math.pi); fillstroke(c, CREAM, 6)
    text(c, txt, 130, 30, INK, align="center", face="Bebas Neue", size=96, bold=False)
    c.restore()


def crib(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -230, -260, 460, 40, 10); fillstroke(c, hexc("E9C46A"), 8)
    rrect(c, -230, -40, 460, 40, 10); fillstroke(c, hexc("E9C46A"), 8)
    for k in range(9):
        bx = -200 + k * 50
        line(c, [(bx, -220), (bx, -40)], 9, INK)
    line(c, [(-230, -280), (-230, 40)], 18, INK); line(c, [(230, -280), (230, 40)], 18, INK)
    c.restore()


def save(s, name):
    p = os.path.join(OUT, name); s.write_to_png(p); print("wrote", p); return p


paths = []

# T1 NOT YET.
s, c = canvas()
c.rectangle(0, 0, W, H); c.set_source_rgb(*hexc("FFD23F")); c.fill()
glowc(c, 1350, 560, 700, WHITE, 0.45)
c.rectangle(0, 930, W, 150); c.set_source_rgb(*hexc("E0A866")); c.fill()
stroller(c, 1420, 900, 1.35)
price_tag(c, 1180, 330, "$303,418", ang=-0.18, s=1.0)
line(c, [(1150, 330), (1290, 560)], 5, INK)
big_char(c, MAYA, 470, 1560, 2.05, facing=1, action="chin", look=(1, -0.2), mouth="flat", brow="sad")
stroke_text(c, "NOT YET.", 1450, 230, 230, WHITE)
paths.append(save(s, "ep004_sketch_T1_not_yet.png"))

# T2 NO ROOM.
s, c = canvas()
c.rectangle(0, 0, W, H); c.set_source_rgb(*hexc("2E2A5C")); c.fill()
rrect(c, 160, 180, 1000, 760, 18); fillstroke(c, hexc("F4E3C3"), 10)            # tiny room
rrect(c, 980, 380, 160, 560, 8); fillstroke(c, hexc("8A5632"), 9)              # door
c.rectangle(170, 840, 980, 100); c.set_source_rgb(*hexc("C9A27A")); c.fill()
big_char(c, DAN, 420, 930, 1.05, facing=1, action="head_hands", look=(1, 0), mouth="oh", brow="sad")
big_char(c, MAYA, 650, 930, 1.05, facing=1, action="shrug", look=(1, 0), mouth="flat", brow="up")
crib(c, 1380, 860, 1.25)
stroke_text(c, "NO ROOM.", 1460, 240, 210, CORAL)
paths.append(save(s, "ep004_sketch_T2_no_room.png"))

# T3 MAYBE NEVER?
s, c = canvas()
c.rectangle(0, 0, W, H); c.set_source_rgb(*hexc("9DB4E8")); c.fill()
c.rectangle(0, 900, W, 180); c.set_source_rgb(*hexc("D9B98F")); c.fill()
rrect(c, 640, 120, 640, 760, 10); fillstroke(c, hexc("FFF1D6"), 10)           # nursery wall
glowc(c, 960, 360, 560, hexc("FFE8A3"), 0.55)
crib(c, 960, 840, 1.0)
for k, col in enumerate((CORAL, MINT, GOLD, SKYB)):                          # mobile
    a = k * math.pi / 2 + 0.4
    line(c, [(960, 200), (960 + 120 * math.cos(a), 300)], 4, INK)
    c.new_path(); c.arc(960 + 120 * math.cos(a), 320, 22, 0, 2 * math.pi); fillstroke(c, col, 5)
big_char(c, DAN, 470, 1080, 1.15, facing=1, action="idle", look=(1, 0), mouth="flat")
big_char(c, MAYA, 1450, 1080, 1.15, facing=-1, action="chin", look=(-1, 0), mouth="sad", brow="up")
stroke_text(c, "MAYBE NEVER?", 960, 1020, 170, WHITE)
paths.append(save(s, "ep004_sketch_T3_maybe_never.png"))

# T4 WHAT FUTURE? (owner's AI angle)
s, c = canvas()
c.rectangle(0, 0, W, H); c.set_source_rgb(*hexc("12162E")); c.fill()
rrect(c, 980, 120, 820, 620, 16); fillstroke(c, hexc("0B2F33"), 12)            # window
glowc(c, 1390, 430, 520, MINT, 0.55)
c.new_path(); c.save(); c.translate(1390, 430); c.scale(1.9, 1)
c.arc(0, 0, 150, 0, 2 * math.pi); c.restore(); fillstroke(c, hexc("E8FFF6"), 10)
c.new_path(); c.arc(1390, 430, 110, 0, 2 * math.pi); fillstroke(c, MINT, 8)
c.new_path(); c.arc(1390, 430, 45, 0, 2 * math.pi); rgba(c, INK); c.fill()
big_char(c, MAYA, 520, 1560, 2.0, facing=1, action="hold", look=(1, -0.3), mouth="oh", brow="sad")
stroke_text(c, "WHAT FUTURE?", 1390, 990, 190, GOLD)
paths.append(save(s, "ep004_sketch_T4_what_future.png"))
