#!/usr/bin/env python3
"""Render the News Image 20261205 v2 poster (1024x1024).

Build-time only: requires Pillow. The entrypoint main.py is stdlib-only and
just copies the pre-rendered entry.png. This renderer parses STORIES.md as
the single source of truth for story text; display titles/decks are short
forms whose every number also appears in STORIES.md.
Edition: 5 December 2026
"""
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
STORIES = HERE / "STORIES.md"
OUT = HERE / "entry.png"

W = 1024
H = 1024
PAPER = (250, 247, 240)
INK = (26, 26, 26)
RED = (176, 42, 30)
MUTED = (110, 104, 92)
LAND = (201, 191, 165)
LAND_EDGE = (90, 84, 70)
SEA = (214, 226, 232)
RULE = (26, 26, 26)
FOOTER_BG = (232, 226, 212)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)

# Text sizes (all roles >= 20px except map pin numbers, which are cartography
# labels duplicated at 20px in the legend).
TEXT_SIZES = {
    "masthead": 64,
    "edition": 20,
    "ticker": 22,
    "hero_headline": 30,
    "headline": 24,
    "deck": 20,
    "stat": 36,
    "legend": 20,
    "list": 20,
    "footer": 20,
    "section": 20,
}


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_h(fnt):
    box = fnt.getbbox("Ay")
    return box[3] - box[1]


