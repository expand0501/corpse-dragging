"""Corpse Dragging: external\\out\\shovel\\<motion>_NNN.npy (cdr_build_shovel.py -- movie) -> one GIF per motion (right side, front, back), 15 pictures a second."""
import glob
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "external", "out", "shovel")
for name in ("cdr_take_0", "cdr_stow_0"):
    im = [Image.fromarray(np.load(f)) for f in sorted(glob.glob(os.path.join(OUT, name + "_*.npy")))]
    if im: im[0].save(os.path.join(OUT, name + ".gif"), save_all=True, append_images=im[1:] + [im[-1]] * 10, duration=67, loop=0)
