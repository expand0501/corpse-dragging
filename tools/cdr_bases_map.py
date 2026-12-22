"""Corpse Dragging: draws the faction bases of misc\\cdr_bases.ltx on the game's global map (for Expand's review of the list).

Needs unpacked game files: python cdr_bases_map.py <all.spawn> <folder with levels\\<level>\\level.ltx> <out.png>
(F:\\Anomaly\\tools\\converter.exe -unpack -xdb <db0> -dir <folder> [-flt level.ltx]; spawns.db0 and the level_*.db0 archives).
A base = one group below; its zones (smart terrains) must be exactly those of the ltx.
"""
import os, re, struct, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MAP = os.path.join(ROOT, "mods", "pda-expanded", "src", "70 HD Map", "gamedata", "textures", "ui", "ui_global_map.dds")
RECTS = os.path.join(ROOT, "reference", "anomaly-1.5.3", "configs", "game_maps_single.ltx")
LTX = os.path.join(ROOT, "mods", "corpse-dragging", "src", "gamedata", "configs", "misc", "cdr_bases.ltx")
SIZE = (1024, 2634)                    # global_map bound_rect
SCALE = 2.4
PARTS = ((-40, 1220), (1210, 2450))    # north, south: rows of the global map, side by side
BASES = [  # level, name, faction, zones
    ("k00_marsh", "Hidden Base", "Clear Sky", "mar_smart_terrain_base"),
    ("l01_escape", "Rookie Village", "Loners", "esc_smart_terrain_2_12"),
    ("l01_escape", "Southern Checkpoint", "Military", "esc_smart_terrain_3_16"),
    ("l03_agroprom", "Research Institute", "Military", "agr_smart_terrain_1_6 agr_smart_terrain_1_6_near_1 agr_smart_terrain_1_6_near_2"),
    ("l03_agroprom", "Factory Complex", "Loners, Ecologists", "agr_smart_terrain_4_4 agr_smart_terrain_4_4_near_1 agr_smart_terrain_4_4_near_2 agr_smart_terrain_4_4_near_3"),
    ("l04_darkvalley", "Factory", "Bandits", "val_smart_terrain_7_3 val_smart_terrain_7_4 val_smart_terrain_7_5"),
    ("l05_bar", "Duty base, 100 Rads bar", "Duty, Loners", "bar_dolg_bunker bar_dolg_general bar_visitors"),
    ("l08_yantar", "Sakharov's bunker", "Ecologists", "yan_smart_terrain_6_4"),
    ("l07_military", "Military Base", "Freedom", "mil_smart_terrain_7_7 mil_smart_terrain_7_8 mil_smart_terrain_7_10 mil_smart_terrain_7_12"),
    ("l09_deadcity", "Sports Center", "Mercenaries", "cit_killers"),
    ("k02_trucks_cemetery", "Eastern Checkpoint", "Bandits", "trc_sim_20"),
    ("zaton", "Skadovsk", "Loners", "zat_stalker_base_smart"),
    ("zaton", "Processing Station", "Mercenaries", "zat_b40_smart_terrain"),
    ("jupiter", "Yanov Station", "Loners, Freedom", "jup_a6"),
    ("jupiter", "Container Warehouse", "Bandits", "jup_a12"),
    ("jupiter", "Hermann's bunker", "Ecologists", "jup_b41"),
    ("pripyat", "Laundromat", "Loners", "pri_a16"),
    ("pripyat", "Service Center", "Monolith", "kbo_terrain"),
    ("l10_radar", "Brain Scorcher", "Monolith", "rad_antenna_monolith rad_antenna_patrol"),
    ("l11_pripyat", "Cultural Center, theater", "Monolith", "pri_monolith mlr_terrain"),
    ("l12_stancia", "Power Station", "Monolith", "aes_smart_terrain_monolit_blockpost4"),
    ("l12_stancia_2", "North CNPP, west side", "Monolith", "aes2_monolith_camp1 aes2_monolith_camp2"),
    ("l13_generators", "War Lab surface", "Monolith", "gen_smart_terrain_lab_entrance"),
]
spawn, levels, out = sys.argv[1:4]
listed = set(re.findall(r"^(\w+) =", open(LTX).read(), re.M))
assert listed == {z for b in BASES for z in b[3].split()}, "the groups differ from the ltx"
data = open(spawn, "rb").read()
text = open(RECTS, encoding="cp1251").read()


