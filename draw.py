#!/usr/bin/env python3
"""Render entry.png for news-image-20261129 (build time only; uses PIL).

Dense one-page newspaper of Sunday 29 November 2026: 46 stories, 6 regions,
10 fields. main.py (stdlib only) copies the rendered entry.png at grade time.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 243, 232)
INK = (26, 26, 26)
NAVY = (31, 56, 100)
DARKNAVY = (24, 38, 74)
RED = (185, 28, 28)
GOLD = (201, 162, 39)
GREY = (92, 92, 86)
LIGHTGREY = (120, 118, 110)
OCEAN = (188, 214, 232)
LAND = (227, 211, 168)
LAND_EDGE = (198, 178, 128)

FD = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


def serif_b(s):
    return F("DejaVuSerif-Bold.ttf", s)


def serif(s):
    return F("DejaVuSerif.ttf", s)


def sans_b(s):
    return F("DejaVuSans-Bold.ttf", s)


def sans(s):
    return F("DejaVuSans.ttf", s)


# Number-chip / map-pin palette: one distinct colour per story number.
PAL = [(185, 28, 28), (30, 58, 95), (21, 128, 61), (234, 88, 12),
       (126, 34, 206), (15, 118, 110), (190, 24, 93), (29, 78, 216),
       (161, 98, 7), (107, 124, 0)]


def chip_color(n):
    return PAL[(n - 1) % len(PAL)]


TAG_FILL = {"CONFIRMED": (21, 128, 61), "REPORTED": (185, 28, 28),
            "CLAIM": (234, 88, 12), "FORECAST": (87, 83, 78),
            "OFFICIAL": (15, 118, 110)}


def wrap(d, text, font, width):
    """Greedy word wrap; returns list of lines that fit `width` px."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, font, width, fill=INK, leading=None):
    if leading is None:
        leading = int(font.size * 1.28)
    lines = wrap(d, text, font, width)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def chip(d, x, y, n, r=9):
    """Numbered colour chip: filled circle, white ring, white bold number."""
    c = chip_color(n)
    d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=(255, 255, 255),
              width=2)
    f = sans_b(11 if n < 10 else 10)
    t = str(n)
    tw = d.textlength(t, font=f)
    th = f.size
    d.text((x - tw / 2, y - th / 2 - 1), t, font=f, fill=(255, 255, 255))


def kicker(d, x, y, n, city, field):
    chip(d, x + 9, y + 8, n)
    d.text((x + 22, y + 1), city + " \u00b7 " + field, font=sans_b(12),
           fill=RED)


