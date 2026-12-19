"""Corpse Dragging: texture of the bones and equipment in the ash piles (textures\\cdr\\cdr_ash_parts*.dds, .thm).

One picture for every pile (cdr_build_ash.py lays the parts of cdr_ash_parts.py on it): 4 x 2 tiles of burnt materials. All
procedural (numpy, helpers of cdr_ash_texture.py). Colours are texture values 0..1; the game shows them lighter than Blender.

Run:  python cdr_ash_parts_texture.py [dds]     (reports\\cdr-ash\\cdr_ash_parts*.png; dds = also into src\\gamedata\\textures\\cdr)
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

import cdr_ash_texture as A

TILES = ("bone_black", "bone_white", "bone_brown", "soot", "rust", "steel", "rubber", "brass")     # row by row, 4 per row
T = 256
SEED = 5


def mix(a, b, t):
    return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]


def tile(name, rng):
    """Colour and height (m) of one material, computed on the whole sheet and cut to the tile later."""
    big, mid, small = A.fbm(rng, 0.16, 4), A.fbm(rng, 0.05, 4), A.fbm(rng, 0.016, 3)
    grain = rng.random((A.H, A.W))
    c1, c2, cv = A.cells(rng, 0.030, 0.014)
    crack = 1 - A.ss(0.0, 0.10, c2 - c1)
    ash = A.ss(0.60, 0.78, mid * 0.6 + small * 0.4)             # grey dust lying on it
    if name.startswith("bone"):
        base = {"bone_black": ((0.045, 0.040, 0.036), (0.120, 0.105, 0.088)),
                "bone_white": ((0.190, 0.178, 0.158), (0.370, 0.354, 0.320)),
                "bone_brown": ((0.130, 0.098, 0.065), (0.330, 0.275, 0.200))}[name]
        col = mix(*base, A.ss(0.25, 0.75, mid * 0.7 + small * 0.3))
        black = A.ss(0.48, 0.68, big * 0.6 + mid * 0.4) * (0.85 if name == "bone_white" else 0.6)
        col = mix(col, (0.050, 0.045, 0.040), black)
        col = col * (1 - 0.65 * crack * A.ss(0.35, 0.6, big))[..., None]           # heat cracks
        h = 0.0012 * small - 0.0016 * crack
    elif name == "soot":
        col = mix((0.030, 0.028, 0.026), (0.085, 0.080, 0.074), small)
        h = 0.0025 * small
    elif name == "rust":
        col = mix((0.080, 0.045, 0.028), (0.190, 0.112, 0.068), A.ss(0.25, 0.8, mid * 0.5 + small * 0.5))
        col = mix(col, (0.060, 0.056, 0.053), A.ss(0.55, 0.7, big))
        h = 0.0016 * small
    elif name == "steel":
        col = mix((0.075, 0.074, 0.074), (0.165, 0.163, 0.160), mid)
        col = mix(col, (0.190, 0.105, 0.058), A.ss(0.60, 0.80, small * 0.5 + big * 0.5) * 0.8)
        h = 0.0005 * small
    elif name == "rubber":
        bub = (1 - A.ss(0.2, 0.7, c1)) * A.ss(0.5, 0.7, cv)
        col = mix((0.038, 0.037, 0.037), (0.090, 0.088, 0.086), small)
        h = 0.003 * bub + 0.001 * small
    else:
        col = mix((0.120, 0.085, 0.040), (0.270, 0.205, 0.110), mid)
        col = mix(col, (0.055, 0.048, 0.042), A.ss(0.5, 0.75, big))
        h = 0.0004 * small
    dust = ash * (0.15 if name == "soot" else 0.5)
    col = mix(col, A.ASH_MID, dust) * (0.86 + 0.28 * grain)[..., None]
    return col, h


def main():
    cols, hs = np.zeros((A.H, A.W, 3)), np.zeros((A.H, A.W))
    for i, name in enumerate(TILES):
        c, h = tile(name, np.random.default_rng(SEED + i))
        y, x = (i // 4) * T, (i % 4) * T
        cols[y:y + T, x:x + T], hs[y:y + T, x:x + T] = c[:T, :T], h[:T, :T]
    out = lambda n: os.path.join(A.OUT_DIR, n)
    n = A.normals(hs) * 0.5 + 0.5
    half, one = np.full(hs.shape, 0.5), np.ones(hs.shape)
    Image.fromarray(np.dstack([A.u8(cols), A.u8(one)])).save(out("cdr_ash_parts.png"))
    Image.fromarray(A.u8(n)).save(out("cdr_ash_parts_n.png"))
    Image.fromarray(np.dstack([A.u8(c) for c in (one * np.sqrt(A.GLOSS), n[..., 2], n[..., 1], n[..., 0])])).save(out("cdr_ash_parts_bump.png"))
    hh = (hs - hs.min()) / (hs.max() - hs.min())
    Image.fromarray(np.dstack([A.u8(c) for c in (half, half, half, hh)])).save(out("cdr_ash_parts_bump#.png"))
    if "dds" in sys.argv:
        for f in ("cdr_ash_parts", "cdr_ash_parts_bump", "cdr_ash_parts_bump#"):
            fmt = "BC1_UNORM" if f == "cdr_ash_parts" else "BC3_UNORM"
            subprocess.run([A.TEXCONV, "-nologo", "-y", "-f", fmt, "-m", "0", "-sepalpha", "-o", A.DDS_DIR, out(f + ".png")], check=True)
        A.thm(os.path.join(A.DDS_DIR, "cdr_ash_parts.thm"), 0, "cdr\\cdr_ash_parts_bump")


if __name__ == "__main__":
    main()
