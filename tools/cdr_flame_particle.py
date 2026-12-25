"""Corpse Dragging: the flames of Particles Cinematic VFX as our own steady effect, fitted to a body.
Source (read 2026-12-22): damage_fx\\burn_creatures.pg = campfire_flame_hd_blow_00 (flames) + _blow_06 (glow), both cut off by a
4 s time limit, then campfire_flame_hd_smoke_03 (the black smoke, not taken). Here: the same textures, shader, flipbook and
fades, no time limit, no smoke.
Placement as the engine does it for anybody who burns (entity_alive.cpp StartFireParticles, ParticlesPlayer.cpp): one flame per
bone of the model's [particle_bones] list (stalkers: head, spine, forearms, thighs, calves), moved with the bone every frame;
script: obj:start_particles(name, bone). That call turns the effect: its local z is up.
The author of Particles Cinematic VFX allowed the use of the textures (Expand, 2026-12-22).

Run:  python cdr_flame_particle.py   -> src\\gamedata: particles\\cdr\\cdr_body_*.pe / .pg, textures\\cdr\\cdr_flame*.dds
      python cdr_flame_particle.py preview <backdrop picture> <pixels per metre>   -> reports\\cdr-flame\\preview.png and preview.gif
The preview runs the numbers through a copy of the engine's actions (particle_actions_collection.cpp); no depth, no game light.
"""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(WS, "reports", "cdr-flame")
MOD = "Particles Cinematic VFX 3.5 1.1.2 BOTZ YAWM"
FPS_ANIM, GRID, AGE = 32.0, 4, 1.5  # flipbook of blow_00, age limit of both effects

# rate per s, radius of the source (m), size at birth and grown (m), rise (m/s, from-to), drift (m/s), glow size (m) and rate
OLD = dict(rate=12, r=0.0, s0=1.5, s1=2.0, up=(-0.25, 0.25), drift=0.6, glow=1.5, glow1=4.0, glow_rate=5)
# lift (m): the source lies that far over the bone, which is inside the body: from there the body hid most of the flames (Expand's picture, 2026-12-25)
NEW = dict(rate=8, r=0.28, s0=0.45, s1=1.3, up=(0.15, 0.70), drift=0.14, glow=0.6, glow1=1.4, glow_rate=1.2, lift=0.15)
# the eight burn bones of the stalker on the backdrop reports\\cdr-flame\\tile.png, pixels: head, spine, forearms, thighs, calves
BONES = [(352, 392), (285, 378), (272, 344), (268, 432), (222, 360), (215, 390), (170, 357), (155, 398)]


GD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "gamedata")
SIZES = {"": 1.0, "_s": 0.8, "_l": 1.6}  # a man; rat and tushkano; boar, flesh, chimera, pseudogiant (cdr_burn.FLAME_SIZE)


def mod_dir():
    with open(os.path.join(WS, "workspace.paths.json"), encoding="utf-8-sig") as f:
        return os.path.join(json.load(f)["mo2"], "mods", MOD, "gamedata")


def effect(name, texture, set_flags, values):
    """The mod's text effect with our own values; the time limit goes, everything else stays."""
    out, sec = ["; Corpse Dragging by Expand - from Particles Cinematic VFX, %s (tools\\cdr_flame_particle.py)" % name], None
    values = {**values, ("_effect", "flags"): set_flags, ("sprite", "texture"): texture}
    used = set()
    with open(os.path.join(mod_dir(), "particles", "explosions", "effects", name + ".pe"), encoding="latin1") as f:
        for line in f:
            line = line.strip()
            if line.startswith("["):
                sec = line[1:-1]
                if sec != "timelimit":
                    out += ["", line]
            elif "=" in line and sec != "timelimit":
                key, val = (x.strip() for x in line.split("=", 1))
                if (sec, key) in values:
                    val = values[sec, key]
                    used.add((sec, key))
                out.append("%s = %s" % (key, val))
    assert used == set(values), "not in the source: %s" % (set(values) - used)
    return out


def write(name, lines):
    with open(os.path.join(GD, "particles", "cdr", name), "w", newline="", encoding="ascii") as f:
        f.write("\r\n".join(lines) + "\r\n")


