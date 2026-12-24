"""Contact sheet and GIF of the frames cdr_build_cross.py wrote. python cdr_cross_sheet.py [frame ...] -> external\\out\\cross\\cross_sheet.jpg, cross.gif"""
import os, sys
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "external", "out", "cross")
FR = [int(x) for x in sys.argv[1:]] or [0, 12, 21, 24, 30, 36, 42, 51, 63, 69, 78, 105, 132, 153, 162, 189, 219, 231, 285, 374 // 3 * 3]
img = lambda v, f: Image.open(os.path.join(OUT, "f_%s_%03d.png" % (v, f))).convert("RGB")
rows = [FR[i:i + 10] for i in range(0, len(FR), 10)]
W, H = 250, 290
sheet = Image.new("RGB", (W * 10, H * 5 * len(rows)))
for i, row in enumerate(rows):
    for c, f in enumerate(row):
        for j, v in enumerate(("side", "front", "back", "hands", "left")):
            im = img(v, f).resize((W, H)); ImageDraw.Draw(im).text((6, 4), "%.1f s (%d)" % (f / 30, f), fill="white")
            sheet.paste(im, (c * W, (i * 5 + j) * H))
sheet.save(os.path.join(OUT, "cross_sheet.jpg"), quality=88)
gif = []
for f in range(0, 375, 3):
    im = Image.new("RGB", (1140, 440))
    for c, v in enumerate(("side", "front", "back")): im.paste(img(v, f), (c * 380, 0))
    ImageDraw.Draw(im).text((8, 6), "%.1f s" % (f / 30), fill="white"); gif.append(im.quantize(64))
gif[0].save(os.path.join(OUT, "cross.gif"), save_all=True, append_images=gif[1:], duration=100, loop=0)
