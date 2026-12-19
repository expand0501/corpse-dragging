"""Corpse Dragging: textures of the ash pile left by a burned body (textures\\cdr\\cdr_ash*.dds, .thm).

Top-down picture laid on the mesh by a planar UV (cdr_build_ash.py): dark grey crumbly ash with light flakes, charcoal pieces along
the long axis, broken burnt bones, scorched ground around it that breaks up into crumbs (alpha, cut out by the shader at 200/255).
The relief is in the bump (normals, height); gloss is near zero. Charcoal pieces and bones are listed in pieces.json: the mesh
raises them at the same places. All procedural (numpy), no source pictures.

Run:  python cdr_ash_texture.py            -> reports\\cdr-ash\\ cdr_ash.png, cdr_ash_h.png, normal map, pieces.json (for the Blender build)
      python cdr_ash_texture.py dds        -> also src\\gamedata\\textures\\cdr\\ cdr_ash.dds, cdr_ash_bump.dds, cdr_ash_bump#.dds, cdr_ash.thm
Every look value is a constant below; SEED changes the pattern. Colours are texture values (0..1): the first version had ash at 0.58
and no bump, which the game showed as a flat white blob (Expand 2026-12-19); the game shows it much lighter
than Blender: ash at 0.37 was still whitish in the sun (run 20261219-020626), at 0.20 it vanished on
the ground (run 20261219-021225).
"""
import json
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
WS = os.path.dirname(os.path.dirname(MOD))
OUT_DIR = os.path.join(WS, "reports", "cdr-ash")
DDS_DIR = os.path.join(MOD, "src", "gamedata", "textures", "cdr")
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")

W, H = 1024, 512
LEN, WID = 1.5, 0.95                       # m, size of the mesh (cdr_build_ash.py reads them from pieces.json)
SEED = 11
ASH_DARK = np.array([0.160, 0.156, 0.149])   # damp ash in the dips
ASH_MID = np.array([0.270, 0.263, 0.252])
ASH_LIGHT = np.array([0.365, 0.356, 0.341])  # dry ash on the crumbs
FLAKE = np.array([0.44, 0.43, 0.41])      # few light flakes
CHAR = np.array([0.040, 0.038, 0.036])     # charcoal
BONE = np.array([0.36, 0.325, 0.265])       # burnt bone
SCORCH = np.array([0.050, 0.044, 0.037])   # scorched ground
PILE = (0.54, 0.29)                        # m, half axes of the ash
BURNT = (0.62, 0.36)                       # m, half axes of the scorched ground
CHARS, BONES = 130, 0                       # pieces; bones are own meshes with the texture cdr_ash_parts (cdr_ash_parts.py)
MOUND = 0.055                              # m, height of the ash in the middle
BUMP = 1.1                                 # strength of the normals
GLOSS = 0.06


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(rng, cell):
    """Smooth noise 0..1 with features of `cell` metres."""
    gw, gh = max(2, int(LEN / cell)) + 1, max(2, int(WID / cell)) + 1
    img = Image.fromarray((rng.random((gh, gw)) * 65535).astype(np.int32), "I").convert("F")
    return np.clip(np.asarray(img.resize((W, H), Image.BICUBIC)) / 65535.0, 0, 1)


def fbm(rng, cell, octaves, gain=0.55):
    acc, amp, total = 0, 1.0, 0
    for o in range(octaves):
        acc = acc + amp * noise(rng, cell / 2 ** o)
        total += amp
        amp *= gain
    acc = acc / total
    return (acc - acc.min()) / (acc.max() - acc.min())