def three(*v):
    return ", ".join("%.6f" % x for x in v)


def build():
    """Local z is up (start_particles). Domains of the source action: 1 place, 3 size at birth, 4 speed."""
    for sfx, k in SIZES.items():
        s = NEW
        room = lambda rate: int(rate * AGE * 1.6) + 3
        dom = lambda i, kind, v0, v1, v2: {("domain_action_0001_%04d" % i, "type"): kind, ("domain_action_0001_%04d" % i, "v0"): v0,
                                          ("domain_action_0001_%04d" % i, "v1"): v1, ("domain_action_0001_%04d" % i, "v2"): v2}
        zero = three(0, 0, 0)
        both = dom(1, 5, three(0, 0, s["lift"] * k), three(s["r"] * k, 0, 0), zero)  # sphere
        up = dom(4, 6, three(0, 0, s["up"][0] * k), three(0, 0, s["up"][1] * k), three(s["drift"] * k, 0, 0))  # cylinder
        flame = {**both, **up}
        flame.update(dom(3, 0, zero, three(s["s0"] * k, s["s0"] * k, 0), zero))
        flame["sprite", "shader"] = "cdr_flame"  # shaders\\r3\\cdr_flame.ps: not faded away in front of the body; the glow keeps the soft one
        flame.update({("action_0004", "vec_0001"): three(s["s1"] * k, s["s1"] * k, 0.001), ("_effect", "max_particles"): room(s["rate"]),
                      ("action_0001", "flt_0003"): "%.6f" % s["rate"], ("frame", "frame_count"): GRID * GRID})
        # vec_0000 = scale, vec_0001 = size of targetsize
        glow = {**both, **dom(3, 0, zero, three(s["glow"] * k, s["glow"] * k, 0), zero)}
        glow.update({("action_0004", "vec_0001"): three(s["glow1"] * k, s["glow1"] * k, 0.001), ("_effect", "max_particles"): room(s["glow_rate"]),
                     ("action_0001", "flt_0003"): "%.6f" % s["glow_rate"]})
        write("cdr_body_burn%s.pe" % sfx, effect("campfire_flame_hd_blow_00", "cdr\\cdr_flame", 1 | 1 << 10 | 1 << 11, flame))
        write("cdr_body_glow%s.pe" % sfx, effect("campfire_flame_hd_blow_06", "cdr\\cdr_flame_glow", 1, glow))
        group = ["; Corpse Dragging by Expand - one flame on a bone of a burning body (tools\\cdr_flame_particle.py)", "[_group]", "version = 3",
                 "flags = 0", "effects_count = 2", "timelimit = 0"]
        for i, name in enumerate(("glow", "burn")):
            group += ["", "[effect_%04d]" % i, "effect_name = cdr\\cdr_body_%s%s" % (name, sfx), "on_play_child =", "on_birth_child =",
                      "on_death_child =", "time0 = 0", "time1 = 0", "flags = 5"]
        write("cdr_body_fire%s.pg" % sfx, group)
    for src, dst in (("crysis_3\\fireball_anim_b.dds", "cdr_flame.dds"), ("unrealengine\\PuffColorSplash.dds", "cdr_flame_glow.dds")):
        shutil.copyfile(os.path.join(mod_dir(), "textures", *src.split("\\")), os.path.join(GD, "textures", "cdr", dst))


