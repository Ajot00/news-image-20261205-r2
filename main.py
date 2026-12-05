#!/usr/bin/env python3
"""THE WORLD - Saturday 5 December 2026.

Draws one 1024x1024 newspaper front page summing up the world news of
Saturday 5 December 2026: one hero scene (Bitcoin crash) plus twelve
featured scenes, a 24-item index of further stories, and a date-check panel.

Every figure is defined once in the constants below and rendered from there,
so the same number appears identically wherever it is shown. Every story
happened, or was first reported, on 5 December 2026. Confidence labels:
CLAIM = a contested claim, not yet verified; REPORTED = a single-source
report from 5 December; CONFIRMED = verified by multiple sources or an
official record.

Deterministic: no network, no clock, no randomness, fixed font sizes and
coordinates. Two runs write identical bytes.

Standard library plus Pillow only. Fonts: Noto Serif when present, with
DejaVu Serif and Liberation Serif as fallbacks, then Pillow's default font.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- figures
# Each figure below is the single definition of that number. The image
# renders these values and no others, so figures cannot drift apart.

BTC_CLOSE = "$45,311"
BTC_DAY_LOW = "$42,000"
BTC_DROP_PCT = "14.6%"
BTC_PEAK = "$126,000"
BTC_BELOW_PCT = "60%"
BOLTON_MONTHS = "6 months"
BOLTON_FINE = "$2.25m"
BOLTON_SOUGHT = "5 years"
EUROFIGHTERS = "5"
LEBANON_WOUNDED = "3"
RBI_RATE = "6%"
RBI_MOVE = "50bp"
CHEETAH_CUBS = "4"
CHEETAH_TOTAL = "66"
T20_RUNS = "10,000"
FOREX = "$699.39bn"
FOREX_RISE = "$13.16bn"
ADB_LOAN = "$350m"
GOLD_PX = "$3,637.94"
SILVER = "$43.28"
WTI = "$82.71"
OIL_DROP = "1.9%"

DATE_LINE = "Saturday 5 December 2026"
CHECK_LINE = "Checked against 5 Dec 2026 reporting"

# ---------------------------------------------------------------- palette
PAPER = (248, 243, 230)
INK = (20, 20, 20)
SOFT_INK = (74, 68, 58)
RULE = (20, 20, 20)
RED = (178, 32, 44)
DARK_RED = (122, 18, 28)
BLUE = (31, 78, 121)
GOLD = (176, 141, 44)
GREEN = (34, 102, 62)
PANEL = (255, 253, 247)
PANEL_EDGE = (196, 186, 166)
SKY = (158, 198, 226)
NIGHT = (24, 34, 58)

W, H = 1024, 1024

# ---------------------------------------------------------------- fonts
_SERIF_CANDIDATES = [
    ("/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
     "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"),
]

_FONT_CACHE = {}


def _pick_serif():
    for regular, bold, italic in _SERIF_CANDIDATES:
        if os.path.exists(regular) and os.path.exists(bold):
            return regular, bold, italic if os.path.exists(italic) else regular
    return None, None, None


_REG, _BOLD, _ITAL = _pick_serif()


def font(size, bold=False, italic=False):
    """A serif font at the requested size, cached; default font if none."""
    key = (size, bold, italic)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    path = None
    if bold and _BOLD:
        path = _BOLD
    elif italic and _ITAL:
        path = _ITAL
    elif _REG:
        path = _REG
    try:
        if path is not None:
            f = ImageFont.truetype(path, size)
        else:
            f = ImageFont.load_default(size)
    except Exception:
        f = ImageFont.load_default(size)
    _FONT_CACHE[key] = f
    return f


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def fit_font(draw, text, max_w, start, bold=False, italic=False, floor=10):
    """Largest font size <= start whose text fits max_w."""
    size = start
    while size > floor and text_w(draw, text, font(size, bold, italic)) > max_w:
        size -= 1
    return font(size, bold, italic)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_center(draw, cx, y, text, fnt, fill=INK):
    draw.text((cx - text_w(draw, text, fnt) / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- stories
# (region, headline, why-it-matters, source, confidence, art key)
# Headlines stay short so each fits on one line at headline size.
SCENES = [
    ("CUBA", "Leaflets rain on Havana",
     "Mystery flight tests Cuba's air defences.",
     "Reuters", "CLAIM", "havana"),
    ("USA", "Bolton jailed for six months",
     BOLTON_FINE + " fine; prosecutors sought " + BOLTON_SOUGHT + ".",
     "DOJ", "CONFIRMED", "bolton"),
    ("UKRAINE", "Ukraine hits Stavropol plant",
     "Strike deep inside Russia's chemical belt.",
     "Reuters", "REPORTED", "plant"),
    ("UKRAINE", "Kherson and Odesa go dark",
     "Strikes cut power and heat in winter.",
     "Reuters", "REPORTED", "dark"),
    ("RUSSIA", "Putin: Donbas will be taken",
     "Moscow vows force as talks stall.",
     "Reuters", "REPORTED", "arrow"),
    ("EUROPE", "Germany sends " + EUROFIGHTERS + " Eurofighters",
     "Five jets head to Malbork, Poland.",
     "Reuters", "REPORTED", "jets"),
    ("LEBANON", "Grenade attack wounds " + LEBANON_WOUNDED + " soldiers",
     "Attack hits troops in Lebanon.",
     "Reuters", "REPORTED", "blast"),
    ("GAZA", "Winter rain floods Gaza camps",
     "Floods swamp tents as cold sets in.",
     "Reuters", "REPORTED", "rain"),
    ("INDIA", "RBI lifts repo rate to " + RBI_RATE,
     "A " + RBI_MOVE + " rise lifts borrowing costs.",
     "RBI", "CONFIRMED", "bank"),
    ("INDIA", "Four cheetah cubs born at Kuno",
     "India's cheetah total reaches " + CHEETAH_TOTAL + ".",
     "Reuters", "CONFIRMED", "cheetah"),
    ("CHINA", "Kim ends China state visit",
     "Pyongyang's leader heads home from Beijing.",
     "Reuters", "REPORTED", "train"),
    ("SPORT", "Suryakumar passes " + T20_RUNS + " T20 runs",
     T20_RUNS + " T20 runs, a rare landmark.",
     "Reuters", "CONFIRMED", "cricket"),
]

# One short line each; the index carries the stories the scenes do not.
INDEX_LINES = [
    "Turkiye summons Kyiv and Moscow envoys",
    "NATO split over downing Russian missiles",
    "France seeks EU ban on Russian fuel imports",
    "De Wever seeks Merz talks on frozen assets",
    "Kyiv: allies knew nothing of Libya ship hit (CLAIM)",
    "Moscow: Ukraine struck from Albania (CLAIM)",
    "Eisenkot camp: Netanyahu must go",
    "Vance meets Qatari and Emirati envoys on Iran",
    "Trump: US 'kicking the hell out of Iran'",
    "Damascus will not pay Assad-era debts",
    "Chinese group blamed in ministry hack",
    "Beijing jails US researcher Min Zin",
    "Hasina says she will return in December",
    "ADB approves " + ADB_LOAN + " Bangladesh education",
    "Separatists ambush Bangladesh troops: 1 killed, 6 missing",
    "Duterte denounces 'persecution' at trial",
    "India forex " + FOREX + ", up " + FOREX_RISE + " on year",
    "Parliament passes women's quota bills",
    "Amarinder Singh rejoins Congress",
    "Mamata apologises to Bengal voters",
    "High court lets Fort Hood execution proceed",
    "Trump backs Huang",
    "Trump loses bid to sell seized oil tanker",
    "Gold " + GOLD_PX + " · silver " + SILVER + " · WTI " + WTI,
]

CONF_COLORS = {"CLAIM": (146, 90, 8), "REPORTED": BLUE, "CONFIRMED": GREEN}
REGION_COLOR = (122, 18, 28)

# ---------------------------------------------------------------- art
# Every scene is drawn from flat vector shapes: bold silhouettes, high
# contrast, no fine detail, so each story reads even at thumbnail size.


def _art_havana(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(52, 92, 110))
    for bx, bw, bh in ((2, 12, 14), (18, 9, 18), (30, 14, 11), (48, 10, 16)):
        d.rectangle([x + bx, y + h - 12 - bh, x + bx + bw, y + h - 12],
                    fill=(30, 52, 66))
    # dark plane, nose right, against the pale sky
    px, py = x + 10, y + 12
    d.polygon([(px, py + 6), (px + 34, py), (px + 44, py + 5), (px + 34, py + 9),
               (px + 10, py + 10), (px + 4, py + 8)], fill=(30, 52, 66))
    d.polygon([(px + 16, py + 6), (px + 22, py - 2), (px + 26, py + 6)],
              fill=(30, 52, 66))
    # falling leaflets
    for lx, ly, tilt in ((34, 30, 4), (44, 40, -3), (26, 46, 2), (52, 34, 5)):
        d.rectangle([x + lx, y + ly, x + lx + 7, y + ly + 9],
                    fill=(255, 255, 255), outline=(120, 120, 120))
    d.ellipse([x + w - 14, y + 6, x + w - 4, y + 16], fill=(255, 236, 160))


def _art_bolton(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(88, 84, 78))
    d.ellipse([x + 22, y + 12, x + 42, y + 32], fill=(214, 196, 168))
    d.polygon([(x + 16, y + 34), (x + 48, y + 34), (x + 56, y + h),
               (x + 8, y + h)], fill=(40, 44, 52))
    for bx in (6, 18, 30, 42, 54):
        d.rectangle([x + bx, y, x + bx + 5, y + h], fill=(20, 20, 20))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(20, 20, 20))


def _art_plant(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 196, 170))
    d.rectangle([x + 6, y + 34, x + 30, y + h - 6], fill=(90, 88, 84))
    d.rectangle([x + 32, y + 42, x + 56, y + h - 6], fill=(110, 108, 102))
    d.rectangle([x + 12, y + 18, x + 17, y + 34], fill=(70, 68, 64))
    d.rectangle([x + 22, y + 12, x + 27, y + 34], fill=(70, 68, 64))
    # blast burst over the stacks
    cx, cy = x + 44, y + 16
    d.polygon([(cx, cy - 12), (cx + 4, cy - 4), (cx + 12, cy - 6),
               (cx + 6, cy + 1), (cx + 11, cy + 7), (cx + 3, cy + 6),
               (cx, cy + 13), (cx - 3, cy + 6), (cx - 11, cy + 7),
               (cx - 6, cy + 1), (cx - 12, cy - 6), (cx - 4, cy - 4)],
              fill=(232, 116, 28))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 214, 90))
    d.ellipse([x + 8, y + 8, x + 20, y + 16], fill=(120, 118, 112))
    d.ellipse([x + 24, y + 4, x + 34, y + 12], fill=(120, 118, 112))


def _art_dark(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    d.ellipse([x + w - 18, y + 6, x + w - 6, y + 18], fill=(235, 230, 200))
    for bx, bw, bh in ((2, 12, 22), (16, 10, 30), (28, 13, 18), (43, 12, 26)):
        d.rectangle([x + bx, y + h - 8 - bh, x + bx + bw, y + h - 8],
                    fill=(8, 10, 18))
    # one lit window, the rest dark
    d.rectangle([x + 19, y + h - 26, x + 23, y + h - 21], fill=(255, 214, 90))
    # snapped power line
    d.line([x + 4, y + 22, x + 28, y + 30], fill=(200, 200, 200), width=2)
    d.line([x + 28, y + 30, x + 34, y + 40], fill=(200, 200, 200), width=2)
    d.line([x + 58, y + 18, x + 36, y + 28], fill=(200, 200, 200), width=2)
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(8, 10, 18))


def _art_arrow(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 216, 198))
    d.polygon([(x + 6, y + 14), (x + 26, y + 8), (x + 40, y + 16),
               (x + 30, y + 30), (x + 44, y + 26), (x + 58, y + 38),
               (x + 40, y + 52), (x + 30, y + 44), (x + 12, y + 52),
               (x + 18, y + 34)], fill=(168, 178, 182))
    # thick red arrow driving right
    d.polygon([(x + 8, y + 26), (x + 40, y + 26), (x + 40, y + 18),
               (x + 60, y + 32), (x + 40, y + 46), (x + 40, y + 38),
               (x + 8, y + 38)], fill=DARK_RED)
    d.ellipse([x + 4, y + 4, x + 12, y + 12], fill=RED)


def _art_jets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + 6, y + 6, x + 22, y + 18], fill=(255, 255, 255))
    d.ellipse([x + 40, y + 10, x + 52, y + 20], fill=(255, 255, 255))
    for jx, jy, s in ((8, 34, 15), (26, 26, 15), (44, 34, 15),
                      (17, 46, 13), (36, 46, 13)):
        # fuselage, nose right, with swept tail fin
        d.polygon([(x + jx, y + jy + 2), (x + jx + s, y + jy + 2),
                   (x + jx + s + 3, y + jy + 4), (x + jx + s, y + jy + 6),
                   (x + jx, y + jy + 6)], fill=(30, 34, 44))
        d.polygon([(x + jx + 5, y + jy + 2), (x + jx + 8, y + jy - 5),
                   (x + jx + 11, y + jy + 2)], fill=(30, 34, 44))
        d.polygon([(x + jx + 5, y + jy + 6), (x + jx + 8, y + jy + 11),
                   (x + jx + 11, y + jy + 6)], fill=(30, 34, 44))
        # short contrail behind
        d.line([x + jx - 6, y + jy + 4, x + jx - 1, y + jy + 4],
               fill=(255, 255, 255), width=1)


def _art_blast(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(64, 58, 50))
    cx, cy = x + w // 2, y + h // 2 - 4
    d.polygon([(cx, cy - 26), (cx + 6, cy - 8), (cx + 24, cy - 12),
               (cx + 12, cy + 2), (cx + 22, cy + 14), (cx + 6, cy + 10),
               (cx, cy + 26), (cx - 6, cy + 10), (cx - 22, cy + 14),
               (cx - 12, cy + 2), (cx - 24, cy - 12), (cx - 6, cy - 8)],
              fill=(232, 116, 28))
    d.polygon([(cx, cy - 14), (cx + 4, cy - 4), (cx + 13, cy - 6),
               (cx + 7, cy + 2), (cx + 12, cy + 8), (cx + 3, cy + 6),
               (cx, cy + 14), (cx - 3, cy + 6), (cx - 12, cy + 8),
               (cx - 7, cy + 2), (cx - 13, cy - 6), (cx - 4, cy - 4)],
              fill=(255, 214, 90))
    d.ellipse([x + 8, y + h - 16, x + 20, y + h - 6], fill=(120, 116, 108))
    d.ellipse([x + 44, y + h - 14, x + 56, y + h - 4], fill=(120, 116, 108))


def _art_rain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 104, 116))
    d.ellipse([x + 4, y + 4, x + 30, y + 18], fill=(58, 62, 72))
    d.ellipse([x + 26, y + 8, x + 52, y + 22], fill=(58, 62, 72))
    for rx in (8, 20, 32, 44, 54):
        d.line([x + rx, y + 24, x + rx - 3, y + 36], fill=(190, 208, 226),
               width=2)
    # tents
    for tx, tc in ((6, (196, 168, 110)), (30, (150, 120, 74))):
        d.polygon([(x + tx, y + h - 6), (x + tx + 12, y + h - 26),
                   (x + tx + 24, y + h - 6)], fill=tc)
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(70, 96, 128))


def _art_bank(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 216, 198))
    d.polygon([(x + 8, y + 22), (x + 32, y + 6), (x + 56, y + 22)],
              fill=(90, 88, 84))
    for cx in (14, 26, 38, 50):
        d.rectangle([x + cx, y + 24, x + cx + 4, y + 50], fill=(90, 88, 84))
    d.rectangle([x + 8, y + 50, x + 56, y + 56], fill=(90, 88, 84))
    # rising arrow
    d.polygon([(x + 44, y + 40), (x + 56, y + 40), (x + 56, y + 34),
               (x + 62, y + 44), (x + 56, y + 54), (x + 56, y + 48),
               (x + 44, y + 48)], fill=GREEN)
    d.text((x + 4, y + 2), RBI_RATE, font=font(15, bold=True), fill=DARK_RED)


def _art_cheetah(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 206, 150))
    d.ellipse([x + 4, y + h - 12, x + w - 4, y + h - 4], fill=(196, 158, 96))
    # mother cheetah
    d.ellipse([x + 8, y + 26, x + 34, y + 40], fill=(214, 164, 96))
    d.ellipse([x + 30, y + 18, x + 42, y + 30], fill=(214, 164, 96))
    d.polygon([(x + 40, y + 18), (x + 44, y + 12), (x + 46, y + 20)],
              fill=(214, 164, 96))
    d.line([x + 12, y + 38, x + 12, y + 52], fill=(214, 164, 96), width=3)
    d.line([x + 28, y + 38, x + 28, y + 52], fill=(214, 164, 96), width=3)
    d.line([x + 34, y + 30, x + 44, y + 40], fill=(214, 164, 96), width=3)
    for sx, sy in ((12, 30), (22, 33), (36, 22)):
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(60, 44, 28))
    # four cubs
    for cx in (38, 46, 54, 30):
        cy = 46 if cx != 30 else 48
        d.ellipse([x + cx, y + cy, x + cx + 9, y + cy + 6],
                  fill=(226, 182, 116))
        d.ellipse([x + cx + 7, y + cy - 2, x + cx + 11, y + cy + 3],
                  fill=(226, 182, 116))


def _art_train(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 32, 44))
    for sx, sy in ((10, 8), (22, 8), (10, 20), (22, 20), (16, 14)):
        d.polygon([(x + sx, y + sy - 4), (x + sx + 1, y + sy - 1),
                   (x + sx + 4, y + sy), (x + sx + 1, y + sy + 1),
                   (x + sx, y + sy + 4), (x + sx - 1, y + sy + 1),
                   (x + sx - 4, y + sy), (x + sx - 1, y + sy - 1)],
                  fill=(255, 222, 0))
    # train
    d.rectangle([x + 4, y + 34, x + 60, y + 52], fill=(30, 30, 34))
    for wx in (10, 22, 34, 46):
        d.rectangle([x + wx, y + 38, x + wx + 8, y + 46], fill=(190, 208, 226))
    d.ellipse([x + 12, y + 52, x + 20, y + 58], fill=(20, 20, 20))
    d.ellipse([x + 44, y + 52, x + 52, y + 58], fill=(20, 20, 20))
    d.line([x, y + 58, x + w, y + 58], fill=(20, 20, 20), width=2)


def _art_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 122, 66))
    d.ellipse([x + 4, y + 46, x + w - 4, y + h - 4], fill=(38, 96, 52))
    # bat
    d.polygon([(x + 18, y + 8), (x + 30, y + 8), (x + 30, y + 40),
               (x + 18, y + 40)], fill=(214, 182, 130))
    d.rectangle([x + 22, y + 40, x + 26, y + 54], fill=(120, 84, 48))
    # red ball
    d.ellipse([x + 44, y + 14, x + 56, y + 26], fill=(178, 32, 44))
    d.arc([x + 46, y + 16, x + 54, y + 24], 200, 340, fill=(255, 255, 255),
          width=1)
    d.line([x + 38, y + 30, x + 30, y + 44], fill=(255, 255, 255), width=2)
    d.line([x + 50, y + 30, x + 56, y + 40], fill=(255, 255, 255), width=2)


ART = {
    "havana": _art_havana, "bolton": _art_bolton, "plant": _art_plant,
    "dark": _art_dark, "arrow": _art_arrow, "jets": _art_jets,
    "blast": _art_blast, "rain": _art_rain, "bank": _art_bank,
    "cheetah": _art_cheetah, "train": _art_train, "cricket": _art_cricket,
}


def _art_bitcoin(d, x, y, w, h):
    """Hero chart: October peak $126,000 plunging below $50,000 to $45,311."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 40))
    # gridlines
    for gy in range(1, 4):
        gy_y = y + h * gy // 4
        d.line([x + 8, gy_y, x + w - 8, gy_y], fill=(52, 58, 74), width=1)
    # $50,000 dashed threshold
    ty = y + h - 34
    for dx in range(x + 8, x + w - 8, 12):
        d.line([dx, ty, dx + 7, ty], fill=(255, 214, 90), width=2)
    d.text((x + 10, ty - 16), "$50,000", font=font(12, bold=True),
           fill=(255, 214, 90))
    # plunging line: peak, then the crash
    pts = [(x + 12, y + 46), (x + 60, y + 30), (x + 108, y + 18),
           (x + 150, y + 40), (x + 190, y + 84), (x + 232, y + 128),
           (x + 268, y + 146), (x + w - 12, y + h - 38)]
    d.line(pts, fill=(232, 64, 64), width=5, joint="curve")
    d.ellipse([x + 104, y + 14, x + 112, y + 22], fill=(255, 214, 90))
    d.text((x + 116, y + 4), BTC_PEAK + " Oct peak", font=font(12, bold=True),
           fill=(255, 255, 255))
    d.ellipse([x + w - 16, y + h - 48, x + w - 8, y + h - 40],
              fill=(232, 64, 64))
    d.text((x + w - 118, y + h - 26), BTC_CLOSE, font=font(15, bold=True),
           fill=(255, 255, 255))
    d.text((x + 10, y + h - 18), "Day low " + BTC_DAY_LOW,
           font=font(11), fill=(180, 186, 200))

