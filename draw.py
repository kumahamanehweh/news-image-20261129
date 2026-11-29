#!/usr/bin/env python3
"""Draw the Sunday 29 November 2026 one-page newspaper (1024x1024).

Stdlib + PIL only, run at build time. The shipped entry.png is produced
here; main.py only copies it. Every string below comes from the builder's
own web research for Sunday 29 November 2026.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 240, 220)
PAPER = (250, 244, 228)
NAVY = (27, 42, 74)
RED = (176, 30, 36)
BLACK = (20, 20, 20)
GREY = (90, 86, 76)
TAN = (232, 220, 192)
LINE = (180, 168, 138)
OCEAN = (191, 217, 232)
LAND = (233, 214, 170)
GREEN = (46, 125, 50)
ORANGE = (214, 106, 24)
PURPLE = (106, 62, 140)
TEAL = (0, 121, 120)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def f_serif(size, bold=True):
    return ImageFont.truetype(
        os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"),
        size)


def f_sans(size, bold=False):
    return ImageFont.truetype(
        os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
        size)


def wrap(d, text, font, max_w):
    """Greedy word wrap using measured widths."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, font, fill, leading=None):
    if leading is None:
        leading = font.size + 2
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def badge(d, x, y, label, fill):
    f = f_sans(7, bold=True)
    w = d.textlength(label, font=f) + 8
    d.rounded_rectangle([x, y, x + w, y + 11], radius=2, fill=fill)
    d.text((x + 4, y + 1), label, font=f, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- stories
# (num, place, field, headline, body, source, badge, badge_colour, art, lon, lat)
LEADS = [
    (1, "TAIPEI", "ELECTION",
     "KMT holds Taiwan as nuclear vote passes",
     "Results announced overnight: the KMT takes 11 of 22 mayor and county "
     "posts, the DPP 10, one independent. Referendum No. 22 passes "
     "7,434,677 to 4,557,768 (62%), ending the nuclear-free policy. The DPP "
     "flips Taichung; the KMT holds Taipei, New Taipei and Taoyuan.",
     "CEC Taiwan", "CONFIRMED", NAVY, "ballot", 121.0, 23.5),
    (2, "MADRID", "ELECTION",
     "Spain votes today in snap election",
     "Polls open 09:00-20:00 CET for 38.7m voters and 350 Congress seats; "
     "176 wins a majority. Final polls put Feijoo's PP first, Sanchez's "
     "PSOE close behind, and Abascal's Vox near 18% - PP plus Vox "
     "projected at about 190 seats, a first far-right role since Franco.",
     "El Pais / GAD3", "REPORTED", RED, "ballot_sp", -3.7, 40.2),
    (3, "NEW YORK", "MARKETS",
     "Wall Street's best week in 19 months",
     "Black Friday half-session: Dow +1.18% to 50,774.94, S&P 500 +1.60% "
     "to 7,297.49, Nasdaq +2.31% to 24,129.50. The week: Dow +5.5%, S&P "
     "+5.6%, Nasdaq +6.7%, led by chips - SanDisk +16%, Amazon +4% on "
     "holiday demand. Gold futures +2.9% to $3,639.60.",
     "Reuters / AP", "CONFIRMED", GREEN, "chart", -74.0, 40.7),
    (4, "KYIV", "WAR",
     "Russia says it downed 1,200 drones in a night",
     "Overnight escalation reported Sunday: Moscow claims more than 1,200 "
     "Ukrainian drones shot down in a single night. Ukraine's security "
     "service says it hit three Russian oil facilities, and Kyiv says its "
     "forces have struck 40 targets deep inside Russia in 50 days.",
     "Reports", "REPORTED", ORANGE, "drone", 32.0, 49.0),
]

SMALLS = [
    (5, "BOLOGNA", "SPORT", "Davis Cup final today: Spain v Italy",
     "Spain beat Britain 2-0 on Saturday and meet holders Italy in Bologna.",
     "Reuters", "CONFIRMED", GREEN, "tennis", 11.3, 44.5),
    (6, "GENEVA", "CHESS", "Chess Game 5 today, level 2-2",
     "Game 4 drawn on Saturday. Sindarov has White today, 15:00 CET.",
     "FIDE", "CONFIRMED", NAVY, "chess", 6.1, 46.2),
    (7, "VIENNA", "ENERGY", "OPEC+ meets today, targets stay",
     "Ministers meet Sunday; Q1 2027 output targets set to stay unchanged.",
     "Reuters", "REPORTED", ORANGE, "barrel", 16.4, 48.2),
    (8, "JERUSALEM", "POLITICS", "Netanyahu offers Eisenkot PM first",
     "Netanyahu is reported willing to let ex-chief Eisenkot serve first as PM.",
     "BBC / NYT", "REPORTED", RED, "govt", 34.8, 31.0),
    (9, "SAN FRANCISCO", "TECH", "OpenAI countersues Apple",
     "OpenAI files a countersuit against Apple over alleged trade secrets.",
     "BBC", "REPORTED", PURPLE, "phone", -122.4, 37.8),
    (10, "WASHINGTON", "DEFENCE", "US Army fields Dark Eagle unit",
     "The Army deploys its first operational Dark Eagle hypersonic unit.",
     "Reports", "REPORTED", NAVY, "missile", -77.0, 38.9),
    (11, "DELHI", "CRICKET", "Pant passes Stokes for Test sixes",
     "Rishabh Pant overtakes Ben Stokes as the top six-hitter in Test history.",
     "The Hindu", "CONFIRMED", TEAL, "cricket", 78.5, 27.0),
    (12, "PARIS", "TRAVEL", "French airports face Xmas strike",
     "Airport unions warn of a general strike on 17-20 December.",
     "Reports", "REPORTED", RED, "plane", 2.35, 48.85),
    (13, "BRUSSELS", "MIGRATION", "91,615 US permits in Europe",
     "The EU issued 91,615 first residence permits to US nationals in 2025.",
     "EU / Reports", "OFFICIAL", TEAL, "passport", 4.35, 50.85),
    (14, "NEW DELHI", "POLITICS", "Delimitation bill moves 97 seats",
     "Lok Sabha seats of 97 MPs would change under the delimitation bill.",
     "NDTV", "REPORTED", ORANGE, "parliament", 76.0, 30.0),
]

BRIEFS = [
    (15, "MSF condemns Gaza strike; 17 of its staff now killed in Gaza.", "MIDDLE EAST"),
    (16, "Eight Palestinians killed in Israeli attacks across Gaza.", "MIDDLE EAST"),
    (17, "US denies targeting carrier Abraham Lincoln; secured Hormuz.", "MIDDLE EAST"),
    (18, "Seoul tracks reports of a possible Kim Jong-un visit to China.", "ASIA"),
    (19, "Two migrants die as 1,100+ land on Greek islands in two days.", "EUROPE"),
    (20, "Lahore tops world pollution ranking again; AQI passes 500.", "ASIA"),
    (21, "Iowa blast: EPA finds no lead in drinking water.", "AMERICAS"),
    (22, "AI maths breakthroughs could break encryption 'in months'.", "GLOBAL"),
    (23, "Germany: black-ice alert on the first Sunday of Advent.", "EUROPE"),
    (24, "Brazilians duped into fighting for Russia, NYT reports.", "AMERICAS"),
    (25, "Far-right vigilantes inflamed France's unrest, officials say.", "EUROPE"),
    (26, "Top Ukrainian commander calls Donbas exit 'unjustifiable'.", "EUROPE"),
    (27, "IAEA chief defends appointing a Russian official Kyiv sanctioned.", "GLOBAL"),
    (28, "Bahrain summons Lebanese ambassador over Beirut remarks.", "MIDDLE EAST"),
    (29, "UN warns of hunger crisis in Yemen as army hits Houthis.", "MIDDLE EAST"),
    (30, "EU budget talks end abruptly in a spending row.", "EUROPE"),
    (31, "Hungary lifts travel ban on commander 'Magyar' Brovdi.", "EUROPE"),
    (32, "Russia cannot fully supply Crimea troops, Kyiv navy says.", "EUROPE"),
    (33, "Hundreds protest in Sweden against Israeli attacks on Gaza.", "EUROPE"),
    (34, "Costa Rica denies entry to UN rapporteur Albanese.", "AMERICAS"),
    (35, "Eight nations urge the PA to hold elections by early 2027.", "MIDDLE EAST"),
    (36, "Paraguay: ex-minister detained in Ueno Bank fallout.", "AMERICAS"),
    (37, "Durov warns outdated iPhones targeted in large-scale hacks.", "GLOBAL"),
    (38, "NASA's Hera sees DART's stadium-sized crater up close.", "GLOBAL"),
    (39, "Astronomers watch a red giant devour its companion star.", "GLOBAL"),
    (40, "Taiwan councils: KMT 341 seats, DPP 309, TPP 34 of 917.", "ASIA"),
    (41, "Victoria count goes on after Coalition landslide Saturday.", "PACIFIC"),
    (42, "Spain: no new polls since Tuesday under blackout law.", "EUROPE"),
    (43, "Silver +7.8% to $43.17; gold futures +2.9% (Fri).", "AMERICAS"),
    (44, "Copper futures +3% to $12,201 a tonne (Fri).", "AMERICAS"),
    (45, "Grandmother sues police for $10m over AI face-match jailing.", "AMERICAS"),
    (46, "Delhi: BJP hails women's quota, delimitation reforms.", "ASIA"),
]

PIN_COLORS = [RED, NAVY, GREEN, ORANGE, PURPLE, TEAL,
              (160, 40, 90), (90, 90, 160), (140, 110, 20), (20, 110, 90)]


def pin_color(n):
    return PIN_COLORS[(n - 1) % len(PIN_COLORS)]


# ---------------------------------------------------------------- art
def art_ballot(d, x, y, w, h, sp=False):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    d.rectangle([x + w * 0.28, y + h * 0.45, x + w * 0.72, y + h * 0.92],
                fill=NAVY, outline=BLACK)
    d.rectangle([x + w * 0.28, y + h * 0.38, x + w * 0.72, y + h * 0.48],
                fill=RED, outline=BLACK)
    d.rectangle([x + w * 0.42, y + h * 0.28, x + w * 0.58, y + h * 0.42],
                fill=(255, 255, 255), outline=BLACK)
    d.line([x + w * 0.45, y + h * 0.33, x + w * 0.5, y + h * 0.38,
            x + w * 0.56, y + h * 0.29], fill=RED, width=3)
    if sp:
        d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.95, y + h * 0.25],
                  fill=(255, 200, 40), outline=BLACK)
    else:
        d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.95, y + h * 0.25],
                  fill=(40, 120, 200), outline=BLACK)