def simulate(s, seconds, stop=None, seed=3, dt=1 / 30):
    """Yields the living particles per step: (kind, x, y, size, alpha, colour, frame, angle)."""
    rng = np.random.default_rng(seed)
    ps = []
    for step in range(int(seconds / dt)):
        t = step * dt
        if stop is None or t < stop:
            for kind, rate in (("f", s["rate"]), ("g", s["glow_rate"])):
                for _ in range(rng.poisson(rate * dt)):
                    a, r = rng.uniform(0, 2 * math.pi), s["r"] * rng.uniform()
                    ps.append(dict(k=kind, x=r * math.cos(a), y=s.get("lift", 0.0), vx=rng.uniform(-s["drift"], s["drift"]), vy=rng.uniform(*s["up"]),
                                   s=s["s0"] if kind == "f" else s["glow"], a=1.0 if kind == "f" else 0.001,
                                   c=np.ones(3) if kind == "f" else np.array([0.714, 0.455, 0.204]), t=0.0, ang=rng.uniform(0, 360)))
        for p in ps:
            p["t"] += dt
            if p["t"] > 0.1 * AGE:
                p["a"] += ((0.0 if p["k"] == "f" else 1.0) - p["a"]) * 2 * dt
                if p["k"] == "g":
                    p["c"] = p["c"] * (1 - 2 * dt)
            p["s"] += ((s["s1"] if p["k"] == "f" else s["glow1"]) - p["s"]) * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
        ps = [p for p in ps if p["t"] < AGE]
        yield t, ps


def add(img, sprite, cx, cy, size, alpha, colour):
    n = max(2, int(round(size)))
    sp = np.asarray(sprite.resize((n, n), Image.BILINEAR), np.float32) / 255
    x0, y0 = int(round(cx - n / 2)), int(round(cy - n / 2))
    h, w = img.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(w, x0 + n), min(h, y0 + n)
    if xa < xb and ya < yb:
        sp = sp[ya - y0:yb - y0, xa - x0:xb - x0]
        img[ya:yb, xa:xb] += sp[..., :3] * sp[..., 3:] * alpha * colour


def frame(back, flames, cells, glow, ppm):
    img = back.copy()
    for (bx, by), ps in flames:
        for p in sorted(ps, key=lambda q: q["k"] == "f"):
            tex = glow if p["k"] == "g" else cells[int(p["t"] * FPS_ANIM) % len(cells)].rotate(p["ang"])
            add(img, tex, bx + p["x"] * ppm, by - p["y"] * ppm, p["s"] * ppm, p["a"], p["c"])
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def preview(backdrop, ppm):
    os.makedirs(OUT, exist_ok=True)
    tex = os.path.join(mod_dir(), "textures")
    sheet = Image.open(os.path.join(tex, "crysis_3", "fireball_anim_b.dds")).convert("RGBA")
    glow = Image.open(os.path.join(tex, "unrealengine", "PuffColorSplash.dds")).convert("RGBA").resize((128, 128))
    c = sheet.width // GRID
    cells = [sheet.crop((i % GRID * c, i // GRID * c, i % GRID * c + c, i // GRID * c + c)) for i in range(GRID * GRID)]
    back = np.asarray(Image.open(backdrop).convert("RGB"), np.float32) / 255
    font = ImageFont.truetype("arialbd.ttf", 22)
    times = (1, 3, 6, 12)
    rows, anim = [], []
    for title, s, stop in (("Cinematic VFX", OLD, 4.0), ("New, steady", NEW, None)):
        sims = [[(t, [dict(p) for p in ps]) for t, ps in simulate(s, 13, stop, 3 + i)] for i in range(len(BONES))]
        row = []
        for t in times:
            im = frame(back, [(b, sim[int(t * 30)][1]) for b, sim in zip(BONES, sims)], cells, glow, ppm)
            ImageDraw.Draw(im).text((8, 6), "%s, %d s" % (title, t), font=font, fill="white", stroke_width=2, stroke_fill="black")
            row.append(im)
        rows.append(row)
        if stop is None:
            anim = [frame(back, [(b, sim[i][1]) for b, sim in zip(BONES, sims)], cells, glow, ppm) for i in range(60, 240, 2)]
    w, h = rows[0][0].size
    out = Image.new("RGB", (w * len(times), h * 2))
    for y, row in enumerate(rows):
        for x, im in enumerate(row):
            out.paste(im, (x * w, y * h))
    out.save(os.path.join(OUT, "preview.png"))
    anim[0].save(os.path.join(OUT, "preview.gif"), save_all=True, append_images=anim[1:], duration=66, loop=0)
    print(OUT)


if len(sys.argv) == 4 and sys.argv[1] == "preview":
    preview(sys.argv[2], float(sys.argv[3]))
elif len(sys.argv) == 1:
    build()
else:
    print(__doc__)
