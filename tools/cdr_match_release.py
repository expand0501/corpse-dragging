"""Corpse Dragging: the thrown match leaves the hands' model where the script's flying flame takes over (cdr_player, table FLAME).

The motion of Animated Campfire Ignition drops the match, with its flame, at the player's feet. From RELEASE on the match goes back into
the closed box and the flame below the view: both take their pose of frame 0.
Run:  python cdr_match_release.py <in.ogf> <out.ogf>
"""
import struct
import sys
import zlib

RELEASE = 94        # first frame without the match; the last row of FLAME is frame 93
BONES = (2, 3)      # match, lid (= the flame)
MOTION = b"itm_ignit"


def chunks(buf, start, end):
    p = start
    while p + 8 <= end:
        cid, size = struct.unpack_from("<II", buf, p)
        yield cid, p + 8, size
        p += 8 + size


def hold_first(buf, at, width, count):
    """Keys at (crc first): from RELEASE on the first key. Returns the place after them."""
    p = at + 4
    crc = struct.unpack_from("<I", buf, at)[0]
    assert crc == zlib.crc32(buf[p:p + width * count]), "unknown checksum"
    for f in range(RELEASE, count):
        buf[p + f * width:p + (f + 1) * width] = buf[p:p + width]
    struct.pack_into("<I", buf, at, zlib.crc32(buf[p:p + width * count]))


def main(src, dst):
    buf = bytearray(open(src, "rb").read())
    motions = next((p, s) for c, p, s in chunks(buf, 0, len(buf)) if c == 14)
    done = 0
    for c, p, s in chunks(buf, motions[0], sum(motions)):
        if c == 0 or not buf[p:p + s].startswith(MOTION + b"\0"):
            continue
        end = p + s
        p += len(MOTION) + 1
        count = struct.unpack_from("<I", buf, p)[0]
        p += 4
        bone = 0
        while p < end:
            flags = buf[p]
            p += 1
            if flags & 2:       # one rotation for all frames
                p += 8
            else:
                if bone in BONES:
                    hold_first(buf, p, 8, count)
                p += 4 + 8 * count
            if flags & 1:       # places: 16 bit or 8 bit
                width = 6 if flags & 4 else 3
                if bone in BONES:
                    hold_first(buf, p, width, count)
                    done += 1
                p += 4 + width * count + 24
            else:
                p += 12
            bone += 1
    assert done == len(BONES), done
    open(dst, "wb").write(buf)


main(*sys.argv[1:3])
