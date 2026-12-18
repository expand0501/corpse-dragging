"""Corpse Dragging: texture of the ash pile left by a burned body (textures\\cdr\\cdr_ash.dds).

Top-down picture laid on the mesh by a planar UV over its bounding box (cdr_build_ash.py): the middle is the burned
body (grey-white ash, black charcoal lumps along the long axis, a few pale bone bits), the edge fades into scorched
dark ground so the mesh outline does not show on the terrain. All procedural (numpy noise), no source pictures.

Run:  python cdr_ash_texture.py            -> reports\\cdr-ash\\cdr_ash.png (preview, also used by the Blender build)
      python cdr_ash_texture.py dds        -> also src\\gamedata\\textures\\cdr\\cdr_ash.dds (BC1 + mipmaps, texconv)
Every look value is a constant below; SEED changes the pattern.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
WS = os.path.dirname(os.path.dirname(MOD))
OUT_DIR = os.path.join(WS, "reports", "cdr-ash")
DDS_DIR = os.path.join(MOD, "src", "gamedata", "textures", "cdr")
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")

SIZE = 512
SEED = 7
ASH_LIGHT = np.array([0.58, 0.565, 0.54])   # fine white-grey ash
ASH_DARK = np.array([0.36, 0.35, 0.34])    # grey ash in the dips
CHAR = np.array([0.07, 0.065, 0.06])       # charcoal
BONE = np.array([0.70, 0.67, 0.61])        # burnt bone bits
SCORCH = np.array([0.10, 0.085, 0.07])     # scorched ground at the edge
BODY_W, BODY_H = 0.86, 0.62                # body area (ellipse radii, UV half-units: 1 = edge)
CHAR_AMOUNT = 0.24                         # share of the body area covered by charcoal
BONE_COUNT = 6


def fbm(rng, size, octaves=6, base=4):
    """Tileless fractal noise 0..1 from upscaled random grids."""
    acc = np.zeros((size, size))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        n = base * 2 ** o
        grid = rng.random((n + 1, n + 1))
        img = Image.fromarray((grid * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
        acc += amp * np.asarray(img, dtype=np.float64) / 255.0
        total += amp
        amp *= 0.55
    acc /= total
    return (acc - acc.min()) / (acc.max() - acc.min())


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def build():
    rng = np.random.default_rng(SEED)
    y, x = np.mgrid[0:SIZE, 0:SIZE] / (SIZE - 1) * 2 - 1     # -1..1, x = long axis of the pile
    n1, n2, n3 = fbm(rng, SIZE), fbm(rng, SIZE, base=8), fbm(rng, SIZE, octaves=4, base=16)
    fine = fbm(rng, SIZE, octaves=3, base=64)                 # grain of ash and charcoal
    grain = rng.random((SIZE, SIZE))

    # body area: wobbly ellipse; 1 inside, 0 outside
    r_body = np.sqrt((x / BODY_W) ** 2 + (y / BODY_H) ** 2) + (n1 - 0.5) * 0.45
    body = 1 - smoothstep(0.75, 1.05, r_body)
    # whole pile incl. scorched ground: fades out before the UV edge (mesh rim)
    r_all = np.sqrt(x ** 2 + y ** 2 * 1.15) + (n2 - 0.5) * 0.25
    ground = 1 - smoothstep(0.78, 0.98, r_all)

    ash = ASH_DARK + (ASH_LIGHT - ASH_DARK) * smoothstep(0.25, 0.75, n2)[..., None]
    ash *= (0.8 + 0.25 * n3 + 0.15 * fine + 0.08 * grain)[..., None]
    # charcoal: clumps, more along the spine of the body (y ~ 0)
    spine = np.exp(-(y / 0.22) ** 2) * (1 - smoothstep(0.55, 0.85, np.abs(x)))
    char_field = n3 * 0.45 + fine * 0.3 + n1 * 0.2 + spine * 0.3
    thr = np.quantile(char_field[body > 0.6], 1 - CHAR_AMOUNT)
    char = smoothstep(thr - 0.04, thr + 0.05, char_field) * body
    # charcoal is cracked and dusted: brighter grain and ash showing through on its top
    char_col = CHAR * (0.7 + 1.2 * fine + 0.5 * grain)[..., None]
    dusted = smoothstep(0.62, 0.8, fine) * 0.5
    char_col = char_col * (1 - dusted[..., None]) + ash * dusted[..., None]
    col = ash * (1 - char[..., None]) + char_col * char[..., None]

    # bone bits: small pale elongated flecks inside the body area
    for _ in range(BONE_COUNT):
        cx, cy = rng.uniform(-0.55, 0.55), rng.uniform(-0.28, 0.28)
        ang = rng.uniform(0, np.pi)
        ln, wd = rng.uniform(0.025, 0.06), rng.uniform(0.008, 0.016)
        dx, dy = x - cx, y - cy
        u = dx * np.cos(ang) + dy * np.sin(ang)
        v = -dx * np.sin(ang) + dy * np.cos(ang)
        m = 1 - smoothstep(0.7, 1.0, np.sqrt((u / ln) ** 2 + (v / wd) ** 2) + (fine - 0.5) * 0.8)
        col = col * (1 - m[..., None]) + BONE * m[..., None] * (0.75 + 0.3 * fine[..., None])

    # outside the body: scorched ground with a little ash dust, then the rim
    dust = smoothstep(0.55, 0.9, n3) * 0.25
    outer = SCORCH * (0.8 + 0.6 * n2 + 0.3 * grain)[..., None] + (ASH_DARK - SCORCH) * dust[..., None]
    col = col * body[..., None] + outer * (1 - body[..., None])
    col = col * (0.75 + 0.25 * ground[..., None])
    return np.clip(col, 0, 1)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    img = Image.fromarray((build() * 255 + 0.5).astype(np.uint8), "RGB")
    png = os.path.join(OUT_DIR, "cdr_ash.png")
    img.save(png)
    print("preview", png)
    if "dds" in sys.argv:
        os.makedirs(DDS_DIR, exist_ok=True)
        subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC1_UNORM", "-m", "0", "-o", DDS_DIR, png], check=True)
        print("dds", os.path.join(DDS_DIR, "cdr_ash.dds"))


if __name__ == "__main__":
    main()