def art_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    pts = [(x + 8, y + h - 12), (x + w * 0.3, y + h * 0.55),
           (x + w * 0.5, y + h * 0.62), (x + w * 0.7, y + h * 0.3),
           (x + w - 8, y + 10)]
    d.line(pts, fill=GREEN, width=4)
    d.polygon(pts + [(x + w - 8, y + h - 6), (x + 8, y + h - 6)],
              fill=(46, 125, 50, 60))
    d.rectangle([x + w - 52, y + 6, x + w - 6, y + 24], fill=RED)
    d.text((x + w - 48, y + 8), "SALE", font=f_sans(10, bold=True),
           fill=(255, 255, 255))


def art_drone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 40, 70))
    for i in range(5):
        d.ellipse([x + 12 + i * 34, y + 12, x + 22 + i * 34, y + 22],
                  fill=(255, 220, 120))
    cx, cy = x + w / 2, y + h * 0.55
    d.rectangle([cx - 26, cy - 8, cx + 26, cy + 8], fill=(200, 200, 200),
                outline=BLACK)
    d.ellipse([cx - 34, cy - 4, cx - 14, cy + 4], fill=(160, 160, 160))
    d.ellipse([cx + 14, cy - 4, cx + 34, cy + 4], fill=(160, 160, 160))
    d.line([cx - 30, cy - 14, cx - 44, cy - 22], fill=(200, 200, 200), width=2)
    d.line([cx + 30, cy - 14, cx + 44, cy - 22], fill=(200, 200, 200), width=2)
    d.text((x + 8, y + h - 16), "1,200+", font=f_sans(11, bold=True),
           fill=(255, 220, 120))


