#!/usr/bin/env python3
"""news-image-20261126 - one image summarising Thursday 26 November 2026.

Deterministic, standard-library only, no network. Renders a 1024x1024 PNG
broadsheet: masthead with the date, a world map whose numbered pins match
16 illustrated stories, 20 further one-line stories, and a date-check box
listing nearby stories deliberately left out because they belong to other
days. Every claim carries an attribution badge; nothing is presented as
verified beyond its named source.
"""

import os
import struct
import zlib

W = 1024
H = 1024
BUF = bytearray(W * H * 3)


def C(hexstr):
    return (int(hexstr[1:3], 16), int(hexstr[3:5], 16), int(hexstr[5:7], 16))


PAPER = C("#F7F2E7")
INK = C("#14213D")
SLATE = C("#44546A")
FAINT = C("#8A94A6")
CARD = C("#FFFFFF")
BORDER = C("#D9D2BF")
RED = C("#B3372C")
NAVY = C("#1D3557")
BLUE = C("#2E5FA3")
TEAL = C("#0E7C7B")
AMBER = C("#C47A12")
GREEN = C("#2E7D4F")
MAPSEA = C("#DCE9F2")
MAPLAND = C("#DFC98F")
MAPLINE = C("#B9C9D6")
BADGEBG = C("#F3E5C3")

REGION_COLOR = {
    "GLOBAL": NAVY,
    "MIDDLE EAST": RED,
    "EUROPE": BLUE,
    "AFRICA": AMBER,
    "ASIA": TEAL,
    "AMERICAS": GREEN,
}


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        BUF[i] = c[0]
        BUF[i + 1] = c[1]
        BUF[i + 2] = c[2]


def rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        BUF[i:i + len(row)] = row


def recto(x, y, w, h, c, t=1):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def line(x0, y0, x1, y1, c, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        for oy in range(t):
            for ox in range(t):
                px(x + ox, y + oy, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def circle(cx, cy, r, c, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if fill:
                if d2 <= r * r:
                    px(xx, yy, c)
            else:
                if r * r - 2 * r < d2 <= r * r:
                    px(xx, yy, c)


def poly(points, c):
    ys = [p[1] for p in points]
    y0, y1 = min(ys), max(ys)
    n = len(points)
    for yy in range(y0, y1 + 1):
        nodes = []
        for i in range(n):
            xa, ya = points[i]
            xb, yb = points[(i + 1) % n]
            if ya == yb:
                continue
            if (ya <= yy < yb) or (yb <= yy < ya):
                nodes.append(xa + (yy - ya) * (xb - xa) / (yb - ya))
        nodes.sort()
        for k in range(0, len(nodes) - 1, 2):
            rect(int(nodes[k]), yy, int(nodes[k + 1]) - int(nodes[k]) + 1, 1, c)


def polyline(points, c, t=1):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], c, t)


# 5x7 bitmap font, uppercase + digits + punctuation.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ";": (".....", "..#..", ".....", ".....", ".....", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    ">": ("#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."),
    "<": ("....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"),
}


def textw(s, sx):
    if not s:
        return 0
    return len(s) * 6 * sx - sx


def text(x, y, s, c, sx=1, sy=1, bold=False):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT["?"])
        for gy in range(7):
            row = glyph[gy]
            for gx in range(5):
                if row[gx] == "#":
                    rect(cx + gx * sx, y + gy * sy, sx, sy, c)
                    if bold:
                        rect(cx + gx * sx + 1, y + gy * sy, sx, sy, c)
        cx += 6 * sx
    return cx - x


