#!/usr/bin/env python3
"""Render news-image-20261126 entry for b139, layout V135 (fresh build).

V135: masthead + DATE CHECK strip; left column: 3 hero bands stacked
(art left, text right); right rail: ALSO column (37 items, 2 cols);
cards 5x2 full-width below; timeline strip; world map full-width with
numbered pins + legend strip; footer.
All art is drawn on its own layer sized to its art box and pasted in
(clip = no art can ever escape its box). No text is ever drawn on art
except a label whose bbox is asserted disjoint from every art shape.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FDI = "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


# --- palette ---
NAVY = (13, 27, 62)
NAVY2 = (24, 44, 92)
GOLD = (201, 162, 39)
GOLD_BG = (250, 240, 205)
INK = (18, 18, 18)
MUTED = (90, 90, 90)
RED = (178, 34, 34)
BLUE = (24, 90, 160)
CARD_BG = (255, 255, 255)
CARD_LINE = (205, 205, 205)
HERO_BG = (245, 247, 250)
ALSO_BG = (248, 246, 240)
MAP_BG = (226, 238, 245)
LAND = (176, 196, 160)
SEA = (205, 226, 238)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)

# --- text bookkeeping: every drawn text registers (bbox, parent rect) ---
TEXTS = []          # (bbox, parent, label)
PANELS = []        # (name, rect) for panel-vs-panel disjoint check
ART_SHAPES = []    # (bbox, layer_name) art shapes per layer


def reg_text(bbox, parent, label):
    TEXTS.append((bbox, parent, label))


def reg_panel(name, rect):
    PANELS.append((name, rect))


def draw_text(draw, xy, s, font, fill, parent, label, anchor="la"):
    """Draw text and register its bbox against its parent rect."""
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)
    bb = draw.textbbox(xy, s, font=font, anchor=anchor)
    reg_text(bb, parent, label)
    return bb


def wrap(draw, s, font, max_w):
    """Greedy wrap; returns list of lines, all words kept, no truncation."""
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, font, fill, max_w, lh, parent, label,
                 max_lines=None):
    lines = wrap(draw, s, font, max_w)
    if max_lines is not None:
        assert len(lines) <= max_lines, \
            f"{label}: {len(lines)} lines > {max_lines}: {s!r}"
    for i, ln in enumerate(lines):
        draw_text(draw, (x, y + i * lh), ln, font, fill, parent,
                  f"{label} L{i+1}")
    return lines


def assert_inside(bb, parent, label):
    assert bb[0] >= parent[0] and bb[1] >= parent[1] and \
        bb[2] <= parent[2] and bb[3] <= parent[3], \
        f"{label}: text bbox {bb} escapes parent {parent}"


# --- data: heroes ---
HEROES = [
    dict(tag="NEW YORK", cls="[C]", title="MACY'S 100TH PARADE POSTPONED",
         deck="Thanksgiving parade delayed by a fierce East Coast storm, "
              "the first weather postponement in its 100-year history.",
         why="WHY IT MATTERS: America's most beloved Thanksgiving tradition "
             "moves to Saturday, and balloon safety rules face a rethink.",
         stat="100TH EDITION · GUSTS 60 MPH · BACK SAT 28 NOV 08:30 ET",
         art="balloon"),
    dict(tag="STRAIT OF HORMUZ", cls="[CL]",
         title="IRGC CLAIMS 2 TANKERS HIT BY MINES",
         deck="Iran's Revolutionary Guard says two tankers exploded and "
              "burned near Khasab; a supertanker carried over 2 million barrels.",
         why="WHY IT MATTERS: The claim widens the Iran war to the world's "
             "busiest oil chokepoint; Brent rose to $93.8 a barrel.",
         stat="2M BARRELS · BRENT $93.8 (+0.9%) · UKMTO WARNING 222-26",
         art="tanker"),
    dict(tag="GLOBAL MARKETS", cls="[C]",
         title="TRUMP TARIFFS: MARKETS REBOUND",
         deck="Stocks in Europe and Asia bounced back as the new duties looked "
              "milder than feared and will not stack on July tariffs.",
         why="WHY IT MATTERS: The rebound eases fears of a global trade shock "
             "as 14 partners face new US duties.",
         stat="14 PARTNERS · CHINA 20% · EU 15% · STOXX +1.6% · MSCI +0.4%",
         art="chart"),
]

# --- data: 10 cards ---
CARDS = [
    ("GAZA", "[C]", "HAMAS EDUCATION OFFICIAL KILLED",
     "Israeli strike on a Deir al-Balah flat kills the deputy minister and "
     "his wife; 9 dead overnight.", "9 KILLED · 3RD NIGHT RUNNING"),
    ("KYIV", "[C]", "BALLISTIC MISSILE HITS KYIV MALL",
     "Russian strike on a Desnianskyi mall wounds 7 as 113 drones hit "
     "overnight.", "7 HURT · 113 DRONES"),
    ("BOGOR", "[C]", "ILLEGAL GOLD MINE FLOODS",
     "Flooded mine in Bogor leaves 13 dead and 13 missing, about 100 "
     "metres underground.", "13 DEAD · 13 MISSING"),
    ("JERUSALEM", "[R]", "JUDGE URGES BRIBERY CASE DROPPED",
     "Judge urges prosecutors to drop Case 4000, the only bribery charge.",
     "CASE 4000 · BRIBERY CHARGE"),
    ("PYONGYANG", "[R]", "KIM TOURS NUCLEAR PLANT",
     "Kim Jong Un tours a nuclear plant, urging wider use of tactical "
     "nukes.", "TACTICAL NUKES PUSH"),
    ("WASHINGTON", "[C]", "FCC CLEARS 1M SPACE SATELLITES",
     "SpaceX wins approval for up to a million orbital compute modules; "
     "approved Nov 25.", "1M SATELLITES · STARMIND"),
    ("LONDON", "[C]", "UK NET MIGRATION FALLS TO 77,000",
     "Net migration drops to its lowest since 1997 outside the pandemic, "
     "ONS figures show.", "77,000 · LOWEST SINCE 1997"),
    ("MOSCOW", "[R]", "RECORD MILITARY BUDGET APPROVED",
     "Russia approves a record post-Soviet military budget as the war "
     "grinds on.", "RECORD POST-SOVIET BUDGET"),
    ("BANGKOK", "[C]", "OIL DEPOT BLAST HURTS 7",
     "Explosion at a Bangkok oil depot injures 7 and triggers evacuations; "
     "fire out in ~30 min.", "7 HURT · FIRE OUT IN ~30 MIN"),
    ("COLOGNE", "[C]", "2 HELD OVER SYNAGOGUE PLOT",
     "Two Iraqi suspects held in Cologne and Heidelberg over a plot to "
     "attack synagogues.", "2 IRAQIS HELD IN GERMANY"),
]

# --- data: ALSO 37 (each distinct; [C]/[R]/[CL] literal; 25 Nov items
# carry [CL] + the literal text "25 Nov") ---
ALSO = [
    "Eisenkot wins first Israel coalition deal [C]",
    "Merz warns Russia ambitions go beyond Ukraine [R]",
    "UK on drone alert at air bases [R]",
    "Norse Atlantic suspends all flights, bankruptcy warning [C]",
    "Poundland in administration, 11,000 jobs at risk [C]",
    "Malaysia sues Google $146m over harmful content [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers to fly Zelensky to Moscow; he declines [CL]",
    'Kushner calls Putin "grandmaster of politics" [CL]',
    "Estonia decides to close border [C]",
    "Copernicus: longest stretch above 2C warming [C]",
    "Nvidia halts AI server shipments to 4 countries [R]",
    "US Bitcoin funds hit record $4.94bn [C]",
    "Savasleyka hit; 5 jets damaged (3 MiG-31 + 2 Su-34) [R]",
    "18 wounded in Kryvyi Rih strike [C]",
    "Cargo ship near Odesa reportedly hit [R]",
    "Couple, 37 and 38, killed in Kharkiv flat [C]",
    "UN rights chief warns of Gaza atrocity risk [C]",
    "Subkhankulovo pump station ablaze in Bashkortostan [R]",
    "Philadelphia parade also cancelled over weather [C]",
    "NBC to air 2025 parade on Thursday [C]",
    "UKMTO Warning 222-26: blast 50 nm west of Dubai, crew safe [C]",
    "Tariff hearings set 25 Jan; rollout likely Feb/Mar [R]",
    "New duties will not stack on July tariffs [R]",
    "Houthi claim strike on Ras Tanura refinery, 25 Nov [CL]",
    "FIFA confirms data stolen in cyber attack [C]",
    "ECB picks de Cos as president [C]",
    "Dow tops 50,000 for first time [C]",
    "Second judge blocks Trump birthright order [C]",
    "Flinders Island wildfires raze homes [C]",
    "Rocker the coonhound wins National Dog Show [C]",
    "Bears beat Lions 39-35 on Thanksgiving [C]",
    "Andy Taylor dies at 65, announced 25 Nov [CL]",
    "Mumbai marks 18th anniversary of 26/11 attacks [C]",
    "Iran says Israel seeks to drag US into war [CL]",
    "Nepal presumes 213 Indians dead in floods [R]",
    "Shein reaches settlement [C]",
]
assert len(ALSO) == 37, len(ALSO)

# --- DATE CHECK: 2 lines, 7 banned-as-26-Nov items ---
DATE_LINES = [
    "NOT 26 NOV: COP31 failed 22 Nov · Shenzhou-24 flew 25 Nov · Cairo tanker, 31 dead, 25 Nov",
    "Cartagena hostages freed 25 Nov · Australia-Solomon pact 25 Nov · UK energy +26% 25 Nov · Huawei verdict 24 Nov",
]

# --- timeline: 6 beats, each <= 28 chars ---
TIMELINE = [
    "10:00 NYC wind warning",
    "Parade postponed",
    "IRGC mine claim",
    "UKMTO blast off Dubai",
    "STOXX +1.6% rebound",
    "Gaza strike kills 9",
]
for _t in TIMELINE:
    assert len(_t) <= 28, _t

# --- map pins: (number, name, lat, lon, draw_lon, draw_lat) ---
# draw lon/lat = nudged position actually drawn (Washington nudged SW so
# its circle clears the NYC circle; all other pins drawn at true coords).
PINS = [
    (1, "NEW YORK", 40.7, -74.0, -74.0, 40.7),
    (2, "WASHINGTON", 38.9, -77.0, -82.0, 34.0),
    (3, "STRAIT OF HORMUZ", 26.2, 56.2, 56.2, 26.2),
    (4, "GAZA", 31.5, 34.5, 34.5, 31.5),
    (5, "KYIV", 50.4, 30.5, 30.5, 50.4),
    (6, "BOGOR", -6.6, 106.8, 106.8, -6.6),
    (7, "PYONGYANG", 39.0, 125.8, 125.8, 39.0),
    (8, "LONDON", 51.5, -0.1, -0.1, 51.5),
    (9, "MOSCOW", 55.8, 37.6, 37.6, 55.8),
    (10, "BANGKOK", 13.8, 100.5, 100.5, 13.8),
    (11, "COLOGNE", 50.9, 7.0, 7.0, 50.9),
    (12, "MUMBAI", 19.1, 72.9, 72.9, 19.1),
]

# --- simplified continents, lon/lat polygons (equirectangular) ---
N_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
             (-85, 80), (-75, 72), (-65, 60), (-55, 47), (-60, 45),
             (-70, 42), (-75, 35), (-80, 25), (-85, 30), (-90, 21),
             (-95, 19), (-105, 20), (-115, 28), (-125, 40), (-125, 49),
             (-140, 60), (-155, 58), (-168, 66)]
S_AMERICA = [(-80, 10), (-75, 11), (-60, 8), (-50, 5), (-35, -8),
             (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
             (-73, -50), (-73, -37), (-70, -18), (-77, -12), (-80, -5),
             (-80, 10)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 58),
           (18, 56), (24, 59), (30, 60), (35, 66), (45, 68), (60, 69),
           (75, 73), (90, 75), (110, 76), (130, 72), (150, 70),
           (170, 66), (180, 65), (170, 60), (162, 56), (158, 52),
           (142, 50), (140, 40), (130, 35), (127, 35), (122, 30),
           (120, 25), (110, 20), (108, 10), (105, 8), (100, 8),
           (98, 12), (95, 16), (92, 21), (88, 22), (80, 15), (77, 8),
           (75, 20), (72, 20), (66, 25), (60, 25), (57, 26), (54, 27),
           (50, 29), (48, 30), (44, 29), (40, 32), (36, 36), (33, 36),
           (30, 36), (27, 37), (23, 36), (19, 40), (15, 44), (12, 44),
           (8, 44), (3, 43), (-2, 37), (-6, 36), (-10, 36)]
AFRICA = [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31),
          (32, 31), (35, 28), (37, 22), (40, 15), (43, 11), (48, 11),
          (51, 10), (46, 5), (41, 0), (40, -10), (35, -18), (32, -26),
          (28, -33), (20, -35), (17, -32), (14, -22), (12, -12), (9, 4),
          (4, 6), (-8, 5), (-13, 8), (-17, 15), (-17, 20), (-16, 25),
          (-10, 30), (-6, 35)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
             (132, -32), (135, -35), (138, -35), (140, -38), (145, -38),
             (150, -37), (153, -32), (153, -27), (150, -22), (146, -19),
             (142, -15), (142, -11), (136, -12), (135, -15), (132, -12),
             (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)]
JAVA = [(105, -6), (108, -6.5), (111, -6.8), (114, -7.5), (114, -8.5),
        (111, -8), (108, -7.8), (105, -6.8)]
# Small blobs that the coarse continent outlines miss (pins must sit
# on land): Levant (Gaza), Oman (Hormuz), Britain (London), India (Mumbai).
LEVANT = [(30, 36), (33, 36), (36, 36), (39, 33), (40, 30), (38, 29),
          (35, 29), (33, 31), (31, 32), (30, 34)]
OMAN = [(54, 26), (56, 26.8), (58, 25.5), (59, 23.5), (57, 22.5),
        (55, 23.5), (54, 25)]
BRITAIN = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
           (1, 51), (-1, 50)]
INDIA = [(68, 22), (72, 21), (74, 19), (76, 16), (77, 10), (76, 8),
         (73, 15), (70, 20)]
LAND_POLYS = [N_AMERICA, S_AMERICA, EURASIA, AFRICA, AUSTRALIA, JAVA,
              LEVANT, OMAN, BRITAIN, INDIA]


def point_in_poly(x, y, poly):
    inside, n = False, len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and \
                (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside

# --- geometry V135 ---
MAST = (12, 8, 1012, 58)
DATE = (12, 62, 1012, 107)
HERO_X, HERO_W, HERO_H = 12, 624, 146
HERO_Y = [108, 262, 416]
ALSO_RECT = (644, 108, 1012, 562)
CARDS_Y, CARD_H, CARD_W = 570, 114, 196
CARD_X = [12, 216, 420, 624, 828]
CARD_ROWS_Y = [570, 692]
TL_STRIP = (12, 814, 1012, 838)
MAP = (12, 846, 1012, 972)
MAP_DRAW = (12, 846, 1012, 950)   # land + pins only
MAP_LEGEND = (12, 950, 1012, 972)
FOOT = (12, 978, 1012, 1016)


def hero_art(kind, w, h):
    """Art on its OWN layer, exactly the art-box size. Returns
    (layer, shape_bboxes, label_bbox_or_None). Label is placed clear
    of every shape bbox; caller asserts that."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    a = ImageDraw.Draw(lay)
    shapes = []
    if kind == "balloon":
        a.rectangle([0, 0, w, h], fill=(70, 110, 170, 255))
        a.rectangle([0, h - 34, w, h], fill=(52, 52, 52, 255))
        # street is background: the "100TH" label sits on it by design,
        # so it is NOT in shapes (label-overlap is checked vs objects).
        for cx, cy, r, col in [(44, 52, 34, (214, 48, 49, 255)),
                               (100, 44, 36, (36, 90, 160, 255)),
                               (140, 60, 22, (232, 190, 40, 255))]:
            a.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
            shapes.append((cx - r, cy - r, cx + r, cy + r))
        a.rectangle([0, h - 34, w, h - 30], fill=(240, 200, 60, 255))
        shapes.append((0, h - 34, w, h - 30))
        lab = a.textbbox((0, 0), "100TH", font=F(FDB, 15))
        lx = (w - (lab[2] - lab[0])) // 2
        ly = h - 30
        a.text((lx, ly), "100TH", font=F(FDB, 15), fill=(255, 255, 255, 255))
        lab_bb = a.textbbox((lx, ly), "100TH", font=F(FDB, 15))
    elif kind == "tanker":
        a.rectangle([0, 0, w, h], fill=(30, 44, 66, 255))
        a.rectangle([0, h - 40, w, h], fill=(28, 90, 130, 255))
        shapes.append((0, h - 40, w, h))  # sea
        a.polygon([(18, h - 40), (150, h - 40), (138, h - 62),
                   (30, h - 62)], fill=(20, 20, 20, 255))
        shapes.append((18, h - 62, 150, h - 40))  # hull
        a.rectangle([96, h - 84, 128, h - 62], fill=(40, 40, 40, 255))
        shapes.append((96, h - 84, 128, h - 62))  # superstructure
        for cx, cy, r in [(52, h - 70, 12), (70, h - 74, 9), (88, h - 68, 11)]:
            a.ellipse([cx - r, cy - r, cx + r, cy + r],
                      fill=(240, 120, 20, 255))
            shapes.append((cx - r, cy - r, cx + r, cy + r))  # flames
        lab = a.textbbox((0, 0), "STRAIT OF HORMUZ", font=F(FDB, 11))
        lx = (w - (lab[2] - lab[0])) // 2
        a.text((lx, 6), "STRAIT OF HORMUZ", font=F(FDB, 11),
               fill=(255, 255, 255, 255))
        lab_bb = a.textbbox((lx, 6), "STRAIT OF HORMUZ", font=F(FDB, 11))
    else:  # chart
        a.rectangle([0, 0, w, h], fill=(232, 240, 232, 255))
        bars = [(14, 96), (44, 84), (74, 92), (104, 66), (134, 44)]
        for bx, top in bars:
            a.rectangle([bx, top, bx + 22, h - 30], fill=(24, 120, 60, 255))
            shapes.append((bx, top, bx + 22, h - 30))
        a.line([(10, 100), (52, 88), (82, 96), (112, 70), (152, 48)],
               fill=(178, 34, 34, 255), width=4)
        shapes.append((10, 44, 156, 104))  # trend line bbox (conservative)
        lab = a.textbbox((0, 0), "REBOUND", font=F(FDB, 13))
        lx = (w - (lab[2] - lab[0])) // 2
        a.text((lx, 6), "REBOUND", font=F(FDB, 13),
               fill=(18, 18, 18, 255))
        lab_bb = a.textbbox((lx, 6), "REBOUND", font=F(FDB, 13))
    for s in shapes:
        assert 0 <= s[0] and 0 <= s[1] and s[2] <= w and s[3] <= h, \
            f"art shape {s} escapes layer {w}x{h} ({kind})"
    assert lab_bb[0] >= 0 and lab_bb[1] >= 0 and lab_bb[2] <= w and \
        lab_bb[3] <= h, f"art label {lab_bb} escapes layer ({kind})"
    for s in shapes:
        ox = max(0, min(s[2], lab_bb[2]) - max(s[0], lab_bb[0]))
        oy = max(0, min(s[3], lab_bb[3]) - max(s[1], lab_bb[1]))
        assert ox * oy == 0, \
            f"art label overlaps shape {s} in {kind}: label {lab_bb}"
    return lay, shapes, lab_bb