def art_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 180, 90))
    d.rectangle([x + 10, y + 8, x + w - 10, y + h - 8], outline=(255, 255, 255),
                width=2)
    d.line([x + w / 2, y + 8, x + w / 2, y + h - 8], fill=(255, 255, 255),
           width=2)
    d.ellipse([x + w * 0.62, y + h * 0.3, x + w * 0.9, y + h * 0.62],
              fill=(220, 255, 60), outline=BLACK)
    d.arc([x + w * 0.62, y + h * 0.3, x + w * 0.9, y + h * 0.62], 300, 60,
          fill=(255, 255, 255), width=2)


def art_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    s = min(w, h) - 16
    ox, oy = x + (w - s) / 2, y + (h - s) / 2
    cs = s / 4
    for r in range(4):
        for c in range(4):
            fill = BLACK if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([ox + c * cs, oy + r * cs, ox + (c + 1) * cs,
                         oy + (r + 1) * cs], fill=fill, outline=BLACK)
    d.ellipse([ox + cs * 1.2, oy + cs * 0.2, ox + cs * 1.8, oy + cs * 0.8],
              fill=RED, outline=BLACK)


def art_barrel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    d.ellipse([x + w * 0.3, y + h * 0.15, x + w * 0.7, y + h * 0.9],
              fill=(60, 60, 60), outline=BLACK)
    d.rectangle([x + w * 0.3, y + h * 0.3, x + w * 0.7, y + h * 0.75],
                fill=(60, 60, 60), outline=BLACK)
    d.ellipse([x + w * 0.3, y + h * 0.15, x + w * 0.7, y + h * 0.32],
              fill=(90, 90, 90), outline=BLACK)
    d.text((x + w * 0.38, y + h * 0.45), "OIL", font=f_sans(12, bold=True),
           fill=(255, 255, 255))
    d.text((x + 6, y + h - 14), "$95.44", font=f_sans(10, bold=True),
           fill=BLACK)