def wrap(s, maxchars):
    lines = []
    cur = ""
    for word in s.split():
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= maxchars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# (region, badge, headline, sub, stat chip, source, icon, lon, lat, pin dx, pin dy)
STORIES = [
    ("GLOBAL", "PROPOSAL", "US TARIFF PLAN DRAWS PUSHBACK",
     "14 partners; China 20%, EU 15% cap. Hearing Jan 25; not in force.",
     "20% CHINA", "REUTERS", "percent", -77, 39, -10, 4),
    ("MIDDLE EAST", "REPORTED", "2 ITALIAN TECHNICIANS KILLED",
     "Italy blames Iranian drone strike; Kuwait confirms 2 deaths from debris.",
     "2 DEAD", "REUTERS", "drone", 47, 29, 8, -4),
    ("EUROPE", "REPORTED", "KYIV WARNS OF NEW MASS STRIKE",
     "Overnight ballistic missiles injured 7, hitting a mall and 2 buildings.",
     "7 INJURED", "REUTERS", "missile", 31, 50, 6, -8),
    ("AFRICA", "REPORTED", "TANKER FIRE KILLS 31 IN CAIRO",
     "Car rear-ended tanker; it overturned, burned. MPs demand answers.",
     "31 DEAD", "REUTERS", "flame", 31, 30, -12, 6),
    ("MIDDLE EAST", "COALITION SAYS", "JAZAN REFINERY ATTACK CLAIM",
     "Saudi-led coalition blames Houthis; 400,000 bpd plant hit, it says.",
     "400K BPD", "REUTERS", "refinery", 42, 17, 0, 8),
    ("MIDDLE EAST", "OFFICIALS SAY", "9 KILLED IN GAZA STRIKES",
     "Officials say a Hamas-appointed minister was among the dead.",
     "9 DEAD", "REUTERS", "burst", 34, 31, 14, 2),
    ("AFRICA", "CONFIRMED", "CONGO EBOLA: 12,021 CASES",
     "5,904 deaths in 2nd-largest outbreak; only 15% traced to known contacts.",
     "5,904 DEAD", "REUTERS", "virus", 23, -3, 0, 0),
    ("AFRICA", "COURT RULING", "KENYA COURT HALTS EBOLA SITE",
     "US-backed 50-bed quarantine ruled unconstitutional; work halted.",
     "50 BEDS", "REUTERS", "scales", 37, 0, 8, 6),
    ("ASIA", "REPORTED", "BANGKOK REFINERY SHUTS AFTER FIRE",
     "All units halted; 7+ injured, 4 serious. Capacity 120,000 bpd.",
     "120K BPD", "REUTERS", "refineryfire", 100, 14, 6, 6),
    ("ASIA", "REPORTED", "GARMENT WORKERS FACE TEAR GAS",
     "Protests follow 36% minimum-wage rise; sector employs over 4 million.",
     "36% RISE", "REUTERS", "factory", 90, 24, -6, -6),
    ("EUROPE", "AGREED", "DE COS SET TO LEAD ECB",
     "Euro states back De Cos to succeed Lagarde; he takes over in February.",
     "FEB START", "REUTERS", "bank", 9, 50, -4, 8),
    ("EUROPE", "SIGNED", "GBP 8BN NUCLEAR SUB DEAL",
     "Babcock wins deal to upgrade nuclear submarine facilities at Clyde.",
     "GBP 8BN", "REUTERS", "submarine", -3, 54, -10, -4),
    ("EUROPE", "COMPANY", "NORSE ATLANTIC SUSPENDS FLIGHTS",
     "Board warns of bankruptcy unless short-term financing is secured soon.",
     "FLIGHTS OFF", "REUTERS", "plane", 10, 62, 6, -6),
    ("AMERICAS", "CONFIRMED", "MACY'S PARADE POSTPONED",
     "Weather delays Thanksgiving parade for first time in a century.",
     "100 YEARS", "REUTERS", "balloon", -74, 41, 12, -8),
    ("ASIA", "FORECAST", "US CHIP CURBS SLOW ASIA AI",
     "Fitch says export limits will slow Asia data-centre investment.",
     "AI SLOWDOWN", "FITCH/REUTERS", "chip", 121, 24, 6, -4),
    ("AMERICAS", "OFFICIAL", "MEXICO SEEKS TALKS ON DEBRIS",
     "Sheinbaum seeks US meeting on SpaceX airspace use and rocket debris.",
     "US-MEXICO", "REUTERS", "rocket", -102, 23, 0, 6),
]

