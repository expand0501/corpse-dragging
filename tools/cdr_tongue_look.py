"""Corpse Dragging: the looks of cdr_tongue_particle.py drawn outside the game, from their own numbers and textures, on a picture of a dead stalker. Added light only: no depth, no
light on the ground, no smoke.
Run:  python cdr_tongue_look.py   -> reports\\cdr-flame\\tongues.png (day and night), tongues.gif
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["cdr_flame_particle.py", ""]
src = open(os.path.join(HERE, "cdr_flame_particle.py"), encoding="utf-8").read().split("\nif len(sys.argv) == 4")[0]
F = {"__file__": os.path.join(HERE, "cdr_flame_particle.py"), "__name__": "x"}
exec(compile(src, "f", "exec"), F)
import cdr_tongue_particle as T

PPM = 150
TEX = os.path.join(T.GD, "textures", "cdr")
load = lambda n: Image.open(os.path.join(TEX, n)).convert("RGBA")
flame, glow = load("cdr_flame.dds"), load("cdr_flame_glow.dds").resize((128, 128))
c = flame.width // 4
balls = [flame.crop((i % 4 * c, i // 4 * c, i % 4 * c + c, i // 4 * c + c)) for i in range(16)]


def cut(name):
    a = np.asarray(load(name + ".dds"), np.float32)[..., :3] / 255
    ch, cw = a.shape[0] * T.ROW // T.N, a.shape[1] // T.ROW
    return [a[i // T.ROW * ch:(i // T.ROW + 1) * ch, i % T.ROW * cw:(i % T.ROW + 1) * cw] for i in range(T.N)]


cells = {n: cut(n) for n in T.TONGUES}
# as FLAMES in cdr_burn: along the body, and to both sides of chest and hips
PLACES = [(285, 378), (300, 352), (300, 404), (250, 352), (250, 400), (355, 395), (195, 358), (180, 400), (140, 362), (120, 398), (268, 340), (258, 440)]


def tongues(name, t, seed):
    d, rng = T.TONGUES[name], np.random.default_rng(seed)
    (w, h), b = d["size"], d["wide"]
    n = int((t + 2) * d["rate"])
    for _ in range(n):
        born, q = rng.uniform(-2, t), rng.random(8)
        age = t - born
        if age > d["life"]: continue
        k = np.exp(-2.6 * age)
        fade = np.exp(-6 * max(age - d["life"] / 2, 0))
        col = fade * (np.array([1, .82, .68]) * (1 - q[0]) + q[0])
        x, deep = (2 * q[1] - 1) * b, (2 * q[2] - 1) * b
        y = h * (0.12 + 0.18 * q[3]) + h * (0.13 + 0.08 * q[4]) * age
        cell = cells[name][(int(q[5] * T.N) + int(age * 30)) % T.N]
        yield x, y - deep * 0.5, w * (1 - k * (1 - (0.45 + 0.30 * q[6]))), h * (1 - k * (1 - (0.40 + 0.28 * q[6]))), col, cell


def fire(back, kind, t, sims):
    img = back.copy()
    for i, (px, py) in enumerate(PLACES):
        for p in sorted(sims[i][int(t * 30)], key=lambda q: q["k"] == "f"):
            s = glow if p["k"] == "g" else balls[int(p["t"] * 32) % 16].rotate(p["ang"])
            F["add"](img, s, px + p["x"] * PPM, py - p["y"] * PPM, p["s"] * PPM, p["a"], p["c"])
        for name in {"plain": ("cdr_tongue",), "blue": ("cdr_tongue_blue", "cdr_tongue")}[kind]:
            for x, y, w, h, col, cell in tongues(name, t, 100 * i + len(name)):
                sw, sh = max(2, int(w * PPM)), max(2, int(h * PPM * 0.94))
                sp = np.asarray(Image.fromarray((cell * 255).astype("uint8")).resize((sw, sh), Image.BILINEAR), np.float32) / 255 * col
                l, u = int(px + x * PPM - sw / 2), int(py - y * PPM - sh / 2)
                a, b, e, g = max(u, 0), min(u + sh, img.shape[0]), max(l, 0), min(l + sw, img.shape[1])
                if a < b and e < g: img[a:b, e:g] += sp[a - u:b - u, e - l:g - l]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype("uint8"))


out = F["OUT"]
day = np.asarray(Image.open(os.path.join(out, "tile.png")).convert("RGB"), np.float32) / 255
font = ImageFont.truetype("arialbd.ttf", 22)
names = (("plain", "Combined"), ("blue", "Combined, a little blue"))
sims = [[[dict(p) for p in ps] for _, ps in F["simulate"](F["NEW"], 7, None, 3 + i)] for i in range(len(PLACES))]


def row(back, t, which):
    r = []
    for k, title in which:
        im = fire(back, k, t, sims).crop((40, 130, 500, 510))
        ImageDraw.Draw(im).text((8, 6), title, font=font, fill="white", stroke_width=2, stroke_fill="black")
        r.append(np.asarray(im))
    return np.hstack(r)


Image.fromarray(np.vstack([row(day, 4.0, names), row(day * 0.15, 5.0, names)])).save(os.path.join(out, "tongues.png"))
fr = [Image.fromarray(row(day * 0.55, 2 + i / 15, names)) for i in range(45)]
fr[0].save(os.path.join(out, "tongues.gif"), save_all=True, append_images=fr[1:], duration=66, loop=0)
print(out)
