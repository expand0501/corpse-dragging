"""Corpse Dragging: charred skins of burning bodies (textures\\cdr\\cdr_char*.dds), swapped in by cdr_burn.script.

cdr_char         generic, tileable: every stalker part and every mutant without an own skin
cdr_char_<name>  one skin per mutant model (MODELS): the pattern is computed at each texel's place on the model, so
                 cracks have an even size and run over the UV seams
<name>_hot       the same skin later in the fire: the same cracks, many of them red (HOT)
cdr_char_none    fully transparent: fur and other see-through parts burn away
All pictures are computed (noise and cracks); of the installed models only the geometry is read, no pixel of anybody's
texture. One skin serves every colour variant of a model, since the variants share its UV layout.

Run:  python cdr_char_textures.py        -> reports\\cdr-char\\*.png and preview.png (skins on the models)
      python cdr_char_textures.py dds    -> also src\\gamedata\\textures\\cdr\\*.dds (BC1 / BC3 + mipmaps, texconv)
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

import cdr_ogf

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
WS = os.path.dirname(os.path.dirname(MOD))
OUT_DIR = os.path.join(WS, "reports", "cdr-char")
DDS_DIR = os.path.join(MOD, "src", "gamedata", "textures", "cdr")
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")

SIZE = 1024
MODELS = {  # name -> installed mod, model
    "dog": ("299- Blind Dogs Remodel and Retexture - KynesPeace", r"monsters\dog\dog.ogf"),
    "boar": ("323- Alternative Boars - KynesPeace", r"monsters\mutant_boar\mutant_boar.ogf"),
    "bloodsucker": ("364- Alternative Bloodsuckers - KynesPeace", r"monsters\krovosos\krovosos.ogf"),
}
# look; colours are RGB 0..1 as stored in the texture
CHAR = np.array([0.055, 0.050, 0.047])     # burnt crust
CHAR_BROWN = np.array([0.125, 0.085, 0.06])  # less burnt, brown patches
ASH = np.array([0.27, 0.26, 0.25])        # grey ash on ridges and in spots
CRACK = np.array([0.012, 0.010, 0.010])    # crack bottom
FLESH = np.array([0.135, 0.045, 0.032])    # raw flesh in some wide cracks (own skins only: the generic one is mostly cloth)
PLATE_M = 0.030        # size of the crust plates, metres
GENERIC_PLATES = 24    # plates across the generic texture (Expand 2026-12-22: large cracks on stalkers, was 48)
CRACK_W = 0.07         # crack width, share of a plate
FLESH_AMOUNT = 0.20    # share of the surface where cracks show flesh
ASH_AMOUNT = 0.30
HOT = np.array([0.62, 0.11, 0.035])        # red cracks of the hot stage (painted, no light of their own)
HOT_AMOUNT = 0.42


def hash3(ix, iy, iz, k):
    h = (ix.astype(np.uint32) * np.uint32(374761393)) ^ (iy.astype(np.uint32) * np.uint32(668265263)) \
        ^ (iz.astype(np.uint32) * np.uint32(2147483647)) ^ np.uint32(k * 1274126177 & 0xFFFFFFFF)
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
    h = (h ^ (h >> np.uint32(16))) * np.uint32(2246822519)
    return (h ^ (h >> np.uint32(13))).astype(np.float64) / 4294967296.0


def cell(i, period):
    return np.mod(i, period) if period else i


def noise(p, period=None, k=0):
    """Value noise 0..1 at points p (n, 3); period wraps x and y."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * hash3(cell(i[:, 0] + dx, period), cell(i[:, 1] + dy, period), i[:, 2] + dz, k)
    return out


def fbm(p, octaves, period=None, k=0):
    acc, amp, total = 0, 1.0, 0.0
    for o in range(octaves):
        acc = acc + amp * noise(p * 2 ** o, period and period * 2 ** o, k + o)
        total += amp
        amp *= 0.55
    return acc / total


def cracks(p, period=None, k=50):
    """Distance to the border between two crust plates (0 = in the crack), and a random value per plate."""
    i = np.floor(p).astype(np.int64)
    d1 = np.full(len(p), 9.0)
    d2 = d1.copy()
    plate = np.zeros(len(p))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + (dx, dy, dz)
                hx, hy = cell(c[:, 0], period), cell(c[:, 1], period)
                q = c + np.stack([hash3(hx, hy, c[:, 2], k + a) for a in range(3)], 1)
                d = np.sqrt(((q - p) ** 2).sum(1))
                near = d < d1
                d2 = np.where(near, d1, np.minimum(d2, d))
                plate = np.where(near, hash3(hx, hy, c[:, 2], k + 7), plate)
                d1 = np.where(near, d, d1)
    return d2 - d1, plate


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[:, None]