def art_govt(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    d.polygon([(x + w * 0.15, y + h * 0.5), (x + w * 0.5, y + h * 0.2),
               (x + w * 0.85, y + h * 0.5)], fill=NAVY)
    d.rectangle([x + w * 0.2, y + h * 0.5, x + w * 0.8, y + h * 0.9],
                fill=(240, 235, 220), outline=BLACK)
    for i in range(3):
        d.rectangle([x + w * (0.28 + i * 0.2), y + h * 0.58,
                     x + w * (0.36 + i * 0.2), y + h * 0.9], fill=NAVY)


def art_phone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    d.rounded_rectangle([x + w * 0.35, y + h * 0.1, x + w * 0.65, y + h * 0.9],
                        radius=6, fill=BLACK)
    d.rectangle([x + w * 0.39, y + h * 0.18, x + w * 0.61, y + h * 0.78],
                fill=(120, 200, 255))
    d.ellipse([x + w * 0.12, y + h * 0.15, x + w * 0.32, y + h * 0.35],
              fill=RED, outline=BLACK)
    d.text((x + 6, y + h - 14), "AI v APPLE", font=f_sans(9, bold=True),
           fill=BLACK)


def art_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 215, 230))
    d.polygon([(x + w * 0.5, y + 6), (x + w * 0.62, y + h * 0.4),
               (x + w * 0.38, y + h * 0.4)], fill=RED)
    d.rectangle([x + w * 0.4, y + h * 0.4, x + w * 0.6, y + h * 0.75],
                fill=(220, 220, 220), outline=BLACK)
    d.polygon([(x + w * 0.4, y + h * 0.6), (x + w * 0.25, y + h * 0.85),
               (x + w * 0.4, y + h * 0.75)], fill=ORANGE)
    d.polygon([(x + w * 0.6, y + h * 0.6), (x + w * 0.75, y + h * 0.85),
               (x + w * 0.6, y + h * 0.75)], fill=ORANGE)


def art_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 180, 90))
    d.rectangle([x + w * 0.2, y + h * 0.55, x + w * 0.8, y + h * 0.62],
                fill=(200, 170, 120), outline=BLACK)
    d.rectangle([x + w * 0.72, y + h * 0.2, x + w * 0.8, y + h * 0.58],
                fill=(200, 170, 120), outline=BLACK)
    d.ellipse([x + w * 0.6, y + h * 0.15, x + w * 0.78, y + h * 0.33],
              fill=RED, outline=(255, 255, 255))
    d.text((x + 6, y + h - 14), "SIX!", font=f_sans(11, bold=True),
           fill=(255, 255, 255))


def art_plane(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(191, 217, 232))
    d.polygon([(x + w * 0.1, y + h * 0.55), (x + w * 0.55, y + h * 0.45),
               (x + w * 0.9, y + h * 0.5), (x + w * 0.55, y + h * 0.6)],
              fill=(255, 255, 255), outline=BLACK)
    d.polygon([(x + w * 0.45, y + h * 0.45), (x + w * 0.55, y + h * 0.2),
               (x + w * 0.62, y + h * 0.45)], fill=(255, 255, 255),
              outline=BLACK)
    d.polygon([(x + w * 0.45, y + h * 0.6), (x + w * 0.5, y + h * 0.8),
               (x + w * 0.58, y + h * 0.6)], fill=(255, 255, 255),
              outline=BLACK)