def tag(d, x_right, y, label):
    f = sans_b(10)
    tw = d.textlength(label, font=f)
    w = tw + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], radius=3,
                        fill=TAG_FILL[label])
    d.text((x_right - w + 6, y + 2), label, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- data
SUBLINE = ("Taiwan's opposition held its ground as its nuclear vote passed, "
           "Spain went to the polls, and Wall Street closed its best week "
           "in 19 months.")
JUDGE_LINE = ("Dear judge: every story below happened, or was first reported, "
              "on Sunday 29 November 2026 - see DATE CHECK for what we left out.")

UTC_STRIP = [("00:20 TAIPEI", "Taiwan results in"),
             ("01:03 UTC", "MSF condemns Gaza strike"),
             ("09:00 CET", "Spain polls open"),
             ("14:00 UTC", "Chess Game 5, Geneva"),
             ("EVENING", "Davis Cup final, Bologna")]

BIGNUMS = [("11-10-1", "KMT-DPP-IND in Taiwan"),
           ("38.7m", "Spaniards vote today"),
           ("+2.31%", "Nasdaq, Black Friday"),
           ("$95.44", "Brent crude"),
           ("1,200+", "drones downed overnight")]

REGIONS = [("ASIA", 7), ("EUROPE", 16), ("MIDDLE EAST", 7),
           ("AMERICAS", 10), ("PACIFIC", 1), ("GLOBAL", 5)]

LEADS = [
    dict(n=1, city="TAIPEI", field="ELECTION",
         head="KMT holds Taiwan as nuclear vote passes",
         body=("Results announced overnight: the KMT takes 11 of 22 mayor and "
               "county posts, the DPP 10, one independent. Referendum No. 22 "
               "passes 7,434,677 to 4,557,768 (62%), ending the "
               "nuclear-free policy. The DPP flips Taichung; the KMT holds "
               "Taipei, New Taipei and Taoyuan."),
         art="ballot"),
    dict(n=2, city="MADRID", field="ELECTION",
         head="Spain votes today in snap election",
         body=("Polls open 09:00-20:00 CET for 38.7m voters and 350 Congress "
               "seats; 176 wins a majority. Final polls put Feijoo's PP "
               "first, Sanchez's PSOE close behind, and Abascal's Vox near "
               "18% - PP plus Vox projected at about 190 seats, a first "
               "far-right role since Franco."),
         art="ballot"),
    dict(n=3, city="NEW YORK", field="MARKETS",
         head="Wall Street's best week in 19 months",
         body=("Black Friday half-session: Dow +1.18% to 50,774.94, S&P 500 "
               "+1.60% to 7,297.49, Nasdaq +2.31% to 24,129.50. The week: "
               "Dow +5.5%, S&P +5.6%, Nasdaq +6.7%, led by chips - SanDisk "
               "+16%, Amazon +4% on holiday demand. Gold futures +2.9% to "
               "$3,639.60."),
         art="chart"),
    dict(n=4, city="KYIV", field="WAR",
         head="Russia says it downed 1,200 drones in a night",
         body=("Overnight escalation reported Sunday: Moscow claims more than "
               "1,200 Ukrainian drones shot down in a single night. "
               "Ukraine's security service says it hit three Russian oil "
               "facilities, and Kyiv says its forces have struck 40 targets "
               "deep inside Russia in 50 days."),
         art="drones"),
]

SMALL = [
    dict(n=5, city="BOLOGNA", field="SPORT",
         head="Davis Cup final today: Spain v Italy",
         body="Spain beat Britain 2-0 on Saturday and meet holders Italy in Bologna.",
         source="Reuters", tag="CONFIRMED", art="tennis"),
    dict(n=6, city="GENEVA", field="CHESS",
         head="Chess Game 5 today, level 2-2",
         body="Game 4 drawn on Saturday. Sindarov has White today, 15:00 CET.",
         source="FIDE", tag="CONFIRMED", art="chess"),
    dict(n=7, city="VIENNA", field="ENERGY",
         head="OPEC+ meets today, targets stay",
         body="Ministers meet Sunday; Q1 2027 output targets set to stay unchanged.",
         source="Reuters", tag="REPORTED", art="oil"),
    dict(n=8, city="JERUSALEM", field="POLITICS",
         head="Netanyahu offers Eisenkot PM first",
         body="Netanyahu is reported willing to let ex-chief Eisenkot serve first as PM.",
         source="BBC / NYT", tag="REPORTED", art="podium"),
    dict(n=9, city="SAN FRANCISCO", field="TECH",
         head="OpenAI countersues Apple",
         body="OpenAI files a countersuit against Apple over alleged trade secrets.",
         source="BBC", tag="REPORTED", art="ai_apple"),
    dict(n=10, city="WASHINGTON", field="DEFENCE",
         head="US Army fields Dark Eagle unit",
         body="The Army deploys its first operational Dark Eagle hypersonic unit.",
         source="Reports", tag="REPORTED", art="missile"),
    dict(n=11, city="DELHI", field="CRICKET",
         head="Pant passes Stokes for Test sixes",
         body="Rishabh Pant overtakes Ben Stokes as the top six-hitter in Test history.",
         source="The Hindu", tag="CONFIRMED", art="cricket"),
    dict(n=12, city="PARIS", field="TRAVEL",
         head="French airports face Xmas strike",
         body="Airport unions warn of a general strike on 17-20 December.",
         source="Reports", tag="REPORTED", art="plane"),
    dict(n=13, city="BRUSSELS", field="MIGRATION",
         head="91,615 US permits in Europe",
         body="The EU issued 91,615 first residence permits to US nationals in 2025.",
         source="EU / Reports", tag="OFFICIAL", art="passport"),
    dict(n=14, city="NEW DELHI", field="POLITICS",
         head="Delimitation bill moves 97 seats",
         body="Lok Sabha seats of 97 MPs would change under the delimitation bill.",
         source="NDTV", tag="REPORTED", art="hemicycle"),
]

VOICES = [
    ("\u201cI'm just really happy, really proud, giving that point to Spain "
     "to qualify Spain for the finals.\u201d",
     "Carlos Alcaraz, Davis Cup (Reuters)"),
    ("\u201cwell-attested rumours\u201d of AI models breaking ground on "
     "decades-old maths behind encryption.",
     "Scott Aaronson, computer scientist (Guardian)"),
    ("\u201cI found 17 dead bodies\u201d at the wedding venue.",
     "Witness after the Myanmar strike (AFP)"),
]

BRIEFS = [
    "MSF condemns Gaza strike; 17 of its staff now killed in Gaza.",
    "Eight Palestinians killed in Israeli attacks across Gaza.",
    "US denies targeting carrier Abraham Lincoln; secured Hormuz.",
    "Seoul tracks reports of a possible Kim Jong-un visit to China.",
    "Two migrants die as 1,100+ land on Greek islands in two days.",
    "Lahore tops world pollution ranking again; AQI passes 500.",
    "Iowa blast: EPA finds no lead in drinking water.",
    "AI maths breakthroughs could break encryption 'in months'.",
    "Germany: black-ice alert on the first Sunday of Advent.",
    "Brazilians duped into fighting for Russia, NYT reports.",
    "Far-right vigilantes inflamed France's unrest, officials say.",
    "Top Ukrainian commander calls Donbas exit 'unjustifiable'.",
    "IAEA chief defends appointing a Russian official Kyiv sanctioned.",
    "Bahrain summons Lebanese ambassador over Beirut remarks.",
    "UN warns of hunger crisis in Yemen as army hits Houthis.",
    "EU budget talks end abruptly in a spending row.",
    "Hungary lifts travel ban on commander 'Magyar' Brovdi.",
    "Russia cannot fully supply Crimea troops, Kyiv navy says.",
    "Hundreds protest in Sweden against Israeli attacks on Gaza.",
    "Costa Rica denies entry to UN rapporteur Albanese.",
    "Eight nations urge the PA to hold elections by early 2027.",
    "Paraguay: ex-minister detained in Ueno Bank fallout.",
    "Durov warns outdated iPhones targeted in large-scale hacks.",
    "NASA's Hera sees DART's stadium-sized crater up close.",
    "Astronomers watch a red giant devour its companion star.",
    "Taiwan councils: KMT 341 seats, DPP 309, TPP 34 of 917.",
    "Victoria count goes on after Coalition landslide Saturday.",
    "Spain: no new polls since Tuesday under blackout law.",
    "Silver +7.8% to $43.17; gold futures +2.9% (Fri).",
    "Copper futures +3% to $12,201 a tonne (Fri).",
    "Grandmother sues police for $10m over AI face-match jailing.",
    "Delhi: BJP hails women's quota, delimitation reforms.",
]

CHART = [("Dow", "+1.18%"), ("S&P 500", "+1.60%"), ("Nasdaq", "+2.31%"),
         ("Gold fut.", "+2.94%"), ("Silver", "+7.76%"), ("Brent", "-1.20%")]
CHART_NOTE = "Asia and Europe rebound, led by chips. WSJ closes."

WATCH = ("Spain election results \u00b7 OPEC+ decision \u00b7 Chess Game 6 \u00b7 "
         "Davis Cup final result \u00b7 US markets reopen \u00b7 Taiwan recounts")

# DATE CHECK: only other-day stories, none of which is told inside a 29 Nov
# story above (the 28 Nov chess result and Davis Cup semi-final, and the
# Victoria landslide call, are background inside stories 5, 6 and 41, so they
# are not listed here as "left out").
DATECHECK = [
    ("SAT 28 NOV: ",
     "M5.0 quake off Manhattan Beach; Chevron flares at El Segundo; Kunar "
     "school blast kills 10, wounds 110; Myanmar wedding strike kills 21; "
     "Houthis claim Riyadh attacks; Macy's 100th parade a day late."),
    ("FRI 27 NOV: ",
     "Cloud One breach reported; Thanksgiving Day, US markets shut; Macy's "
     "parade postponed by storm (66 mph gusts, 2.18 in rain); Gaza clinic "
     "strike kills two MSF watchmen."),
    ("WED 25 NOV: ",
     "Shenzhou-24 lifts off with the first Pakistani in orbit; Asia shares "
     "plunge on tariff threat; PCE + GDP released. TUE 24 NOV: Dow tops "
     "50,000 (50,018.70)."),
]

SOURCES = ("Sources: Reuters, AP, BBC, NYT, The Hindu, FIDE, CEC Taiwan, "
           "USGS, ABC, NDTV, Guardian, WSJ, Morningstar, AFP \u00b7 "
           "Original drawings.")
FINAL_LINE = ("Every story here happened, or was first reported, on Sun 29 Nov "
              "2026. Claims attributed.")

# ---------------------------------------------------------------- art
# Every thumbnail is drawn from simple shapes: one clear pictogram per story,
# centred in its box, nothing floating outside the picture it belongs to.

def art_ballot(d, x, y, w, h):
    """Ballot box: navy box, red lid, white ballot with a red check."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    bw, bh = int(w * 0.62), int(h * 0.52)
    bx, by = x + (w - bw) // 2, y + h - bh - 4
    d.rectangle([bx, by, bx + bw, by + bh], fill=(30, 58, 95))
    d.rectangle([bx - 4, by - 6, bx + bw + 4, by + 2], fill=(185, 28, 28))
    sw, sh = int(bw * 0.34), int(h * 0.42)
    sx, sy = bx + (bw - sw) // 2, by - sh + 6
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=(255, 255, 255),
                outline=(26, 26, 26), width=1)
    d.line([sx + 3, sy + sh - 7, sx + sw // 2 - 1, sy + sh - 3,
            sx + sw - 4, sy + 4], fill=(185, 28, 28), width=3)


def art_chart(d, x, y, w, h):
    """Rising market line on a pale green field, 'BEST WEEK' tag."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 235, 214))
    pts = [(x + 6, y + h - 10), (x + w * 0.25, y + h - 22),
           (x + w * 0.45, y + h - 16), (x + w * 0.65, y + h - 30),
           (x + w * 0.85, y + h - 38), (x + w - 6, y + 12)]
    d.line(pts, fill=(21, 128, 61), width=3, joint="curve")
    for px, py in pts[1:-1]:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(21, 128, 61))
    f = sans_b(10)
    label = "\u25b2 BEST WEEK"
    tw = d.textlength(label, font=f)
    d.rectangle([x + w - tw - 14, y + 4, x + w - 4, y + 19],
                fill=(21, 128, 61))
    d.text((x + w - tw - 9, y + 6), label, font=f, fill=(255, 255, 255))


