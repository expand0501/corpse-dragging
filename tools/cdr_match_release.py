"""Corpse Dragging: the thrown match of the hands' model flies to the body together with the script's flame (cdr_player, table FLAME).

The motion of Animated Campfire Ignition drops the match, with its flame, at the player's feet. Here the match flies on from frame 90 along
the way of the script's flame to a body 3.2 m away (6 m/s, as FLY_SPEED), and the model's own flame stays below the view (its pose of frame 0).
Run:  python cdr_match_release.py <in.ogf> <out.ogf>    (can be run again on its own result)
"""
import struct
import sys
import zlib

MOTION = b"itm_ignit"
MATCH, FLAME = 2, 3     # bones match, lid
FLAME_FROM = 88         # the frame in which the original flame appears
FLY_FROM = 90           # the last row of FLAME is frame 89
STEP = 1e-4             # m, precision of the match's places
# places of the match from FLY_FROM on, relative to its parent bone: solved in Blender for the way above, hands' view 0.6, world view 75
WAY = (
    (0.3336, -0.0083, 0.0614), (0.4932, 0.0202, 0.1979), (0.6439, 0.0505, 0.3411), (0.8076, 0.1823, 0.4306),
    (0.9519, 0.3650, 0.5124), (1.1289, 0.4160, 0.6284), (1.3230, 0.4212, 0.7581), (1.5251, 0.3800, 0.9024),
    (1.7243, 0.3041, 1.0588), (1.9134, 0.2196, 1.2221), (2.0925, 0.1666, 1.3854), (2.2687, 0.1433, 1.5488),
    (2.4461, 0.1150, 1.7178), (2.6248, 0.0818, 1.8923), (2.6734, 0.0720, 1.9406), (2.6734, 0.0720, 1.9406),
)


def chunks(buf, start, end):
    p = start
    while p + 8 <= end:
        cid, size = struct.unpack_from("<II", buf, p)
        yield cid, p + 8, size
        p += 8 + size


def seal(buf, at, size):
    struct.pack_into("<I", buf, at, zlib.crc32(buf[at + 4:at + 4 + size]))


def hold(buf, at, width, count, first, source):
    """Keys at (checksum first): from frame first on the key of frame source."""
    p = at + 4
    assert struct.unpack_from("<I", buf, at)[0] == zlib.crc32(buf[p:p + width * count]), "unknown checksum"
    for f in range(first, count):
        buf[p + f * width:p + (f + 1) * width] = buf[p + source * width:p + (source + 1) * width]
    seal(buf, at, width * count)


def fly(buf, at, count):
    p = at + 4
    scale, zero = struct.unpack_from("<3f", buf, p + 6 * count), struct.unpack_from("<3f", buf, p + 6 * count + 12)
    for f in range(count):
        if f < FLY_FROM:
            v = [k * s + z for k, s, z in zip(struct.unpack_from("<3h", buf, p + 6 * f), scale, zero)]
        else:
            v = WAY[f - FLY_FROM]
        struct.pack_into("<3h", buf, p + 6 * f, *(round(x / STEP) for x in v))
    struct.pack_into("<6f", buf, p + 6 * count, STEP, STEP, STEP, 0, 0, 0)
    seal(buf, at, 6 * count)


def main(src, dst):
    buf = bytearray(open(src, "rb").read())
    motions = next((p, s) for c, p, s in chunks(buf, 0, len(buf)) if c == 14)
    done = 0
    for c, p, s in chunks(buf, motions[0], sum(motions)):
        if c == 0 or not buf[p:p + s].startswith(MOTION + b"\0"):
            continue
        p += len(MOTION) + 1
        count = struct.unpack_from("<I", buf, p)[0]
        assert count == FLY_FROM + len(WAY), count
        p += 4
        for bone in range(4):
            flags = buf[p]
            p += 1
            if bone in (MATCH, FLAME):
                assert flags == 5, flags        # rotations for every frame, places of 16 bit
                first, source = (FLY_FROM, FLY_FROM - 1) if bone == MATCH else (FLAME_FROM, 0)
                hold(buf, p, 8, count, first, source)
                at = p + 4 + 8 * count
                if bone == MATCH:
                    fly(buf, at, count)
                else:
                    hold(buf, at, 6, count, first, source)
                done += 1
            p += 8 if flags & 2 else 4 + 8 * count
            p += 4 + (6 if flags & 4 else 3) * count + 24 if flags & 1 else 12
    assert done == 2, done
    open(dst, "wb").write(buf)


main(*sys.argv[1:3])