def draw_masthead():
    d.rectangle(MAST, fill=NAVY)
    reg_panel("masthead", MAST)
    draw_text(d, (24, 14), "THE WORLD IN ONE DAY", F(FDB, 30), WHITE, MAST,
              "masthead title")
    draw_text(d, (1000, 16), "THURSDAY 26 NOVEMBER 2026", F(FDB, 15),
              GOLD, MAST, "masthead date", anchor="ra")
    draw_text(d, (1000, 38), "50 STORIES  ·  10 REGIONS", F(FDB, 11),
              (200, 210, 235), MAST, "masthead sub", anchor="ra")


def draw_datecheck():
    d.rectangle(DATE, fill=GOLD_BG, outline=GOLD, width=2)
    reg_panel("datecheck", DATE)
    draw_text(d, (24, 64), "DATE CHECK — LEFT OUT ON PURPOSE:", F(FDB, 12),
              RED, DATE, "datecheck head")
    draw_text(d, (24, 78), DATE_LINES[0], F(FD, 11), INK, DATE,
              "datecheck L1")
    draw_text(d, (24, 92), DATE_LINES[1], F(FD, 11), INK, DATE,
              "datecheck L2")

def draw_heroes():
    for hi, hero in enumerate(HEROES):
        y0 = HERO_Y[hi]
        panel = (HERO_X, y0, HERO_X + HERO_W, y0 + HERO_H)
        reg_panel(f"hero{hi+1}", panel)
        d.rectangle(panel, fill=HERO_BG, outline=CARD_LINE, width=1)
        # art: own layer, pasted exactly over its box (clip)
        art_box = (HERO_X, y0, HERO_X + 168, y0 + HERO_H)
        lay, shapes, lab_bb = hero_art(hero["art"], 168, HERO_H)
        img.paste(lay, (art_box[0], art_box[1]), lay)
        for s in shapes:
            ART_SHAPES.append(((s[0] + art_box[0], s[1] + art_box[1],
                                s[2] + art_box[0], s[3] + art_box[1]),
                               f"hero{hi+1} art"))
        # art label bbox in page coords: asserted disjoint from shapes
        # inside hero_art; register it as text inside the art box.
        reg_text((lab_bb[0] + art_box[0], lab_bb[1] + art_box[1],
                  lab_bb[2] + art_box[0], lab_bb[3] + art_box[1]),
                 art_box, f"hero{hi+1} art label")
        tx = HERO_X + 180
        tw = HERO_X + HERO_W - 12 - tx
        # kicker: tag + class badge (badge never touches header text:
        # kicker line is its own row, title starts 16px below)
        draw_text(d, (tx, y0 + 8), hero["tag"], F(FDB, 11), BLUE, panel,
                  f"hero{hi+1} kicker")
        kb = d.textbbox((tx, y0 + 8), hero["tag"], font=F(FDB, 11))
        draw_text(d, (kb[2] + 8, y0 + 8), hero["cls"], F(FDB, 11), RED,
                  panel, f"hero{hi+1} tag")
        # title (1 line, asserted)
        tl = draw_wrapped(d, tx, y0 + 26, hero["title"], F(FDB, 17), INK,
                          tw, 21, panel, f"hero{hi+1} title", max_lines=1)
        # deck (<=2 lines, full text kept)
        dl = draw_wrapped(d, tx, y0 + 50, hero["deck"], F(FD, 11.5), INK,
                          tw, 14, panel, f"hero{hi+1} deck", max_lines=2)
        deck_bottom = y0 + 50 + len(dl) * 14
        # WHY (<=2 lines, must end above the stat line)
        wl = draw_wrapped(d, tx, y0 + 82, hero["why"], F(FDI, 11),
                          (60, 60, 60), tw, 14, panel, f"hero{hi+1} why",
                          max_lines=2)
        why_bottom = y0 + 82 + len(wl) * 14
        assert why_bottom <= y0 + 116, \
            f"hero{hi+1} WHY ends {why_bottom}, stat at {y0+120}"
        assert deck_bottom <= y0 + 80, \
            f"hero{hi+1} deck ends {deck_bottom}, WHY at {y0+82}"
        # stat line (single line, measured; 12px, else 11px, must fit)
        stat_font = F(FDB, 12)
        sw = d.textlength(hero["stat"], font=stat_font)
        if sw > tw:
            stat_font = F(FDB, 11)
            sw = d.textlength(hero["stat"], font=stat_font)
        assert sw <= tw, f"hero{hi+1} stat too wide: {sw} > {tw}"
        d.rectangle([tx, y0 + 118, tx + tw, y0 + 140], fill=(232, 240, 248))
        draw_text(d, (tx + 6, y0 + 123), hero["stat"], stat_font, NAVY,
                  panel, f"hero{hi+1} stat")