def cells(rng, size, warp):
    """Crumbs: distance to the nearest and second nearest of jittered points (in cells), and a random value per crumb."""
    u = (X + warp * (fbm(rng, 0.02, 3) - 0.5) * 2) / size       # warped: crumbs, not tiles
    v = (Y + warp * (fbm(rng, 0.02, 3) - 0.5) * 2) / size
    iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
    n = 512
    jx, jy, val = rng.random((n, n)), rng.random((n, n)), rng.random((n, n))
    d1 = np.full(X.shape, 9.0); d2 = d1.copy(); who = np.zeros(X.shape)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            a, b = (iu + di) % n, (iv + dj) % n
            d = np.hypot(iu + di + jx[b, a] - u, iv + dj + jy[b, a] - v)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            who = np.where(near, val[b, a], who)
            d1 = np.where(near, d, d1)
    return d1, d2, who


X, Y = np.meshgrid((np.arange(W) + 0.5) / W * LEN - LEN / 2, (np.arange(H) + 0.5) / H * WID - WID / 2)


def make_pieces(rng):
    """Charcoal: many small, few large, densest along the axis. Bones: shafts, short ends, a few ribs (bent)."""
    out = []
    for i in range(CHARS):
        big = i < 18
        x, y = rng.normal(0, 0.24), rng.normal(0, 0.065 if big else 0.12)
        if (x / PILE[0]) ** 2 + (y / PILE[1]) ** 2 > 0.8: x, y = x * 0.55, y * 0.55
        ln = rng.uniform(0.028, 0.052) if big else rng.uniform(0.007, 0.022)
        out.append(dict(kind="char", x=x, y=y, a=rng.uniform(0, np.pi), l=ln, w=ln * rng.uniform(0.4, 0.75), h=ln * rng.uniform(0.35, 0.6), bend=0))
    for i in range(BONES):
        x, y = rng.uniform(-0.42, 0.42), rng.uniform(-0.16, 0.16)
        rib = i % 3 == 0
        ln = rng.uniform(0.05, 0.085) if i < 6 else rng.uniform(0.02, 0.04)
        out.append(dict(kind="bone", x=x, y=y, a=rng.uniform(0, np.pi), l=ln, w=0.0065 if rib else rng.uniform(0.008, 0.012), h=0.013,
                        bend=rng.uniform(3, 5) * rng.choice((-1, 1)) if rib else 0))
    return [{k: (v if isinstance(v, str) else float(v)) for k, v in p.items()} for p in out]