def position(name):
    key = b"smart_terrain\0" + name.encode() + b"\0"
    hits = [m.start() for m in re.finditer(re.escape(key), data)]
    assert hits, name + " not in the spawn file"
    return struct.unpack_from("<3f", data, hits[0] + len(key) + 2)      # after game id and respawn byte


def rect(t, key):
    return [float(x) for x in re.search(r"^\s*%s\s*=\s*(.+)" % key, t, re.M)[1].split(";")[0].split(",")]


def to_global(level, p):
    g = rect(text[text.index("[%s]" % level):], "global_rect")
    b = rect(open(os.path.join(levels, "levels", level, "level.ltx"), encoding="cp1251").read(), "bound_rect")
    u, v = (p[0] - b[0]) / (b[2] - b[0]), (b[3] - p[2]) / (b[3] - b[1])
    assert -0.01 < u < 1.01 and -0.01 < v < 1.01, (level, p, b)
    return g[0] + u * (g[2] - g[0]), g[1] + v * (g[3] - g[1])


Image.MAX_IMAGE_PIXELS = None
full = Image.open(MAP).convert("RGB").resize((round(SIZE[0] * SCALE), round(SIZE[1] * SCALE)), Image.LANCZOS)
font = lambda n, bold=True: ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", n)
W, H = full.width, round(max(b - a for a, b in PARTS) * SCALE)
HEAD, GAP = 90, 24
img = Image.new("RGB", (W * 2 + GAP, H + HEAD), (18, 20, 22))
d = ImageDraw.Draw(img)
d.text((24, 22), "Corpse Dragging: %d permanent faction bases" % len(BASES), font=font(44), fill="white")
d.text((W + GAP + 24, 30), "Small dots = zones of one base", font=font(32, False), fill="white")
for i, (a, b) in enumerate(PARTS):
    img.paste(full.crop((0, round(a * SCALE), W, round(a * SCALE) + H)), (i * (W + GAP), HEAD))
boxes, pins = [], []
for n, (level, name, faction, zones) in enumerate(BASES, 1):
    pts = [to_global(level, position(z)) for z in zones.split()]
    print(n, name, [tuple(round(c, 1) for c in p) for p in pts])
    part = next(i for i, (a, b) in enumerate(PARTS) if a <= pts[0][1] < b)
    px = [(x * SCALE + part * (W + GAP), (y - PARTS[part][0]) * SCALE + HEAD) for x, y in pts]
    pins.append((n, "%d  %s" % (n, name), faction, px, (sum(p[0] for p in px) / len(px), sum(p[1] for p in px) / len(px)), part))
R = 21
hit = lambda p, q: p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]
taken = [(c[0] - R, c[1] - R, c[0] + R, c[1] + R) for _, _, _, _, c, _ in pins]
for n, name, faction, px, c, part in pins:
    col = (255, 225, 60)
    w = max(d.textlength(name, font=font(27)), d.textlength(faction, font=font(22, False))) + 20
    h = 64
    lo, hi = part * (W + GAP), part * (W + GAP) + W
    spots = []
    for r in (34, 60, 95, 140, 190):
        for dx, dy in ((1, 0), (-1, 0), (.8, -.8), (.8, .8), (-.8, -.8), (-.8, .8), (0, -1), (0, 1)):
            x = c[0] + dx * r - (w if dx < 0 else w / 2 if dx == 0 else 0); y = c[1] + dy * (r + h / 2) - h / 2
            spots.append((x, y, x + w, y + h))
    box = next(s for s in spots if s[0] >= lo + 4 and s[2] <= hi - 4 and s[1] >= HEAD + 4 and s[3] <= HEAD + H - 4 and not any(hit(s, t) for t in taken))
    taken.append(box)
    near = (min(max(c[0], box[0]), box[2]), min(max(c[1], box[1]), box[3]))
    d.line((c, near), fill=col, width=4)
    for p in px if len(px) > 1 else ():
        d.line((c, p), fill=col, width=2)
        d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=col, outline="black")
    d.ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill=col, outline="black", width=3)
    d.text(c, str(n), font=font(25), fill="black", anchor="mm")
    d.rounded_rectangle(box, 8, fill=(12, 14, 16), outline=col, width=2)
    d.text((box[0] + 10, box[1] + 4), name, font=font(27), fill=col)
    d.text((box[0] + 10, box[1] + 35), faction, font=font(22, False), fill="white")
img.save(out)
print(img.size)
