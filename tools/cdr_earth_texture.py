"""Corpse Dragging: fresh dark earth for the grave (mounds, earth on the blade): textures\\cdr\\cdr_earth.dds, _bump, _bump#, .thm, and the place
where the NPC digs, cdr_pit.* (the same earth, a hollow with a loose rim; its relief in metres goes to reports\\cdr-earth\\cdr_pit.npy for cdr_build_pit.py).

Colour and relief come from vanilla grnd\\grnd_dirt_dark_01 (dug earth), made a little lighter and warmer. A file of our own: texture packs replace the
vanilla ground textures, so the mounds were light clay in Expand's build (2026-12-24, "use more dark texture"). The height goes into the bump (parallax).

Run:  python cdr_earth_texture.py         -> previews reports\\cdr-earth
      python cdr_earth_texture.py dds     -> also src\\gamedata\\textures\\cdr (dds pit: only the dug place)
"""
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SRC = os.path.join(WS, "external", "unpacked", "anomaly", "textures", "grnd", "grnd_dirt_dark_01.dds")
DDS_DIR = os.environ.get("CDR_EARTH_OUT") or os.path.join(os.path.dirname(HERE), "src", "gamedata", "textures", "cdr")
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")
OUT = os.path.join(WS, "reports", "cdr-earth")
SIZE = 1024
MEAN = np.array([54.0, 42.0, 32.0]) / 255     # average colour (vanilla: 32, 27, 21; the old light mounds in game about 120, 105, 80)
GAMMA = 0.85                                  # below 1: the darkest hollows are not black
BUMP = 7.0                                    # strength of the normals
GLOSS = 0.05                                  # damp, not shiny


def u8(a): return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)


def blur(a, r):
    """Gauss, across the edges of the tile."""
    f = np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.fftfreq(a.shape[1])[None] ** 2
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * r) ** 2 * f)).real


def build():
    c = np.asarray(Image.open(SRC).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)) / 255.0
    c = c ** GAMMA
    c = c * (MEAN / c.mean((0, 1)))
    lum = c @ np.array([0.3, 0.59, 0.11])
    # light = high (clods catch the light, gaps are dark): broad shapes and grain, the slow drift of the picture taken out
    h = 0.65 * (blur(lum, 5) - blur(lum, 60)) + 0.35 * (blur(lum, 1.2) - blur(lum, 9))
    lo, hi = np.quantile(h, (0.004, 0.996))
    h = np.clip((h - lo) / (hi - lo), 0, 1)
    return c, h, slopes(h, BUMP)


PIT = 1.60                                    # m, the square the dug place lies in
P = 1024
FLOOR, RIM = 0.010, 0.036                     # m above the ground: the engine cannot open the ground, so the hollow is what lies between the rims.
# Low and wide with loose earth around it (Expand 2026-12-24: 0.085 with a closed edge was "too tall and thick"): the depth comes from the dark floor
SKIRT = 0.14                                  # m: outside the rim the loose earth goes on down into the ground, this deep at the edge. Before, the model ended at
# the height of flat ground: on uneven ground there was a gap under it (Expand 2026-12-24). Now the ground itself cuts it, at whatever height it lies


def noise(n, cells, rng):
    g = rng.random((cells + 3, cells + 3))
    return np.asarray(Image.fromarray(g.astype(np.float32)).resize((n, n), Image.BICUBIC)) * 2 - 1


