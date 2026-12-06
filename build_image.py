#!/usr/bin/env python3
"""Build the 6 December 2026 front page: a dense newspaper image.

Written from scratch in this session. PIL only, no network, no photos:
every picture on the page is drawn here with PIL shapes.
Layout: masthead + numbers strip + UTC timeline, 4 large illustrated
stories, 8 medium cards with icons, a world map with numbered pins,
an ALSO list, a DATE CHECK box and a sources footer. 1024x1024.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
NAVY = (22, 38, 77)
NAVY_D = (16, 28, 58)
GOLD = (201, 162, 39)
RED = (163, 22, 33)
RED_L = (176, 30, 40)
PAPER = (247, 243, 232)
CARD = (255, 255, 255)
INK = (26, 26, 26)
GRAY = (85, 85, 85)
LGRAY = (150, 150, 150)
RULE = (120, 120, 120)
GREEN = (27, 120, 70)
BLUE = (30, 90, 160)
MAP_BG = (207, 227, 238)
LAND = (232, 220, 192)
PINK = (253, 240, 240)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_fonts = {}


def F(path, size):
    key = (path, size)
    if key not in _fonts:
        try:
            _fonts[key] = ImageFont.truetype(path, size)
        except Exception:
            _fonts[key] = ImageFont.load_default()
    return _fonts[key]


def serif(size, bold=False):
    return F(SERIFB if bold else SERIF, size)


def sans(size, bold=False):
    return F(SANSB if bold else SANS, size)


def tw(d, text, font):
    return d.textlength(text, font=font)


def wrap(d, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if tw(d, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, font, max_w):
    """Shorten text with an ellipsis so it fits max_w."""
    if tw(d, text, font) <= max_w:
        return text
    while text and tw(d, text + "...", font) > max_w:
        text = text[:-1]
    return text + "..."


def draw_lines(d, x, y, lines, font, fill, lh):
    for line in lines:
        d.text((x, y), line, font=font, fill=fill)
        y += lh
    return y


def chip(d, x, y, text, bg):
    """Small filled label with white bold text; returns its right edge."""
    f = sans(9, bold=True)
    w = int(tw(d, text, f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=2, fill=bg)
    d.text((x + 6, y + 2), text, font=f, fill=(255, 255, 255))
    return x + w


def vgrad(d, box, top, bottom):
    """Vertical gradient fill inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / n
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


# ---------------------------------------------------------------- masthead
def draw_masthead(d):
    d.rectangle([0, 0, W, 84], fill=NAVY)
    d.text((14, 7), "THE WORLD ON ONE PAGE  ·  EVERY ITEM DATED  ·  NEWS OF SUNDAY, IN ANY TIME ZONE",
           font=sans(11, bold=True), fill=GOLD)
    d.text((14, 22), "Sunday 6 December 2026", font=serif(44, bold=True), fill=(255, 255, 255))
    d.text((14, 68), "Five tankers ablaze  ·  Riyadh drone downed  ·  Hamas chief killed  ·  Gambia counts its marbles",
           font=sans(13), fill=(216, 220, 234))
    d.rectangle([836, 10, 1014, 74], fill=RED)
    d.text((925, 14), "DATED STORIES", font=sans(11, bold=True), fill=(255, 255, 255), anchor="ma")
    d.text((925, 28), "34", font=serif(30, bold=True), fill=(255, 255, 255), anchor="ma")
    d.text((925, 60), "ALL FROM 6 DEC 2026", font=sans(10, bold=True), fill=(255, 255, 255), anchor="ma")


def draw_numbers(d):
    cells = [
        ("5", "tankers ablaze, Iran claims"),
        ("12", "dead in Ukraine strikes"),
        ("600,000", "Russian troops killed, MI6"),
        ("40°C", "Australia heatwave"),
        ("72%", "Ladakh poll turnout"),
    ]
    cw = 1004 / 5
    for i, (num, lab) in enumerate(cells):
        x = 10 + i * cw
        if i:
            d.line([(x, 90), (x, 116)], fill=LGRAY, width=1)
        d.text((x + 8, 87), num, font=sans(22, bold=True), fill=NAVY)
        d.text((x + 8, 109), lab, font=sans(10), fill=GRAY)
    d.line([(10, 121), (1014, 121)], fill=NAVY, width=1)