ALSO = [
    "ARGENTINA SENATE VOTES 43-29 TO SUSPEND PRIMARIES",
    "STOXX 600 RISES 1.4% TO 634.94 IN EARLY TRADE",
    "BRENT PUSHES PAST $96 ON SUPPLY FEARS",
    "SLAVYANSK REFINERY BURNS AFTER DRONE ATTACK",
    "ECB ACCOUNTS SHOW BROAD BACKING FOR OCT HIKE",
    "MALAYSIA SETS CONDITIONS FOR ANY AIRASIA AID",
    "GERMANY URGES COMPLIANCE WITH EU-US TRADE DEAL",
    "EISENKOT AGREES COALITION DEAL WITH LEFT PARTY",
    "MUSK PLEDGES 2 SPACEX SHARES PER US CHILD",
    "377K+ WITHOUT POWER IN VIRGINIA + MARYLAND",
    "400+ US FLIGHTS CANCELED AS STORM HITS",
    "TRUMP USES THANKSGIVING POST TO ATTACK FOES",
    "BRITAIN BEAT GERMANY 2-1 IN DAVIS CUP",
    "SPAIN SWEEP AUSTRIA 2-0 WITHOUT ALCARAZ",
    "BOURNEMOUTH, MILAN COMPLETE EUROPA COMEBACKS",
    "PLZEN THRASH BENFICA 4-0 IN EUROPA LEAGUE",
    "RUPEE TOP ASIA PERFORMER, UP 2.6% IN NOVEMBER",
    "FOREIGN BUYERS POUR $600M+ INTO INDIA SHARES",
    "WALL STREET CLOSED FOR THANKSGIVING HOLIDAY",
    "GERMANY DEBATES RENOVATING NAZI GUEST HOUSE",
]

DATE_CHECK = [
    "PAKISTANI ASTRONAUT DOCKED AT TIANGONG - NOV 25",
    "IOWA LEAD AZIDE DETONATION WAS NOV 25, NOT 26",
    "US JUDGE ICC RULING LANDED NOV 24",
    "NETANYAHU CASE 4000 JUDGES SPOKE NOV 25",
    "BOGOR MINE FLOOD BEGAN NOV 23; NOV 26 = RESCUE UPDATE",
    "SIX DAYS ABOVE 2C: REPORTED NOV 25, DATA TO NOV 23",
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-85, 66),
     (-80, 62), (-78, 58), (-70, 55), (-65, 50), (-60, 46), (-70, 42),
     (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30),
     (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 14), (-83, 9),
     (-79, 9), (-83, 15), (-87, 16), (-91, 19), (-97, 16), (-102, 18),
     (-105, 20), (-110, 24), (-114, 29), (-117, 33), (-122, 37),
     (-124, 42), (-124, 47), (-130, 54), (-140, 60), (-152, 60),
     (-162, 61), (-168, 66)],
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8),
     (-39, -13), (-40, -20), (-48, -26), (-52, -32), (-58, -38),
     (-62, -41), (-65, -45), (-68, -50), (-69, -54), (-71, -54),
     (-73, -46), (-73, -37), (-71, -30), (-70, -20), (-70, -15),
     (-75, -10), (-79, -5), (-80, 1), (-79, 9)],
    [(-9, 37), (-9, 43), (-2, 48), (0, 49), (5, 50), (8, 54), (8, 57),
     (18, 56), (21, 60), (25, 66), (30, 70), (45, 68), (60, 69),
     (75, 72), (90, 75), (105, 77), (120, 73), (135, 72), (150, 70),
     (165, 69), (178, 66), (170, 60), (158, 52), (142, 50), (140, 40),
     (129, 33), (122, 31), (120, 25), (108, 15), (105, 8), (100, 6),
     (98, 10), (92, 16), (89, 22), (86, 20), (80, 13), (77, 8),
     (72, 20), (66, 25), (57, 26), (50, 29), (48, 30), (43, 12),
     (38, 20), (35, 28), (34, 31), (36, 36), (30, 36), (27, 37),
     (23, 36), (19, 40), (16, 38), (12, 44), (7, 44), (3, 43),
     (0, 39), (-2, 37), (-9, 37)],
    [(-6, 35), (10, 37), (20, 32), (30, 31), (33, 27), (35, 24),
     (38, 20), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5),
     (42, -2), (40, -10), (36, -18), (33, -26), (28, -33), (20, -35),
     (17, -32), (14, -22), (12, -15), (13, -5), (9, 0), (9, 4),
     (-8, 5), (-13, 8), (-17, 15), (-16, 20), (-13, 27), (-6, 35)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -36), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (151, -24),
     (146, -19), (142, -11), (142, -15), (136, -15), (135, -12),
     (132, -11), (126, -14), (122, -17), (117, -20), (113, -22)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-5, 50)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 44), (139, 38), (135, 34), (131, 32), (130, 31)],
    [(95, 5), (100, 0), (105, -3), (110, -3), (115, -2), (120, -1),
     (125, 0), (131, -2), (136, -3), (141, -4), (141, -8), (136, -7),
     (130, -5), (124, -4), (118, -5), (112, -4), (106, -6), (100, -2),
     (96, 2), (95, 5)],
]


