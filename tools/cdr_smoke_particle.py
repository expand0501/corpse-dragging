"""Corpse Dragging: one plume and one flame per burning pile, growing with the number of bodies in it.
Writes cdr_smoke_1..5.pe and cdr_flame_1..5.pe to PE_DIR (the work folder until they ran in game: the engine reads every loose .pe) (text format, read by the modded exes, PSLibrary.cpp; they use
vanilla textures, nothing of them is shipped),
the shipped effects of one burning body in src\\gamedata\\particles\\cdr (cdr_smoke.pe = smoke stage 1, cdr_body_fire.pg, cdr_none.pe) and a preview: the same numbers run through a small copy of the engine's actions
(particle_actions_collection.cpp) and drawn on a screenshot. The preview is an approximation: no fog, no depth, no lighting.

Run:  python cdr_smoke_particle.py [backdrop.jpg x y px_per_m]
Keys of an action are numbered in the alphabetical order of their engine names (ParticleEffectActions.cpp, std::map).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GD = os.path.join(os.path.dirname(HERE), "src", "gamedata")
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(WS, "reports", "cdr-smoke")
PE_DIR = os.path.join(OUT, "particles")
SHIP_DIR = os.path.join(GD, "particles", "cdr")
TEX = os.path.join(WS, "external", "unpacked", "anomaly", "textures")

SMOKE_TEX = "amik\\explosions\\explosion_smoke01"
FLAME_TEX = "pfx\\pfx_ani-fire01"
FLAME_GRID = (11, 7)
WIND = (0.10, 0.04)      # m/s2 sideways: the plume leans as it rises
SMOKE_RGB = (0.50, 0.49, 0.48)  # lighter grey than before (was 0.30, 0.29, 0.28)
# bodies: shown for the count from here on. Smoke: puffs per s, radius of the source (m), size at birth and grown (m), rise
# (m/s), opacity, life (s). Flame: per s, radius of the source, size.
STAGES = [
    dict(bodies=1, rate=6,  r=0.25, s0=0.5, s1=2.0, up=1.1, a=0.35, age=6.0,  f_rate=5,  f_r=0.25, f_s=0.7),
    dict(bodies=2, rate=8,  r=0.45, s0=0.7, s1=2.9, up=1.4, a=0.45, age=7.0,  f_rate=8,  f_r=0.45, f_s=1.0),
    dict(bodies=3, rate=10, r=0.65, s0=0.9, s1=3.8, up=1.7, a=0.55, age=8.0,  f_rate=12, f_r=0.65, f_s=1.3),
    dict(bodies=4, rate=12, r=0.85, s0=1.2, s1=4.8, up=2.0, a=0.65, age=9.0,  f_rate=16, f_r=0.85, f_s=1.6),
    dict(bodies=6, rate=14, r=1.10, s0=1.5, s1=6.0, up=2.3, a=0.75, age=10.0, f_rate=20, f_r=1.10, f_s=2.0),
]
# Smoke grows less with the count than the flames: stage i takes SMOKE_MIX[i] of the way from stage 1 to stage 4's smoke
# (6+ bodies = the 4-5 look, the upper limit).
# Smoke now follows the pile's mass (sum of body masses, BODY_MASS; a stalker = 1), not the head count; stage = the mass
# thresholds in STAGES["bodies"] (1, 2, 3, 4, 6). Maximum smoke is reached at mass 4 and is the old 3-body smoke; the 1-body smoke is
# a bit stronger than before (SMOKE_1_BOOST).
SMOKE_TOP = 2            # index of the STAGES entry whose smoke is the maximum
SMOKE_MIX = [0.0, 0.35, 0.7, 1.0, 1.0]
SMOKE_KEYS = ("rate", "r", "s0", "s1", "up", "a", "age")
SMOKE_1_BOOST = dict(rate=1.25, r=1.15, s0=1.2, s1=1.3, up=1.1, a=0.95, age=1.1)
SMOKE_ALPHA = 0.8        # opacity of every stage (lighter smoke)
# Mass of one body for the smoke and light size (design numbers, fixed): by species, matching cdr_bodies.BODY_TYPES.
BODY_MASS = dict(stalker=1.0, dog=0.5, pseudodog=0.8, flesh=0.7, boar=1.2, snork=1.0, bloodsucker=1.4, burer=1.0,
                 controller=1.1, chimera=2.0, pseudogiant=3.5, kikimora=1.2)
# Firelight per stage: range (m) = LIGHT_BASE * LIGHT_RANGE[i] (baseline 3 m + 50%), brightness x campfire = LIGHT_BRIGHT[i].
# Design numbers for the pile light (MCM fire_light_range / fire_light_brightness are the 1-body values; MCM max range is 8 m).
LIGHT_BASE = 4.5
LIGHT_RANGE = [1.0, 1.25, 1.5, 1.8, 10 / 4.5]
LIGHT_BRIGHT = [1.0, 1.3, 1.6, 1.9, 2.3]
GROW = 0.28              # per s: how fast a puff reaches its grown size
FADE_FROM, FADE = 0.45, 0.5  # fades from this part of its life on, per s
FLAME_AGE, FLAME_FPS = 1.1, 24


def smoke_stage(i):
    a, b, m = STAGES[0], STAGES[SMOKE_TOP], SMOKE_MIX[i]
    d = dict(STAGES[i])
    for k in SMOKE_KEYS:
        a1 = a[k] * SMOKE_1_BOOST[k]
        d[k] = a1 + (b[k] - a1) * m
    d["a"] *= SMOKE_ALPHA
    return d


def vec(*v):
    return ", ".join("%g" % x for x in v)


def domain(sect, n, kind, *v):
    v = [x if isinstance(x, tuple) else (x, x, x) for x in v] + [(0, 0, 0)] * (3 - len(v))
    return ["[domain_%s_%04d]" % (sect, n), "type = %d" % kind] + ["v%d = %s" % (i, vec(*x)) for i, x in enumerate(v)] + [""]


def action(n, kind, name, keys):
    return ["[action_%04d]" % n, "action_type = %d" % kind, "version = 1", "action_name = %s" % name, "flags = 1"] + keys + [""]


POINT, LINE, SPHERE, DISC = 0, 1, 5, 9
SOURCE, KILL, GRAVITY, MOVE, COLOR, SIZE = 21, 10, 8, 12, 23, 24


def source(rate, age_sigma, alpha, color, place, spin, size, vel):
    # floats: Age Sigma, Color\Alpha, Parent Motion, Rate, Starting Age; bools: Allow Rotate, Single Size
    t = action(0, SOURCE, "Source", ["flt_0000 = %g" % age_sigma, "flt_0001 = %g" % alpha, "flt_0002 = 0", "flt_0003 = %g" % rate,
                                     "flt_0004 = 0", "bool_0000 = off", "bool_0001 = on"])
    for i, d in enumerate((color, place, spin, size, vel)):
        t += domain("action_0000", i, *d)
    return t


def smoke(s):
    t = ["; Corpse Dragging by Expand - smoke of a burning pile (tools\\cdr_smoke_particle.py)", "[_effect]", "version = 1",
         "max_particles = %d" % math.ceil(s["rate"] * s["age"] * 1.2), "flags = 1", "action_count = 6", "",
         "[sprite]", "shader = particles\\blend", "texture = %s" % SMOKE_TEX, ""]
    up = s["up"]
    t += source(s["rate"], 0.4, s["a"], (POINT, SMOKE_RGB), (DISC, (0, 0.3, 0), (0, 1, 0), (s["r"], 0, 0)),
                (LINE, (-math.pi, 0, 0), (math.pi, 0, 0)), (LINE, (s["s0"] * 0.8,) * 3, (s["s0"] * 1.2,) * 3),
                (LINE, (-0.12, up * 0.85, -0.12), (0.12, up * 1.15, 0.12)))
    t += action(1, KILL, "KillOld", ["flt_0000 = %g" % s["age"], "bool_0000 = off"])
    t += action(2, GRAVITY, "Gravity", ["vec_0000 = %s" % vec(WIND[0], 0, WIND[1]), "bool_0000 = off"])
    # vectors: Scale, Size
    t += action(3, SIZE, "TargetSize", ["vec_0000 = %s" % vec(GROW, GROW, GROW), "vec_0001 = %s" % vec(*(s["s1"],) * 3)])
    # floats: Alpha, Scale, TimeFrom, TimeTo
    t += action(4, COLOR, "TargetColor", ["flt_0000 = 0", "flt_0001 = %g" % FADE, "flt_0002 = %g" % FADE_FROM, "flt_0003 = 1",
                                          "vec_0000 = %s" % vec(*SMOKE_RGB)])
    t += action(5, MOVE, "Move", [])
    return t


def flame(s):
    gx, gy = FLAME_GRID
    sprite_framed_random = 1 | 1 << 10 | 1 << 11 | 1 << 12
    size = s["f_s"]
    t = ["; Corpse Dragging by Expand - flames of a burning pile (tools\\cdr_smoke_particle.py)", "[_effect]", "version = 1",
         "max_particles = %d" % math.ceil(s["f_rate"] * FLAME_AGE * 1.3), "flags = %d" % sprite_framed_random, "action_count = 4", "",
         "[sprite]", "shader = particles\\add", "texture = %s" % FLAME_TEX, "",
         "[frame]", "tex_size = %s" % vec(1 / gx, 1 / gy), "reserved = 0, 0", "dim_x = %d" % gx, "frame_count = %d" % (gx * gy),
         "speed = %d" % FLAME_FPS, ""]
    t += source(s["f_rate"], 0.1, 0.9, (POINT, 1), (DISC, (0, size * 0.35, 0), (0, 1, 0), (s["f_r"], 0, 0)),
                (POINT, 0), (LINE, (size * 0.7,) * 3, (size * 1.1,) * 3), (POINT, (0, 0.15, 0)))
    t += action(1, KILL, "KillOld", ["flt_0000 = %g" % FLAME_AGE, "bool_0000 = off"])
    t += action(2, COLOR, "TargetColor", ["flt_0000 = 0", "flt_0001 = 5", "flt_0002 = 0.6", "flt_0003 = 1", "vec_0000 = 1, 1, 1"])
    t += action(3, MOVE, "Move", [])
    return t


def none():
    """An effect that never emits: idle and blowout particles of the fire zone (mod_system_cdr_fire.ltx). Time limit set (flag 1<<14): the engine refuses auto-remove on a looped effect (fatal, run 20261219-091316)."""
    t = ["; Corpse Dragging by Expand - empty effect (tools\\cdr_smoke_particle.py)", "[_effect]", "version = 1", "max_particles = 1",
         "flags = 16385", "action_count = 2", "", "[sprite]", "shader = particles\\blend", "texture = %s" % SMOKE_TEX, "",
         "[timelimit]", "value = 0.1", ""]
    t += source(0, 0, 0, (POINT, 0), (POINT, 0), (POINT, 0), (POINT, 0.01), (POINT, 0))
    return t + action(1, KILL, "KillOld", ["flt_0000 = 0.1", "bool_0000 = off"])


def body_fire():
    """The vanilla flames of somebody who burns (damage_fx\\burn_creatures00) without its time limit of 5 s; the two effects are our own copies
    (cdr_body_fire_particle.py), so a particle mod does not change them."""
    t = ["; Corpse Dragging by Expand - flames on a burning body (tools\\cdr_smoke_particle.py)", "[_group]", "version = 3", "flags = 0",
         "effects_count = 2", "timelimit = 0", ""]
    for i, name in enumerate(("cdr_body_glow", "cdr_body_burn")):
        t += ["[effect_%04d]" % i, "effect_name = cdr\\%s" % name, "on_play_child =", "on_birth_child =", "on_death_child =",
              "time0 = 0", "time1 = 0", "flags = 5", ""]
    return t


def simulate(s, rng, seconds=14.0, dt=1 / 30):
    """Steady state of both effects: lists of (x, y, z, size, alpha, angle or frame), metres from the fire point."""
    puffs, fl = [], []
    for _ in range(int(seconds / dt)):
        for _ in range(rng.poisson(s["rate"] * dt)):
            a, r, k = rng.uniform(0, 2 * math.pi), s["r"] * math.sqrt(rng.uniform()), rng.uniform()
            puffs.append([r * math.cos(a), 0.3, r * math.sin(a), s["s0"] * rng.uniform(0.8, 1.2), s["a"], rng.uniform(-math.pi, math.pi),
                          -0.12 + 0.24 * k, s["up"] * (0.85 + 0.3 * k), -0.12 + 0.24 * k, rng.normal(0, 0.2)])
        for p in puffs:
            p[6] += WIND[0] * dt
            p[8] += WIND[1] * dt
            p[3] += (s["s1"] - p[3]) * GROW * dt
            if p[9] > FADE_FROM * s["age"]:
                p[4] -= p[4] * FADE * dt
            p[0] += p[6] * dt
            p[1] += p[7] * dt
            p[2] += p[8] * dt
            p[9] += dt
        puffs = [p for p in puffs if p[9] < s["age"]]
    for _ in range(rng.poisson(s["f_rate"] * FLAME_AGE)):
        a, r, age = rng.uniform(0, 2 * math.pi), s["f_r"] * math.sqrt(rng.uniform()), rng.uniform(0, FLAME_AGE)
        fade = math.exp(-5 * max(0, age - 0.6 * FLAME_AGE))
        fl.append([r * math.cos(a), s["f_s"] * 0.35 + 0.15 * age, r * math.sin(a), s["f_s"] * rng.uniform(0.7, 1.1), 0.9 * fade,
                   int(rng.integers(FLAME_GRID[0] * FLAME_GRID[1]))])
    return puffs, fl


def stamp(img, sprite, cx, cy, size, alpha, add):
    n = max(2, int(round(size)))
    sp = np.asarray(sprite.resize((n, n), Image.BILINEAR), np.float32) / 255
    x0, y0 = int(round(cx - n / 2)), int(round(cy - n / 2))
    h, w = img.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(w, x0 + n), min(h, y0 + n)
    if xa >= xb or ya >= yb:
        return
    sp = sp[ya - y0:yb - y0, xa - x0:xb - x0]
    part = img[ya:yb, xa:xb]
    if add:
        part += sp[..., :3] * sp[..., 3:] * alpha
    else:
        a = sp[..., 3:] * alpha
        part *= 1 - a
        part += sp[..., :3] * np.array(SMOKE_RGB) * 1.0 * a


def preview(backdrop, fx, fy, scale):
    back = np.asarray(Image.open(backdrop).convert("RGB"), np.float32) / 255
    puff = Image.open(os.path.join(TEX, SMOKE_TEX + ".dds")).convert("RGBA")
    sheet = Image.open(os.path.join(TEX, FLAME_TEX + ".dds")).convert("RGBA")
    gx, gy = FLAME_GRID
    cw, ch = sheet.width / gx, sheet.height / gy
    tiles = []
    font = ImageFont.truetype("arialbd.ttf", 26)
    for i, s in enumerate(STAGES):
        rng = np.random.default_rng(5)
        img = back.copy()
        puffs, fl = simulate(dict(smoke_stage(i), **{k: s[k] for k in s if k.startswith("f_") or k == "bodies"}), rng)
        yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
        rng_m = LIGHT_BASE * LIGHT_RANGE[i]
        glow = np.exp(-(((xx - fx) / (scale * rng_m * 0.6)) ** 2 + ((yy - fy) / (scale * rng_m * 0.25)) ** 2))
        img *= 1 + glow[..., None] * np.array([1.6, 0.8, 0.2]) * LIGHT_BRIGHT[i]
        for p in sorted(fl, key=lambda p: -p[2]):
            c, r = p[5] % gx, p[5] // gx
            t = sheet.crop((int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)))
            stamp(img, t, fx + p[0] * scale, fy - p[1] * scale + p[2] * scale * -0.3, p[3] * scale, p[4], True)
        for p in sorted(puffs, key=lambda p: -p[2]):
            stamp(img, puff.rotate(math.degrees(p[5])), fx + p[0] * scale, fy - p[1] * scale - p[2] * scale * 0.3, p[3] * scale, p[4], False)
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        n = s["bodies"]
        label = {1: "mass 1", 4: "mass 4-6", 6: "mass 6+"}.get(n, "mass %d" % n)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 190, 40), fill=(0, 0, 0))
        d.text((10, 5), label, font=font, fill=(255, 255, 255))
        tiles.append(im)
    w, h = tiles[0].size
    out = Image.new("RGB", (w * 2, h * 3))
    for i, t in enumerate(tiles):
        out.paste(t, (i % 2 * w, i // 2 * h))
    path = os.path.join(OUT, "plume-preview.png")
    out.save(path)
    print(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PE_DIR, exist_ok=True)
    for i, s in enumerate(STAGES):
        for name, lines in (("cdr_smoke", smoke(smoke_stage(i))), ("cdr_flame", flame(s))):
            with open(os.path.join(PE_DIR, "%s_%d.pe" % (name, i + 1)), "w", newline="", encoding="ascii") as f:
                f.write("\r\n".join(lines))
    for name, lines in (("cdr_smoke.pe", smoke(smoke_stage(0))), ("cdr_none.pe", none()), ("cdr_body_fire.pg", body_fire())):
        with open(os.path.join(SHIP_DIR, name), "w", newline="", encoding="ascii") as f:
            f.write("\r\n".join(lines))
    if len(sys.argv) == 5:
        preview(sys.argv[1], *map(float, sys.argv[2:]))


main()