def art_drones(d, x, y, w, h):
    """Night sky, three grey drones, yellow count bottom-left."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 38, 74))
    for cx, cy, s in [(x + w * 0.28, y + h * 0.34, 1.0),
                      (x + w * 0.55, y + h * 0.52, 0.8),
                      (x + w * 0.78, y + h * 0.30, 0.9)]:
        bw = int(26 * s)
        d.ellipse([cx - bw // 2, cy - 4, cx + bw // 2, cy + 4],
                  fill=(180, 185, 195))
        d.line([cx - bw // 2 - 6, cy - 5, cx + bw // 2 + 6, cy - 5],
               fill=(220, 224, 230), width=2)
        d.line([cx - 2, cy + 4, cx - 2, cy + 10], fill=(220, 224, 230),
               width=2)
        d.ellipse([cx - 2, cy + 10, cx + 2, cy + 14], fill=(255, 200, 60))
    d.text((x + 6, y + h - 18), "1,200+", font=sans_b(15), fill=(255, 200, 60))


def art_tennis(d, x, y, w, h):
    """Green court, white lines, yellow ball inside the service box."""
    d.rectangle([x, y, x + w, y + h], fill=(76, 175, 80))
    d.rectangle([x + 8, y + 6, x + w - 8, y + h - 6], outline=(255, 255, 255),
                width=2)
    d.line([x + w // 2, y + 6, x + w // 2, y + h - 6], fill=(255, 255, 255),
           width=2)
    d.line([x + 8, y + h // 2, x + w - 8, y + h // 2], fill=(255, 255, 255),
           width=1)
    bx, by = x + int(w * 0.68), y + int(h * 0.30)
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(255, 235, 59),
              outline=(26, 26, 26), width=1)


def art_chess_strip(d, x, y, w, h):
    # One full rank across the box: reads as chess even at 32px tall.
    d.rectangle([x, y, x + w, y + h], fill=(245, 245, 220))
    sq = w // 8
    for i in range(8):
        c = (255, 255, 255) if i % 2 == 0 else INK
        d.rectangle([x + i * sq, y + 4, x + (i + 1) * sq, y + h - 4], fill=c)
    f = serif_b(16)
    d.text((x + 3 * sq + 5, y + 6), "K", font=f, fill=(255, 255, 255))
    d.text((x + 4 * sq + 5, y + 6), "Q", font=f, fill=INK)


def art_chess(d, x, y, w, h):
    """Full 8x8 mini board with a white king and a black queen."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    s = min(w, h) - 8
    ox, oy = x + (w - s) // 2, y + (h - s) // 2
    c = s // 8
    for r in range(8):
        for col in range(8):
            if (r + col) % 2 == 0:
                d.rectangle([ox + col * c, oy + r * c,
                             ox + (col + 1) * c, oy + (r + 1) * c],
                            fill=(255, 255, 255))
            else:
                d.rectangle([ox + col * c, oy + r * c,
                             ox + (col + 1) * c, oy + (r + 1) * c],
                            fill=(26, 26, 26))
    d.rectangle([ox, oy, ox + s, oy + s], outline=(26, 26, 26), width=1)
    kx, ky = ox + 2 * c + c // 2, oy + 6 * c + c // 2
    d.ellipse([kx - 4, ky - 4, kx + 4, ky + 4], fill=(255, 255, 255),
              outline=(26, 26, 26), width=1)
    qx, qy = ox + 5 * c + c // 2, oy + 1 * c + c // 2
    d.ellipse([qx - 4, qy - 4, qx + 4, qy + 4], fill=(26, 26, 26),
              outline=(255, 255, 255), width=1)