def draw_timeline(d):
    d.text((14, 126), "SUNDAY IN UTC", font=sans(10, bold=True), fill=NAVY)
    items = [
        "05:28 JST  Japan M4.6 quake",
        "03:00 GMT  Gambia count 19% in",
        "07:40 NSW  shark attack at Narooma",
        "ALL DAY  Doha Forum on Gulf security",
    ]
    x = 130
    for it in items:
        d.text((x, 126), it, font=sans(10), fill=INK)
        x += int(tw(d, it, sans(10))) + 26
        if it is not items[-1]:
            d.text((x - 18, 126), "|", font=sans(10), fill=LGRAY)
    d.line([(10, 141), (1014, 141)], fill=RULE, width=1)


# ------------------------------------------------------- big illustrations
def ill_hormuz(d, x, y, w, h):
    """Sunset sea, three tankers, two burning."""
    vgrad(d, (x, y, x + w, y + 52), (242, 178, 92), (224, 127, 62))
    d.ellipse([x + w - 52, y + 8, x + w - 16, y + 44], fill=(250, 220, 140))
    d.rectangle([x, y + 52, x + w, y + h], fill=(29, 78, 107))
    for wy in (66, 80, 96):
        for wx in range(x + 6, x + w - 6, 34):
            d.arc([wx, y + wy, wx + 22, y + wy + 8], 180, 360, fill=(120, 180, 200), width=2)
    # tankers: (xoff, hull_w, burning)
    for tx, hw, burn in ((14, 62, True), (92, 74, False), (176, 52, True)):
        hy = y + 78
        d.polygon([(x + tx, hy), (x + tx + hw, hy), (x + tx + hw - 8, hy + 12),
                   (x + tx + 6, hy + 12)], fill=(24, 24, 30))
        d.rectangle([x + tx + 10, hy - 12, x + tx + 30, hy], fill=(200, 200, 200))
        d.rectangle([x + tx + 34, hy - 8, x + tx + 48, hy], fill=(160, 160, 160))
        if burn:
            for fx, fw, fh in ((tx + 16, 16, 26), (tx + 34, 12, 20)):
                d.polygon([(x + fx, hy - 12), (x + fx + fw // 2, hy - 12 - fh),
                           (x + fx + fw, hy - 12)], fill=(240, 120, 20))
                d.ellipse([x + fx + 2, hy - 12 - fh - 6, x + fx + fw - 2, hy - 12 - fh + 6],
                          fill=(250, 200, 60))
            d.ellipse([x + tx + 18, hy - 52, x + tx + 40, hy - 30], fill=(110, 110, 110))
            d.ellipse([x + tx + 28, hy - 62, x + tx + 46, hy - 44], fill=(140, 140, 140))


def ill_riyadh(d, x, y, w, h):
    """Dusk sky, Riyadh skyline silhouette, drone, interceptor streak."""
    vgrad(d, (x, y, x + w, y + h), (246, 165, 92), (122, 74, 107))
    d.ellipse([x + 18, y + 10, x + 48, y + 40], fill=(250, 214, 130))
    base = y + h
    sil = (43, 43, 61)
    # low blocks
    d.rectangle([x, base - 26, x + 60, base], fill=sil)
    d.rectangle([x + 150, base - 30, x + w, base], fill=sil)
    # Kingdom Centre tower: two pillars + top bar, arch opening shows sky
    d.rectangle([x + 78, base - 78, x + 88, base - 26], fill=sil)
    d.rectangle([x + 104, base - 78, x + 114, base - 26], fill=sil)
    d.rectangle([x + 78, base - 86, x + 114, base - 78], fill=sil)
    d.rectangle([x + 88, base - 78, x + 104, base - 52], fill=(246, 165, 92))
    # Al Faisaliah globe tower
    d.rectangle([x + 128, base - 62, x + 138, base - 30], fill=sil)
    d.ellipse([x + 122, base - 76, x + 144, base - 54], fill=sil)
    # minaret
    d.rectangle([x + 168, base - 70, x + 174, base - 30], fill=sil)
    d.polygon([(x + 166, base - 70), (x + 176, base - 70), (x + 171, base - 82)], fill=sil)
    # lit windows
    for wx in (8, 24, 40, 156, 180, 200, 220):
        d.rectangle([x + wx, base - 20, x + wx + 5, base - 14], fill=(250, 210, 110))
    # drone, upper right
    dx, dy = x + w - 46, y + 14
    d.ellipse([dx - 5, dy - 3, dx + 5, dy + 3], fill=(30, 30, 40))
    d.line([(dx - 12, dy - 6), (dx + 12, dy - 6)], fill=(30, 30, 40), width=2)
    d.line([(dx - 12, dy + 6), (dx + 12, dy + 6)], fill=(30, 30, 40), width=2)
    # interceptor streak rising from the ground
    d.line([(x + 56, base - 26), (x + 108, y + 26)], fill=(255, 230, 140), width=5)
    d.line([(x + 56, base - 26), (x + 108, y + 26)], fill=(255, 255, 255), width=2)


def ill_azores(d, x, y, w, h):
    """Flooded street: houses half under water, a red car adrift, rain."""
    vgrad(d, (x, y, x + w, y + 46), (185, 196, 201), (150, 165, 172))
    for rx in range(x + 4, x + w, 26):
        d.line([(rx, y + 4), (rx - 6, y + 40)], fill=(120, 135, 145), width=1)
    # houses
    for hx, hw in ((10, 62), (86, 56), (158, 66)):
        d.rectangle([x + hx, y + 34, x + hx + hw, y + 74], fill=(240, 235, 220))
        d.polygon([(x + hx - 4, y + 34), (x + hx + hw // 2, y + 18), (x + hx + hw + 4, y + 34)],
                  fill=(150, 60, 45))
        d.rectangle([x + hx + 10, y + 48, x + hx + 22, y + 62], fill=(90, 110, 130))
    # flood water
    d.rectangle([x, y + 62, x + w, y + h], fill=(93, 125, 140))
    for wy in (74, 88, 102):
        for wx in range(x + 4, x + w - 4, 30):
            d.arc([wx, y + wy, wx + 24, y + wy + 9], 180, 360, fill=(200, 220, 228), width=2)
    # red car, tilted, half sunk
    cx, cy = x + 96, y + 78
    d.polygon([(cx - 26, cy + 10), (cx + 26, cy - 4), (cx + 30, cy + 8), (cx - 22, cy + 16)],
              fill=(178, 40, 40))
    d.polygon([(cx - 14, cy - 2), (cx + 10, cy - 8), (cx + 16, cy - 2), (cx - 12, cy + 2)],
              fill=(120, 160, 190))
    d.ellipse([cx - 20, cy + 8, cx - 8, cy + 18], fill=(30, 30, 30))
    d.ellipse([cx + 8, cy + 2, cx + 20, cy + 12], fill=(30, 30, 30))


def ill_gambia(d, x, y, w, h):
    """Three ballot drums with marbles dropping in."""
    d.rectangle([x, y, x + w, y + h], fill=(243, 226, 184))
    d.rectangle([x, y + 84, x + w, y + h], fill=(214, 190, 140))
    drums = [(18, (232, 185, 15)), (92, (43, 94, 167)), (166, (192, 57, 43))]
    for dx, col in drums:
        d.rectangle([x + dx, y + 52, x + dx + 52, y + 96], fill=col)
        d.ellipse([x + dx, y + 44, x + dx + 52, y + 60], fill=(255, 255, 255))
        d.ellipse([x + dx + 6, y + 47, x + dx + 46, y + 57], fill=(60, 60, 60))
        d.rectangle([x + dx + 22, y + 68, x + dx + 30, y + 80], fill=(255, 255, 255))
    for mx, my, col in ((34, 26, (232, 185, 15)), (52, 14, (232, 185, 15)),
                        (112, 30, (43, 94, 167)), (128, 16, (43, 94, 167)),
                        (186, 26, (192, 57, 43)), (204, 14, (192, 57, 43))):
        d.ellipse([x + mx, y + my, x + mx + 10, y + my + 10], fill=col)


BIG = [
    dict(n=1, tag="1  MIDDLE EAST · STRAIT OF HORMUZ", ill=ill_hormuz,
         head="Iran says five tankers ablaze in Hormuz",
         body="IRGC navy says the ships ran crude on 'unauthorised' routes, hit by blasts east of the strait.",
         src="CLAIM · IRGC via Gulf News", chip_bg=RED),
    dict(n=2, tag="2  MIDDLE EAST · SAUDI ARABIA", ill=ill_riyadh,
         head="Saudis answer Houthi threats",
         body="Air defences down a Riyadh-bound drone; coalition hits launchers in Sanaa and Dhamar.",
         src="REPORTED · Gulf News", chip_bg=BLUE),
    dict(n=3, tag="3  EUROPE · PORTUGAL", ill=ill_azores,
         head="Floods sweep cars through Azores streets",
         body="Torrential rain swamps São Miguel: five hurt, cars carried down streets.",
         src="CONFIRMED · Al Jazeera", chip_bg=GREEN),
    dict(n=4, tag="4  AFRICA · THE GAMBIA", ill=ill_gambia,
         head="Gambia counts its marbles: result due",
         body="One marble per voter, dropped in a drum per candidate; early returns put Barrow ahead of Darboe.",
         src="SCHEDULED · IEC", chip_bg=(90, 90, 90)),
]


def draw_big_cards(d):
    xs = [10, 263, 516, 769]
    y, cw, ch = 146, 245, 252
    for x, s in zip(xs, BIG):
        d.rectangle([x, y, x + cw, y + ch], outline=RULE, width=1, fill=CARD)
        s["ill"](d, x + 1, y + 1, cw - 2, 112)
        tx = x + 8
        d.text((tx, y + 120), s["tag"], font=sans(10, bold=True), fill=RED)
        hl = wrap(d, s["head"], serif(17, bold=True), cw - 16)[:3]
        hy = draw_lines(d, tx, y + 136, hl, serif(17, bold=True), INK, 20)
        # body must end above the source chip at y + ch - 22
        avail = (y + ch - 26) - (hy + 4)
        max_bl = max(1, avail // 14)
        bl = wrap(d, s["body"], sans(11), cw - 16)[:max_bl]
        draw_lines(d, tx, hy + 4, bl, sans(11), INK, 14)
        chip(d, tx, y + ch - 22, s["src"], s["chip_bg"])


# ------------------------------------------------------------- medium icons
def ic_helmet(d, x, y, s):
    d.arc([x + 6, y + 8, x + 40, y + 34], 180, 360, fill=(27, 120, 70), width=5)
    d.line([(x + 4, y + 32), (x + 42, y + 32)], fill=(27, 120, 70), width=4)
    d.line([(x + 20, y + 10), (x + 26, y + 18), (x + 22, y + 26)], fill=(120, 40, 40), width=2)


def ic_dam(d, x, y, s):
    d.rectangle([x + 6, y + 8, x + 40, y + 26], fill=(120, 120, 125))
    d.line([(x + 6, y + 26), (x + 40, y + 26)], fill=(80, 80, 85), width=2)
    for wy in (30, 36):
        d.arc([x + 6, y + wy, x + 20, y + wy + 8], 180, 360, fill=(30, 90, 160), width=2)
        d.arc([x + 24, y + wy, x + 38, y + wy + 8], 180, 360, fill=(30, 90, 160), width=2)


def ic_flags(d, x, y, s):
    d.line([(x + 12, y + 6), (x + 12, y + 40)], fill=(60, 60, 60), width=2)
    d.line([(x + 32, y + 6), (x + 32, y + 40)], fill=(60, 60, 60), width=2)
    d.polygon([(x + 12, y + 6), (x + 26, y + 10), (x + 12, y + 15)], fill=(128, 0, 32))
    d.polygon([(x + 32, y + 6), (x + 46, y + 10), (x + 32, y + 15)], fill=(0, 90, 160))


def ic_jet(d, x, y, s):
    d.polygon([(x + 8, y + 34), (x + 38, y + 12), (x + 40, y + 22), (x + 24, y + 34)],
              fill=(90, 95, 105))
    d.polygon([(x + 14, y + 34), (x + 10, y + 42), (x + 18, y + 42)], fill=(240, 120, 20))
    d.polygon([(x + 38, y + 12), (x + 44, y + 10), (x + 40, y + 18)], fill=(60, 65, 75))


def ic_dome(d, x, y, s):
    d.arc([x + 12, y + 10, x + 34, y + 30], 180, 360, fill=(150, 110, 40), width=4)
    d.line([(x + 8, y + 30), (x + 38, y + 30)], fill=(150, 110, 40), width=3)
    for cx in (14, 20, 26, 32):
        d.line([(x + cx, y + 30), (x + cx, y + 40)], fill=(150, 110, 40), width=2)
    d.line([(x + 6, y + 40), (x + 40, y + 40)], fill=(150, 110, 40), width=3)


def ic_protest(d, x, y, s):
    d.line([(x + 14, y + 12), (x + 14, y + 40)], fill=(60, 60, 60), width=2)
    d.line([(x + 30, y + 12), (x + 30, y + 40)], fill=(60, 60, 60), width=2)
    d.rectangle([x + 6, y + 4, x + 22, y + 14], fill=(178, 40, 40))
    d.rectangle([x + 24, y + 4, x + 40, y + 14], fill=(250, 200, 60))
    d.ellipse([x + 10, y + 34, x + 16, y + 40], fill=(40, 40, 40))
    d.ellipse([x + 20, y + 34, x + 26, y + 40], fill=(40, 40, 40))
    d.ellipse([x + 30, y + 34, x + 36, y + 40], fill=(40, 40, 40))


def ic_maple(d, x, y, s):
    d.ellipse([x + 14, y + 8, x + 32, y + 26], outline=(200, 30, 30), width=3)
    for a in range(8):
        import math
        ang = a * 3.14159 / 4
        d.line([(x + 23, y + 17), (x + 23 + int(8 * math.cos(ang)), y + 17 + int(8 * math.sin(ang)))],
               fill=(200, 30, 30), width=2)
    d.line([(x + 23, y + 26), (x + 23, y + 40)], fill=(200, 30, 30), width=2)


def ic_quake(d, x, y, s):
    d.line([(x + 4, y + 22), (x + 12, y + 22), (x + 16, y + 10), (x + 22, y + 34),
            (x + 28, y + 14), (x + 34, y + 22), (x + 42, y + 22)], fill=(200, 30, 30), width=2)
    d.rectangle([x + 8, y + 36, x + 38, y + 42], fill=(120, 120, 120))


MED = [
    dict(n=5, tag="5  MIDDLE EAST · GAZA", ic=ic_helmet,
         head="Hamas chief killed in Gaza strike",
         body="Israel says it targeted Nafiz Sobaih, Hamas' military chief; 4 killed, 9 hurt.",
         src="AP"),
    dict(n=6, tag="6  EUROPE · UKRAINE", ic=ic_dam,
         head="12 dead as Russia strikes Kyiv",
         body="Kaniv dam targeted; MI6 chief puts Russian dead past 600,000.",
         src="Guardian"),
    dict(n=7, tag="7  MIDDLE EAST · DOHA", ic=ic_flags,
         head="Doha Forum: Gulf needs new security",
         body="Araghchi warns US-Iran conflict could spiral; mediators admit talks stalled.",
         src="Gulf News"),
    dict(n=8, tag="8  MIDDLE EAST · HORMUZ", ic=ic_jet,
         head="F-16 probe: was it friendly fire?",
         body="US investigates whether its own fire downed the jet near Hormuz; pilot rescued.",
         src="Pentagon"),
    dict(n=9, tag="9  ASIA · INDIA", ic=ic_dome,
         head="7 states to ratify women's quota",
         body="Bihar first as assemblies call sessions; 14 states needed.",
         src="TOI"),
    dict(n=10, tag="10  MIDDLE EAST · LEBANON", ic=ic_protest,
         head="Hezbollah backers protest in Beirut",
         body="Fury at weapons case sent to Lebanon's top court; roads blocked.",
         src="AFP"),
    dict(n=11, tag="11  ASIA · INDIA-CANADA", ic=ic_maple,
         head="Modi to Ottawa, trade deal 'close'",
         body="Canada says CEPA is 'very close' ahead of Modi's 11-12 Dec visit.",
         src="TOI"),
    dict(n=12, tag="12  ASIA · JAPAN", ic=ic_quake,
         head="M4.6 quake off Amami islands",
         body="103 km NNE of Tatsugo, 05:28 JST, depth 74 km.",
         src="USGS"),
]


def draw_medium_cards(d):
    xs = [10, 263, 516, 769]
    ys = [404, 520]
    cw, ch = 245, 110
    for row, y in enumerate(ys):
        for col, x in enumerate(xs):
            s = MED[row * 4 + col]
            d.rectangle([x, y, x + cw, y + ch], outline=RULE, width=1, fill=CARD)
            d.text((x + 8, y + 6), s["tag"], font=sans(10, bold=True), fill=RED)
            d.rectangle([x + 8, y + 24, x + 54, y + 70], fill=(240, 238, 230))
            s["ic"](d, x + 8, y + 24, 46)
            hl = wrap(d, s["head"], serif(13, bold=True), 173)[:2]
            draw_lines(d, x + 62, y + 24, hl, serif(13, bold=True), INK, 15)
            bl = wrap(d, s["body"], sans(10), 173)[:3]
            draw_lines(d, x + 62, y + 56, bl, sans(10), INK, 12)
            d.text((x + 8, y + 94), "Source: " + s["src"], font=sans(9, bold=True), fill=GRAY)


# ------------------------------------------------------------------- map
def pin(d, x, y, n):
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=RED, outline=(255, 255, 255), width=1)
    d.text((x, y - 5), str(n), font=sans(9, bold=True), fill=(255, 255, 255), anchor="ma")


def draw_map(d):
    x0, y0, x1, y1 = 10, 636, 330, 916
    d.rectangle([x0, y0, x1, y1], outline=RULE, width=1, fill=CARD)
    d.text((x0 + 8, y0 + 6), "WHERE SUNDAY HAPPENED · pins = story nos.",
           font=sans(11, bold=True), fill=NAVY)
    mx0, my0, mx1, my1 = x0 + 8, y0 + 26, x1 - 8, y0 + 236
    d.rectangle([mx0, my0, mx1, my1], fill=MAP_BG)
    # rough continents (own outline drawing, no copied map)
    d.polygon([(mx0 + 12, my0 + 42), (mx0 + 52, my0 + 28), (mx0 + 100, my0 + 34),
               (mx0 + 108, my0 + 62), (mx0 + 84, my0 + 92), (mx0 + 58, my0 + 86),
               (mx0 + 36, my0 + 100), (mx0 + 14, my0 + 76)], fill=LAND)          # N America
    d.polygon([(mx0 + 66, my0 + 118), (mx0 + 96, my0 + 112), (mx0 + 104, my0 + 146),
               (mx0 + 86, my0 + 182), (mx0 + 70, my0 + 152)], fill=LAND)          # S America
    d.polygon([(mx0 + 138, my0 + 36), (mx0 + 172, my0 + 26), (mx0 + 188, my0 + 50),
               (mx0 + 164, my0 + 66), (mx0 + 142, my0 + 60)], fill=LAND)          # Europe
    d.polygon([(mx0 + 140, my0 + 78), (mx0 + 184, my0 + 72), (mx0 + 198, my0 + 108),
               (mx0 + 178, my0 + 152), (mx0 + 150, my0 + 138), (mx0 + 138, my0 + 102)],
              fill=LAND)                                                            # Africa
    d.polygon([(mx0 + 194, my0 + 30), (mx0 + 268, my0 + 26), (mx0 + 288, my0 + 60),
               (mx0 + 258, my0 + 90), (mx0 + 220, my0 + 84), (mx0 + 198, my0 + 58)],
              fill=LAND)                                                            # Asia
    d.polygon([(mx0 + 252, my0 + 156), (mx0 + 282, my0 + 150), (mx0 + 288, my0 + 176),
               (mx0 + 258, my0 + 182)], fill=LAND)                                # Australia
    # pins on the main map
    for px, py, n in [(178, 52, 4), (262, 48, 7), (40, 66, 8), (84, 48, 10),
                      (64, 62, 11), (240, 76, 13), (272, 164, 17), (286, 140, 30),
                      (188, 82, 3)]:
        pin(d, mx0 + px, my0 + py, n)
    # Middle East zoom inset
    zx0, zy0, zx1, zy1 = mx0 + 176, my0 + 128, mx1 - 6, my0 + 204
    d.rectangle([zx0, zy0, zx1, zy1], fill=(235, 240, 244), outline=RED, width=1)
    d.text((zx0 + 6, zy0 + 4), "MIDDLE EAST ZOOM", font=sans(9, bold=True), fill=RED)
    d.polygon([(zx0 + 30, zy0 + 30), (zx0 + 90, zy0 + 26), (zx0 + 104, zy0 + 52),
               (zx0 + 70, zy0 + 68), (zx0 + 36, zy0 + 58)], fill=LAND)
    for px, py, n in [(52, 44, 1), (38, 56, 2), (24, 38, 3), (66, 52, 5), (82, 44, 6)]:
        pin(d, zx0 + px, zy0 + py, n)
    d.text((x0 + 8, y0 + 244), "Colour = region · own outline drawing",
           font=sans(9), fill=GRAY)
    d.text((x0 + 8, y0 + 258), "14 pins on the map; the rest are listed at right.",
           font=sans(9), fill=GRAY)


# ------------------------------------------------------- also list + bottom
ALSO = [
    (13, "Ladakh: 72% turnout in council polls", "News Radio"),
    (14, "Mangione: 'not a hero', asks for 25 years", "CNN"),
    (15, "Sudan: army to respect UN aid sites", "SUNA"),
    (16, "Senegal: president visits Bargny families", "AFP"),
    (17, "Shark kills surfer at Narooma, NSW", "NSW Police"),
    (18, "Australia: under-16 social ban hits 1.5m", "ABC"),
    (19, "F1 finale: Hadjar takes maiden pole", "F1"),
    (20, "US stocks to trade 23 hours a day", "NYSE"),
    (21, "SpaceX to fly 32 new OneWeb satellites", "Eutelsat"),
    (22, "CIA: Iran oil income to end by year's close", "CIA"),
    (23, "China tested satellite missile interception", "Reuters"),
    (24, "Nvidia delays filing over control lapses", "SEC"),
    (25, "Bitcoin below $42,000, first in 3 years", "CoinGlass"),
    (26, "Trump warns of 300% tariffs w/o US plants", "Yonhap"),
    (27, "TSMC breaks ground on fifth Arizona fab", "TSMC"),
    (28, "Ethiopia: secession clause (Art. 39) recast", "BBC"),
    (29, "Gaza: Israeli fire wounds 7 despite truce", "Anadolu"),
    (30, "Papua: death toll rises to 62 in riots", "Reuters"),
    (31, "Australia bakes above 40°C, bushfire warnings", "BOM"),
    (32, "Channel: three migrants dead in two days", "AFP"),
    (33, "AI models found encryption flaws", "Reuters"),
    (34, "Japan: $18.8bn a year household support", "Reuters"),
]


def draw_also(d):
    d.text((338, 640), "ALSO ON SUNDAY 6 DECEMBER", font=sans(12, bold=True), fill=NAVY)
    d.text((1014, 640), "22 more dated stories", font=sans(10), fill=GRAY, anchor="ra")
    cols = [338, 686]
    for i, (n, head, src) in enumerate(ALSO):
        col = i // 11
        row = i % 11
        x = cols[col]
        y = 664 + row * 23
        f_num = sans(11, bold=True)
        f_txt = sans(11)
        f_src = sans(11)
        num_w = tw(d, str(n) + "  ", f_num)
        src_txt = " — " + src
        max_head = 320 - num_w - tw(d, src_txt, f_src)
        head_f = fit(d, head, f_txt, max_head)
        d.text((x, y), str(n), font=f_num, fill=RED)
        d.text((x + num_w, y), head_f, font=f_txt, fill=INK)
        d.text((x + num_w + tw(d, head_f, f_txt), y), src_txt, font=f_src, fill=GRAY)


def draw_datecheck(d):
    d.rectangle([10, 922, 1014, 968], outline=RED, width=2, fill=PINK)
    d.text((18, 928), "DATE CHECK", font=sans(11, bold=True), fill=RED)
    txt = ("Big stories of 4–5 Dec, NOT Sunday news, so left out:  Fort Hood firing-squad execution (Sat)  ·  "
           "Fujian tunnel fire, 26 dead (Fri)  ·  US jobs fell 6,000, jobless 4.0% (Fri)  ·  "
           "Bolton sentenced to 6 months (Fri).")
    # first line shares its row with the label, so wrap it narrower
    lines = wrap(d, txt, sans(11), 862)
    y = 928
    for i, line in enumerate(lines):
        d.text(((128 if i == 0 else 18), y), line, font=sans(11), fill=INK)
        y += 14


def draw_footer(d):
    src = ("Sources: Gulf News, Al Jazeera, AP, Reuters, BBC, Times of India, AFP, Anadolu, USGS, NSW Police, "
           "IEC, SUNA, Eutelsat, SEC, CoinGlass, NYSE, CIA, BOM, ABC, Yonhap, Pentagon, Guardian, News Radio, TSMC.")
    y = draw_lines(d, 14, 976, wrap(d, src, sans(10), 996), sans(10), GRAY, 13)
    d.text((14, y + 2),
           "Every story above was reported on Sunday 6 December 2026; times are UTC unless marked JST or local. "
           "All drawings original.",
           font=sans(10), fill=GRAY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_numbers(d)
    draw_timeline(d)
    draw_big_cards(d)
    draw_medium_cards(d)
    draw_map(d)
    draw_also(d)
    draw_datecheck(d)
    draw_footer(d)
    img.save(OUT, "PNG")
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