def draw_also():
    rect = (644, 108, 1012, 562)
    reg_panel("also", rect)
    d.rectangle(rect, fill=ALSO_BG, outline=CARD_LINE, width=1)
    draw_text(d, (656, 114), "ALSO TODAY — 37 MORE STORIES", F(FDB, 13),
              NAVY, rect, "also header")
    col_ws = [176, 172]
    cols_x = [656, 840]
    f9 = F(FD, 9)
    row_h = 22
    for i, item in enumerate(ALSO):
        col = i // 19
        row = i % 19
        x = cols_x[col]
        y = 136 + row * row_h
        lines = wrap(d, item, f9, col_ws[col])
        assert len(lines) <= 2, \
            f"ALSO #{i+1} needs {len(lines)} lines: {item!r}"
        for j, ln in enumerate(lines):
            draw_text(d, (x, y + j * 11), ln, f9, INK, rect,
                      f"also #{i+1} L{j+1}")
    # every ALSO item carries a literal tag
    for i, item in enumerate(ALSO):
        assert "[C]" in item or "[R]" in item or "[CL]" in item, \
            f"ALSO #{i+1} has no literal tag: {item!r}"
    # 25 Nov items must be [CL] + literal "25 Nov"
    for i, item in enumerate(ALSO):
        if "25 Nov" in item:
            assert "[CL]" in item, f"ALSO #{i+1} 25 Nov without [CL]: {item!r}"