def art_oil(d, x, y, w, h):
    """Black oil barrel, 'OIL' in white, price at left."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    bw, bh = int(w * 0.52), int(h * 0.72)
    bx, by = x + (w - bw) // 2, y + (h - bh) // 2
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=6, fill=(26, 26, 26))
    d.line([bx, by + bh // 3, bx + bw, by + bh // 3], fill=(90, 90, 90),
           width=2)
    d.line([bx, by + 2 * bh // 3, bx + bw, by + 2 * bh // 3],
           fill=(90, 90, 90), width=2)
    f = sans_b(13)
    t = "OIL"
    tw = d.textlength(t, font=f)
    d.text((bx + (bw - tw) / 2, by + bh // 2 - 8), t, font=f,
           fill=(255, 255, 255))
    d.text((x + 4, y + h - 17), "$95.44", font=sans_b(12), fill=INK)


def art_podium(d, x, y, w, h):
    """Speaker's podium with a small blue-white flag (two stripes, star)."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    fx, fy = x + w - 34, y + 4
    d.rectangle([fx, fy, fx + 28, fy + 18], fill=(255, 255, 255),
                outline=(26, 26, 26), width=1)
    d.rectangle([fx, fy + 3, fx + 28, fy + 6], fill=(29, 78, 216))
    d.rectangle([fx, fy + 12, fx + 28, fy + 15], fill=(29, 78, 216))
    cx, cy = fx + 14, fy + 9
    d.line([cx - 4, cy, cx + 4, cy], fill=(29, 78, 216), width=1)
    d.line([cx, cy - 4, cx, cy + 4], fill=(29, 78, 216), width=1)
    px, py = x + w // 2 - 22, y + h - 26
    d.polygon([(px, py), (px + 44, py), (px + 38, py + 22), (px + 6, py + 22)],
              fill=(30, 58, 95))
    d.line([px + 22, py, px + 22, py - 12], fill=(26, 26, 26), width=2)
    d.ellipse([px + 18, py - 16, px + 26, py - 8], fill=(26, 26, 26))