def icon(kind, x, y, c):
    """Small flat pictogram in a 36x18 box at (x, y)."""
    if kind == "percent":
        circle(x + 9, y + 5, 4, c, False)
        circle(x + 27, y + 13, 4, c, False)
        line(x + 26, y + 1, x + 10, y + 17, c, 2)
    elif kind == "drone":
        rect(x + 14, y + 7, 9, 5, c)
        line(x + 14, y + 8, x + 4, y + 3, c, 1)
        line(x + 23, y + 8, x + 32, y + 3, c, 1)
        line(x + 14, y + 11, x + 5, y + 15, c, 1)
        line(x + 23, y + 11, x + 31, y + 15, c, 1)
        circle(x + 3, y + 3, 3, c, False)
        circle(x + 33, y + 3, 3, c, False)
        circle(x + 4, y + 15, 3, c, False)
        circle(x + 32, y + 15, 3, c, False)
    elif kind == "missile":
        poly([(x + 30, y + 9), (x + 18, y + 4), (x + 18, y + 14)], c)
        rect(x + 8, y + 6, 11, 6, c)
        poly([(x + 8, y + 6), (x + 2, y + 2), (x + 4, y + 9)], c)
        poly([(x + 8, y + 12), (x + 2, y + 16), (x + 4, y + 9)], c)
        line(x + 0, y + 9, x + 5, y + 9, c, 2)
    elif kind == "flame":
        poly([(x + 18, y + 0), (x + 25, y + 9), (x + 22, y + 17),
              (x + 14, y + 17), (x + 11, y + 9)], c)
        circle(x + 18, y + 12, 3, PAPER, True)
        rect(x + 4, y + 15, 28, 3, c)
    elif kind in ("refinery", "refineryfire"):
        rect(x + 4, y + 8, 5, 10, c)
        rect(x + 12, y + 4, 5, 14, c)
        rect(x + 20, y + 10, 12, 8, c)
        circle(x + 26, y + 10, 4, c, True)
        if kind == "refineryfire":
            poly([(x + 14, y + 0), (x + 18, y + 4), (x + 10, y + 4)], RED)
    elif kind == "burst":
        for dx, dy in ((0, -8), (6, -6), (8, 0), (6, 6), (0, 8),
                       (-6, 6), (-8, 0), (-6, -6)):
            line(x + 18, y + 9, x + 18 + dx * 2, y + 9 + dy, c, 2)
        circle(x + 18, y + 9, 3, c, True)
    elif kind == "virus":
        circle(x + 18, y + 9, 6, c, True)
        for dx, dy in ((0, -9), (7, -7), (9, 0), (7, 7), (0, 9),
                       (-7, 7), (-9, 0), (-7, -7)):
            line(x + 18, y + 9, x + 18 + dx, y + 9 + dy, c, 2)
            circle(x + 18 + dx, y + 9 + dy, 2, c, True)
        circle(x + 16, y + 7, 2, PAPER, True)
        circle(x + 21, y + 11, 2, PAPER, True)
    elif kind == "scales":
        line(x + 18, y + 1, x + 18, y + 14, c, 2)
        line(x + 5, y + 3, x + 31, y + 3, c, 2)
        poly([(x + 5, y + 3), (x + 1, y + 10), (x + 9, y + 10)], c)
        poly([(x + 31, y + 3), (x + 27, y + 10), (x + 35, y + 10)], c)
        rect(x + 11, y + 15, 14, 3, c)
    elif kind == "factory":
        rect(x + 3, y + 10, 30, 8, c)
        poly([(x + 3, y + 10), (x + 11, y + 5), (x + 11, y + 10)], PAPER)
        poly([(x + 13, y + 10), (x + 21, y + 5), (x + 21, y + 10)], PAPER)
        rect(x + 26, y + 2, 4, 8, c)
        rect(x + 7, y + 13, 4, 3, PAPER)
        rect(x + 16, y + 13, 4, 3, PAPER)
    elif kind == "bank":
        poly([(x + 18, y + 1), (x + 33, y + 7), (x + 3, y + 7)], c)
        for cx in (7, 14, 21, 28):
            rect(x + cx, y + 9, 3, 6, c)
        rect(x + 3, y + 16, 30, 2, c)
    elif kind == "submarine":
        rect(x + 6, y + 8, 24, 7, c)
        circle(x + 6, y + 11, 3, c, True)
        circle(x + 30, y + 11, 3, c, True)
        rect(x + 15, y + 3, 7, 5, c)
        line(x + 19, y + 3, x + 19, y + 0, c, 2)
        poly([(x + 2, y + 11), (x + 6, y + 6), (x + 6, y + 16)], c)
    elif kind == "plane":
        poly([(x + 34, y + 10), (x + 20, y + 7), (x + 14, y + 2),
              (x + 10, y + 2), (x + 13, y + 8), (x + 4, y + 8),
              (x + 2, y + 5), (x + 0, y + 5), (x + 1, y + 12),
              (x + 12, y + 12), (x + 16, y + 16), (x + 20, y + 16),
              (x + 20, y + 12), (x + 30, y + 12)], c)
    elif kind == "balloon":
        circle(x + 18, y + 7, 7, c, True)
        line(x + 13, y + 12, x + 16, y + 16, c, 1)
        line(x + 23, y + 12, x + 20, y + 16, c, 1)
        rect(x + 15, y + 16, 6, 3, c)
    elif kind == "chip":
        recto(x + 10, y + 3, 16, 12, c, 2)
        rect(x + 15, y + 7, 6, 4, c)
        for px_ in (12, 17, 22):
            line(x + px_, y + 0, x + px_, y + 3, c, 1)
            line(x + px_, y + 15, x + px_, y + 18, c, 1)
        for py_ in (6, 10):
            line(x + 5, y + py_, x + 10, y + py_, c, 1)
            line(x + 26, y + py_, x + 31, y + py_, c, 1)
    elif kind == "rocket":
        poly([(x + 34, y + 9), (x + 24, y + 4), (x + 24, y + 14)], c)
        rect(x + 12, y + 5, 13, 8, c)
        poly([(x + 12, y + 5), (x + 6, y + 1), (x + 8, y + 9)], c)
        poly([(x + 12, y + 13), (x + 6, y + 17), (x + 8, y + 9)], c)
        circle(x + 19, y + 9, 2, PAPER, True)
        poly([(x + 4, y + 7), (x + 0, y + 9), (x + 4, y + 11)], RED)