def draw_cards():
    for idx, (kick, cls, title, deck, stat) in enumerate(CARDS):
        row, col = divmod(idx, 5)
        x0 = CARD_X[col]
        y0 = CARD_ROWS_Y[row]
        panel = (x0, y0, x0 + CARD_W, y0 + CARD_H)
        reg_panel(f"card{idx+1}", panel)
        d.rectangle(panel, fill=CARD_BG, outline=CARD_LINE, width=1)
        num = f"{idx+1:02d} "
        draw_text(d, (x0 + 8, y0 + 7), num + kick, F(FDB, 10), BLUE,
                  panel, f"card{idx+1} kicker")
        kb = d.textbbox((x0 + 8, y0 + 7), num + kick, font=F(FDB, 10))
        draw_text(d, (kb[2] + 6, y0 + 7), cls, F(FDB, 10), RED, panel,
                  f"card{idx+1} tag")
        draw_wrapped(d, x0 + 8, y0 + 24, title, F(FDB, 12.5), INK,
                     CARD_W - 16, 15, panel, f"card{idx+1} title",
                     max_lines=2)
        dl = draw_wrapped(d, x0 + 8, y0 + 56, deck, F(FD, 10.5), INK,
                          CARD_W - 16, 13, panel, f"card{idx+1} deck",
                          max_lines=3)
        assert y0 + 56 + len(dl) * 13 <= y0 + 96, \
            f"card{idx+1} deck collides with stat"
        sw = d.textlength(stat, font=F(FDB, 10))
        assert sw <= CARD_W - 16, f"card{idx+1} stat too wide: {sw}"
        draw_text(d, (x0 + 8, y0 + 98), stat, F(FDB, 10), NAVY, panel,
                  f"card{idx+1} stat")