def fit_text(draw, text, fnt, max_w):
    """Truncate with an ellipsis so text never crosses the page margin."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


# ---------------------------------------------------------------- STORIES.md
def parse_stories(path):
    text = path.read_text(encoding="utf-8")
    header = re.search(r"(\d+) stories, (\d+) regions", text)
    stories = []
    pattern = re.compile(
        r"^### (\d+)\. (.+?) — (.+?) — (TODAY|CLAIM) — (.+?), (5 December 2026)\s*$",
        re.M,
    )
    for m in pattern.finditer(text):
        num = int(m.group(1))
        title, region, status, source = m.group(2), m.group(3), m.group(4), m.group(5)
        # body = text after this heading until the next heading / section
        idx = m.end()
        nxt = text.find("\n### ", idx)
        sec = text.find("\n## ", idx)
        end = min(x for x in (nxt, sec) if x != -1) if (nxt != -1 or sec != -1) else len(text)
        body = text[idx:end].strip()
        poster = None
        pm = re.search(r"^Poster: (.+)$", body, flags=re.M)
        if pm:
            poster = pm.group(1).strip()
            body = re.sub(r"^Poster: .+$", "", body, flags=re.M).strip()
        stories.append(
            dict(num=num, title=title, region=region, status=status,
                 source=source, body=body, poster=poster)
        )
    return (int(header.group(1)), int(header.group(2))), stories


# ------------------------------------------------------- display short forms
# Short card / list titles and one-line decks. Every number in these strings
# also appears in STORIES.md (checked by tests/test_main.py).
CARD_DISPLAY = {
    1: ("Kyiv mall strike kills four", "Four killed, 26 hurt in mall strike."),
    2: ("Opera house will dance on", "Debris cleared, will dance on."),
    13: ("Fujian tunnel fire kills 26", "Truck fire kills 26 in tunnel."),
    14: ("Kim wraps up China visit", "Talks by armoured train."),
    15: ("India passes 850-seat bill", "Upper house votes 177–65."),
    25: ("Bitcoin flash crash: $42,600", "Lowest since February 2024."),
}

LIST_DISPLAY = {
    3: ("Drone by German embassy", "Pistorius warns escalation."),
    4: ("Rubio: Russia not serious", "Talks stall as strikes go on."),
    5: ("Denmark joins nuclear pact", "European defence deepens."),
    6: ("Serbia busts $294M ring", "Two Russians held in Serbia."),
    7: ("Russia builds near Finland", "Barracks rise at the border."),
    11: ("Hezbollah 'day of rage'", "Protests sweep Lebanon."),
    12: ("Israel strikes in Syria", "Military confirms the strike."),
    16: ("S. Korea upholds Kim term", "Nine years in total."),
    17: ("Nepal: 3,915 missing dead", "Confirmed toll now 5,366."),
    19: ("Papua riots kill 10", "Toll rises as order returns."),
    22: ("Ethiopia votes on new rule", "A shift to presidential rule."),
    23: ("Drone hits UN guesthouse", "Aid workers hit in Darfur."),
    24: ("Somalia cholera surges", "Clean water runs short."),
    26: ("Huang grilled on smuggling", "Senators press Nvidia chief."),
    27: ("Big Tech backs NSA plan", "Post-quantum shift urged."),
    28: ("California rescues 200", "10.37 in at Thousand Oaks."),
    29: ("Trump touts $1.5T budget", "Reagan forum hears the pitch."),
    30: ("Mexico arrests four mayors", "Operation Swarm nets mayors."),
    31: ("Haiti retakes power plant", "Gangs pushed from key sites."),
}

LIST_COLS = [
    [3, 4, 5, 6, 7, 11, 12],
    [16, 17, 19, 22, 23, 24],
    [26, 27, 28, 29, 30, 31],
]

# ------------------------------------------------------------- world map data
NA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
      (-80, 73), (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
      (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-97, 26), (-105, 22),
      (-110, 24), (-117, 33), (-125, 40), (-124, 48), (-130, 55),
      (-145, 60), (-158, 58), (-168, 66)]
SA = [(-80, 10), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-65, -25), (-57, -30), (-52, -33), (-48, -28), (-40, -20),
      (-35, -9), (-40, -3), (-50, 0), (-55, 5), (-60, 8), (-70, 11),
      (-77, 8), (-80, 10)]
EU = [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
      (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70),
      (40, 68), (45, 68), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
      (19, 42), (12, 44), (8, 44), (3, 42), (0, 39), (-2, 37), (-6, 36),
      (-10, 36)]
AF = [(-6, 35), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28),
      (37, 22), (40, 15), (43, 11), (48, 11), (51, 12), (46, 5), (42, 0),
      (40, -5), (40, -10), (36, -18), (33, -26), (28, -33), (20, -35),
      (16, -30), (13, -20), (12, -10), (9, -1), (9, 4), (4, 6), (-8, 5),
      (-13, 8), (-17, 15), (-17, 21), (-16, 25), (-15, 30), (-10, 31),
      (-6, 35)]
AS = [(32, 70), (45, 68), (60, 70), (75, 73), (90, 75), (105, 77), (120, 74),
      (135, 72), (150, 70), (158, 64), (162, 58), (156, 52), (142, 50),
      (140, 42), (135, 35), (128, 33), (122, 30), (118, 25), (112, 22),
      (108, 18), (105, 10), (102, 8), (99, 12), (96, 16), (92, 21),
      (89, 22), (86, 19), (82, 16), (78, 8), (76, 10), (73, 18), (70, 22),
      (66, 25), (62, 25), (58, 26), (55, 27), (52, 28), (49, 30), (46, 30),
      (43, 28), (40, 25), (38, 20), (36, 15), (34, 12), (36, 18), (39, 21),
      (42, 24), (45, 25), (48, 28), (50, 29), (54, 28), (57, 26), (60, 25),
      (62, 23), (58, 20), (55, 17), (52, 15), (50, 12), (48, 12), (45, 13),
      (43, 13), (40, 15), (38, 16), (36, 18), (35, 20), (33, 22), (32, 25),
      (32, 30), (32, 36), (30, 42), (28, 45), (30, 50), (32, 55), (30, 60),
      (32, 70)]
AU = [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
      (132, -32), (135, -35), (137, -38), (140, -38), (142, -39), (145, -38),
      (147, -39), (150, -37), (153, -32), (153, -27), (151, -24), (149, -20),
      (146, -19), (142, -15), (142, -11), (140, -10), (137, -12), (135, -12),
      (132, -11), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)]
NZ = [(167, -45), (170, -42), (174, -39), (177, -38), (178, -38),
      (175, -40), (172, -43), (168, -46), (167, -45)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
      (-3, 50), (-5, 50)]
JP = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
      (141, 41), (142, 44), (144, 44), (141, 42), (140, 38), (138, 35),
      (135, 33), (132, 31), (130, 31)]
BORNEO = [(109, 1), (111, 3), (114, 4), (117, 2), (118, -1), (116, -3),
          (113, -3), (110, -1), (109, 1)]
SUMATRA = [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (104, -6),
           (102, -4), (100, -1), (97, 2), (95, 5)]
NGUINEA = [(131, -1), (134, -2), (137, -3), (141, -4), (145, -6), (147, -7),
           (146, -8), (142, -8), (138, -8), (135, -6), (132, -4), (131, -1)]
MADAG = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
         (43, -22), (43, -18), (44, -16)]
CONTINENTS = [NA, SA, EU, AF, AS, AU, NZ, UK, JP, BORNEO, SUMATRA, NGUINEA, MADAG]

# story number -> (lon, lat); pin 2 is offset from pin 1 (same city, Kyiv)
PINS = {
    1: (30.5, 50.5), 2: (30.5, 50.5), 8: (56.5, 26.5), 9: (46.7, 24.6),
    10: (34.5, 31.5), 13: (118, 26), 14: (117, 39), 15: (77, 28.6),
    18: (-170, 0), 20: (-16.6, 13.5), 21: (-16, 20), 25: (-74, 40.7),
    32: (178, -17.7),
}
PIN_DXDY = {2: (16, -12), 9: (-2, 10), 13: (14, 12)}
LEGEND_COL1 = [(1, "Kyiv mall"), (2, "Kyiv opera"), (8, "F-16 Hormuz"),
               (9, "Riyadh"), (10, "Gaza storm"), (13, "Fujian fire"),
               (14, "Tianjin")]
LEGEND_COL2 = [(15, "New Delhi"), (18, "El Niño"), (20, "Banjul"),
               (21, "Mauritania"), (25, "New York"), (32, "Fiji")]


# ------------------------------------------------------------ scene drawings
def scene_hero(d, x, y, w, h):
    # dusk sky bands, sea, jet silhouette, drone boat
    top, bot = (232, 196, 150), (70, 110, 140)
    bands = 8
    bh = (h // 2) // bands
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(int(top[c] + (bot[c] - top[c]) * t) for c in range(3))
        d.rectangle([x, y + i * bh, x + w, y + (i + 1) * bh], fill=col)
    d.ellipse([x + w - 70, y + 8, x + w - 26, y + 52], fill=(240, 214, 140))
    sea_y = y + h // 2
    d.rectangle([x, sea_y, x + w, y + h], fill=(38, 78, 104))
    for i, wy in enumerate((sea_y + 14, sea_y + 34, sea_y + 54)):
        d.line([x + 10 + i * 30, wy, x + 90 + i * 40, wy], fill=(120, 160, 190), width=2)
    # jet: fuselage + swept wings + tail
    jx, jy = x + w // 2 - 60, y + 26
    jet = [(jx, jy + 10), (jx + 120, jy), (jx + 132, jy + 8), (jx + 118, jy + 12),
           (jx + 96, jy + 10), (jx + 78, jy + 26), (jx + 62, jy + 10),
           (jx + 30, jy + 14), (jx + 8, jy + 22), (jx + 22, jy + 12)]
    d.polygon(jet, fill=(30, 30, 34))
    d.polygon([(jx + 96, jy + 10), (jx + 104, jy - 6), (jx + 112, jy + 8)], fill=(30, 30, 34))
    # drone boat: hull + mast + wake
    bx, by = x + w // 2 - 40, y + h - 34
    d.polygon([(bx, by), (bx + 84, by), (bx + 72, by + 16), (bx + 12, by + 16)], fill=(20, 22, 26))
    d.line([bx + 42, by, bx + 42, by - 18], fill=(20, 22, 26), width=3)
    d.polygon([(bx + 42, by - 18), (bx + 58, by - 10), (bx + 42, by - 8)], fill=RED)
    d.line([bx - 26, by + 20, bx + 110, by + 20], fill=(180, 205, 220), width=2)


def scene_fire(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 34, 40))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(20, 18, 22))
    for i, fx in enumerate((8, 34, 60)):
        d.polygon([(x + fx, y + h - 18), (x + fx + 12, y + 14 + i * 6),
                   (x + fx + 24, y + h - 18)], fill=(232, 140, 40) if i != 1 else (240, 200, 60))
    d.rectangle([x + 6, y + 6, x + 26, y + 22], fill=(90, 90, 100))
    d.rectangle([x + 70, y + 6, x + 88, y + 18], fill=(90, 90, 100))


def scene_opera(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 200, 170))
    d.polygon([(x + w // 2 - 34, y + 8), (x + w // 2 + 34, y + 8),
               (x + w // 2, y + 26)], fill=(120, 90, 70))
    d.rectangle([x + 8, y + 26, x + w - 8, y + 32], fill=(90, 70, 55))
    for i in range(4):
        cx = x + 16 + i * 20
        d.rectangle([cx, y + 32, cx + 8, y + h - 8], fill=(240, 232, 210))
    d.rectangle([x + 8, y + h - 8, x + w - 8, y + h], fill=(90, 70, 55))
    d.ellipse([x + w - 26, y + 4, x + w - 12, y + 18], fill=(240, 220, 160))


def scene_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 78, 62))
    d.pieslice([x + 14, y + 6, x + w - 14, y + h + 30], 180, 360, fill=(24, 20, 22))
    d.pieslice([x + 26, y + 16, x + w - 26, y + h + 20], 180, 360, fill=(232, 140, 40))
    d.polygon([(x + w // 2 - 10, y + h - 8), (x + w // 2, y + h - 34),
               (x + w // 2 + 10, y + h - 8)], fill=(240, 200, 60))
    d.ellipse([x + 6, y + 2, x + 26, y + 16], fill=(180, 170, 155))
    d.ellipse([x + w - 30, y + 4, x + w - 12, y + 16], fill=(180, 170, 155))


def scene_train(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 214, 220))
    d.line([x, y + h - 12, x + w, y + h - 12], fill=(60, 60, 64), width=3)
    # three linked cars with windows and wheels: reads as a train, not a house
    for i in range(3):
        cx = x + 4 + i * 30
        d.rectangle([cx, y + 16, cx + 27, y + h - 16], fill=(30, 34, 44))
        d.rectangle([cx + 4, y + 22, cx + 11, y + 32], fill=(150, 200, 230))
        d.rectangle([cx + 15, y + 22, cx + 22, y + 32], fill=(150, 200, 230))
        d.ellipse([cx + 5, y + h - 16, cx + 11, y + h - 10], fill=(10, 10, 12))
        d.ellipse([cx + 16, y + h - 16, cx + 22, y + h - 10], fill=(10, 10, 12))
    d.polygon([(x + w - 12, y + 6), (x + w - 2, y + 10), (x + w - 12, y + 14)],
              fill=(200, 40, 30))


def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 200, 170))
    d.rectangle([x + 10, y + 30, x + w - 10, y + h - 6], fill=(168, 138, 100))
    d.pieslice([x + w // 2 - 16, y + 4, x + w // 2 + 16, y + 36], 180, 360,
               fill=(120, 90, 60))
    for i in range(3):
        cx = x + 20 + i * 22
        d.rectangle([cx, y + 38, cx + 8, y + h - 6], fill=(240, 232, 210))
    d.line([x + w // 2, y + 4, x + w // 2, y + 12], fill=INK, width=2)
    d.polygon([(x + w // 2, y + 2), (x + w // 2 + 14, y + 6), (x + w // 2, y + 10)],
              fill=(200, 90, 40))


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 26, 34))
    for i, ch in enumerate((18, 30, 44)):
        cw = x + 8 + i * 16
        d.rectangle([cw, y + h - 10 - ch, cw + 10, y + h - 10], fill=(60, 200, 120) if i < 2 else (220, 60, 50))
    cx, cy, r = x + w - 30, y + h // 2, 22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 180, 40), outline=(180, 130, 20), width=2)
    d.text((cx, cy), "B", font=SANS_B(28), fill=(120, 70, 10), anchor="mm")
    d.line([x + 8, y + 12, x + w - 52, y + 30], fill=(220, 60, 50), width=3)
    d.polygon([(x + w - 52, y + 30), (x + w - 62, y + 22), (x + w - 64, y + 34)],
              fill=(220, 60, 50))


SCENES = {8: scene_hero, 1: scene_fire, 2: scene_opera, 13: scene_tunnel,
          14: scene_train, 15: scene_parliament, 25: scene_bitcoin}


# ------------------------------------------------------------------- render
def render():
    (n_stories, n_regions), stories = parse_stories(STORIES)
    by_num = {s["num"]: s for s in stories}
    assert n_stories == 32 and n_regions == 7, (n_stories, n_regions)
    assert len(stories) == 32
    assert sum(1 for s in stories if s["poster"]) == 13

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 20  # side margin
    y = 10

    # --- masthead ---
    f_title = SERIF_B(TEXT_SIZES["masthead"])
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, y), title, font=f_title, fill=INK)
    y += text_h(f_title) + 4
    f_ed = SANS(TEXT_SIZES["edition"])
    ed = "SATURDAY 5 DECEMBER 2026  ·  32 STORIES  ·  7 REGIONS  ·  6 CONTINENTS"
    ew = d.textlength(ed, font=f_ed)
    d.text(((W - ew) / 2, y), ed, font=f_ed, fill=INK)
    y += text_h(f_ed) + 8
    d.line([M, y, W - M, y], fill=RULE, width=3)
    y += 5
    d.line([M, y, W - M, y], fill=RULE, width=1)
    y += 6
    masthead_h = y - 10

    # --- ticker ---
    tick_h = 30
    d.rectangle([M, y, W - M, y + tick_h], fill=RED)
    tick = "F-16 DOWN, PILOT RESCUED   •   BITCOIN CRASHES TO $42,600   •   GAMBIA VOTES"
    f_tick = SANS_B(TEXT_SIZES["ticker"])
    while d.textlength(tick, font=f_tick) > (W - 2 * M - 24) and TEXT_SIZES["ticker"] > 18:
        TEXT_SIZES["ticker"] -= 1
        f_tick = SANS_B(TEXT_SIZES["ticker"])
    d.text((M + 12, y + (tick_h - text_h(f_tick)) // 2 - 1), tick, font=f_tick, fill=(255, 255, 255))
    y += tick_h + 5

    # --- hero: F-16 story ---
    hero_h = 132
    hero_y = y
    scene_w = 400
    d.rectangle([M, hero_y, M + scene_w, hero_y + hero_h], outline=RULE, width=2)
    SCENES[8](d, M + 2, hero_y + 2, scene_w - 4, hero_h - 4)
    tx = M + scene_w + 16
    tw_col = W - M - tx
    f_hh = SERIF_B(TEXT_SIZES["hero_headline"])
    d.text((tx, hero_y + 2), "F-16 down over Strait of Hormuz", font=f_hh, fill=INK)
    f_deck = SANS(TEXT_SIZES["deck"])
    deck_lines = wrap(d, "Pilot rescued by drone boat as the Pentagon suspects Iranian fire.",
                      f_deck, tw_col)
    dy = hero_y + 2 + text_h(f_hh) + 6
    for ln in deck_lines:
        d.text((tx, dy), ln, font=f_deck, fill=INK)
        dy += text_h(f_deck) + 2
    # stat chip: 2ND + DRONE-BOAT RESCUE (measured, never overlapping)
    chip_y = hero_y + hero_h - 42
    f_stat = SERIF_B(TEXT_SIZES["stat"])
    f_chip = SANS_B(TEXT_SIZES["deck"])
    stat_w = d.textlength("2ND", font=f_stat)
    label_w = d.textlength("DRONE-BOAT RESCUE", font=f_chip)
    chip_w = int(stat_w + 14 + label_w + 20)
    d.rectangle([tx, chip_y, tx + chip_w, chip_y + 40], outline=RED, width=2)
    d.text((tx + 10, chip_y + 2), "2ND", font=f_stat, fill=RED)
    d.text((tx + 10 + stat_w + 8, chip_y + 10), "DRONE-BOAT RESCUE", font=f_chip, fill=RED)
    y = hero_y + hero_h + 5

    # --- map band ---
    map_h = 144
    map_y = y
    map_x0, map_w = M, 640
    d.rectangle([map_x0, map_y, map_x0 + map_w, map_y + map_h], fill=SEA,
                outline=RULE, width=2)

    def project(lon, lat):
        px = map_x0 + 2 + (lon + 180) / 360 * (map_w - 4)
        py = map_y + 2 + (80 - lat) / 136 * (map_h - 4)
        return px, py

    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # graticule hint: equator
    _, eq_y = project(0, 0)
    d.line([map_x0 + 2, eq_y, map_x0 + map_w - 2, eq_y], fill=(170, 185, 195), width=1)
    # pins (clamped inside the map box so none is clipped by the border)
    f_pin = SANS_B(14)
    for num, (lon, lat) in sorted(PINS.items()):
        px, py = project(lon, lat)
        dx, dy = PIN_DXDY.get(num, (0, 0))
        px = min(max(px + dx, map_x0 + 12), map_x0 + map_w - 12)
        py = min(max(py + dy, map_y + 12), map_y + map_h - 12)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px, py), str(num), font=f_pin, fill=(255, 255, 255), anchor="mm")
    # legend, two columns right of the map
    lx = map_x0 + map_w + 16
    col_w = (W - M - lx) // 2
    f_leg = SANS(TEXT_SIZES["legend"])
    f_leg_b = SANS_B(TEXT_SIZES["legend"])
    d.text((lx, map_y + 2), "WHERE IT HAPPENED", font=f_leg_b, fill=RED)
    for col_i, col in enumerate((LEGEND_COL1, LEGEND_COL2)):
        cx = lx + col_i * col_w
        ly = map_y + 2 + text_h(f_leg_b) + 6
        for num, label in col:
            d.ellipse([cx, ly + 3, cx + 16, ly + 19], fill=RED)
            d.text((cx + 8, ly + 11), str(num), font=SANS_B(12),
                   fill=(255, 255, 255), anchor="mm")
            d.text((cx + 22, ly), label, font=f_leg, fill=INK)
            ly += 20
    y = map_y + map_h + 5

    # --- grid: 6 illustrated cards, 3 rows x 2 cols ---
    grid_y = y
    f_sec = SANS_B(TEXT_SIZES["section"])
    d.text((M, grid_y), "IN PICTURES", font=f_sec, fill=RED)
    grid_top = grid_y + text_h(f_sec) + 4
    card_nums = [1, 2, 13, 14, 15, 25]
    col_w = (W - 2 * M - 12) // 2
    row_h = 54
    for i, num in enumerate(card_nums):
        row, col = divmod(i, 2)
        cx = M + col * (col_w + 12)
        cy = grid_top + row * (row_h + 6)
        title, deck = CARD_DISPLAY[num]
        thumb = 96
        d.rectangle([cx, cy, cx + thumb, cy + row_h], outline=RULE, width=1)
        SCENES[num](d, cx + 1, cy + 1, thumb - 2, row_h - 2)
        tx2 = cx + thumb + 10
        tw2 = cx + col_w - tx2
        f_hd = SERIF_B(TEXT_SIZES["headline"])
        d.text((tx2, cy + 1), fit_text(d, title, f_hd, tw2), font=f_hd, fill=INK)
        f_dk = SANS(TEXT_SIZES["deck"])
        d.text((tx2, cy + 1 + text_h(f_hd) + 3), fit_text(d, deck, f_dk, tw2),
               font=f_dk, fill=MUTED)
    y = grid_top + 3 * row_h + 2 * 6 + 5

    # --- ALSO TODAY: 19 text stories, 3 columns, title + 1-line deck ---
    also_y = y
    d.text((M, also_y), "ALSO TODAY", font=f_sec, fill=RED)
    d.line([M + 150, also_y + 12, W - M, also_y + 12], fill=RULE, width=1)
    list_top = also_y + text_h(f_sec) + 6
    col_w3 = (W - 2 * M - 2 * 12) // 3
    row_h3 = 44
    f_lt = SANS_B(TEXT_SIZES["list"])
    f_ld = SANS(TEXT_SIZES["list"])
    for ci, col in enumerate(LIST_COLS):
        cx = M + ci * (col_w3 + 12)
        ly = list_top
        for num in col:
            title, deck = LIST_DISPLAY[num]
            d.text((cx, ly), fit_text(d, title, f_lt, col_w3), font=f_lt, fill=INK)
            d.text((cx, ly + text_h(f_lt) + 1), fit_text(d, deck, f_ld, col_w3),
                   font=f_ld, fill=MUTED)
            ly += row_h3
    y = list_top + 7 * row_h3 + 5

    # --- footer: restructured LEFT OUT strip ---
    foot_y = y
    d.rectangle([M, foot_y, W - M, foot_y + 44], fill=FOOTER_BG)
    d.line([M, foot_y, W - M, foot_y], fill=RED, width=3)
    f_ft = SANS_B(TEXT_SIZES["footer"])
    d.text((M + 12, foot_y + 5),
           "NOT IN THIS EDITION — EXCLUDED FROM TODAY'S POSTER",
           font=f_ft, fill=MUTED)
    f_fi = SANS(TEXT_SIZES["footer"])
    d.text((M + 12, foot_y + 5 + text_h(f_ft) + 2),
           "Oman tanker rescue  •  UN secretary-general deadlock  •  "
           "Indigenous remains return from Paris",
           font=f_fi, fill=INK)
    y = foot_y + 44

    # --- sharpen + save ---
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
    img.save(OUT, optimize=True)
    print(f"rendered {OUT} {img.size} final_y={y} masthead_h={masthead_h}")
    if y > H:
        print(f"OVERFLOW by {y - H}px")
    return y


if __name__ == "__main__":
    final_y = render()
    sys.exit(0 if final_y <= H else 1)