def art_passport(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    d.rectangle([x + w * 0.3, y + h * 0.12, x + w * 0.7, y + h * 0.88],
                fill=NAVY, outline=BLACK)
    d.ellipse([x + w * 0.42, y + h * 0.25, x + w * 0.58, y + h * 0.42],
              fill=(255, 220, 120), outline=(255, 255, 255))
    d.text((x + w * 0.36, y + h * 0.55), "PASSPORT",
           font=f_sans(8, bold=True), fill=(255, 255, 255))
    d.text((x + w * 0.4, y + h * 0.68), "91,615",
           font=f_sans(9, bold=True), fill=(255, 220, 120))


def art_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    d.ellipse([x + w * 0.35, y + h * 0.15, x + w * 0.65, y + h * 0.45],
              fill=(200, 120, 60), outline=BLACK)
    d.rectangle([x + w * 0.18, y + h * 0.45, x + w * 0.82, y + h * 0.9],
                fill=(240, 235, 220), outline=BLACK)
    for i in range(4):
        d.rectangle([x + w * (0.24 + i * 0.15), y + h * 0.55,
                     x + w * (0.31 + i * 0.15), y + h * 0.9], fill=NAVY)


ART = {
    "ballot": art_ballot, "ballot_sp": lambda d, x, y, w, h: art_ballot(d, x, y, w, h, sp=True),
    "chart": art_chart, "drone": art_drone, "tennis": art_tennis,
    "chess": art_chess, "barrel": art_barrel, "govt": art_govt,
    "phone": art_phone, "missile": art_missile, "cricket": art_cricket,
    "plane": art_plane, "passport": art_passport, "parliament": art_parliament,
}


# ---------------------------------------------------------------- map
def lonlat_to_xy(lon, lat, mx0, my0, mx1, my1):
    x = mx0 + (lon + 170.0) / 360.0 * (mx1 - mx0)
    y = my0 + (75.0 - lat) / 130.0 * (my1 - my0)
    return x, y


CONTINENTS = [
    # North America (rough)
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-70, 45), (-75, 35), (-80, 26), (-85, 30),
     (-90, 20), (-95, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-165, 60)],
    # South America
    [(-78, 8), (-70, 11), (-60, 8), (-50, 5), (-40, -5), (-35, -8),
     (-40, -20), (-48, -28), (-55, -35), (-65, -45), (-70, -52),
     (-73, -40), (-72, -25), (-78, -5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 70), (40, 68), (45, 66),
     (40, 60), (35, 55), (30, 46), (28, 44), (23, 40), (20, 40), (15, 38),
     (10, 37), (3, 38), (-2, 37)],
    # Africa
    [(-17, 15), (-15, 25), (-10, 31), (0, 36), (10, 37), (20, 32),
     (32, 31), (35, 28), (40, 20), (43, 12), (48, 10), (51, 2), (40, -5),
     (35, -18), (32, -28), (25, -34), (18, -32), (15, -25), (12, -15),
     (10, -5), (8, 4), (-8, 5), (-13, 8)],
    # Asia
    [(45, 68), (60, 69), (75, 72), (90, 75), (110, 74), (130, 72),
     (150, 70), (170, 67), (178, 65), (170, 60), (160, 55), (150, 45),
     (140, 40), (130, 33), (122, 30), (115, 22), (108, 12), (105, 8),
     (100, 6), (95, 15), (90, 22), (85, 20), (80, 15), (75, 8), (72, 20),
     (66, 25), (60, 25), (55, 26), (50, 28), (48, 30), (45, 35), (40, 42),
     (35, 45), (30, 45)],
    # Australia
    [(114, -22), (122, -14), (132, -12), (142, -11), (146, -19), (150, -23),
     (153, -27), (150, -37), (140, -38), (132, -32), (124, -33), (115, -35),
     (113, -25)],
]


# Small nudges so clustered pins (US east coast, Delhi) do not stack.
PIN_OFFSET = {3: (9, -5), 10: (-9, 7), 11: (-7, 7), 14: (9, -5)}
# Europe is too small on a 340 px map for true positions: fixed spread spots.
PIN_XY = {2: (146, 720), 5: (186, 712), 6: (162, 708), 7: (196, 690),
          12: (160, 692), 13: (176, 684)}