def skin(p, ridge, period=None, flesh_on=True, hot=False):
    """Colour at points p (unit = one plate). ridge: -1 hollow .. 1 edge of the model."""
    per = lambda f: period and int(round(period * f))
    warp = np.stack([fbm(p, 2, period, 90 + a) for a in range(3)], 1) - 0.5
    gap, plate = cracks(p + warp * 0.9, period)
    fine_gap, _ = cracks(p * 3 + warp, period and period * 3, 70)
    big = fbm(p * 0.25, 4, per(0.25), 10)
    mid = fbm(p, 4, period, 20)
    grain = fbm(p * 8, 3, period and period * 8, 30)
    depth = fbm(p * 0.5, 2, per(0.5), 40)          # where the crust is cracked deeply
    col = mix(np.broadcast_to(CHAR, p.shape), CHAR_BROWN, smooth(0.50, 0.68, big) * 0.75)
    col = col * (0.55 + 0.9 * grain)[:, None] * (0.75 + 0.5 * plate)[:, None]
    ash = smooth(1 - ASH_AMOUNT - 0.22, 1 - ASH_AMOUNT + 0.12, mid * 0.75 + grain * 0.25 + ridge * 0.22)
    col = mix(col, ASH * (0.6 + 0.8 * grain)[:, None], ash * 0.55)
    col = mix(col, CRACK, (1 - smooth(0.0, 0.10, fine_gap)) * 0.45)
    width = CRACK_W * (0.35 + 1.6 * smooth(0.35, 0.7, depth))
    in_crack = 1 - smooth(width * 0.45, width, gap)
    amount = HOT_AMOUNT if hot else FLESH_AMOUNT
    flesh = smooth(1 - amount - 0.16, 1 - amount + 0.02, depth) * (1 - smooth(0, width * 0.55, gap))
    col = mix(col, CRACK, in_crack)
    if flesh_on or hot:
        col = mix(col, (HOT if hot else FLESH) * (0.5 + grain)[:, None], flesh)
    rim = smooth(width, width * 1.5, gap) * (1 - smooth(width * 1.5, width * 3, gap))
    return np.clip(col * (1 + 0.5 * rim)[:, None], 0, 1)


def raster(xy, attr, tri, w, h, depth=None):
    """Triangles with corners xy (pixels) -> attribute picture and mask; depth: nearest (smallest) wins."""
    out = np.zeros((h, w, attr.shape[1]))
    zbuf = np.full((h, w), np.inf)
    mask = np.zeros((h, w), bool)
    for t in tri:
        a, b, c = xy[t]
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9:
            continue
        x0, y0 = np.maximum(np.floor(xy[t].min(0)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(xy[t].max(0)).astype(int) + 1, (w - 1, h - 1))
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / area
        l2 = ((b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0])) / area
        l0 = 1 - l1 - l2
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if depth is not None:
            z = l0 * depth[t[0]] + l1 * depth[t[1]] + l2 * depth[t[2]]
            m &= z < zbuf[y0:y1 + 1, x0:x1 + 1]
            zbuf[y0:y1 + 1, x0:x1 + 1][m] = z[m]
        val = l0[..., None] * attr[t[0]] + l1[..., None] * attr[t[1]] + l2[..., None] * attr[t[2]]
        out[y0:y1 + 1, x0:x1 + 1][m] = val[m]
        mask[y0:y1 + 1, x0:x1 + 1] |= m
    return out, mask


