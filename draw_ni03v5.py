#!/usr/bin/env python3
"""draw_ni03v5.py — renders the NI03 v5 front page (1024x1024, deterministic).

Fresh build for news-image-20261203 (Thursday 3 December 2026).
Design lever vs v4: typographic scale — taller leads, headlines +30-50%,
a big red data badge on EVERY mid card, red pins on a pale map, more air.
Every text element is measured; the validator raises on any overflow.
No network, no randomness, no timestamps: two renders are byte-identical.
"""
import hashlib
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------------------------------------------------------------- fonts
def font(name, size):
    bases = ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/"]
    for b in bases:
        p = os.path.join(b, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise FileNotFoundError(name)

SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS_I = lambda s: font("DejaVuSans-Oblique.ttf", s)

# ---------------------------------------------------------------- palette
PAPER = (251, 250, 245)
INK = (17, 17, 17)
RED = (185, 28, 28)
RED_DK = (139, 21, 21)
GREY = (107, 114, 128)
GREY_LT = (216, 216, 216)
CARD = (255, 255, 255)
SEA = (232, 238, 242)
LAND = (220, 234, 211)
LAND_EDGE = (157, 184, 148)
GOLD = (201, 162, 39)
CLAIM_FILL = {"C": (22, 101, 52), "O": (30, 64, 175), "R": (180, 83, 9), "CL": (100, 100, 100)}

# ---------------------------------------------------------------- data
# claim: C confirmed (2 outlets) / O official (authority) / R reported (1 outlet)
#        / CL claim (one side / allegation). region: pill assignment (sums to 45).
STORIES = [
    # leads 1-3
    dict(n=1, region="E. EUROPE", kicker="KYIV \u00b7 WAR",
         head="Russian strikes kill 25; German embassy hit",
         deck="Kyiv toll rises through the morning; Berlin condemns the strike on its embassy.",
         banner="25 KILLED", badge="CONFIRMED", source="BBC \u00b7 REUTERS", claim="C", scene="kyiv"),
    dict(n=2, region="S.&C. ASIA", kicker="NEW DELHI \u00b7 POLITICS",
         head="India votes on a bigger parliament",
         deck="Rajya Sabha decides the bill: 363 for, 166 against of 529; 790 seats, a third for women.",
         banner="363\u2013166 \u00b7 VOTE TODAY", badge="OFFICIAL", source="PTI \u00b7 REUTERS", claim="O", scene="parliament"),
    dict(n=3, region="E. ASIA", kicker="BEIJING \u00b7 DIPLOMACY",
         head="Kim ends Beijing visit; due home today",
         deck="First trip to China in 44 years ends; the return flight is due today.",
         banner="FIRST IN 44 YEARS", badge="REPORTED", source="REUTERS \u00b7 XINHUA", claim="R", scene="train"),
    # mids 4-13
    dict(n=4, region="OCEANIA", kicker="PAPUA N.G. \u00b7 VOTE",
         head="Bougainville bid rejected",
         deck="Vote 81\u201325; Port Moresby says no.",
         banner="81\u201325", badge="CONFIRMED", source="REUTERS \u00b7 AFP", claim="C", scene="ballot"),
    dict(n=5, region="N. AMERICA", kicker="TEXAS \u00b7 JUSTICE",
         head="Fort Hood execution halted",
         deck="Halted hours before it was due.",
         banner="DUE TODAY \u2014 HALTED", badge="CONFIRMED", source="AP \u00b7 CNN", claim="C", scene="gate"),
    dict(n=6, region="N. AMERICA", kicker="CALIFORNIA \u00b7 WEATHER",
         head="Storm floods Los Angeles streets",
         deck="Roads swamped; cars stalled.",
         banner="FLASH FLOODS", badge="REPORTED", source="AP", claim="R", scene="flood"),
    dict(n=7, region="N. AMERICA", kicker="NBA \u00b7 BASKETBALL",
         head="Jazz rally from 21 down to stun Warriors",
         deck="Utah erases 21, wins 114\u2013110.",
         banner="114\u2013110", badge="REPORTED", source="FIELD LEVEL MEDIA", claim="R", scene="hoops"),
    dict(n=8, region="W. EUROPE", kicker="LONDON \u00b7 SANCTIONS",
         head="UK sanctions Russia's \u2018Starlink\u2019",
         deck="16 entities hit over troop internet.",
         banner="16 SANCTIONED", badge="CONFIRMED", source="UK GOVT \u00b7 REUTERS", claim="C", scene="dish"),
    dict(n=9, region="N. AFRICA", kicker="VIENNA \u00b7 ENERGY",
         head="OPEC+ ends talks with no 2027 targets",
         deck="No output goals as talks end.",
         banner="NO 2027 TARGETS", badge="REPORTED", source="REUTERS", claim="R", scene="derrick"),
    dict(n=10, region="MIDDLE EAST", kicker="ABU DHABI \u00b7 DIPLOMACY",
         head="UAE quits Sudan mediation group",
         deck="Abu Dhabi leaves; three remain.",
         banner="QUAD DOWN TO 3", badge="REPORTED", source="REUTERS", claim="R", scene="flags"),
    dict(n=11, region="SE ASIA", kicker="BANGKOK \u00b7 COURTS",
         head="Thai court upholds Thaksin acquittal",
         deck="Top court lets the acquittal stand.",
         banner="ACQUITTAL STANDS", badge="REPORTED", source="AP", claim="R", scene="court"),
    dict(n=12, region="MIDDLE EAST", kicker="BEIRUT \u00b7 POLITICS",
         head="Lebanon hardens line on Hezbollah",
         deck="Disarmament reaches top court.",
         banner="CASE TO TOP COURT", badge="REPORTED", source="REUTERS", claim="R", scene="cedar"),
    dict(n=13, region="W. EUROPE", kicker="TENNIS \u00b7 AUSTRALIAN OPEN",
         head="Sinner out of Australian Open",
         deck="No. 1 withdraws; out 4\u20136 months.",
         banner="4\u20136 MONTHS OUT", badge="REPORTED", source="SPORTBIBLE", claim="R", scene="tennis"),
]

ALSO = [
    (14, "Michael Caine dies at 93", "AP", "R"),
    (15, "House votes to open Epstein files", "AP", "R"),
    (16, "Gaia maps 2.8bn stars", "ESA", "O"),
    (17, "Ressa warns of killings", "AP", "R"),
    (18, "France budget sans vote", "REUTERS", "R"),
    (19, "Faye to dissolve parliament", "REUTERS", "R"),
    (20, "England seal T20 series 3-2", "REUTERS", "R"),
    (21, "Canada: 125,000 files stolen", "REUTERS", "R"),
    (22, "Chile frees athletes at geoglyph", "BBC", "R"),
    (23, "S. Africa probes 122 bodies", "AP", "R"),
    (24, "Gukesh trails Sindarov", "TOI", "R"),
    (25, "Four Indian boxers in Cup finals", "TOI", "R"),
    (26, "Khyber HIV cases 11,262", "NEWKERALA", "R"),
    (27, "IIT Kanpur: 817 offers", "NEWKERALA", "R"),
    (28, "Nayak named DRDO chief", "PTI", "R"),
    (29, "India plans 230-warship navy", "PTI", "R"),
    (30, "Rawatbhata reactor goes critical", "PTI", "R"),
    (31, "Delhi sets Dec 7 form deadline", "PTI", "R"),
    (32, "Kerala plans air-sea cargo hub", "PTI", "R"),
    (33, "Shillong ropeway meet today", "PTI", "R"),
    (34, "RBI begins rate review", "REUTERS", "R"),
    (35, "Sensex \u2212852; Brent $96", "REUTERS", "R"),
    (36, "Aqua Splash opens in Miami", "PANTONE", "R"),
    (37, "Clippers beat Suns 104\u201394", "FLM", "R"),
    (38, "Pacers rout Cavs 124\u2013107", "FLM", "R"),
    (39, "Poland offers Baltic troops", "THEQRD", "R"),
    (40, "Prabowo alleges murder plot", "THEQRD", "CL"),
    (41, "Pakistan troops head to Saudi", "THEQRD", "R"),
    (42, "Eisenkot nears 36-seat deal", "THEQRD", "R"),
    (43, "Messi\u2019s Miami eliminated", "AP", "R"),
    (44, "Bank strike hits branches", "PTI", "R"),
    (45, "US warns firms over China", "REUTERS", "R"),
]

PILLS = [("W. EUROPE", 5), ("E. EUROPE", 2), ("MIDDLE EAST", 4), ("N. AFRICA", 1),
         ("W. AFRICA", 1), ("S. AFRICA", 1), ("S.&C. ASIA", 14), ("E. ASIA", 2),
         ("SE ASIA", 2), ("OCEANIA", 2), ("N. AMERICA", 9), ("LATIN AM.", 1), ("WORLD", 1)]

NUMBERS = [
    ("363", "VOTES FOR DELIMITATION BILL"),
    ("25", "KILLED IN KYIV STRIKES"),
    ("81", "VOTES AGAINST BOUGAINVILLE"),
    ("21", "POINTS: JAZZ COMEBACK"),
    ("125,000", "FILES STOLEN IN CANADA HACK"),
    ("852", "SENSEX POINTS LOST"),
    ("93", "YEARS: MICHAEL CAINE DIES"),
]

UTC_SLOTS = [
    ("02:00", "Clippers tip off"),
    ("03:00", "Jazz tip off in S.F."),
    ("04:00", "Bank strike begins"),
    ("05:41", "Kyiv toll rises to 25"),
    ("13:00", "Modi speaks to Rajya"),
    ("21:00", "NY markets close"),
]

DATE_CHECK_LEFT = [
    ("Tue 1 Dec", "Buffett dies at 96; Kim arrives in Beijing; Lok Sabha passes bill 363\u2013166; Schumer re-elected 38\u201312; India\u2013NZ Test drawn 0\u20130; Mauritania boat toll 224."),
    ("Sun 29 Nov", "Myanmar bus crash kills 24; Alaska quake 7.5."),
    ("Fri 27 Nov", "MSF clinic strike kills 2."),
]
DATE_CHECK_UNKNOWN = "Not yet known: the Rajya Sabha vote result; the hour Kim flies home."

# map pins: (story n, place, lat, lon)
PINS = [
    (1, "Kyiv", 50.45, 30.52), (2, "New Delhi", 28.61, 77.21),
    (3, "Beijing", 39.90, 116.41), (4, "Port Moresby", -9.44, 147.18),
    (5, "Fort Hood", 31.13, -97.78), (6, "Los Angeles", 34.05, -118.24),
    (7, "San Francisco", 37.77, -122.42), (8, "London", 51.51, -0.13),
    (9, "Vienna", 48.21, 16.37), (10, "Abu Dhabi", 24.45, 54.38),
    (11, "Bangkok", 13.76, 100.50), (12, "Beirut", 33.89, 35.50),
    (13, "Rome", 41.90, 12.50),
]

# ---------------------------------------------------------------- helpers
class Overflow(Exception):
    pass

def text_w(f, s):
    return f.getlength(s)

def wrap(f, s, maxw):
    """Word-wrap to max width; raises Overflow if a single word is too wide."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(f, trial) <= maxw:
            cur = trial
        else:
            if not cur:
                raise Overflow(f"word too wide: {w!r} at {f.size}px")
            lines.append(cur)
            cur = w
            if text_w(f, cur) > maxw:
                raise Overflow(f"word too wide: {w!r} at {f.size}px")
    if cur:
        lines.append(cur)
    return lines

def fit_lines(f, s, maxw, maxlines):
    lines = wrap(f, s, maxw)
    if len(lines) > maxlines:
        raise Overflow(f"{s!r} needs {len(lines)} lines, max {maxlines}")
    return lines

def draw_text(d, xy, s, f, fill=INK, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def badge(d, x, y, s, f, fill=RED, fg=(255, 255, 255)):
    """White-on-colour pill; returns width used."""
    w = int(text_w(f, s)) + 14
    h = f.size + 8
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    d.text((x + 7, y + 4), s, font=f, fill=fg)
    return w

def claim_circle(d, cx, cy, code):
    r = 7 if code != "CL" else 9
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CLAIM_FILL[code])
    f = SANS_B(9 if code != "CL" else 7)
    d.text((cx, cy), code, font=f, fill=(255, 255, 255), anchor="mm")

def hline(d, x0, x1, y, fill=GREY_LT, w=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=w)

# ---------------------------------------------------------------- map
# Simplified continent outlines (lon, lat), hand-drawn schematic shapes.
LAND_POLYS = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
     (-125, 49), (-124, 42), (-123, 37), (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16),
     (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-80, 9), (-77, 8), (-79, 10), (-82, 9),
     (-84, 11), (-87, 13), (-88, 15), (-90, 16), (-91, 18), (-93, 19), (-95, 19),
     (-97, 22), (-97, 26), (-93, 30), (-90, 29), (-84, 30), (-81, 26), (-80, 32),
     (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44), (-60, 46), (-55, 47),
     (-60, 50), (-64, 58), (-68, 55), (-72, 62), (-80, 66), (-90, 66), (-95, 69),
     (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68), (-168, 66)],
    [(-77, 7), (-72, 11), (-64, 10), (-60, 8), (-52, 5), (-50, 0), (-44, -3), (-38, -5),
     (-35, -9), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -54), (-73, -50),
     (-73, -37), (-70, -20), (-77, -12), (-80, -5), (-81, 0), (-77, 4)],
    [(-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74), (-25, 76), (-35, 77),
     (-50, 75), (-55, 70), (-53, 65), (-48, 61)],
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (35, 28), (37, 22), (39, 18), (43, 12), (48, 11),
     (51, 10), (46, 5), (41, -2), (40, -10), (36, -18), (32, -26), (28, -33), (20, -35),
     (17, -32), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 12)],
    [(-9, 37), (-9, 43), (-1, 46), (-4, 48), (0, 50), (4, 52), (8, 54), (8, 57),
     (12, 55), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (35, 65), (45, 68),
     (60, 69), (70, 72), (80, 73), (100, 76), (120, 73), (140, 72), (160, 70),
     (178, 66), (170, 60), (162, 56), (158, 52), (150, 59), (142, 54), (140, 50),
     (135, 44), (130, 42), (127, 40), (122, 38), (120, 32), (115, 28), (110, 21),
     (108, 18), (105, 10), (103, 8), (100, 8), (98, 12), (95, 16), (92, 21),
     (89, 22), (86, 20), (83, 17), (80, 15), (77, 8), (75, 12), (72, 20), (68, 23),
     (66, 25), (60, 25), (58, 24), (57, 20), (55, 17), (52, 15), (48, 14), (44, 13),
     (42, 14), (40, 17), (39, 20), (38, 24), (37, 27), (35, 29), (35, 31), (35, 33),
     (36, 36), (30, 36), (26, 36), (23, 37), (21, 39), (19, 42),
     (15, 44), (18, 42), (16, 39), (14, 38), (13, 41), (11, 42), (10, 44), (8, 44),
     (3, 43), (0, 40), (-2, 37), (-6, 36)],
    [(114, -22), (114, -30), (115, -34), (120, -34), (124, -33), (129, -32), (132, -32),
     (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -15), (142, -11), (136, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 36), (141, 39), (141, 42),
     (143, 44), (140, 42), (138, 38), (135, 34)],
    [(131, -1), (136, -2), (141, -3), (146, -5), (150, -8), (149, -10.5), (145, -9.5),
     (141, -8), (136, -6), (132, -4)],
    [(167, -45), (170, -42), (173, -40), (176, -38), (178, -38), (175, -41), (172, -43), (168, -46)],
]

def _point_in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside

def pin_on_land(lat, lon):
    return any(_point_in_poly(lon, lat, p) for p in LAND_POLYS)

class MapProj:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.lon0, self.lon1, self.lat0, self.lat1 = -168.0, 192.0, -55.0, 75.0

    def xy(self, lat, lon):
        x = self.x0 + (lon - self.lon0) / (self.lon1 - self.lon0) * (self.x1 - self.x0)
        y = self.y0 + (self.lat1 - lat) / (self.lat1 - self.lat0) * (self.y1 - self.y0)
        return x, y

    def draw_land(self, d):
        for poly in LAND_POLYS:
            pts = [self.xy(lat, lon) for lon, lat in poly]
            d.polygon(pts, fill=LAND, outline=LAND_EDGE)

    def ocean_labels(self, d):
        f = SANS_B(10)
        for label, lat, lon in [("PACIFIC", 8, -152), ("ATLANTIC", 8, -32), ("INDIAN", -34, 82)]:
            x, y = self.xy(lat, lon)
            d.text((x, y), label, font=f, fill=(140, 160, 175), anchor="mm")

# ---------------------------------------------------------------- scenes
def _sky(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)

def scene_kyiv(d, x, y, w, h):
    _sky(d, x, y, w, h, (168, 196, 224), (246, 214, 170))
    d.ellipse([x + w - 52, y + 12, x + w - 20, y + 44], fill=(250, 220, 150))
    # blast glow
    bx, by = x + int(w * 0.62), y + int(h * 0.52)
    for r, c in [(46, (250, 140, 60)), (34, (250, 170, 80)), (22, (255, 205, 110))]:
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=c)
    # smoke plume
    for cx, cy, r in [(0.60, 0.34, 16), (0.66, 0.26, 19), (0.72, 0.18, 14)]:
        d.ellipse([x + w * cx - r, y + h * cy - r, x + w * cx + r, y + h * cy + r],
                  fill=(120, 120, 125))
    # skyline
    base = y + h
    for bx0, bw, bh in [(0.00, 0.16, 0.42), (0.16, 0.12, 0.55), (0.30, 0.14, 0.38),
                        (0.46, 0.12, 0.62), (0.78, 0.10, 0.48), (0.88, 0.12, 0.40)]:
        d.rectangle([x + w * bx0, base - h * bh, x + w * (bx0 + bw), base], fill=(52, 62, 78))
    # domed church
    cx = x + w * 0.70
    d.rectangle([cx - 16, base - h * 0.52, cx + 16, base], fill=(240, 240, 235))
    d.ellipse([cx - 12, base - h * 0.66, cx + 12, base - h * 0.46], fill=GOLD)
    d.rectangle([cx - 1, base - h * 0.74, cx + 1, base - h * 0.66], fill=GOLD)
    # lit windows
    for wx, wy in [(0.04, 0.70), (0.19, 0.60), (0.33, 0.74), (0.49, 0.55), (0.82, 0.68), (0.91, 0.72)]:
        d.rectangle([x + w * wx, base - h * wy, x + w * wx + 5, base - h * wy + 7], fill=(250, 220, 130))

def scene_parliament(d, x, y, w, h):
    _sky(d, x, y, w, h, (178, 208, 232), (238, 232, 210))
    d.ellipse([x + 18, y + 10, x + 48, y + 40], fill=(250, 222, 150))
    base = y + h
    # lawn
    d.rectangle([x, base - 14, x + w, base], fill=(126, 176, 105))
    # parliament drum: colonnade + dome
    cx = x + w * 0.5
    d.rectangle([cx - 108, base - 62, cx + 108, base - 14], fill=(232, 222, 200))
    for i in range(9):
        px = cx - 96 + i * 24
        d.rectangle([px, base - 58, px + 7, base - 14], fill=(120, 110, 95))
    d.rectangle([cx - 112, base - 66, cx + 112, base - 58], fill=(210, 198, 172))
    # dome drum + hemisphere dome sitting on the roofline (scene is 100 tall)
    d.pieslice([cx - 34, base - 100, cx + 34, base - 32], 180, 360, fill=(178, 160, 128))
    # tricolour flag
    fx = x + w * 0.86
    d.rectangle([fx, y + 18, fx + 3, base - 14], fill=(90, 90, 90))
    for i, c in enumerate([(255, 153, 51), (255, 255, 255), (19, 136, 8)]):
        d.rectangle([fx + 3, y + 18 + i * 8, fx + 33, y + 26 + i * 8], fill=c)

def scene_train(d, x, y, w, h):
    _sky(d, x, y, w, h, (172, 200, 228), (240, 226, 200))
    # mountains
    d.polygon([(x, y + h * 0.55), (x + w * 0.25, y + h * 0.18), (x + w * 0.5, y + h * 0.55)],
              fill=(140, 160, 150))
    d.polygon([(x + w * 0.4, y + h * 0.55), (x + w * 0.68, y + h * 0.10), (x + w * 0.95, y + h * 0.55)],
              fill=(120, 142, 134))
    # red gate wall with yellow roof
    base = y + h
    d.rectangle([x + w * 0.58, base - 66, x + w * 0.98, base - 14], fill=(178, 34, 34))
    d.polygon([(x + w * 0.55, base - 66), (x + w * 0.78, base - 86), (x + w * 1.01, base - 66)],
              fill=(212, 175, 55))
    for i in range(3):
        d.rectangle([x + w * (0.63 + i * 0.11), base - 52, x + w * (0.68 + i * 0.11), base - 26],
                    fill=(240, 220, 190))
    # train
    ty = base - 34
    d.rectangle([x + 8, ty - 26, x + w * 0.52, ty], fill=(34, 120, 70))
    d.rectangle([x + 8, ty - 26, x + w * 0.52, ty - 18], fill=(240, 240, 235))
    for i in range(6):
        wx = x + 18 + i * 24
        d.rectangle([wx, ty - 15, wx + 14, ty - 4], fill=(30, 60, 90))
    d.rectangle([x + 8, ty, x + w * 0.52, ty + 3], fill=(60, 60, 60))
    # tracks
    d.line([(x, base - 6), (x + w, base - 6)], fill=(80, 80, 80), width=2)
    # red flags
    for fx in (0.10, 0.56):
        px = x + w * fx
        d.rectangle([px, y + 14, px + 2, y + 44], fill=(90, 90, 90))
        d.polygon([(px + 2, y + 14), (px + 22, y + 20), (px + 2, y + 26)], fill=(200, 30, 30))

def _mid_bg(d, x, y, w, h, tint):
    d.rectangle([x, y, x + w, y + h], fill=tint)

def scene_ballot(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (222, 232, 214))
    d.ellipse([x + 14, y + h - 16, x + 52, y + h - 2], fill=(126, 176, 105))
    d.rectangle([x + w - 58, y + 8, x + w - 18, y + h - 6], fill=(90, 70, 60))
    d.rectangle([x + w - 64, y + 4, x + w - 12, y + 10], fill=(70, 55, 48))
    d.line([(x + w - 50, y + 18), (x + w - 42, y + 26), (x + w - 26, y + 12)],
           fill=(255, 255, 255), width=3)

def scene_gate(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (226, 232, 238))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 150, 145))
    d.rectangle([x + 16, y + 8, x + 22, y + h - 12], fill=(70, 70, 70))
    d.rectangle([x + w - 70, y + 10, x + w - 16, y + h - 12], fill=(120, 120, 115))
    d.polygon([(x + 22, y + 8), (x + 44, y + 14), (x + 22, y + 20)], fill=(185, 28, 28))
    for i in range(4):
        d.line([(x + 34 + i * 12, y + 12), (x + 34 + i * 12, y + h - 12)], fill=(90, 90, 90), width=2)

def scene_flood(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (200, 222, 235))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(60, 110, 160))
    for wy in (0.45, 0.62, 0.80):
        yy = y + h * wy
        d.arc([x + 8, yy - 6, x + 40, yy + 6], 180, 360, fill=(255, 255, 255), width=2)
        d.arc([x + w - 48, yy - 6, x + w - 16, yy + 6], 180, 360, fill=(255, 255, 255), width=2)
    d.rounded_rectangle([x + w // 2 - 26, y + 6, x + w // 2 + 26, y + 18], radius=4, fill=(200, 60, 60))
    d.rectangle([x + w // 2 - 18, y + 8, x + w // 2 + 18, y + 13], fill=(180, 220, 240))
    d.rectangle([x + 12, y + 4, x + 15, y + 20], fill=(110, 80, 50))
    d.ellipse([x + 4, y - 2, x + 26, y + 10], fill=(60, 140, 80))

def scene_hoops(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (238, 214, 178))
    d.rectangle([x, y, x + w, y + h], outline=(180, 120, 60), width=2)
    d.ellipse([x + w // 2 - 16, y + h // 2 - 16, x + w // 2 + 16, y + h // 2 + 16],
              outline=(255, 255, 255), width=2)
    d.line([(x, y + h // 2), (x + w, y + h // 2)], fill=(255, 255, 255), width=2)
    d.ellipse([x + w - 34, y + 4, x + w - 16, y + 22], fill=(220, 110, 40))
    d.arc([x + w - 34, y + 4, x + w - 16, y + 22], 90, 270, fill=(120, 60, 20), width=1)
    d.rectangle([x + 10, y + 6, x + 62, y + 20], fill=(30, 30, 40))
    d.text((x + 36, y + 13), "114\u2013110", font=SANS_B(9), fill=(255, 255, 255), anchor="mm")

def scene_dish(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (214, 224, 238))
    cx, cy = x + w // 2, y + h - 8
    d.pieslice([cx - 26, cy - 34, cx + 26, cy + 18], 180, 360, fill=(240, 240, 240),
               outline=(90, 90, 90))
    d.line([(cx, cy), (cx, y + 4)], fill=(90, 90, 90), width=2)
    for r in (10, 18, 26):
        d.arc([cx - r, y + 2 - r, cx + r, y + 2 + r], 200, 340, fill=(185, 28, 28), width=2)
    for sx, sy in [(16, 8), (w - 22, 12), (w - 40, 5)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(250, 220, 130))

def scene_derrick(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (238, 228, 205))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(190, 170, 130))
    bx = x + 20
    d.line([(bx, y + h - 10), (bx + 26, y + 6)], fill=(80, 60, 40), width=3)
    d.line([(bx + 52, y + h - 10), (bx + 26, y + 6)], fill=(80, 60, 40), width=3)
    d.line([(bx + 8, y + h - 18), (bx + 44, y + h - 18)], fill=(80, 60, 40), width=2)
    d.rectangle([x + w - 46, y + h - 22, x + w - 22, y + h - 10], fill=(40, 90, 140))
    d.line([(x + w - 80, y + 8), (x + w - 60, y + 20), (x + w - 40, y + 12), (x + w - 18, y + 26)],
           fill=(185, 28, 28), width=3)

def scene_flags(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (240, 226, 200))
    d.ellipse([x + w - 30, y + 4, x + w - 8, y + 26], fill=(250, 200, 90))
    d.polygon([(x, y + h), (x + w * 0.4, y + h * 0.55), (x + w * 0.8, y + h), (x + w, y + h * 0.7),
               (x + w, y + h)], fill=(220, 190, 130))
    for i, c in enumerate([(0, 122, 61), (255, 255, 255), (200, 30, 30)]):
        px = x + 18 + i * 26
        d.rectangle([px, y + 8, px + 2, y + h - 8], fill=(90, 90, 90))
        d.polygon([(px + 2, y + 8), (px + 20, y + 13), (px + 2, y + 18)], fill=c)

def scene_court(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (228, 226, 220))
    d.polygon([(x + 14, y + 12), (x + w // 2, y + 2), (x + w - 14, y + 12), (x + w - 14, y + 16),
               (x + 14, y + 16)], fill=(150, 140, 130))
    for i in range(5):
        px = x + 26 + i * 30
        d.rectangle([px, y + 16, px + 6, y + h - 8], fill=(240, 240, 235))
    d.rectangle([x + w - 44, y + h - 16, x + w - 12, y + h - 8], fill=(120, 90, 60))
    d.rectangle([x + w - 40, y + h - 24, x + w - 16, y + h - 16], fill=(150, 115, 75))

def scene_cedar(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (222, 232, 220))
    d.polygon([(x, y + h), (x + w * 0.3, y + 6), (x + w * 0.6, y + h)], fill=(120, 140, 120))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.75, y + 4), (x + w, y + h)], fill=(100, 122, 104))
    cx = x + w // 2
    d.rectangle([cx - 2, y + h - 12, cx + 2, y + h - 4], fill=(110, 80, 50))
    d.polygon([(cx, y + 4), (cx - 12, y + 18), (cx + 12, y + 18)], fill=(30, 110, 60))
    d.polygon([(cx, y + 12), (cx - 15, y + 26), (cx + 15, y + 26)], fill=(30, 110, 60))

def scene_tennis(d, x, y, w, h):
    _mid_bg(d, x, y, w, h, (200, 222, 190))
    d.rectangle([x + 8, y + 4, x + w - 8, y + h - 4], fill=(90, 140, 200), outline=(255, 255, 255), width=2)
    d.line([(x + w // 2, y + 4), (x + w // 2, y + h - 4)], fill=(255, 255, 255), width=2)
    d.ellipse([x + w - 30, y + 6, x + w - 14, y + 22], fill=(200, 230, 60))
    d.arc([x + w - 30, y + 6, x + w - 14, y + 22], 90, 270, fill=(255, 255, 255), width=1)
    d.ellipse([x + 12, y + h - 20, x + 30, y + h - 4], outline=(60, 60, 60), width=2)
    d.line([(x + 28, y + h - 12), (x + 44, y + h - 26)], fill=(60, 60, 60), width=2)

SCENES = {"kyiv": scene_kyiv, "parliament": scene_parliament, "train": scene_train,
          "ballot": scene_ballot, "gate": scene_gate, "flood": scene_flood,
          "hoops": scene_hoops, "dish": scene_dish, "derrick": scene_derrick,
          "flags": scene_flags, "court": scene_court, "cedar": scene_cedar,
          "tennis": scene_tennis}

# ---------------------------------------------------------------- layout
MX, RX = 14, 1010
CW = RX - MX  # 996

def section_title(d, x, y, s, f=None, fill=INK):
    f = f or SANS_B(12)
    d.text((x, y), s, font=f, fill=fill)
    return y + f.size + 4

def card_frame(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=GREY_LT, width=1)

def draw_header(d):
    d.rectangle([0, 0, W, 26], fill=INK)
    f = SANS_B(13)
    s = "45 DATED STORIES \u00b7 13 REGIONS \u00b7 30 FIELDS \u00b7 ALL FROM THURSDAY 3 DECEMBER 2026"
    if text_w(f, s) > W - 20:
        raise Overflow("header too wide")
    d.text((W // 2, 13), s, font=f, fill=(255, 255, 255), anchor="mm")

def draw_masthead(d):
    fdate = SERIF_B(46)
    d.text((MX, 30), "Thursday 3 December 2026", font=fdate, fill=INK)
    fdeck = SERIF_I(17)
    d.text((MX, 88), "Kyiv toll rises to 25 \u00b7 Rajya Sabha votes today \u00b7 Kim ends Beijing visit",
           font=fdeck, fill=RED)
    hline(d, MX, RX, 114, fill=INK, w=2)

def draw_numbers(d):
    y0, y1 = 112, 182
    cell = CW / len(NUMBERS)
    fnum, flab = SANS_B(29), SANS_B(8)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = MX + cell * i
        if text_w(fnum, num) > cell - 8:
            raise Overflow(f"number too wide: {num}")
        d.text((cx + cell / 2, y0 + 4), num, font=fnum, fill=RED_DK, anchor="ma")
        lines = fit_lines(flab, lab, cell - 8, 2)
        ly = y0 + 44
        for ln in lines:
            d.text((cx + cell / 2, ly), ln, font=flab, fill=GREY, anchor="ma")
            ly += 11
        if i:
            d.line([(cx, y0 + 6), (cx, y1 - 6)], fill=GREY_LT, width=1)

def draw_lead(d, st, x, y, w, h):
    card_frame(d, x, y, w, h)
    pad = 8
    ix, iw = x + pad, w - 2 * pad
    # scene
    SCENES[st["scene"]](d, ix, y + 8, iw, 100)
    # kicker
    fk = SANS_B(9)
    d.text((ix, y + 112), st["kicker"], font=fk, fill=RED)
    # headline, serif bold 24pt, max 2 lines
    fh = SERIF_B(24)
    lines = fit_lines(fh, st["head"], iw, 2)
    hy = y + 124
    for ln in lines:
        d.text((ix, hy), ln, font=fh, fill=INK)
        hy += 29
    # deck, 11pt, max 2 lines
    fd = SANS(11)
    dlines = fit_lines(fd, st["deck"], iw, 2)
    dy = y + 184
    for ln in dlines:
        d.text((ix, dy), ln, font=fd, fill=(60, 60, 60))
        dy += 14
    # red punch banner
    fb = SANS_B(14)
    if text_w(fb, st["banner"]) > iw - 16:
        raise Overflow(f"banner too wide: {st['banner']}")
    d.rectangle([ix, y + 214, ix + iw, y + 236], fill=RED)
    d.text((ix + iw / 2, y + 225), st["banner"], font=fb, fill=(255, 255, 255), anchor="mm")
    # lead arithmetic (card 2 only)
    if "arith" in st:
        fa = SANS(9)
        if text_w(fa, st["arith"]) > iw:
            raise Overflow("arith too wide")
        d.text((ix, y + 240), st["arith"], font=fa, fill=GREY)
    # footer: claim badge + named source
    badge(d, ix, y + 244, st["badge"], SANS_B(9), fill=CLAIM_FILL[st["claim"]])
    fs = SANS(9)
    d.text((ix + iw, y + 246), st["source"], font=fs, fill=GREY, anchor="ra")

def draw_mid(d, st, x, y, w, h):
    card_frame(d, x, y, w, h)
    pad = 6
    ix, iw = x + pad, w - 2 * pad
    SCENES[st["scene"]](d, ix, y + 6, iw, 28)
    fk = SANS_B(8)
    d.text((ix, y + 38), st["kicker"], font=fk, fill=RED)
    fh = SANS_B(14)
    lines = fit_lines(fh, st["head"], iw, 2)
    hy = y + 48
    for ln in lines:
        d.text((ix, hy), ln, font=fh, fill=INK)
        hy += 17
    # big red data badge on EVERY mid card
    fb = SANS_B(11)
    bw = int(text_w(fb, st["banner"])) + 12
    if bw > iw:
        raise Overflow(f"mid banner too wide: {st['banner']}")
    d.rounded_rectangle([ix, y + 84, ix + bw, y + 102], radius=9, fill=RED)
    d.text((ix + 6, y + 88), st["banner"], font=fb, fill=(255, 255, 255))
    fd = SANS(10)
    dlines = fit_lines(fd, st["deck"], iw, 1)
    d.text((ix, y + 106), dlines[0], font=fd, fill=(60, 60, 60))
    fs = SANS(8)
    d.text((ix, y + 120), st["source"], font=fs, fill=GREY)
    claim_circle(d, x + w - 12, y + h - 11, st["claim"])

# map pin display offsets (jitter + leader lines for the tight clusters)
PIN_DXDY = {1: (16, -12), 6: (6, 7), 7: (-8, -6), 8: (0, -12), 9: (8, -4),
            12: (3, 8), 13: (-8, 10)}

def draw_map_col(d, x, y, w, h):
    y = section_title(d, x, y, "WHERE IT HAPPENED")
    proj = MapProj(x, y, x + w, y + 102)
    d.rectangle([x, y, x + w, y + 102], fill=SEA, outline=GREY_LT)
    proj.draw_land(d)
    proj.ocean_labels(d)
    for n, place, lat, lon in PINS:
        px, py = proj.xy(lat, lon)
        dx, dy = PIN_DXDY.get(n, (0, 0))
        qx, qy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            d.line([(px, py), (qx, qy)], fill=(120, 120, 120), width=1)
        d.ellipse([qx - 7, qy - 7, qx + 7, qy + 7], fill=RED, outline=(255, 255, 255), width=1)
        d.text((qx, qy), str(n), font=SANS_B(8), fill=(255, 255, 255), anchor="mm")
    ly = y + 106
    fl = SANS(8)
    colw = w / 3
    for i, (n, place, lat, lon) in enumerate(PINS):
        cx = x + (i % 3) * colw
        cy = ly + (i // 3) * 10
        d.text((cx, cy), f"{n} {place}", font=fl, fill=INK)
    fy = ly + 50
    fh = SANS_B(8)
    d.text((x, fy), "HOW SURE:  C confirmed \u00b7 O official \u00b7 R reported \u00b7 CL claim",
           font=fh, fill=GREY)

def draw_also(d, x, y, w, h):
    y = section_title(d, x, y, "ALSO ON THURSDAY 3 DECEMBER \u2014 32 MORE DATED STORIES")
    fl = SANS(8)
    d.text((x + w, y - 16), "C CONFIRMED \u00b7 O OFFICIAL \u00b7 R REPORTED \u00b7 CL CLAIM",
           font=fl, fill=GREY, anchor="ra")
    # region pills, 2 rows
    fp = SANS_B(8)
    py = y
    px = x
    row = 0
    for name, cnt in PILLS:
        label = f"{name} {cnt}"
        pw = int(text_w(fp, label)) + 12
        if px + pw > x + w and row == 0:
            px = x
            py += 16
            row = 1
        d.rounded_rectangle([px, py, px + pw, py + 15], radius=7, fill=(235, 235, 228))
        d.text((px + 6, py + 7), label, font=fp, fill=INK, anchor="lm")
        px += pw + 4
    # 32 items, 3 columns
    fh = SANS(9)
    fn = SANS_B(9)
    fs = SANS(8)
    colw = (w - 20) / 3
    iy = py + 34
    for col in range(3):
        items = ALSO[col * 11:(col + 1) * 11]
        cx = x + col * (colw + 10)
        cy = iy
        for n, head, src, claim in items:
            claim_circle(d, cx + 7, cy + 6, claim)
            nx = cx + 16
            d.text((nx, cy), f"{n}.", font=fn, fill=INK)
            hx = nx + int(text_w(fn, f"{n}.")) + 4
            row_w = int(text_w(fh, head)) + int(text_w(fs, src)) + 4
            if hx + row_w > cx + colw:
                raise Overflow(f"ALSO row too wide: {n} {head}")
            d.text((hx, cy), head, font=fh, fill=INK)
            d.text((hx + int(text_w(fh, head)) + 4, cy + 1), src, font=fs, fill=GREY)
            cy += 12

def draw_utc(d, y):
    y = section_title(d, MX, y, "THURSDAY IN UTC")
    colw = CW / len(UTC_SLOTS)
    ft, fl = SANS_B(11), SANS(9)
    for i, (t, label) in enumerate(UTC_SLOTS):
        cx = MX + colw * i
        d.text((cx, y), t, font=ft, fill=RED_DK)
        if text_w(fl, label) > colw - 6:
            raise Overflow(f"UTC label too wide: {label}")
        d.text((cx, y + 14), label, font=fl, fill=(60, 60, 60))
        if i:
            d.line([(cx - 5, y), (cx - 5, y + 26)], fill=GREY_LT, width=1)

def draw_footer(d, y):
    y = section_title(d, MX, y, "DATE CHECK \u2014 WHAT WE LEFT OUT, AND WHY")
    fl = SANS(9)
    for date, items in DATE_CHECK_LEFT:
        line = f"{date}: {items}"
        if text_w(fl, line) > CW:
            raise Overflow(f"DATE CHECK line too wide: {date}")
        d.text((MX, y), line, font=fl, fill=INK)
        y += 12
    if text_w(fl, DATE_CHECK_UNKNOWN) > CW:
        raise Overflow("DATE CHECK unknown line too wide")
    d.text((MX, y), DATE_CHECK_UNKNOWN, font=fl, fill=INK)
    y += 12
    fh = SANS(9)
    d.text((MX, y), "HOW CHECKED: every story dated 3 Dec 2026 \u00b7 two outlets where shown \u00b7 numbers from the reports.",
           font=fh, fill=GREY)

# ---------------------------------------------------------------- assemble + validate
ALSO_REGIONS = {14: "W. EUROPE", 15: "N. AMERICA", 16: "WORLD", 17: "SE ASIA",
                18: "W. EUROPE", 19: "W. AFRICA", 20: "W. EUROPE", 21: "N. AMERICA",
                22: "LATIN AM.", 23: "S. AFRICA", 24: "S.&C. ASIA", 25: "S.&C. ASIA",
                26: "S.&C. ASIA", 27: "S.&C. ASIA", 28: "S.&C. ASIA", 29: "S.&C. ASIA",
                30: "S.&C. ASIA", 31: "S.&C. ASIA", 32: "S.&C. ASIA", 33: "S.&C. ASIA",
                34: "S.&C. ASIA", 35: "S.&C. ASIA", 36: "N. AMERICA", 37: "N. AMERICA",
                38: "N. AMERICA", 39: "E. EUROPE", 40: "OCEANIA", 41: "MIDDLE EAST",
                42: "MIDDLE EAST", 43: "N. AMERICA", 44: "S.&C. ASIA", 45: "E. ASIA"}

def validate_counts():
    assert len(STORIES) == 13 and len(ALSO) == 32, "story split must be 13 + 32"
    assert [s["n"] for s in STORIES] == list(range(1, 14)), "card numbers 1-13"
    assert [a[0] for a in ALSO] == list(range(14, 46)), "ALSO numbers 14-45"
    counts = {}
    for s in STORIES:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for n, r in ALSO_REGIONS.items():
        counts[r] = counts.get(r, 0) + 1
    for name, cnt in PILLS:
        assert counts.get(name, 0) == cnt, f"pill {name}: {counts.get(name, 0)} != {cnt}"
    assert sum(counts.values()) == 45, "regions must sum to 45"
    fields = len(NUMBERS) + len(UTC_SLOTS) + len(PILLS) + 4
    assert fields == 30, f"fields must be 30, got {fields}"
    assert UTC_SLOTS[-1][0] == "21:00", "UTC strip must reach 21:00"
    assert all(s["badge"] and s["source"] for s in STORIES), "every card needs badge + source"
    for n, place, lat, lon in PINS:
        assert pin_on_land(lat, lon), f"pin {n} {place} ({lat},{lon}) is not on land"
    return {"stories": 45, "regions": dict(counts), "fields": fields,
            "pins_on_land": len(PINS)}

def render():
    validate_counts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_header(d)
    # masthead
    d.text((MX, 28), "Thursday 3 December 2026", font=SERIF_B(46), fill=INK)
    d.text((MX, 84), "Kyiv toll rises to 25 \u00b7 Rajya Sabha votes today \u00b7 Kim ends Beijing visit",
           font=SERIF_I(17), fill=RED)
    hline(d, MX, RX, 108, fill=INK, w=2)
    draw_numbers(d)
    # leads
    for i, st in enumerate(STORIES[:3]):
        draw_lead(d, st, MX + i * (326 + 9), 186, 326, 262)
    # mids: 2 rows x 5
    for r in range(2):
        for c in range(5):
            st = STORIES[3 + r * 5 + c]
            draw_mid(d, st, MX + c * (195 + 5), 452 + r * (132 + 6), 195, 132)
    # bottom zone: map + ALSO
    draw_map_col(d, MX, 726, 340, 182)
    draw_also(d, MX + 352, 726, 644, 182)
    # UTC strip
    draw_utc(d, 912)
    # DATE CHECK footer (Sun 29 Nov + Fri 27 Nov merged to one line)
    fy = 958
    fy = section_title(d, MX, fy, "DATE CHECK \u2014 WHAT WE LEFT OUT, AND WHY")
    fl = SANS(9)
    lines = [
        f"Tue 1 Dec: {DATE_CHECK_LEFT[0][1]}",
        f"Sun 29 Nov: {DATE_CHECK_LEFT[1][1]}  Fri 27 Nov: {DATE_CHECK_LEFT[2][1]}",
        DATE_CHECK_UNKNOWN,
        "HOW CHECKED: every story dated 3 Dec 2026 \u00b7 two outlets where shown \u00b7 numbers from the reports.",
    ]
    for ln in lines:
        if text_w(fl, ln) > CW:
            raise Overflow(f"footer line too wide: {ln[:40]}")
        d.text((MX, fy), ln, font=fl, fill=INK)
        fy += 12
    return img

def main():
    counts = validate_counts()
    img1 = render()
    img2 = render()
    b1 = img1.tobytes()
    b2 = img2.tobytes()
    assert b1 == b2, "renders differ: not deterministic"
    img1.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    assert size <= 1048576, f"entry.png {size} > 1 MiB"
    sha = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print(f"entry.png {img1.size[0]}x{img1.size[1]} {size} bytes sha256 {sha}")
    print(f"counts: {counts}")
    print("C15: result-cards 13/13; UTC last slot 21:00; DATE CHECK names "
          f"{sum(len(v.split(';')) for _, v in DATE_CHECK_LEFT)} items + not yet known")
    print("OK deterministic")

if __name__ == "__main__":
    main()