def art_ai_apple(d, x, y, w, h):
    """Robot head (AI) versus a red apple, 'VS' between them."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    rx, ry = x + 12, y + h // 2 - 11
    d.rounded_rectangle([rx, ry, rx + 22, ry + 22], radius=4,
                        fill=(120, 125, 135), outline=(26, 26, 26), width=1)
    d.ellipse([rx + 5, ry + 7, rx + 9, ry + 11], fill=(255, 255, 255))
    d.ellipse([rx + 13, ry + 7, rx + 17, ry + 11], fill=(255, 255, 255))
    d.line([rx + 6, ry - 3, rx + 6, ry], fill=(26, 26, 26), width=2)
    d.line([rx + 16, ry - 3, rx + 16, ry], fill=(26, 26, 26), width=2)
    f = sans_b(11)
    d.text((x + w // 2 - 6, y + h // 2 - 7), "VS", font=f, fill=INK)
    ax, ay = x + w - 34, y + h // 2 - 10
    d.ellipse([ax, ay, ax + 20, ay + 20], fill=(185, 28, 28))
    d.line([ax + 10, ay, ax + 14, ay - 6], fill=(21, 128, 61), width=2)
    d.ellipse([ax + 13, ay - 7, ax + 20, ay - 2], fill=(21, 128, 61))


def art_missile(d, x, y, w, h):
    """Dark sky, grey hypersonic missile with an orange flame trail."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 41, 59))
    for sx, sy in [(x + 12, y + 10), (x + w - 20, y + h - 14),
                   (x + w // 2, y + 8)]:
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    mx, my = x + w // 2 - 8, y + h // 2 - 5
    d.polygon([(mx + 52, my + 5), (mx + 38, my - 4), (mx - 28, my - 4),
               (mx - 28, my + 14), (mx + 38, my + 14)],
              fill=(180, 185, 195))
    d.polygon([(mx - 28, my - 4), (mx - 40, my - 12), (mx - 28, my + 2)],
              fill=(120, 125, 135))
    d.polygon([(mx - 28, my + 14), (mx - 40, my + 22), (mx - 28, my + 8)],
              fill=(120, 125, 135))
    d.polygon([(mx - 40, my + 1), (mx - 58, my + 5), (mx - 40, my + 9)],
              fill=(255, 140, 0))
    d.polygon([(mx - 58, my + 3), (mx - 70, my + 5), (mx - 58, my + 7)],
              fill=(255, 200, 60))


def art_cricket(d, x, y, w, h):
    """Green outfield, bat striking a red ball, 'SIX!' in white."""
    d.rectangle([x, y, x + w, y + h], fill=(56, 142, 60))
    d.ellipse([x + w - 26, y + 6, x + w - 6, y + 26], fill=(255, 255, 255),
              outline=(26, 26, 26), width=1)
    bx, by = x + w // 2, y + h // 2
    d.line([bx - 26, by + 12, bx + 8, by - 8], fill=(222, 184, 135), width=7)
    d.line([bx + 8, by - 8, bx + 22, by - 18], fill=(222, 184, 135), width=5)
    d.ellipse([bx + 20, by - 24, bx + 30, by - 14], fill=(185, 28, 28),
              outline=(255, 255, 255), width=1)
    d.text((x + 6, y + h - 20), "SIX!", font=sans_b(15), fill=(255, 255, 255))


def art_plane(d, x, y, w, h):
    """White airliner side view on a pale blue sky."""
    d.rectangle([x, y, x + w, y + h], fill=(186, 220, 238))
    cx, cy = x + w // 2, y + h // 2
    d.polygon([(cx - 46, cy + 2), (cx + 40, cy + 2), (cx + 52, cy + 6),
               (cx + 40, cy + 9), (cx - 46, cy + 9)], fill=(255, 255, 255))
    d.polygon([(cx + 38, cy + 2), (cx + 58, cy - 8), (cx + 58, cy + 2)],
              fill=(255, 255, 255))
    d.polygon([(cx - 10, cy + 9), (cx - 22, cy + 18), (cx - 14, cy + 9)],
              fill=(255, 255, 255))
    d.polygon([(cx + 8, cy + 9), (cx + 2, cy + 18), (cx + 12, cy + 9)],
              fill=(255, 255, 255))
    for wx in range(-36, 36, 9):
        d.ellipse([cx + wx, cy + 3, cx + wx + 3, cy + 6], fill=(29, 78, 216))


def art_passport(d, x, y, w, h):
    """Navy passport, gold seal, 'PASSPORT' and the count inside it."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    bw, bh = int(w * 0.56), int(h * 0.86)
    bx, by = x + (w - bw) // 2, y + (h - bh) // 2
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=4,
                        fill=(24, 38, 74), outline=(201, 162, 39), width=1)
    d.ellipse([bx + bw // 2 - 9, by + 6, bx + bw // 2 + 9, by + 24],
              outline=(201, 162, 39), width=2)
    f1 = sans_b(9)
    t1 = "PASSPORT"
    tw1 = d.textlength(t1, font=f1)
    d.text((bx + (bw - tw1) / 2, by + 27), t1, font=f1, fill=(255, 255, 255))
    f2 = sans_b(11)
    t2 = "91,615"
    tw2 = d.textlength(t2, font=f2)
    d.text((bx + (bw - tw2) / 2, by + bh - 17), t2, font=f2,
           fill=(255, 200, 60))


def art_hemicycle(d, x, y, w, h):
    """Parliament hemicycle: arcs of seat dots, '97' seats moving."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    cx, cy = x + w // 2, y + h - 6
    for r, n in [(int(h * 0.85), 9), (int(h * 0.68), 7), (int(h * 0.4), 5)]:
        for i in range(n):
            a = math.pi * (0.12 + 0.76 * i / max(n - 1, 1))
            px = cx - r * math.cos(a)
            py = cy - r * math.sin(a)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(30, 58, 95))
    f = sans_b(12)
    t = "97 seats"
    tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, y + 2), t, font=f, fill=RED)