def ridges(m):
    """Per vertex: 1 on outer edges, -1 in hollows (neighbours' mean against the normal); vertices at one place merged."""
    _, inv = np.unique(np.round(m["pos"], 4), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    n = inv.max() + 1
    pos, nrm = np.zeros((n, 3)), np.zeros((n, 3))
    pos[inv] = m["pos"]
    np.add.at(nrm, inv, m["nrm"])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    e = inv[np.concatenate([m["tri"][:, [0, 1]], m["tri"][:, [1, 2]], m["tri"][:, [2, 0]]])]
    e = np.concatenate([e, e[:, ::-1]])
    acc, cnt, ln = np.zeros((n, 3)), np.zeros(n), np.zeros(n)
    d = pos[e[:, 1]] - pos[e[:, 0]]
    np.add.at(acc, e[:, 0], d)
    np.add.at(cnt, e[:, 0], 1)
    np.add.at(ln, e[:, 0], np.linalg.norm(d, axis=1))
    v = -(acc * nrm).sum(1) / np.maximum(ln, 1e-9) * 3
    for _ in range(2):
        s = v.copy()
        np.add.at(s, e[:, 0], v[e[:, 1]])
        v = s / (cnt + 1)
    return np.clip(v, -1, 1)[inv]


def body_parts(name):
    mod, rel = MODELS[name]
    paths = json.load(open(os.path.join(WS, "workspace.paths.json"), encoding="utf-8-sig"))
    root = paths["mo2"]
    parts = cdr_ogf.submeshes(os.path.join(root, "mods", mod, "gamedata", "meshes", rel))
    return [m for m in parts if "fur" not in m["shader"]]


def model_skin(parts, hot=False):
    img = np.zeros((SIZE, SIZE, 3))
    done = np.zeros((SIZE, SIZE), bool)
    for m in parts:
        attr = np.concatenate([m["pos"], ridges(m)[:, None]], 1)
        pic, mask = raster(m["uv"].astype(float) * SIZE, attr, m["tri"], SIZE, SIZE)
        mask &= ~done
        v = pic[mask]
        img[mask] = skin(v[:, :3] / PLATE_M + 100, v[:, 3], hot=hot)
        done |= mask
    # bleed the islands outwards so mipmaps and filtering never pick up the background
    _, lab = cv2.distanceTransformWithLabels((~done).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    lut = np.zeros((lab.max() + 1, 3))
    lut[lab[done]] = img[done]
    return lut[lab], done.mean()


def generic_skin(hot=False):
    v, u = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    p = np.stack([u.ravel() * GENERIC_PLATES, v.ravel() * GENERIC_PLATES, np.full(SIZE * SIZE, 5.37)], 1)
    return skin(p, np.zeros(len(p)), GENERIC_PLATES, flesh_on=False, hot=hot).reshape(SIZE, SIZE, 3)


def view(parts, tex, size=700):
    """Side view of the model with the skin, simple light (a check by eye, not the game's renderer)."""
    pos = np.concatenate([m["pos"] for m in parts])
    lo, hi = pos.min(0), pos.max(0)
    side = 0 if hi[2] - lo[2] > hi[0] - lo[0] else 2     # look along the thinner horizontal axis
    across = 2 - side
    s = size * 0.92 / max(hi[across] - lo[across], hi[1] - lo[1])
    xy, attr, dep, tri, base = [], [], [], [], 0
    for m in parts:
        xy.append(np.stack([(m["pos"][:, across] - (lo + hi)[across] / 2) * s + size / 2,
                            size / 2 - (m["pos"][:, 1] - (lo + hi)[1] / 2) * s], 1))
        attr.append(np.concatenate([m["uv"], m["nrm"]], 1))
        dep.append(m["pos"][:, side])
        tri.append(m["tri"] + base)
        base += len(m["pos"])
    pic, mask = raster(np.concatenate(xy), np.concatenate(attr), np.concatenate(tri), size, size, np.concatenate(dep))
    px = np.mod((pic[..., :2] * SIZE).astype(int), SIZE)
    light = np.array([0.35, 0.8, 0.5])
    light[[side, across]] = (-0.5, 0.35)
    shade = 0.45 + 1.5 * np.clip((pic[..., 2:] * light).sum(-1), 0, 1)
    out = np.full((size, size, 3), 0.42)
    out[mask] = tex[px[..., 1], px[..., 0]][mask] * shade[mask][:, None]
    return out


def save(name, img):
    path = os.path.join(OUT_DIR, name + ".png")
    cv2.imwrite(path, (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)[..., [2, 1, 0] + ([3] if img.shape[2] == 4 else [])])
    return path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        gens = [pool.submit(generic_skin, hot) for hot in (False, True)]
        skins = {name: [pool.submit(model_skin, body_parts(name), hot) for hot in (False, True)] for name in MODELS}
        files = [(save("cdr_char_none", np.zeros((16, 16, 4))), "BC3_UNORM")]
        rows = []
        for i, sfx in enumerate(("", "_hot")):
            generic = gens[i].result()
            files.append((save("cdr_char" + sfx, generic), "BC1_UNORM"))
            views = []
            for name in MODELS:
                tex, cover = skins[name][i].result()
                print(name + sfx, "UV coverage %.0f%%" % (cover * 100))
                files.append((save("cdr_char_" + name + sfx, tex), "BC1_UNORM"))
                views.append(pool.submit(view, body_parts(name), tex))
            views.append(pool.submit(view, body_parts("bloodsucker"), generic))
            rows.append([v.result() for v in views])
    # top row: first stage, bottom row: hot; last column: the generic skin. Gamma lifted: the skins are nearly black.
    print("preview", save("preview", np.concatenate([np.concatenate(r, 1) for r in rows]) ** 0.8))
    if "dds" in sys.argv:
        os.makedirs(DDS_DIR, exist_ok=True)
        for png, fmt in files:
            subprocess.run([TEXCONV, "-nologo", "-y", "-f", fmt, "-m", "0", "-o", DDS_DIR, png], check=True)


if __name__ == "__main__":
    main()
