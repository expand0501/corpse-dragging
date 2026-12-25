"""Corpse Dragging: the earth of one shovelful in the air and where it lands (Expand 2026-12-24: the single flat clod of cdr_dirt.pe looked cheap).
Particle groups particles\\cdr\\cdr_earth.pg (clods, crumbs, dust; runs while the earth slides off the blade) and cdr_earth_land.pg (crumbs that jump
up, dust), their effects cdr_earth_*.pe, sprites textures\\cdr\\cdr_earth_clods.dds, cdr_earth_crumbs.dds (8 each, cut from our own earth texture)
and cdr_earth_dust.dds. Used by cdr_bury.script.

Run:  python cdr_earth_texture.py; python cdr_earth_particle.py [preview]     (preview: reports\\cdr-earth\\throw.gif)
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
GD = os.environ.get("CDR_GAMEDATA_OUT") or os.path.join(os.path.dirname(HERE), "src", "gamedata")
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")
OUT = os.path.join(WS, "reports", "cdr-earth")
GRID, CELL = 4, 128

# rate per s, age s, size m, alpha, spread m/s (random, every direction), start in a ball of m, gravity m/s2, share of the given speed, grow to m, sheet rows
FX = {
    "cdr_earth_clod": dict(rate=230, age=0.62, size=(0.022, 0.085), a=1.0, spread=0.28, ball=0.075, g=-9.8, follow=1, rows="clod", most=75),
    "cdr_earth_crumb": dict(rate=300, age=0.62, size=(0.06, 0.15), a=0.95, spread=0.42, ball=0.085, g=-9.8, follow=1, rows="crumb", most=95),
    "cdr_earth_dust": dict(rate=34, age=0.95, size=(0.12, 0.20), a=0.20, spread=0.12, ball=0.07, g=-0.7, follow=0.45, grow=0.46, rows=None, most=14),
    "cdr_earth_jump": dict(rate=170, age=0.34, size=(0.04, 0.10), a=0.9, spread=0.55, ball=0.14, g=-9.8, follow=1, rows="crumb", most=30, up=0.9),
    "cdr_earth_puff": dict(rate=60, age=1.1, size=(0.16, 0.26), a=0.17, spread=0.22, ball=0.16, g=-0.15, follow=0.3, grow=0.62, rows=None, most=14, up=0.15),
}
GROUPS = {"cdr_earth": ("cdr_earth_dust", "cdr_earth_crumb", "cdr_earth_clod"), "cdr_earth_land": ("cdr_earth_puff", "cdr_earth_jump")}
TINT = 0.72, 1.0                        # brightness of one piece
DUST_RGB = (0.30, 0.245, 0.19)


def vec(*v): return ", ".join("%g" % x for x in v)


def domain(n, kind, *v):
    v = [x if isinstance(x, tuple) else (x, x, x) for x in v] + [(0, 0, 0)] * (3 - len(v))
    return ["[domain_action_0000_%04d]" % n, "type = %d" % kind] + ["v%d = %s" % (i, vec(*x)) for i, x in enumerate(v)] + [""]


def action(n, kind, name, keys):
    return ["[action_%04d]" % n, "action_type = %d" % kind, "version = 1", "action_name = %s" % name, "flags = 1"] + keys + [""]


def effect(s):
    point, line, sphere = 0, 1, 5
    dust = s["rows"] is None
    acts = [action(0, 21, "Source", ["flt_0000 = 0.04", "flt_0001 = %g" % s["a"], "flt_0002 = %g" % s["follow"], "flt_0003 = %g" % s["rate"], "flt_0004 = 0",
                                     "bool_0000 = off", "bool_0001 = on"])
            + (domain(0, point, DUST_RGB) if dust else domain(0, line, TINT[0], TINT[1])) + domain(1, sphere, 0, (s["ball"], 0, 0))
            + domain(2, line, (-math.pi, 0, 0), (math.pi, 0, 0)) + domain(3, line, *s["size"]) + domain(4, sphere, (0, s.get("up", 0), 0), (s["spread"], 0, 0)),
            action(1, 10, "KillOld", ["flt_0000 = %g" % s["age"], "bool_0000 = off"]),
            action(2, 8, "Gravity", ["vec_0000 = 0, %g, 0" % s["g"], "bool_0000 = off"])]
    if dust:
        # Scale: share of the way to the target per s
        acts.append(action(3, 24, "TargetSize", ["vec_0000 = %s" % vec(*(2.2,) * 3), "vec_0001 = %s" % vec(*(s["grow"],) * 3)]))
        acts.append(action(4, 23, "TargetColor", ["flt_0000 = 0", "flt_0001 = 4", "flt_0002 = 0.15", "flt_0003 = 1", "vec_0000 = %s" % vec(*DUST_RGB)]))
    acts.append(action(len(acts), 12, "Move", []))
    t = ["; Corpse Dragging by Expand - thrown earth (tools\\cdr_earth_particle.py)", "[_effect]", "version = 1", "max_particles = %d" % s["most"],
         "flags = %d" % (1 if dust else 1 | 1 << 10 | 1 << 12), "action_count = %d" % len(acts), "",
         "[sprite]", "shader = particles\\blend", "texture = cdr\\%s" % ("cdr_earth_dust" if dust else "cdr_earth_%ss" % s["rows"]), ""]
    if not dust:
        t += ["[frame]", "tex_size = %s" % vec(1 / GRID, 1 / 2), "reserved = 0, 0", "dim_x = %d" % GRID, "frame_count = %d" % (GRID * 2), "speed = 0", ""]
    return "\r\n".join(t + sum(acts, []))


def group(names):
    t = ["; Corpse Dragging by Expand - thrown earth (tools\\cdr_earth_particle.py)", "[_group]", "version = 3", "flags = 0", "effects_count = %d" % len(names), "timelimit = 0"]
    for i, n in enumerate(names):
        t += ["", "[effect_%04d]" % i, "effect_name = cdr\\%s" % n, "on_play_child =", "on_birth_child =", "on_death_child =", "time0 = 0", "time1 = 0", "flags = 5"]
    return "\r\n".join(t) + "\r\n"


def blob(rng, n, r, squash):
    """Outline of one clod: mask with soft edge, and how high its surface is (0..1)."""
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    a, d = np.arctan2(y / squash, x), np.hypot(x, y / squash)
    edge = r * (1 + sum(rng.uniform(0.02, 0.17 / k ** 0.5) * np.sin(k * a + rng.uniform(0, 6.3)) for k in (2, 3, 4, 6, 9)))
    return np.clip((edge - d) * n / 5, 0, 1), np.sqrt(np.clip(1 - (d / edge) ** 2, 0, 1))


def sheets():
    rng = np.random.default_rng(8)
    earth = np.asarray(Image.open(os.path.join(OUT, "cdr_earth.png")).convert("RGB")) / 255.0
    def piece(n, r, squash):
        m, z = blob(rng, n, r, squash)
        y, x = rng.integers(0, len(earth) - n, 2)
        c = earth[y:y + n, x:x + n] * 1.5
        gy, gx = np.gradient(z * n * 0.35)
        light = (gx * 0.35 + gy * 0.75 + 0.75) / np.sqrt(gx ** 2 + gy ** 2 + 1)     # sky from above: y goes down
        return c * np.clip(0.45 + 0.75 * light, 0.3, 1.45)[..., None], m
    clods, crumbs = [np.zeros((2 * CELL, GRID * CELL, 4)) for _ in range(2)]
    for i in range(GRID * 2):
        oy, ox = i // GRID * CELL, i % GRID * CELL
        c, m = piece(CELL, rng.uniform(0.62, 0.72), rng.uniform(0.72, 1.0))
        clods[oy:oy + CELL, ox:ox + CELL] = np.dstack((c, m))
        cell = crumbs[oy:oy + CELL, ox:ox + CELL]; cell[..., :3] = earth.mean((0, 1))
        for _ in range(rng.integers(9, 18)):
            n = int(np.clip(rng.gamma(2.2, 4.5) + 6, 6, 34)); c, m = piece(n, 0.75, rng.uniform(0.6, 1.0))
            d, a = 0.40 * CELL * math.sqrt(rng.random()), rng.uniform(0, 6.3)
            y, x = int(CELL / 2 + d * math.sin(a) - n / 2), int(CELL / 2 + d * math.cos(a) - n / 2)
            y, x = np.clip((y, x), 1, CELL - n - 1); s = cell[y:y + n, x:x + n]
            s[..., :3] = s[..., :3] * (1 - m[..., None]) + c * m[..., None]; s[..., 3] = np.maximum(s[..., 3], m)
    y, x = np.mgrid[0:CELL, 0:CELL] / (CELL - 1) * 2 - 1
    n = sum(np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((CELL, CELL), Image.BICUBIC)) / 2 ** j for j, k in enumerate((5, 10, 20))) / 1.75
    dust = np.dstack([np.ones((CELL, CELL))] * 3 + [np.clip(1 - np.hypot(x, y), 0, 1) ** 1.3 * np.clip(0.25 + 1.3 * n, 0, 1)])
    return {"cdr_earth_clods": clods, "cdr_earth_crumbs": crumbs, "cdr_earth_dust": dust}


def preview(tex, pour=0.26, flight=0.42, px=330):
    """Side view of one throw with the numbers above; what the script gives: the blade's way and the speed to the grave."""
    rng = np.random.default_rng(2); W, H = 620, 460; dt = 1 / 30; ps, frames = [], []
    cell = {k: [Image.fromarray((np.clip(v[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] if v.shape[1] > CELL else v, 0, 1) * 255).astype(np.uint8), "RGBA")
                for r in range(v.shape[0] // CELL) for c in range(v.shape[1] // CELL)] for k, v in tex.items()}
    y = np.linspace(0, 1, H)[:, None, None]
    back = Image.fromarray(np.broadcast_to(((1 - y) * (150, 156, 150) + y * (118, 116, 92)), (H, W, 3)).astype(np.uint8)).convert("RGBA")
    ground = Image.fromarray(np.dstack([(np.ones((H, W, 3)) * (92, 92, 66)).astype(np.uint8), ((np.arange(H)[:, None] > H - 60) * 255 * np.ones((1, W))).astype(np.uint8)]), "RGBA")
    at = lambda x, z: (int(60 + x * px), int(H - 60 - z * px))
    def emit(name, p, v, n):
        s = FX[name]
        for _ in range(n):
            q, w = rng.normal(size=2), rng.normal(size=2); r = lambda u, m: u / np.linalg.norm(u) * m * math.sqrt(rng.random())
            ps.append(dict(s=s, t=0.0, p=np.array(p) + r(q, s["ball"]), v=np.array(v) * s["follow"] + r(w, s["spread"]) + (0, s.get("up", 0)), z=rng.uniform(*s["size"]), a=s["a"],
                           k=rng.uniform(*TINT), ang=rng.uniform(0, 360), i=int(rng.integers(8))))
    for step in range(48):
        t = (step - 6) * dt
        blade = np.array((0.15 + 0.30 * np.clip(t / 0.26, 0, 1), 0.68 + 0.14 * np.clip(t / 0.26, 0, 1))); aim = np.array((1.05, 0.35))
        if 0 <= t < pour:
            v = np.array(((aim[0] - blade[0]) / flight, (aim[1] - blade[1] + 4.9 * flight ** 2) / flight))
            for n in GROUPS["cdr_earth"]: emit(n, blade, v, rng.poisson(FX[n]["rate"] * dt))
        if flight <= t < flight + 0.15:
            for n in GROUPS["cdr_earth_land"]: emit(n, aim, (0, 0), rng.poisson(FX[n]["rate"] * dt))
        im = back.copy()
        for p in list(ps):
            s = p["s"]; p["t"] += dt
            if p["t"] > s["age"]: ps.remove(p); continue
            p["v"] = p["v"] + (0, s["g"] * dt); p["p"] = p["p"] + p["v"] * dt
            dust = s["rows"] is None
            if dust: p["z"] += (s["grow"] - p["z"]) * 2.2 * dt; p["a"] -= p["a"] * 4 * dt * (p["t"] > 0.15 * s["age"])
        for p in sorted(ps, key=lambda p: p["s"]["rows"] is not None):
            s = p["s"]; dust = s["rows"] is None; n = max(2, int(p["z"] * px))
            sp = cell["cdr_earth_dust" if dust else "cdr_earth_%ss" % s["rows"]][0 if dust else p["i"]].resize((n, n), Image.BILINEAR).rotate(p["ang"])
            a = np.asarray(sp).astype(float); a[..., :3] *= DUST_RGB if dust else p["k"]; a[..., 3] *= p["a"]
            x, y_ = at(*p["p"]); im.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"), (max(0, x - n // 2), max(0, y_ - n // 2)))
        im.alpha_composite(ground)
        frames.append(im.convert("RGB"))
    frames[0].save(os.path.join(OUT, "throw.gif"), save_all=True, append_images=frames[1:] + [frames[-1]] * 10, duration=66, loop=0)
    s = Image.new("RGB", (W * 4, H * 2)); [s.paste(frames[f], (i % 4 * W, i // 4 * H)) for i, f in enumerate((7, 10, 13, 16, 19, 22, 28, 36))]
    s.resize((W * 2, H)).save(os.path.join(OUT, "throw_sheet.png"))


def main():
    for d in (OUT, os.path.join(GD, "particles", "cdr"), os.path.join(GD, "textures", "cdr")): os.makedirs(d, exist_ok=True)
    for n, s in FX.items(): open(os.path.join(GD, "particles", "cdr", n + ".pe"), "w", newline="", encoding="ascii").write(effect(s))
    for n, names in GROUPS.items(): open(os.path.join(GD, "particles", "cdr", n + ".pg"), "w", newline="", encoding="ascii").write(group(names))
    tex = sheets()
    for n, img in tex.items():
        png = os.path.join(OUT, n + ".png")
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(png)
        subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC3_UNORM", "-m", "0", "-o", os.path.join(GD, "textures", "cdr"), png], check=True, stdout=subprocess.DEVNULL)
    if "preview" in sys.argv: preview(tex)


main()