def pit(c, h):
    """Colour, fine height 0..1, relief in metres, alpha (the round outline, under the ground)."""
    rng = np.random.default_rng(11)
    y, x = (np.mgrid[0:P, 0:P] + 0.5) / P * 2 - 1
    r0 = np.hypot(x / 0.94, y / 0.86)
    r = r0 * (1 + 0.10 * noise(P, 5, rng) + 0.05 * noise(P, 13, rng))
    ramp = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    wall, fall = ramp(r, 0.27, 0.37), ramp(r, 0.38, 0.66)
    cuts = 0.5 + 0.5 * np.sin((x * 0.35 + y) * 35 + 1.6 * noise(P, 4, rng))           # the blade's cuts in the floor
    lumps = 0.5 + 0.5 * noise(P, 22, rng)
    n = int(SIZE * PIT / 1.3)                                                         # the same scale of earth as on the mounds
    tile = lambda a: np.asarray(Image.fromarray(np.tile(u8(a), (2, 2) + (1,) * (a.ndim - 2))[:n, :n]).resize((P, P), Image.LANCZOS)) / 255.0
    cc, hh = tile(c), tile(h)
    z = FLOOR + 0.006 * cuts * (1 - wall) + (RIM - FLOOR) * wall * (0.45 + 0.75 * lumps)
    skirt = np.clip((r0 - 0.58) / 0.41, 0, 1) ** 1.15
    z = z * (1 - fall) - SKIRT * skirt + 0.010 * (hh - 0.5) * (0.4 + wall)
    z = z + (0.016 * noise(P, 26, rng) + 0.010 * noise(P, 60, rng)) * fall * (1 - skirt)   # ragged where the ground cuts it
    clods, m = np.zeros((P, P)), P / PIT                                              # m: pixels per metre
    for _ in range(150):
        a, d, s = rng.uniform(0, 2 * np.pi), 0.40 + 0.52 * rng.random() ** 1.3, rng.uniform(0.008, 0.026) * (1.15 - 0.4 * rng.random())
        cx, cy = (np.cos(a) * d * 0.94 * 0.5 + 0.5) * P, (np.sin(a) * d * 0.86 * 0.5 + 0.5) * P
        k = int(s * m * 1.6) + 2; i0, i1, j0, j1 = (int(max(v, 0)) for v in (cy - k, cy + k, cx - k, cx + k))
        yy, xx = np.mgrid[i0:min(i1, P), j0:min(j1, P)]; t = rng.uniform(0, np.pi)
        u, v = (xx - cx) * np.cos(t) + (yy - cy) * np.sin(t), (yy - cy) * np.cos(t) - (xx - cx) * np.sin(t)
        q = np.hypot(u, v * 1.35) / (s * m) * (1 + 0.25 * np.sin(3 * np.arctan2(v, u) + t))
        w = clods[i0:min(i1, P), j0:min(j1, P)]; np.maximum(w, 0.75 * s * np.sqrt(np.clip(1 - q * q, 0, 1)), out=w)
    z = z + clods                                                                      # a clod lies on the loose earth
    alpha = np.where(r0 < 0.985, 1.0, 0.0)                                             # no holes: its edge is deep in the ground
    shade = 0.30 + 0.70 * ramp(r, 0.24, 0.42)                                          # little light falls on the floor, and it is wetter
    shade = shade * (0.86 + 0.14 * np.where(wall < 0.5, cuts, 1))
    fine = np.clip(0.55 * hh + 0.45 * np.clip((z - FLOOR) / (RIM - FLOOR), 0, 1), 0, 1)
    return cc * shade[..., None], fine, z, alpha


def slopes(h, k):
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    n = np.dstack((-gx * k, -gy * k, np.ones_like(h)))
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def thm(path, bump, size):
    """Texture description the engine reads for the bump name (engine ETextureParams.cpp, Load); as cdr_ash_texture.py."""
    def chunk(i, data): return struct.pack("<II", i, len(data)) + data
    b = chunk(0x0810, struct.pack("<H", 0x0012)) + chunk(0x0813, struct.pack("<I", 1))
    b += chunk(0x0812, struct.pack("<8I", 3, 0x02000101, 0, 0, 0, 0, size, size))
    b += chunk(0x0814, struct.pack("<I", 0)) + chunk(0x0815, b"\0" + struct.pack("<f", 1))
    b += chunk(0x0816, struct.pack("<If", 0, 0))
    b += chunk(0x0817, struct.pack("<fI", 0.05, 2) + bump.encode() + b"\0")
    b += chunk(0x0818, b"\0") + chunk(0x0819, b"\0")
    open(path, "wb").write(b)


def main():
    os.makedirs(OUT, exist_ok=True)
    save = lambda name, *ch: Image.fromarray(np.dstack([u8(x) for x in ch])).save(os.path.join(OUT, name + ".png"))
    c, h, n = build()
    pc, ph, z, pa = pit(c, h)
    np.save(os.path.join(OUT, "cdr_pit.npy"), np.dstack((z, pa)))
    for name, col, hi, nor, cut in (("cdr_earth", c, h, n, None), ("cdr_pit", pc, ph, slopes(ph, BUMP * 0.8), pa)):
        e = nor * 0.5 + 0.5; half = np.full(hi.shape, 0.5)
        save(name, *((col,) if cut is None else (col, cut))); save(name + "_n", e); save(name + "_h", hi, hi, hi)
        # engine bump: R gloss, G normal z, B normal y, A normal x; the # texture: correction (0.5 = none), A height (parallax)
        save(name + "_bump", np.full(hi.shape, np.sqrt(GLOSS)), e[..., 2], e[..., 1], e[..., 0])
        save(name + "_bump#", half, half, half, hi)
        print(name, "mean colour", (col.mean((0, 1)) * 255).round())
        if "dds" not in sys.argv or "pit" in sys.argv and name != "cdr_pit": continue
        os.makedirs(DDS_DIR, exist_ok=True)
        for f in (name, name + "_bump", name + "_bump#"):
            fmt = "BC1_UNORM" if f == name and cut is None else "BC3_UNORM"
            subprocess.run([TEXCONV, "-nologo", "-y", "-f", fmt, "-m", "0", "-sepalpha", "-o", DDS_DIR, os.path.join(OUT, f + ".png")], check=True, stdout=subprocess.DEVNULL)
        thm(os.path.join(DDS_DIR, name + ".thm"), "cdr\\" + name + "_bump", len(hi))


main()