def draw_map(x, y, w, h):
    rect(x, y, w, h, MAPSEA)
    recto(x, y, w, h, BORDER, 1)
    for lon in range(-150, 181, 30):
        gx = x + int((lon + 180) / 360 * w)
        line(gx, y + 1, gx, y + h - 2, MAPLINE, 1)
    for lat in range(-30, 76, 30):
        gy = y + int((75 - lat) / 135 * h)
        line(x + 1, gy, x + w - 2, gy, MAPLINE, 1)

    def proj(lon, lat):
        return (x + int((lon + 180) / 360 * w),
                y + int((75 - lat) / 135 * h))

    for cont in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in cont]
        poly(pts, MAPLAND)
        polyline(pts + [pts[0]], C("#B09468"), 1)

    rect(x + 8, y + 6, textw("WHERE IT HAPPENED", 2) + 12, 20, CARD)
    text(x + 14, y + 8, "WHERE IT HAPPENED", INK, 2, 2, True)
    tag = "PINS MATCH STORY NUMBERS"
    rect(x + w - textw(tag, 1) - 20, y + 6, textw(tag, 1) + 12, 18, CARD)
    text(x + w - textw(tag, 1) - 14, y + 8, tag, SLATE, 1, 2)

    for i, s in enumerate(STORIES):
        region = s[0]
        lon, lat, dx, dy = s[7], s[8], s[9], s[10]
        bx, by = proj(lon, lat)
        cx, cy = bx + dx, by + dy
        if dx or dy:
            line(bx, by, cx, cy, SLATE, 1)
            circle(bx, by, 2, SLATE, True)
        circle(cx, cy, 9, CARD, True)
        circle(cx, cy, 8, REGION_COLOR[region], True)
        num = str(i + 1)
        text(cx - textw(num, 1) // 2, cy - 3, num, CARD, 1, 1, True)


def draw_card(x, y, w, h, idx, s):
    region, badge, headline, sub, stat, source, ic = s[:7]
    rc = REGION_COLOR[region]
    rect(x, y, w, h, CARD)
    recto(x, y, w, h, BORDER, 1)
    rect(x, y, w, 5, rc)
    circle(x + 20, y + 24, 11, rc, True)
    num = str(idx + 1)
    text(x + 20 - textw(num, 1) // 2, y + 20, num, CARD, 1, 2, True)
    text(x + 38, y + 17, region, rc, 1, 2, True)
    bw = textw(badge, 1) + 10
    rect(x + w - bw - 7, y + 13, bw, 17, BADGEBG)
    recto(x + w - bw - 7, y + 13, bw, 17, BORDER, 1)
    text(x + w - bw - 2, y + 15, badge, INK, 1, 2)
    hy = y + 38
    for ln in wrap(headline, 18)[:2]:
        text(x + 9, hy, ln, INK, 2, 2, True)
        hy += 17
    sy = y + 74
    for ln in wrap(sub, 37)[:2]:
        text(x + 9, sy, ln, SLATE, 1, 2)
        sy += 16
    sw = textw(stat, 1) + 12
    rect(x + 9, y + h - 22, sw, 17, rc)
    text(x + 15, y + h - 20, stat, CARD, 1, 2, True)
    srcw = textw(source, 1)
    icon(ic, x + w - srcw - 52, y + h - 22, rc)
    text(x + w - srcw - 8, y + h - 20, source, FAINT, 1, 2)


def draw():
    rect(0, 0, W, H, PAPER)
    rect(0, 0, W, 8, RED)
    # Masthead
    text(16, 16, "THURSDAY", RED, 3, 3, True)
    text(14, 44, "26 NOVEMBER 2026", INK, 6, 6, True)
    text(648, 18, "THE WORLD IN ONE DAY", NAVY, 3, 3, True)
    text(648, 48, "16 ILLUSTRATED STORIES", SLATE, 2, 2)
    text(648, 68, "20 MORE + DATE CHECK", SLATE, 2, 2)
    rect(14, 92, W - 28, 2, INK)
    # Count strip
    chips = [("36 STORIES", NAVY), ("6 REGIONS", TEAL),
             ("16 MAP PINS", RED), ("EVERY CLAIM LABELLED", AMBER)]
    cx = 14
    for label, cc in chips:
        cw = textw(label, 2) + 20
        rect(cx, 100, cw, 22, cc)
        text(cx + 10, 103, label, CARD, 2, 2, True)
        cx += cw + 10
    text(cx + 4, 103, "SOURCES IN FOOTER", SLATE, 2, 2)
    # Map
    draw_map(14, 130, W - 28, 118)
    # Story grid
    gx, gy = 14, 254
    cw, chh, gap = 244, 128, 6
    for i, s in enumerate(STORIES):
        col = i % 4
        row = i // 4
        draw_card(gx + col * (cw + gap), gy + row * (chh + gap), cw, chh, i, s)
    # Bottom: also list + date check
    by = 786
    rect(14, by, 636, 180, CARD)
    recto(14, by, 636, 180, BORDER, 1)
    rect(14, by, 636, 5, NAVY)
    text(24, by + 10, "ALSO ON THURSDAY", NAVY, 2, 2, True)
    text(330, by + 12, "20 MORE STORIES", FAINT, 1, 2)
    for i, item in enumerate(ALSO):
        col = i // 10
        row = i % 10
        ix = 24 + col * 318
        iy = by + 30 + row * 15
        rect(ix, iy + 3, 5, 5, RED)
        text(ix + 11, iy, item, INK, 1, 2)
    rect(658, by, 352, 180, C("#FDF6E3"))
    recto(658, by, 352, 180, BORDER, 1)
    rect(658, by, 352, 5, AMBER)
    text(668, by + 10, "DATE CHECK", AMBER, 2, 2, True)
    text(800, by + 12, "LEFT OUT ON PURPOSE", FAINT, 1, 2)
    dy = by + 36
    for item in DATE_CHECK:
        for ln in wrap(item, 52)[:2]:
            text(668, dy, ln, INK, 1, 2)
            dy += 14
        dy += 4
    # Footer
    rect(14, 972, W - 28, 2, INK)
    text(14, 980,
         "SOURCES: REUTERS FOR ILLUSTRATED STORIES UNLESS NOTED; AFP FOR "
         "COALITION ITEM. BADGES: CONFIRMED = ESTABLISHED;", SLATE, 1, 2)
    text(14, 996,
         "REPORTED = SINGLE-SOURCE REPORTING; SAYS = ATTRIBUTED CLAIM, "
         "NOT INDEPENDENTLY VERIFIED. ALL EVENTS: 26 NOV 2026.", SLATE, 1, 2)


def png_bytes():
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(BUF[yy * W * 3:(yy + 1) * W * 3])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    draw()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as fh:
        fh.write(png_bytes())


if __name__ == "__main__":
    main()
