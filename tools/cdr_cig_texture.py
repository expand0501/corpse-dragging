"""Corpse Dragging: texture of the cigarette's end that flies to the body: textures\\cdr\\cdr_cig.dds (u around it, v from the filter's end to the lit end).

Run:  python cdr_cig_texture.py
"""
import os
import subprocess

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DDS_DIR = os.path.join(os.path.dirname(HERE), "src", "gamedata", "textures", "cdr")
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")
OUT = os.path.join(WS, "reports", "cdr-cig")
W, H = 64, 256
# v up to here -> colour: end of the filter, cork paper, its darker rim, white paper, burnt paper, ash and ember
PARTS = ((0.03, (205, 190, 160)), (0.52, (190, 128, 66)), (0.545, (150, 98, 50)), (0.86, (216, 211, 200)), (0.91, (92, 78, 66)), (1.0, (70, 58, 52)))

rng = np.random.default_rng(3)
v = (np.arange(H) + 0.5) / H
wave = 0.012 * np.sin(np.arange(W) / W * 4 * np.pi) + rng.normal(0, 0.004, W)     # the burnt edge isn't straight
img = np.zeros((H, W, 3))
for x in range(W):
    at = np.where(v > 0.7, v + wave[x], v)
    for lim, c in reversed(PARTS): img[at <= lim, x] = c
img[v > 0.99] = PARTS[-1][1]
img *= 1 + rng.normal(0, 0.03, (H, W, 1))
spots = (rng.random((H, W)) > 0.985) & (v[:, None] > 0.05) & (v[:, None] < 0.5)
img[spots] *= 0.8                                                                  # the cork's grain
glow = (v[:, None] > 0.94) * (rng.random((H, W)) > 0.45)
img = np.where(glow[..., None] > 0, (235, 92, 24), img)
os.makedirs(OUT, exist_ok=True); png = os.path.join(OUT, "cdr_cig.png")
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(png)
subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC1_UNORM", "-m", "0", "-o", DDS_DIR, png], check=True)