def build():
    rng = np.random.default_rng(SEED)
    large, mid, small = fbm(rng, 0.30, 5), fbm(rng, 0.09, 5), fbm(rng, 0.03, 4)
    grain = rng.random((H, W))
    c1, c2, cv = cells(rng, 0.016, 0.010)
    f1, f2, fv = cells(rng, 0.0065, 0.004)
    crumb = (1 - ss(0.15, 0.75, c1)) * ss(0.35, 0.6, cv)             # about half of the cells hold a crumb
    fine = (1 - ss(0.1, 0.7, f1)) * ss(0.3, 0.6, fv)

    edge = (large - 0.5) * 0.75 + (mid - 0.5) * 0.45 + (small - 0.5) * 0.25
    r_ash = np.hypot(X / PILE[0], Y / PILE[1]) + edge
    r_all = np.hypot(X / BURNT[0], Y / BURNT[1]) + edge * 0.55
    ash = 1 - ss(0.72, 1.02, r_ash + (cv - 0.5) * 0.25)

    # height in metres: a low heap with hollows, crumbs on it
    heap = np.clip(1 - np.hypot(X / PILE[0], Y / PILE[1]) ** 2, 0, 1) ** 0.8 * MOUND
    h_low = heap * (0.45 + 0.9 * mid * (0.5 + large))
    height = h_low + ash * (crumb * 0.006 + fine * 0.0022) + 0.004 * small + (1 - ash) * crumb * 0.003

    tone = np.clip(0.50 * mid + 0.28 * small + 0.22 * large + 0.20 * (crumb - 0.4) + 0.14 * (fine - 0.4), 0, 1)
    t1, t2 = ss(0.22, 0.44, tone)[..., None], ss(0.46, 0.72, tone)[..., None]
    col_ash = ASH_DARK + (ASH_MID - ASH_DARK) * t1 + (ASH_LIGHT - ASH_MID) * t2
    warm = (noise(rng, 0.12)[..., None] - 0.5) * np.array([0.05, 0.015, -0.03])     # brownish and bluish patches
    col_ash = col_ash * (1 + warm * 2.0)
    flakes = ((fv > 0.93) & (f1 < 0.42))[..., None] * ss(0.45, 0.65, mid)[..., None]
    col_ash = col_ash * (1 - flakes) + FLAKE * flakes
    soot = ss(0.56, 0.80, fbm(rng, 0.07, 4))[..., None] * 0.55                       # unburnt black patches
    col_ash = col_ash * (1 - soot) + CHAR * 1.6 * soot
    col_ground = SCORCH * (0.6 + 0.8 * small + 0.35 * crumb)[..., None]
    dust = (ss(0.55, 0.85, mid) * 0.55 * (1 - ss(0.95, 1.45, r_ash)))[..., None]
    col_ground = col_ground * (1 - dust) + ASH_MID * dust
    col = col_ash * ash[..., None] + col_ground * (1 - ash[..., None])
    gap = ss(0.0, 0.16, c2 - c1) * 0.16 + 0.84                        # dark cracks between the crumbs
    col = col * (gap * (0.80 + 0.30 * grain + 0.22 * (small - 0.5)))[..., None]

    pieces = make_pieces(rng)
    for p in sorted(pieces, key=lambda q: q["h"]):
        dx, dy = X - p["x"], Y - p["y"]
        u = dx * np.cos(p["a"]) + dy * np.sin(p["a"])
        v = -dx * np.sin(p["a"]) + dy * np.cos(p["a"]) - p["bend"] * u * u
        if p["kind"] == "char":
            wob = (small - 0.5) * 0.6
            r = np.maximum(np.abs(u) / p["l"] + 0.35 * np.abs(v) / p["w"], np.abs(v) / p["w"] + 0.25 * np.abs(u) / p["l"]) + wob   # angular
            m = 1 - ss(0.88, 1.0, r)
            crack = np.abs(((u / 0.011 + (mid - 0.5) * 3) % 1) - 0.5) * 2                # cracks across the piece
            fibre = noise(rng, 0.004)
            c = CHAR * (0.6 + 0.9 * fibre)[..., None] * (0.35 + 0.65 * ss(0.05, 0.3, crack))[..., None]
            rim = (ss(0.55, 0.9, r) * 0.5 + ss(0.5, 0.75, small) * 0.45)[..., None]          # ash on its edges
            c = c * (1 - rim) + ASH_MID * rim
            top = p["h"] * 0.5 * (1 - ss(0.5, 1.0, r)) + 0.0025 * ss(0.05, 0.3, crack)
        else:
            end = p["w"] * (1 + 0.45 * ss(0.6, 0.95, np.abs(u) / p["l"]) * (p["bend"] == 0))    # thicker joint ends
            r = np.maximum(np.abs(u) / p["l"] + (small - 0.5) * 0.35, np.abs(v) / end)
            m = 1 - ss(0.85, 1.0, r)
            burnt = ss(0.35, 0.65, mid * 0.6 + small * 0.4 + 0.25 * np.abs(u) / p["l"])[..., None]
            c = BONE * (0.7 + 0.4 * noise(rng, 0.005))[..., None]
            c = c * (1 - burnt * 0.6) + CHAR * 2 * burnt * 0.6
            c = c * (1 - 0.45 * (np.abs(v) / end)[..., None] ** 2)
            top = p["h"] * np.sqrt(np.clip(1 - (v / end) ** 2, 0, 1))
        shade = 1 - 0.45 * (1 - ss(0.95, 1.45, r)) * (1 - m)                           # contact shadow in the ash
        col = col * shade[..., None]
        col = col * (1 - m[..., None]) + c * m[..., None]
        height = height + top * m

    # the rim breaks up into crumbs: no outline on the ground. The shader cuts at 200/255 = 0.78
    keep = 1.04 - r_all + (crumb - 0.35) * 0.22 + (fine - 0.35) * 0.12
    alpha = np.clip(0.78 + keep * 3.0, 0, 1)
    side = np.minimum(1 - np.abs(X) / (LEN / 2), 1 - np.abs(Y) / (WID / 2))
    alpha = np.where(side < 0.02, 0, alpha)
    return np.clip(col, 0, 1), alpha, height, h_low, pieces