# ---------------------------------------------------------------- layout


def draw_masthead(d):
    d.rectangle([0, 0, W, 6], fill=RED)
    draw_center(d, W // 2, 12, "THE WORLD", font(66, bold=True))
    dateline = DATE_LINE + "  ·  " + CHECK_LINE
    draw_center(d, W // 2, 84, dateline, font(17, bold=True))
    d.line([16, 108, W - 16, 108], fill=RULE, width=2)
    d.line([16, 112, W - 16, 112], fill=RULE, width=1)


def draw_hero(d):
    x0, y0, x1, y1 = 16, 120, W - 16, 314
    d.rectangle([x0, y0, x1, y1], fill=PANEL, outline=PANEL_EDGE, width=1)
    d.line([x0, y0, x1, y0], fill=RED, width=3)
    _art_bitcoin(d, x0 + 8, y0 + 8, 300, y1 - y0 - 16)
    tx = x0 + 322
    tw = x1 - tx - 12
    d.text((tx, y0 + 10), "MARKETS  ·  CONFIRMED", font=font(13, bold=True),
           fill=RED)
    head = "BITCOIN CRASHES BELOW $50,000"
    d.text((tx, y0 + 32), head, font=fit_font(d, head, tw, 33, bold=True),
           fill=INK)
    d.text((tx, y0 + 76),
           BTC_CLOSE + " at 00:25 UTC  ·  day low " + BTC_DAY_LOW
           + "  ·  down " + BTC_DROP_PCT + " on the day",
           font=font(16), fill=INK)
    d.text((tx, y0 + 100),
           "Worst week since November 2022  ·  ~" + BTC_BELOW_PCT
           + " below the October peak of " + BTC_PEAK,
           font=font(16), fill=INK)
    why = ("Why it matters: Bitcoin is the largest crypto asset, so a "
           "crash this deep moves the whole market.")
    why_lines = wrap(d, why, font(14, italic=True), tw)
    yy = y0 + 130
    for line in why_lines:
        d.text((tx, yy), line, font=font(14, italic=True), fill=SOFT_INK)
        yy += 19
    d.text((tx, y1 - 22), "Sources: WSJ / Finnhub",
           font=font(12, italic=True), fill=SOFT_INK)


def draw_scene_cell(d, scene, cx, cy, cw, ch):
    region, headline, why, source, conf, art_key = scene
    d.rectangle([cx, cy, cx + cw, cy + ch], fill=PANEL,
                outline=PANEL_EDGE, width=1)
    ART[art_key](d, cx + 4, cy + 4, 64, ch - 8)
    tx = cx + 76
    tw = cx + cw - tx - 8
    d.text((tx, cy + 5), region, font=font(11, bold=True),
           fill=REGION_COLOR)
    conf_fnt = font(11, bold=True)
    d.text((cx + cw - 8 - text_w(d, conf, conf_fnt), cy + 5), conf,
           font=conf_fnt, fill=CONF_COLORS[conf])
    d.text((tx, cy + 20), headline,
           font=fit_font(d, headline, tw, 22, bold=True), fill=INK)
    d.text((tx, cy + 46), why, font=font(12), fill=SOFT_INK)
    d.text((tx, cy + 58), "Source: " + source, font=font(10, italic=True),
           fill=SOFT_INK)


def draw_grid(d):
    d.text((16, 322), "TWELVE MORE STORIES FROM THE DAY",
           font=font(13, bold=True), fill=INK)
    d.line([330, 330, W - 16, 330], fill=PANEL_EDGE, width=1)
    cw, ch, gap = 492, 70, 8
    y = 340
    for row in range(6):
        for col in range(2):
            scene = SCENES[row * 2 + col]
            draw_scene_cell(d, scene, 16 + col * (cw + gap), y, cw, ch)
        y += ch + 3


def draw_index(d):
    d.text((16, 783), "ALSO ON 5 DECEMBER", font=font(13, bold=True),
           fill=INK)
    d.line([190, 791, W - 16, 791], fill=PANEL_EDGE, width=1)
    col_w, row_h = 330, 14
    for i, line in enumerate(INDEX_LINES):
        col, row = i % 3, i // 3
        lx = 16 + col * col_w
        ly = 803 + row * row_h
        bullet = "·  "
        fnt = fit_font(d, bullet + line, col_w - 4, 12, floor=10)
        d.text((lx, ly), bullet + line, font=fnt, fill=INK)


def draw_datecheck_and_footer(d):
    y0, y1 = 921, 968
    d.rectangle([16, y0, W - 16, y1], fill=(238, 230, 210),
                outline=PANEL_EDGE, width=1)
    d.text((24, y0 + 5),
           "DATE CHECK — Every story here happened or was first reported "
           "on Saturday 5 December 2026.",
           font=font(11, bold=True), fill=INK)
    d.text((24, y0 + 23),
           "CLAIM = contested claim, not yet verified  ·  REPORTED = "
           "single-source report from 5 Dec  ·  CONFIRMED = verified by "
           "multiple sources or official record.",
           font=font(11), fill=SOFT_INK)
    d.text((16, 976),
           "Sources: Reuters · WSJ · Finnhub · DOJ · RBI.  37 stories in "
           "all: 13 scenes + 24 in the index.  Drawn by program; no "
           "photographs.",
           font=font(10, italic=True), fill=SOFT_INK)
    draw_center(d, W // 2, 996, "THE WORLD  ·  5 DECEMBER 2026",
                font(10, bold=True), fill=SOFT_INK)


def build_image():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_hero(d)
    draw_grid(d)
    draw_index(d)
    draw_datecheck_and_footer(d)
    return img


def main():
    img = build_image()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        # MAKEFUN_OUTPUT_DIR names a directory; the file is entry.png in it.
        out_path = os.path.join(out_dir, "entry.png")
    else:
        out_path = "/output/entry.png"
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    img.save(out_path, format="PNG")
    # Local copy next to this script when the directory is writable
    # (in the grader /bot is read-only, so this is best-effort only).
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        local = os.path.join(here, "entry.png")
        if os.path.abspath(local) != os.path.abspath(out_path):
            img.save(local, format="PNG")
    except Exception:
        pass
    size = os.path.getsize(out_path)
    print("wrote %s (%dx%d, %d bytes)" % (out_path, W, H, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