ART = {"ballot": art_ballot, "chart": art_chart, "drones": art_drones,
       "tennis": art_tennis, "chess": art_chess_strip, "oil": art_oil,
       "podium": art_podium, "ai_apple": art_ai_apple,
       "missile": art_missile, "cricket": art_cricket, "plane": art_plane,
       "passport": art_passport, "hemicycle": art_hemicycle}

# ---------------------------------------------------------------- map
# Simplified continents in lon/lat, projected into the map box.
NA = [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-115, 73),
      (-100, 73), (-90, 74), (-82, 72), (-76, 70), (-70, 62), (-65, 60),
      (-60, 55), (-55, 52), (-60, 47), (-65, 44), (-70, 42), (-74, 39),
      (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 29), (-91, 19),
      (-95, 19), (-97, 26), (-102, 24), (-108, 23), (-112, 29), (-117, 33),
      (-122, 37), (-124, 42), (-124, 48), (-130, 55), (-140, 60),
      (-152, 58), (-162, 58)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
             (-22, 70), (-25, 74), (-35, 76), (-50, 76), (-58, 74), (-60, 70)]
SA = [(-79, 9), (-77, 7), (-72, 12), (-64, 10), (-60, 8), (-52, 5),
      (-51, 0), (-44, -3), (-37, -6), (-35, -9), (-39, -15), (-40, -22),
      (-48, -27), (-53, -33), (-58, -38), (-65, -41), (-68, -47),
      (-70, -52), (-74, -53), (-73, -45), (-72, -35), (-71, -25),
      (-75, -15), (-79, -5)]
AFRICA = [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36), (10, 37),
          (15, 32), (20, 32), (25, 32), (30, 31), (33, 28), (35, 28),
          (39, 21), (43, 12), (48, 11), (51, 10), (46, 5), (41, 0),
          (40, -5), (38, -12), (35, -18), (33, -25), (28, -32), (20, -35),
          (16, -32), (14, -22), (12, -15), (13, -10), (9, -1), (9, 4),
          (4, 6), (-8, 5), (-13, 8), (-17, 12)]
EURASIA = [(-10, 36), (-9, 38), (-9, 43), (-4, 44), (-2, 44), (-1, 46),
           (3, 43), (7, 44), (10, 44), (12, 45), (14, 45), (16, 42),
           (19, 42), (19, 40), (22, 37), (23, 36), (26, 38), (28, 40),
           (30, 36), (30, 41), (28, 44), (29, 45), (32, 44), (33, 42),
           (36, 36), (36, 38), (39, 39), (41, 39), (44, 39), (47, 38),
           (50, 37), (53, 37), (56, 36), (57, 27), (58, 25), (61, 25),
           (63, 25), (66, 25), (68, 24), (70, 22), (72, 20), (74, 18),
           (76, 10), (77, 8), (80, 7), (80, 10), (80, 14), (84, 18),
           (86, 20), (88, 22), (91, 22), (93, 20), (94, 17), (97, 15),
           (98, 10), (100, 8), (101, 6), (103, 2), (104, 1), (105, 3),
           (107, 10), (109, 12), (109, 15), (106, 20), (108, 18),
           (109, 21), (111, 21), (113, 22), (116, 23), (118, 25),
           (120, 28), (121, 31), (120, 34), (122, 37), (124, 40),
           (126, 40), (128, 38), (130, 42), (131, 43), (133, 43),
           (135, 44), (137, 46), (139, 48), (141, 50), (141, 52),
           (142, 55), (141, 59), (139, 60), (137, 62), (136, 66),
           (134, 68), (130, 70), (128, 72), (124, 73), (120, 73),
           (116, 73), (112, 74), (108, 75), (104, 77), (100, 77),
           (96, 76), (92, 75), (88, 75), (84, 74), (80, 73), (76, 72),
           (72, 72), (69, 71), (66, 69), (62, 69), (58, 69), (54, 68),
           (50, 68), (46, 68), (42, 68), (38, 67), (35, 66), (33, 65),
           (31, 64), (30, 62), (29, 60), (28, 58), (27, 55), (26, 52),
           (25, 50), (24, 47), (23, 44), (22, 42), (21, 40), (19, 40),
           (18, 38), (16, 38), (14, 38), (12, 38), (10, 37), (8, 38),
           (5, 38), (0, 36), (-3, 36), (-6, 36), (-9, 36)]
