"""Corpse Dragging: minimal reader of .ogf models (read only): submeshes with texture, shader, vertices, UVs, triangles.

Run:  python cdr_ogf.py <model.ogf> [...]   -> lists the submeshes of each model
"""
import struct
import sys

import numpy as np


def chunks(buf):
    p, out = 0, []
    while p + 8 <= len(buf):
        cid, size = struct.unpack_from("<II", buf, p)
        out.append((cid & 0x7FFFFFFF, buf[p + 8:p + 8 + size]))
        p += 8 + size
    return out


def vertices(data):
    fmt, count = struct.unpack_from("<II", data, 0)
    links = {0x12071980: 1, 0x240E3300: 2}.get(fmt, fmt)
    body = data[8:]
    stride = len(body) // count
    # offsets of position / normal / uv per link count (engine SkeletonX: vertBoned1W .. 4W)
    head = {1: 0, 2: 4, 3: 6, 4: 8}[links]
    arr = np.frombuffer(body[:stride * count], dtype=np.uint8).reshape(count, stride)
    pos = arr[:, head:head + 12].copy().view("<f4")
    nrm = arr[:, head + 12:head + 24].copy().view("<f4")
    uv_at = {1: 48, 2: 4 + 48 + 4, 3: 6 + 48 + 8, 4: 8 + 48 + 12}[links]
    uv = arr[:, uv_at:uv_at + 8].copy().view("<f4")
    return pos, nrm, uv


def submeshes(path):
    top = dict(chunks(open(path, "rb").read()))
    kids = [c for _, c in chunks(top[9])] if 9 in top else [open(path, "rb").read()]
    out = []
    for i, kid in enumerate(kids):
        c = dict(chunks(kid))
        tex, sh = c[2].split(b"\0")[:2]
        m = {"id": i + 1, "texture": tex.decode("latin-1"), "shader": sh.decode("latin-1")}
        if 3 in c and 4 in c:
            m["pos"], m["nrm"], m["uv"] = vertices(c[3])
            n = struct.unpack_from("<I", c[4], 0)[0]
            m["tri"] = np.frombuffer(c[4], "<u2", n, 4).reshape(-1, 3).astype(int)
            if 6 in c:  # progressive mesh: the first window is the full detail
                cnt = struct.unpack_from("<5I", c[6], 0)[4]
                if cnt:
                    off, tris, _ = struct.unpack_from("<IHH", c[6], 20)
                    m["tri"] = m["tri"][off // 3:off // 3 + tris]
        out.append(m)
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p.replace("\\", "/").split("/")[-1])
        for m in submeshes(p):
            print("  ", m["id"], m["texture"], "|", m["shader"], "| verts", len(m.get("pos", [])), "tris", len(m.get("tri", [])),
                  "| uv", np.round([*m["uv"].min(0), *m["uv"].max(0)], 2).tolist() if "uv" in m else "-")