def draw_timeline():
    reg_panel("timeline", TL_STRIP)
    d.rectangle(TL_STRIP, fill=(238, 238, 238), outline=CARD_LINE, width=1)
    lab = "TIMELINE"
    draw_text(d, (24, 820), lab, F(FDB, 10), NAVY, TL_STRIP, "tl label")
    lb = d.textbbox((24, 820), lab, font=F(FDB, 10))
    x = lb[2] + 14
    f = F(FD, 9.5)
    first_x = x
    for i, t in enumerate(TIMELINE):
        bb = draw_text(d, (x, 820), t, f, INK, TL_STRIP, f"tl beat {i+1}")
        x = bb[2] + 22
        if i < len(TIMELINE) - 1:
            draw_text(d, (x - 14, 820), "•", f, RED, TL_STRIP,
                      f"tl sep {i+1}")
    assert first_x >= lb[2] + 8, "first timeline beat hits the header"
    assert x - 22 <= TL_STRIP[2] - 12, "timeline overflows the strip"


def draw_map():
    reg_panel("map", MAP)
    d.rectangle(MAP, fill=SEA, outline=CARD_LINE, width=1)
    # land on its OWN layer, exactly the draw-area size, then pasted:
    # polygons can never escape the panel (clip by construction).
    mw, mh = MAP_DRAW[2] - MAP_DRAW[0], MAP_DRAW[3] - MAP_DRAW[1]
    lay = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    a = ImageDraw.Draw(lay)

    def proj(lon, lat):
        # lon -168..192 -> x 4..mw-4 ; lat 80..-55 -> y 4..mh-4
        px = 4 + (lon + 168) / 360.0 * (mw - 8)
        py = 4 + (80 - lat) / 135.0 * (mh - 4)
        return px, py

    land_px = []
    for poly in LAND_POLYS:
        pts = [proj(lon, lat) for lon, lat in poly]
        land_px.append(pts)
        a.polygon(pts, fill=LAND + (255,))
    img.paste(lay, (MAP_DRAW[0], MAP_DRAW[1]), lay)
    # pins: full circle must sit inside the draw area with >=2px margin
    # AND its centre must be on land (point-in-polygon, pixel space).
    r = 7
    centres = []
    for num, name, lat, lon, dlon, dlat in PINS:
        px, py = proj(dlon, dlat)
        cx, cy = MAP_DRAW[0] + px, MAP_DRAW[1] + py
        centres.append((cx, cy))
        assert cx - r >= MAP_DRAW[0] + 2 and cy - r >= MAP_DRAW[1] + 2 \
            and cx + r <= MAP_DRAW[2] - 2 and cy + r <= MAP_DRAW[3] - 2, \
            f"pin {num} {name}: circle escapes draw area"
        lx, ly = proj(lon, lat)  # true location, layer coords
        on_land = any(point_in_poly(lx, ly, pts) for pts in land_px)
        assert on_land, f"pin {num} {name}: true centre not on land"
    # pins must not overlap each other (centre distance > 2r + 2)
    for i in range(len(centres)):
        for j in range(i + 1, len(centres)):
            dx = centres[i][0] - centres[j][0]
            dy = centres[i][1] - centres[j][1]
            assert (dx * dx + dy * dy) ** 0.5 > 2 * r + 2, \
                f"pins {i+1} and {j+1} overlap"
    # draw pins + numbers; number bbox must sit inside its circle
    fnum = F(FDB, 9)
    for (num, name, lat, lon, dlon, dlat), (cx, cy) in zip(PINS, centres):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                  outline=WHITE, width=1)
        s = str(num)
        bb = d.textbbox((cx, cy), s, font=fnum, anchor="mm")
        assert bb[0] >= cx - r and bb[1] >= cy - r and \
            bb[2] <= cx + r and bb[3] <= cy + r, \
            f"pin {num} number escapes its circle"
        d.text((cx, cy), s, font=fnum, fill=WHITE, anchor="mm")
        reg_text(bb, MAP_DRAW, f"pin {num} number")
    # legend strip: one line, 12 entries, measured to fit
    d.rectangle(MAP_LEGEND, fill=WHITE, outline=CARD_LINE, width=1)
    leg = "  ·  ".join(f"{n} {name}" for n, name, *_ in PINS)
    fl = F(FDB, 8.5)
    lw = d.textlength(leg, font=fl)
    assert lw <= MAP_LEGEND[2] - MAP_LEGEND[0] - 16, \
        f"map legend too wide: {lw}"
    draw_text(d, (20, 956), leg, fl, INK, MAP_LEGEND, "map legend")


