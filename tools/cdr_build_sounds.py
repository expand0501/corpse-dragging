# Corpse Dragging: cuts the mod's sounds out of CC0 recordings (Freesound) and writes them as game sounds (ogg vorbis, mono, 44.1 kHz, X-Ray sound comment).
# Run from the workspace root (Blender brings numpy and the ogg writer), then "-- <folder with the recordings> <gamedata\sounds folder> [preview.wav]":
#   external\blender\blender.exe -b --factory-startup --python mods\corpse-dragging\tools\cdr_build_sounds.py -- "D:\Gamma Files\Sounds" mods\corpse-dragging\src\gamedata\sounds
# The first sample of every file is the start of the event: cdr_bury (CUES) plays it at the ms of the motion, cdr_sound the others.
import glob, os, struct, sys, tempfile
import numpy as np
import aud

SR = 44100
DIG1, DIG2, STAB, BRICK = "384361", "384362", "503672", "325268"
DRAG, FALL, FUEL, MATCH, CATCH, FIRE = "380699", "504626", "464577", "423811", "186374", "563766"
# kind: loudness (highest RMS over 30 ms), low cut (Hz), fade in, fade out (ms), cuts (recording, from, to in s; "hit" = from is moved to the attack found there)
SOUNDS = {
    "stab": (0.22, 90, 3, 90, [(STAB, 1.44, 1.85, "hit"), (STAB, 2.80, 3.20, "hit"), (STAB, 3.98, 4.38, "hit"), (STAB, 5.18, 5.58, "hit"), (STAB, 7.36, 7.76, "hit")]),
    "lift": (0.10, 90, 5, 60, [(DIG1, 5.43, 5.74), (DIG1, 9.785, 9.99), (DIG1, 13.85, 14.03), (DIG1, 21.90, 22.10)]),
    # the earth slides off the spade, then falls: in the recordings 0.35-0.5 s apart, as in the game (LAND_MS)
    "throw": (0.09, 120, 15, 60, [(DIG1, 3.34, 3.72), (DIG2, 3.56, 3.91), (DIG2, 7.55, 7.98), (DIG2, 19.78, 20.14)]),
    "land": (0.16, 60, 4, 110, [(DIG1, 3.735, 4.12), (DIG1, 8.305, 8.68), (DIG1, 12.19, 12.58), (DIG2, 8.055, 8.50), (DIG2, 20.185, 20.62), (DIG2, 23.785, 24.32)]),
    "pat": (0.20, 50, 2, 50, [(BRICK, 1.0, 1.145, "hit"), (BRICK, 2.51, 2.72, "hit")]),
    "fall": (0.24, 45, 3, 120, [(FALL, 0.415, 0.86, "hit")]),  # after 0.88 s: steps
    "strike": (0.09, 200, 2, 300, [(MATCH, 0.03, 0.90, "hit")]),
    "catch": (0.16, 40, 8, 500, [(CATCH, 1.32, 2.5)]),
}
# Longer than the recording's good part: overlapping pieces from random places of it, evened out in loudness. kind: loudness (RMS), low cut, seconds, piece (s), (recording, from, to), loop
TEXTURES = {
    "drag": (0.07, 80, 6.0, 0.30, (DRAG, 2.33, 2.88), True),
    "fuel": (0.05, 90, 2.7, 0.45, (FUEL, 0.66, 1.66), False),  # as long as the stream, then the recording's own last drops
}
LOOPS = {"fire": (0.035, 60, 16.0, 0.8, (FIRE, 8.0))}  # loudness, low cut, seconds, crossfade, (recording, from)
FUEL_TAIL = (1.55, 2.6)
MIN_DIST, MAX_DIST, VOLUME, GAME_TYPE, AI_DIST = 2.0, 40.0, 1.0, 0, 1.0  # game type 0: no NPC reacts to it