def normals(height):
    """Texture space: +x right, +y down (the direction v grows), z out of the surface."""
    gy, gx = np.gradient(height, WID / H, LEN / W)
    n = np.dstack((-gx * BUMP, -gy * BUMP, np.ones_like(height)))
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def u8(a):
    return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)


def thm(path, kind, bump):
    """Texture description the engine reads for the bump name (engine ETextureParams.cpp, Load)."""
    def chunk(i, data): return struct.pack("<II", i, len(data)) + data
    b = chunk(0x0810, struct.pack("<H", 0x0012)) + chunk(0x0813, struct.pack("<I", 1))
    b += chunk(0x0812, struct.pack("<8I", 3, 0x02000101, 0, 0, 0, 0, W, H))
    b += chunk(0x0814, struct.pack("<I", kind)) + chunk(0x0815, b"\0" + struct.pack("<f", 1))
    b += chunk(0x0816, struct.pack("<If", 0, 0))
    b += chunk(0x0817, struct.pack("<fI", 0.05, 2 if bump else 1) + bump.encode() + b"\0")
    b += chunk(0x0818, b"\0") + chunk(0x0819, b"\0")
    open(path, "wb").write(b)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    col, alpha, height, h_low, pieces = build()
    out = lambda n: os.path.join(OUT_DIR, n)
    Image.fromarray(np.dstack((u8(col), u8(alpha)))).save(out("cdr_ash.png"))
    n = normals(height - h_low)        # the heap itself is in the mesh
    Image.fromarray(u8(n * 0.5 + 0.5)).save(out("cdr_ash_n.png"))
    Image.fromarray((np.clip(h_low / 0.1, 0, 1) * 65535).astype(np.uint16)).save(out("cdr_ash_h.png"))
    json.dump(dict(len=LEN, wid=WID, pieces=pieces), open(out("pieces.json"), "w"), indent=1)
    inside = alpha > 0.78
    lum = col @ np.array([0.3, 0.59, 0.11])
    print("visible %.0f %%, brightness mean %.3f, 5 %% %.3f, 95 %% %.3f" % (inside.mean() * 100, lum[inside].mean(), *np.quantile(lum[inside], (0.05, 0.95))))
    if "dds" in sys.argv:
        os.makedirs(DDS_DIR, exist_ok=True)
        # engine bump: R gloss, G normal z, B normal y, A normal x; the # texture: correction (0.5 = none), A height
        e = n * 0.5 + 0.5
        gl = np.full(height.shape, np.sqrt(GLOSS))
        Image.fromarray(np.dstack([u8(c) for c in (gl, e[..., 2], e[..., 1], e[..., 0])])).save(out("cdr_ash_bump.png"))
        half = np.full(height.shape, 0.5)
        hh = (height - height.min()) / (height.max() - height.min())
        Image.fromarray(np.dstack([u8(c) for c in (half, half, half, hh)])).save(out("cdr_ash_bump#.png"))
        for f in ("cdr_ash", "cdr_ash_bump", "cdr_ash_bump#"):
            extra = ["-keepcoverage", "0.78"] if f == "cdr_ash" else []
            subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC3_UNORM", "-m", "0", "-sepalpha", *extra, "-o", DDS_DIR, out(f + ".png")], check=True)
        thm(os.path.join(DDS_DIR, "cdr_ash.thm"), 0, "cdr\\cdr_ash_bump")
        print("dds in", DDS_DIR)


if __name__ == "__main__":
    main()