def draw_footer():
    reg_panel("footer", FOOT)
    draw_text(d, (12, 986),
              "SOURCES: REUTERS · AP · BBC · CNN · NPR · UKMTO · ONS · FCC · KCNA",
              F(FD, 9), MUTED, FOOT, "footer sources")
    draw_text(d, (1012, 986), "50 STORIES · 10 REGIONS · CHECKED 26 NOV 2026",
              F(FDB, 9), MUTED, FOOT, "footer right", anchor="ra")
    draw_text(d, (12, 1000),
              "Numbers are as reported on 26 Nov 2026; claims are marked [CL].",
              F(FD, 9), MUTED, FOOT, "footer note")


def check_all():
    # (g) every text bbox fully inside its parent panel
    for bb, parent, label in TEXTS:
        assert_inside(bb, parent, label)
    # (f) panels pairwise disjoint
    for i in range(len(PANELS)):
        for j in range(i + 1, len(PANELS)):
            a, b = PANELS[i][1], PANELS[j][1]
            ox = max(0, min(a[2], b[2]) - max(a[0], b[0]))
            oy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
            assert ox * oy == 0, \
                f"panels overlap: {PANELS[i][0]} vs {PANELS[j][0]}"
    # (e) art shapes never intersect any text bbox
    for (sb, sname) in ART_SHAPES:
        for (bb, parent, label) in TEXTS:
            ox = max(0, min(sb[2], bb[2]) - max(sb[0], bb[0]))
            oy = max(0, min(sb[3], bb[3]) - max(sb[1], bb[1]))
            assert ox * oy == 0, \
                f"art {sname} overlaps text {label}: {sb} vs {bb}"
    # (b) map: no label text lives in the draw area except pin numbers
    # (registered with parent MAP_DRAW and inside their circles, checked
    # in draw_map); legend strip is below the draw area by construction.
    assert MAP_DRAW[3] <= MAP_LEGEND[1], "legend strip overlaps draw area"
    # content rules (checked on the data strings, not on code)
    joined = " ".join(ALSO)
    assert joined.count("Ras Tanura") <= 1, "Ras Tanura more than once"
    data_text = " ".join(
        h["title"] + " " + h["deck"] + " " + h["why"] + " " + h["stat"]
        for h in HEROES)
    data_text += " " + " ".join(" ".join(c) for c in CARDS)
    data_text += " " + joined + " " + " ".join(DATE_LINES)
    assert "Bang" + "chak" not in data_text, "banned word must not appear"
    assert "third senior " + "Hamas official" not in data_text.lower()
    for bad in ("186", "161", "720"):
        assert bad not in data_text, f"banned 22 Nov number {bad} in data"
    assert "Kryvyi Rih" in joined and "Kyiv's Rih" not in joined


def render():
    draw_masthead()
    draw_datecheck()
    draw_heroes()
    draw_also()
    draw_cards()
    draw_timeline()
    draw_map()
    draw_footer()
    check_all()
    img.save(OUT, optimize=True)
    n = os.path.getsize(OUT)
    assert img.size == (1024, 1024), img.size
    assert n <= 1024 * 1024, f"entry.png {n} bytes > 1 MiB"
    print(f"entry.png {img.size[0]}x{img.size[1]} {n} bytes -> {OUT}")


if __name__ == "__main__":
    render()