def read_wav(path):
    b, i, fmt, data = open(path, "rb").read(), 12, None, None
    while i + 8 <= len(b):
        key, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if key == b"fmt ":
            fmt = struct.unpack("<HHIIHH", b[i + 8:i + 24])
        elif key == b"data":
            data = b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    ch, rate, bits = fmt[1], fmt[2], fmt[5]
    if bits == 16:
        x = np.frombuffer(data[:len(data) // 2 * 2], "<i2") / 32768.0
    elif bits == 24:
        r = np.frombuffer(data[:len(data) // 3 * 3], np.uint8).reshape(-1, 3).astype(np.int32)
        x = (((r[:, 0] | r[:, 1] << 8 | r[:, 2] << 16) << 8) >> 8) / 8388608.0
    else:
        sys.exit("%s: %d bits" % (path, bits))
    return x[:len(x) // ch * ch].reshape(-1, ch).mean(1), rate


def low_cut_and_rate(x, rate, cut):
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / rate)
    s = np.fft.rfft(x) / np.sqrt(1 + (cut / np.maximum(f, 1e-3)) ** 6)
    m = int(round(n * SR / rate))
    out = np.zeros(m // 2 + 1, complex)
    k = min(len(s), len(out))
    out[:k] = s[:k]
    return np.fft.irfft(out, m) * m / n


def cut_out(rec, a, b, hit, loud, cut, fade_in, fade_out):
    x, rate = rec
    pad = 0.2  # s, so that the filter's edges are thrown away
    a0 = max(0, a - pad)
    y = low_cut_and_rate(x[int(a0 * rate):int((b + pad) * rate)], rate, cut)
    y = y[int((a - a0) * SR):int((b - a0) * SR)]
    if hit:
        first = np.argmax(np.abs(y) > 0.15 * np.abs(y).max())
        y = y[max(0, first - int(0.003 * SR)):]
    w = min(len(y), int(0.03 * SR))
    rms = np.sqrt(np.convolve(y * y, np.ones(w) / w, "valid").max())
    y = y * loud / rms
    y = soft(y)  # peaks bent, not cut
    n = int(fade_in / 1000 * SR)
    y[:n] *= np.linspace(0, 1, n)
    n = min(len(y), int(fade_out / 1000 * SR))
    y[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    return y


def rms_of(x):
    return np.sqrt(np.mean(x * x))


def soft(y):
    return np.where(np.abs(y) > 0.6, np.sign(y) * (0.6 + 0.35 * np.tanh((np.abs(y) - 0.6) / 0.35)), y)


def even(y, win=0.08, floor=0.25):
    """The slow swell of the recording taken out; quiet places are lifted 4 times at most."""
    w = int(win * SR)
    e = np.sqrt(np.convolve(y * y, np.hanning(w) / np.hanning(w).sum(), "same"))
    return y / np.maximum(e, floor * e.max())


def texture(kind, recs):
    loud, cut, length, piece, (key, a, b), loop = TEXTURES[kind]
    x, rate = recs[key]
    part = low_cut_and_rate(x[int((a - 0.2) * rate):int((b + 0.2) * rate)], rate, cut)[int(0.2 * SR):int((b - a + 0.2) * SR)]
    part = even(part)
    n, hop = int(piece * SR) // 2 * 2, int(piece * SR) // 2
    count = int(round(length * SR / hop))
    total, rng = count * hop, np.random.default_rng(5)
    y, win, last = np.zeros(total + n), np.sin(np.linspace(0, np.pi, n)), -1
    for i in range(count):
        while True:  # not the place just used
            at = rng.integers(0, len(part) - n)
            if last < 0 or abs(at - last) > 0.03 * SR:
                break
        last = at
        y[i * hop:i * hop + n] += part[at:at + n] * win * rng.uniform(0.75, 1.15)
    if loop:
        y[:n] += y[total:total + n]
        y = y[:total]
        return soft(y * loud / rms_of(y))
    y = y[:total]
    y *= loud / rms_of(y)
    y[:int(0.12 * SR)] *= np.linspace(0, 1, int(0.12 * SR))
    ta, tb = FUEL_TAIL
    tail = low_cut_and_rate(x[int((ta - 0.2) * rate):int((tb + 0.2) * rate)], rate, cut)[int(0.2 * SR):int((tb - ta + 0.2) * SR)]
    fade = int(0.2 * SR)
    tail = tail * loud / rms_of(tail[:fade])
    tail[:fade] *= np.sin(np.linspace(0, np.pi / 2, fade))
    tail[-fade:] *= np.linspace(1, 0, fade)
    y[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))
    out = np.zeros(total - fade + len(tail))
    out[:total] += y
    out[total - fade:] += tail
    return soft(out)


def loop_cut(kind, recs):
    loud, cut, length, cross, (key, a) = LOOPS[kind]
    x, rate = recs[key]
    n, c = int(length * SR), int(cross * SR)
    y = low_cut_and_rate(x[int((a - 0.2) * rate):int((a + length + cross + 0.4) * rate)], rate, cut)[int(0.2 * SR):][:n + c]
    t = np.linspace(0, np.pi / 2, c)
    y[:c] = y[:c] * np.sin(t) + y[n:n + c] * np.cos(t)  # the end runs on into the start
    y = y[:n]
    return soft(y * loud / rms_of(y))


def write_wav(path, x):
    d = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    open(path, "wb").write(b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, SR, SR * 2, 2, 16) + b"data" + struct.pack("<I", len(d)) + d)


CRC = []
for i in range(256):
    r = i << 24
    for _ in range(8):
        r = ((r << 1) ^ 0x04C11DB7 if r & 0x80000000 else r << 1) & 0xFFFFFFFF
    CRC.append(r)


def page(flags, granule, serial, seq, lacing, body):
    p = bytearray(b"OggS\0" + struct.pack("<BqIII", flags, granule, serial, seq, 0) + bytes([len(lacing)]) + bytes(lacing) + body)
    r = 0
    for c in p:
        r = ((r << 8) & 0xFFFFFFFF) ^ CRC[(r >> 24) ^ c]
    p[22:26] = struct.pack("<I", r)
    return bytes(p)


def set_comment(path):
    """The engine reads distances and volume from the first vorbis comment (SoundRender_Source_loader.cpp, version 3)."""
    b, i, pages = open(path, "rb").read(), 0, []
    while i < len(b):
        assert b[i:i + 4] == b"OggS"
        flags, granule, serial = struct.unpack("<BqI", b[i + 5:i + 18])
        n = b[i + 26]
        lacing = list(b[i + 27:i + 27 + n])
        start = i + 27 + n
        pages.append((flags, granule, serial, lacing, b[start:start + sum(lacing)]))
        i = start + sum(lacing)
    packets, now, used = [], b"", 0
    for _, _, _, lacing, body in pages:  # the three header packets end with a page (vorbis over ogg)
        at = 0
        for v in lacing:
            now += body[at:at + v]
            at += v
            if v < 255:
                packets.append(now)
                now = b""
        used += 1
        if len(packets) >= 3:
            break
    assert len(packets) == 3 and packets[1][:7] == b"\x03vorbis" and packets[2][:7] == b"\x05vorbis"
    text = struct.pack("<IfffIf", 3, MIN_DIST, MAX_DIST, VOLUME, GAME_TYPE, AI_DIST)
    vendor = b"cdr_build_sounds"
    packets[1] = b"\x03vorbis" + struct.pack("<I", len(vendor)) + vendor + struct.pack("<II", 1, len(text)) + text + b"\x01"
    serial, lacing = pages[0][2], []
    for p in packets[1:]:
        lacing += [255] * (len(p) // 255) + [len(p) % 255]
    body, out, seq, at, fresh = packets[1] + packets[2], [page(2, 0, serial, 0, [len(packets[0])], packets[0])], 1, 0, True
    while lacing:
        part, lacing = lacing[:255], lacing[255:]
        out.append(page(0 if fresh else 1, 0 if part[-1] < 255 or min(part) < 255 else -1, serial, seq, part, body[at:at + sum(part)]))
        at, seq, fresh = at + sum(part), seq + 1, part[-1] < 255
    for flags, granule, _, lac, bod in pages[used:]:
        out.append(page(flags, granule, serial, seq, lac, bod))
        seq += 1
    open(path, "wb").write(b"".join(out))


def load(src, key):
    path = glob.glob(os.path.join(src, key + "__*"))[0]
    if path.endswith(".wav"):
        return read_wav(path)
    s = aud.Sound(path)
    return s.data().mean(1).astype(float), int(s.specs[0])


def encode(folder, name, y):
    tmp = os.path.join(tempfile.gettempdir(), "cdr_sound.wav")
    out = os.path.join(folder, "cdr_%s.ogg" % name)
    write_wav(tmp, y)
    aud.Sound(tmp).write(out, SR, 1, aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 128000)
    os.remove(tmp)
    set_comment(out)
    back = aud.Sound(out)
    z = back.data()[:, 0]
    print("SOUND %-12s %.3f s, read back %.3f s %s, peak %.2f, RMS %.3f, first 5 %% of the peak at %.0f ms, step at the loop %.3f, %d bytes" % (
        name, len(y) / SR, len(z) / SR, back.specs, np.abs(z).max(), rms_of(z), np.argmax(np.abs(z) > 0.05 * np.abs(z).max()) / SR * 1000, abs(z[0] - z[-1]), os.path.getsize(out)))


def main():
    src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
    preview = sys.argv[sys.argv.index("--") + 3:]
    folder = os.path.join(dst, "cdr")
    os.makedirs(folder, exist_ok=True)
    keys = {c[0] for v in SOUNDS.values() for c in v[4]} | {v[4][0] for v in TEXTURES.values()} | {v[4][0] for v in LOOPS.values()}
    recs, made = {k: load(src, k) for k in sorted(keys)}, {}
    for kind, (loud, cut, fi, fo, cuts) in SOUNDS.items():
        made[kind] = [cut_out(recs[c[0]], c[1], c[2], len(c) > 3, loud, cut, fi, fo) for c in cuts]
    for kind in TEXTURES:
        made[kind] = [texture(kind, recs)]
    for kind in LOOPS:
        made[kind] = [loop_cut(kind, recs)]
    for kind, list_ in made.items():
        for i, y in enumerate(list_, 1):
            encode(folder, "%s_%d" % (kind, i), y)
    if preview:  # a drag (slow, stop, fast) of 8 s, a landing, then the fuel, match and fire at the times of the motions
        t = np.zeros(int(SR * 36))

        def add(at, y):
            s = int(at * SR)
            y = y[:len(t) - s]
            t[s:s + len(y)] += y

        n = 8 * SR
        speed = np.interp(np.arange(n) / SR, [0, 0.4, 3.2, 3.5, 4.2, 4.6, 7.6, 8], [0, 0.45, 0.45, 0, 0, 1, 1, 0])
        add(0, np.resize(made["drag"][0], n) * speed)
        add(9.5, made["fall"][0])
        add(12.0, made["fuel"][0])
        add(18.6, made["strike"][0])
        add(20.3, made["catch"][0])
        fire = made["fire"][0][:int(15 * SR)].copy()
        fire[-2 * SR:] *= np.linspace(1, 0, 2 * SR)
        add(20.3, fire)
        write_wav(preview[0], t)


main()