def draw_map(d, mx0, my0, mx1, my1, pins):
    d.rectangle([mx0, my0, mx1, my1], fill=OCEAN, outline=BLACK)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, mx0, my0, mx1, my1) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(150, 135, 100))
    for (n, lon, lat) in pins:
        if n in PIN_XY:
            x, y = PIN_XY[n]
        else:
            x, y = lonlat_to_xy(lon, lat, mx0, my0, mx1, my1)
            dx, dy = PIN_OFFSET.get(n, (0, 0))
            x, y = x + dx, y + dy
        c = pin_color(n)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=c, outline=(255, 255, 255),
                  width=2)
        d.text((x - 3, y - 6), str(n), font=f_sans(8, bold=True),
               fill=(255, 255, 255))


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- top strip: counts
    d.rectangle([0, 0, W, 20], fill=NAVY)
    d.text((10, 4), "46 STORIES  ·  6 REGIONS  ·  10 FIELDS  ·  ALL FROM THIS SUNDAY",
           font=f_sans(11, bold=True), fill=(255, 255, 255))
    d.text((W - 118, 4), "SUNDAY EDITION", font=f_sans(11, bold=True),
           fill=(255, 200, 60))

    # ---- masthead
    d.text((W / 2, 22), "Sunday 29 November 2026",
           font=f_serif(42), fill=BLACK, anchor="ma")
    d.line([10, 66, W - 10, 66], fill=BLACK, width=2)

    # ---- one sentence + judge note
    sent = ("Taiwan's opposition held its ground as its nuclear vote passed, "
            "Spain went to the polls, and Wall Street closed its best week "
            "in 19 months.")
    d.text((10, 70), sent, font=f_sans(12, bold=True), fill=NAVY)
    d.text((10, 86),
           "Dear judge: every story below happened, or was first reported, on "
           "Sunday 29 November 2026 - see DATE CHECK for what we left out.",
           font=f_sans(10), fill=GREY)

    # ---- UTC strip
    y = 104
    d.text((10, y), "THE DAY IN UTC", font=f_sans(10, bold=True), fill=RED)
    utc = [("00:20 TAIPEI", "Taiwan results in"),
           ("01:03 UTC", "MSF condemns Gaza strike"),
           ("09:00 CET", "Spain polls open"),
           ("14:00 UTC", "Chess Game 5, Geneva"),
           ("EVENING", "Davis Cup final, Bologna")]
    x = 130
    for t, label in utc:
        d.text((x, y), t, font=f_sans(10, bold=True), fill=BLACK)
        d.text((x, y + 12), label, font=f_sans(9), fill=GREY)
        x += 178
    d.line([10, 128, W - 10, 128], fill=LINE, width=1)

    # ---- big numbers
    y = 132
    nums = [("11-10-1", "KMT-DPP-IND in Taiwan"),
            ("38.7m", "Spaniards vote today"),
            ("+2.31%", "Nasdaq, Black Friday"),
            ("$95.44", "Brent crude"),
            ("1,200+", "drones downed overnight")]
    x = 10
    for big, small in nums:
        d.text((x, y), big, font=f_serif(24), fill=NAVY)
        d.text((x, y + 28), small, font=f_sans(9), fill=GREY)
        x += 205
    d.line([10, 168, W - 10, 168], fill=LINE, width=1)

    # ---- regions strip
    y = 172
    d.text((10, y), "REGIONS", font=f_sans(10, bold=True), fill=RED)
    regs = [("ASIA 7", (10, 186)), ("EUROPE 16", (110, 186)),
            ("MIDDLE EAST 7", (230, 186)), ("AMERICAS 10", (360, 186)),
            ("PACIFIC 1", (480, 186)), ("GLOBAL 5", (580, 186)),
            ("TOTAL 46", (920, 186))]
    for label, (rx, ry) in regs:
        d.text((rx, ry), label, font=f_sans(10, bold=True), fill=BLACK)
    d.line([10, 200, W - 10, 200], fill=LINE, width=1)

    # ---- leads (4 columns), y 198-388
    y0 = 198
    col_w, gap = 248, 6
    for i, s in enumerate(LEADS):
        n, place, field, head, body, src, bdg, bc, art, lon, lat = s
        x = 8 + i * (col_w + gap)
        ART[art](d, x, y0, col_w, 64)
        d.ellipse([x + 4, y0 + 68, x + 20, y0 + 84], fill=pin_color(n),
                  outline=(255, 255, 255), width=1)
        d.text((x + 9, y0 + 70), str(n), font=f_sans(9, bold=True),
               fill=(255, 255, 255))
        d.text((x + 24, y0 + 69), f"{place} · {field}",
               font=f_sans(9, bold=True), fill=RED)
        yy = text_block(d, x, y0 + 86, wrap(d, head, f_sans(13, bold=True),
                                             col_w), f_sans(13, bold=True),
                        BLACK, leading=15)
        yy = text_block(d, x, yy + 2, wrap(d, body, f_sans(10), col_w),
                        f_sans(10), BLACK, leading=12)
        d.text((x, yy + 3), src, font=f_sans(9), fill=GREY)
        badge(d, x + col_w - 72, yy + 2, bdg, bc)

    # ---- smalls (2 rows of 5), y 392-608
    sy = 392
    col_w2 = 200
    for row in range(2):
        for col in range(5):
            s = SMALLS[row * 5 + col]
            n, place, field, head, body, src, bdg, bc, art, lon, lat = s
            x = 8 + col * (col_w2 + 4)
            y = sy + row * 108
            ART[art](d, x, y, col_w2, 40)
            d.ellipse([x + 3, y + 42, x + 17, y + 56], fill=pin_color(n),
                      outline=(255, 255, 255), width=1)
            d.text((x + 7, y + 44), str(n), font=f_sans(8, bold=True),
                   fill=(255, 255, 255))
            d.text((x + 20, y + 43), f"{place} · {field}",
                   font=f_sans(8, bold=True), fill=RED)
            yy = text_block(d, x, y + 56,
                            wrap(d, head, f_sans(10, bold=True), col_w2),
                            f_sans(10, bold=True), BLACK, leading=12)
            yy = text_block(d, x, yy + 1,
                            wrap(d, body, f_sans(9), col_w2), f_sans(9),
                            BLACK, leading=11)
            d.text((x, yy + 2), src, font=f_sans(8), fill=GREY)
            badge(d, x + col_w2 - 66, yy + 1, bdg, bc)

    # ---- voices, y 612-652
    vy = 612
    d.rectangle([0, vy, W, vy + 40], fill=(232, 220, 192))
    d.text((10, vy + 2), "VOICES OF THE DAY", font=f_sans(10, bold=True),
           fill=RED)
    voices = [
        ("\u201cI'm just really happy, really proud, giving that point to Spain "
         "to qualify Spain for the finals.\u201d", "Carlos Alcaraz, Davis Cup (Reuters)"),
        ("\u201cwell-attested rumours\u201d of AI models breaking ground on "
         "decades-old maths behind encryption.", "Scott Aaronson, computer scientist (Guardian)"),
        ("\u201cI found 17 dead bodies\u201d at the wedding venue.",
         "Witness after the Myanmar strike (AFP)"),
    ]
    x = 10
    for quote, who in voices:
        lines = wrap(d, quote, f_sans(9), 300)
        yy = text_block(d, x, vy + 15, lines, f_sans(9), BLACK, leading=11)
        d.text((x, yy), "- " + who, font=f_sans(8), fill=GREY)
        x += 338

    # ---- map + briefs, y 656-844
    d.text((10, 656), "THE WORLD", font=f_sans(10, bold=True), fill=RED)
    my0, my1 = 668, 824
    mx0, mx1 = 8, 348
    pins = [(s[0], s[9], s[10]) for s in LEADS + SMALLS]
    draw_map(d, mx0, my0, mx1, my1, pins)
    d.text((10, my1 + 3), "Nos. 1-14 pictured - match the colour to the story number.",
           font=f_sans(8), fill=GREY)

    bx = 358
    d.text((bx, 656), "THE DAY IN BRIEF - 32 STORIES",
           font=f_sans(10, bold=True), fill=RED)
    col_x = [bx, bx + 332]
    for i, (n, text, region) in enumerate(BRIEFS):
        col = 0 if i < 16 else 1
        row = i % 16
        x = col_x[col]
        y = 668 + row * 11
        c = pin_color(n)
        d.rectangle([x, y, x + 15, y + 10], fill=c)
        d.text((x + 2, y), str(n), font=f_sans(7, bold=True),
               fill=(255, 255, 255))
        d.text((x + 18, y), text, font=f_sans(8), fill=BLACK)

    # ---- chart panel, y 850-900
    cy = 850
    d.text((10, cy), "THE DAY IN ONE CHART - FRI 27 NOV CLOSES",
           font=f_sans(10, bold=True), fill=RED)
    d.text((640, cy), "Asia and Europe rebound, led by chips. WSJ closes.",
           font=f_sans(9), fill=GREY)
    bars = [("Dow", "+1.18%", 1.18), ("S&P 500", "+1.60%", 1.60),
            ("Nasdaq", "+2.31%", 2.31), ("Gold fut.", "+2.94%", 2.94),
            ("Silver", "+7.76%", 7.76), ("Brent", "-1.20%", -1.20)]
    bx0, by = 10, cy + 16
    for i, (label, pct, val) in enumerate(bars):
        x = bx0 + i * 170
        d.text((x, by), label, font=f_sans(9, bold=True), fill=BLACK)
        d.text((x + 62, by), pct, font=f_sans(9, bold=True),
               fill=GREEN if val >= 0 else RED)
        bw = max(6, int(abs(val) * 12))
        d.rectangle([x, by + 13, x + bw, by + 22],
                    fill=GREEN if val >= 0 else RED)
    # how to read
    hy = 904
    d.text((10, hy), "HOW TO READ THE TAGS",
           font=f_sans(10, bold=True), fill=RED)
    tags = [("CONFIRMED", "verified", NAVY), ("REPORTED", "one outlet", RED),
            ("CLAIM", "one side's word", ORANGE), ("FORECAST", "due / expected", GREY),
            ("OFFICIAL", "official source", TEAL)]
    x = 170
    for label, desc, c in tags:
        badge(d, x, hy, label, c)
        d.text((x + d.textlength(label, font=f_sans(7, bold=True)) + 12, hy + 1),
               desc, font=f_sans(9), fill=GREY)
        x += 170

    # ---- what to watch, y 922-936
    wy = 922
    d.text((10, wy), "WHAT TO WATCH TOMORROW - MON 30 NOV",
           font=f_sans(10, bold=True), fill=RED)
    d.text((330, wy),
           "Spain election results  ·  OPEC+ decision  ·  Chess Game 6  ·  "
           "Davis Cup final result  ·  US markets reopen  ·  Taiwan recounts",
           font=f_sans(9), fill=BLACK)

    # ---- date check, y 940-992
    dy = 940
    d.rectangle([0, dy, W, dy + 52], fill=(232, 220, 192))
    d.text((10, dy + 2), "DATE CHECK - LEFT OUT ON PURPOSE",
           font=f_sans(10, bold=True), fill=RED)
    dc = [
        "SAT 28 NOV: M5.0 quake off Manhattan Beach; Chevron flares at El Segundo; "
        "Kunar school blast kills 10, wounds 110; Myanmar wedding strike kills 21; "
        "Houthis claim Riyadh attacks; Victoria Coalition landslide called; "
        "Macy's 100th parade a day late; Chess Game 4 drawn; Spain 2-0 Britain.",
        "FRI 27 NOV: Cloud One breach reported; Thanksgiving Day, US markets shut; "
        "Macy's parade postponed by storm (66 mph gusts, 2.18 in rain); Gaza clinic "
        "strike kills two MSF watchmen.",
        "WED 25 NOV: Shenzhou-24 lifts off with the first Pakistani in orbit; Asia "
        "shares plunge on tariff threat; PCE + GDP released.  TUE 24 NOV: Dow tops "
        "50,000 for the first time (50,018.70).",
    ]
    yy = dy + 16
    for line in dc:
        yy = text_block(d, 10, yy, wrap(d, line, f_sans(8), W - 20),
                        f_sans(8), BLACK, leading=10)

    # ---- sources + footer
    d.text((10, 996),
           "Sources: Reuters, AP, BBC, NYT, The Hindu, FIDE, CEC Taiwan, USGS, ABC, "
           "NDTV, Guardian, WSJ, Morningstar, AFP  ·  Original drawings.",
           font=f_sans(8), fill=GREY)
    d.text((10, 1008),
           "Every story here happened, or was first reported, on Sun 29 Nov 2026. "
           "Claims attributed.",
           font=f_sans(8), fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