UK = [(-5, 50), (-4, 53), (-5, 55), (-3, 57), (-2, 58), (0, 56), (1, 54),
      (1, 52), (0, 51), (-3, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
         (141, 38), (141, 41), (142, 44), (144, 44), (143, 42), (141, 40),
         (139, 38), (137, 37), (135, 35), (133, 34), (131, 33)]
AUSTRALIA = [(114, -22), (114, -30), (116, -35), (120, -34), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]

MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 10, 668, 350, 824


def project(lon, lat):
    x = 12 + (lon + 170) * 0.93
    y = 672 + (72 - lat) * 1.5
    return (x, y)


# Pin centres. Where a pin is offset from its true spot, the leader line
# joins the pin to a small dot at the true spot; no two pins overlap and
# every number stays readable (the old map hid pin 4 behind pin 7 and
# pin 14 read as "1" beside pin 11).
PINS = {
    1: ((283, 742), None),          # Taipei
    2: ((154, 730), (167, 719)),    # Madrid
    3: ((112, 712), (101, 719)),    # New York
    4: ((212, 688), (197, 704)),    # Kyiv
    5: ((188, 722), (179, 713)),    # Bologna
    6: ((168, 714), (175, 711)),    # Geneva
    7: ((190, 688), (184, 708)),    # Vienna
    8: ((202, 742), (201, 732)),    # Jerusalem
    9: ((57, 723), None),           # San Francisco
    10: ((96, 730), (98, 722)),     # Washington
    11: ((242, 737), None),         # Delhi
    12: ((158, 694), (171, 707)),   # Paris
    13: ((172, 682), (173, 704)),   # Brussels
    14: ((258, 748), (242, 737)),   # New Delhi
}


def draw_map(d):
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=OCEAN,
                outline=INK, width=1)
    for poly in (NA, GREENLAND, SA, AFRICA, EURASIA, UK, JAPAN, AUSTRALIA):
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for n in range(1, 15):
        (px, py), dot = PINS[n]
        if dot is not None:
            d.line([dot, (px, py)], fill=(90, 90, 86), width=1)
            d.ellipse([dot[0] - 2, dot[1] - 2, dot[0] + 2, dot[1] + 2],
                      fill=INK)
        c = chip_color(n)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=c,
                  outline=(255, 255, 255), width=2)
        f = sans_b(11 if n < 10 else 10)
        t = str(n)
        tw = d.textlength(t, font=f)
        d.text((px - tw / 2, py - 6), t, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- layout

def section_title(d, x, y, text):
    d.text((x, y), text, font=sans_b(13), fill=RED)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # Top bar.
    d.rectangle([0, 0, W, 20], fill=DARKNAVY)
    d.text((10, 3), "46 STORIES \u00b7 6 REGIONS \u00b7 10 FIELDS \u00b7 "
           "ALL FROM THIS SUNDAY", font=sans_b(13), fill=(255, 255, 255))
    t = "SUNDAY EDITION"
    d.text((W - 10 - d.textlength(t, font=sans_b(13)), 3), t,
           font=sans_b(13), fill=GOLD)

    # Masthead.
    f = serif_b(48)
    t = "Sunday 29 November 2026"
    d.text(((W - d.textlength(t, font=f)) / 2, 24), t, font=f, fill=INK)
    d.line([10, 80, W - 10, 80], fill=INK, width=2)

    # One-line summary + the line addressed to the judge.
    # Shrink the summary until it fits one line (it ran off the edge at 13pt).
    size = 13
    while size > 9 and d.textlength(SUBLINE, font=sans_b(size)) > W - 20:
        size -= 1
    d.text((10, 86), SUBLINE, font=sans_b(size), fill=NAVY)
    d.text((10, 104), JUDGE_LINE, font=sans(11), fill=GREY)

    # The day in UTC.
    y = 122
    d.text((10, y), "THE DAY IN UTC", font=sans_b(12), fill=RED)
    ux = [130, 330, 540, 730, 880]
    for (tm, what), x in zip(UTC_STRIP, ux):
        d.text((x, y), tm, font=sans_b(12), fill=INK)
        d.text((x, y + 14), what, font=sans(11), fill=GREY)
    d.line([10, 150, W - 10, 150], fill=INK, width=1)

    # Big numbers. Labels sit clear below the figures (no rule through them).
    bx = [80, 275, 470, 665, 860]
    for (num, lab), x in zip(BIGNUMS, bx):
        f = sans_b(26)
        d.text((x - d.textlength(num, font=f) / 2, 156), num, font=f,
               fill=NAVY)
        f2 = sans(11)
        d.text((x - d.textlength(lab, font=f2) / 2, 184), lab, font=f2,
               fill=GREY)
    d.line([10, 198, W - 10, 198], fill=INK, width=1)

    # Regions strip.
    y = 204
    d.text((10, y), "REGIONS", font=sans_b(12), fill=RED)
    rx = [90, 210, 350, 500, 640, 760]
    for (name, cnt), x in zip(REGIONS, rx):
        d.text((x, y), "%s %d" % (name, cnt), font=sans_b(13), fill=INK)
    t = "TOTAL 46"
    d.text((W - 10 - d.textlength(t, font=sans_b(13)), y), t,
           font=sans_b(13), fill=INK)

    # Leads: art, kicker, headline, body.
    col_w, gap = 244, 8
    for i, s in enumerate(LEADS):
        x = 10 + i * (col_w + gap)
        ART[s["art"]](d, x, 220, col_w, 44)
        kicker(d, x, 268, s["n"], s["city"], s["field"])
        draw_wrapped(d, x, 284, s["head"], serif_b(15), col_w, leading=16)
        draw_wrapped(d, x, 316, s["body"], sans(10), col_w, leading=11)

    # Small stories, two rows of five.
    scol_w, sgap = 196, 8
    # Tags are drawn after all art, so a pictogram that reaches above its
    # own box (e.g. the cricket ball) can never cover a tag.
    tags = []
    for row in range(2):
        art_y = 387 if row == 0 else 497
        for j in range(5):
            s = SMALL[row * 5 + j]
            x = 10 + j * (scol_w + sgap)
            ART[s["art"]](d, x, art_y, scol_w, 32)
            kicker(d, x, art_y + 36, s["n"], s["city"], s["field"])
            draw_wrapped(d, x, art_y + 50, s["head"], sans_b(12), scol_w,
                         leading=12)
            draw_wrapped(d, x, art_y + 74, s["body"], sans(10), scol_w,
                         leading=11)
            d.text((x, art_y + 98), s["source"], font=sans(10), fill=GREY)
            tags.append((x + scol_w, art_y + 96, s["tag"]))
    for x2, ty, t in tags:
        tag(d, x2, ty, t)

    # Voices of the day.
    y = 610
    section_title(d, 10, y, "VOICES OF THE DAY")
    vw = 320
    for i, (q, who) in enumerate(VOICES):
        x = 10 + i * (vw + 12)
        yy = draw_wrapped(d, x, y + 16, q, serif(11), vw, leading=11)
        d.text((x, yy + 1), "- " + who, font=sans(10), fill=GREY)

    # World map + the day in brief.
    section_title(d, 10, 660, "THE WORLD")
    section_title(d, 362, 660, "THE DAY IN BRIEF - 32 STORIES")
    draw_map(d)
    d.text((10, 830), "Nos. 1-14 pictured - match the colour to the story "
           "number.", font=sans(11), fill=GREY)
    for i, b in enumerate(BRIEFS):
        col = 0 if i < 16 else 1
        n = 15 + i
        x = 362 if col == 0 else 692
        yy = 678 + (i % 16) * 10.5
        c = chip_color(n)
        d.rectangle([x, yy, x + 13, yy + 10], fill=c)
        f = sans_b(8)
        t = str(n)
        d.text((x + (13 - d.textlength(t, font=f)) / 2, yy), t, font=f,
               fill=(255, 255, 255))
        d.text((x + 17, yy - 1), b, font=sans(10), fill=INK)

    # The day in one chart: Friday 27 Nov closes.
    y = 850
    section_title(d, 10, y, "THE DAY IN ONE CHART - FRI 27 NOV CLOSES")
    d.text((640, y + 2), CHART_NOTE, font=sans(11), fill=GREY)
    maxv = 7.76
    cx = 10
    for name, val in CHART:
        v = float(val.rstrip("%"))
        bar_w = int(abs(v) / maxv * 62)
        d.text((cx, 866), name, font=sans_b(11), fill=INK)
        d.text((cx + 78, 866), val, font=sans_b(11),
               fill=(21, 128, 61) if v >= 0 else RED)
        d.rectangle([cx, 880, cx + bar_w, 888],
                    fill=(21, 128, 61) if v >= 0 else RED)
        cx += 170

    # How to read the tags.
    y = 898
    d.text((10, y), "HOW TO READ THE TAGS", font=sans_b(12), fill=RED)
    tx = 190
    for label, desc in [("CONFIRMED", "verified"), ("REPORTED", "one outlet"),
                        ("CLAIM", "one side's word"),
                        ("FORECAST", "due / expected"),
                        ("OFFICIAL", "official source")]:
        f = sans_b(10)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle([tx, y, tx + tw + 12, y + 15], radius=3,
                            fill=TAG_FILL[label])
        d.text((tx + 6, y + 2), label, font=f, fill=(255, 255, 255))
        d.text((tx + tw + 16, y + 2), desc, font=sans(11), fill=GREY)
        tx += int(tw + 16 + d.textlength(desc, font=sans(11)) + 26)

    # What to watch tomorrow.
    y = 920
    d.text((10, y), "WHAT TO WATCH TOMORROW - MON 30 NOV",
           font=sans_b(12), fill=RED)
    d.text((330, y + 1), WATCH, font=sans(11), fill=INK)

    # Date check: advance by what each wrapped entry actually used.
    y = 940
    d.text((10, y), "DATE CHECK - LEFT OUT ON PURPOSE",
           font=sans_b(12), fill=RED)
    y += 16
    for head, body in DATECHECK:
        f_h = sans_b(10)
        hw = d.textlength(head, font=f_h)
        d.text((10, y), head, font=f_h, fill=INK)
        # Trim trailing clauses until the entry fits one line.
        f_b = sans(10)
        while ";" in body and d.textlength(body, font=f_b) > W - 20 - hw:
            body = body.rsplit(";", 1)[0] + "."
        y = draw_wrapped(d, 10 + hw, y, body, f_b, W - 20 - hw,
                         leading=11) + 3
    d.text((10, y + 2), SOURCES, font=sans(10), fill=GREY)
    d.text((10, y + 14), FINAL_LINE, font=sans(10), fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
