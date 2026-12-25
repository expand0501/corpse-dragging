"""Corpse Dragging: build the burial motions cdr_dig_0 (one stroke with the shovel, first pose = last), cdr_pat_0 (two pats on the mound) and cdr_mourn_0
(stands with the shovel, head bowed). Reference: Expand's clip of a digging man (2026-12-23), phase table in docs\\notes.md "Dig from the clip".

Two frames: the keys are in the DIGGER's frame (+Y = where his feet point, +X = his right); the finished pose is turned by FACE, because the clip's man
throws to his left and the body lies straight ahead of the NPC (+Y of the motion).

Hands, as in the clip. Pressing: both hands on the upright shaft from the side, thumbs up. Then the right hand turns over the end of the shaft (thumb toward the
blade), after that the left one takes the shaft from below (thumb toward the blade): lever, lift, throw. On the way back both change again. One hand always
holds the shovel: SWAPS lists when the attachment has to change its bone (cdr_bury.script), with the offset on each.

Nothing about the arms is tuned by hand: solve() chooses the place of the palm around the shaft and the elbow for the straightest wrist (dynamic programming).

Run (portable Blender in F:\\Claude Code\\external):
  blender.exe --background --python cdr_build_dig.py            -> preview sheets in external\\out\\dig
  blender.exe --background --python cdr_build_dig.py -- export  -> also external\\out\\dig\\stalker_bandit1a.omf
  ... -- dig nopics overlap   -> how near shovel, hands and forearms come to trunk, thighs and head (mm inside, per frame)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdr_rig import *
from mathutils import Quaternion

SHOVEL = os.path.join(EXT, "unpacked", "anomaly", "meshes", "dynamics", "workshop_room", "lopata.ogf")
SOIL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "gamedata", "meshes", "dynamics", "cdr", "cdr_soil.ogf")
OUT = os.path.join(EXT, "out", "dig")
os.makedirs(OUT, exist_ok=True)
SCALE = 0.75                           # 1.46 m long, as in the clip
TOP = 1.37                             # m from the tip of the blade: the right hand
FACE = -65                             # degrees: the digger's frame in the motion's frame
FIST = ("norm_torso_10_idle_1", 40, 0.8)
SHAFT = (-0.046, -0.062, 0.084, 0.030)  # left hand: slant toward the fingers and the palm side, m along the fingers, m under the palm
HINGE = {"r": Vector((0.382, -0.001, 0.921)).normalized(), "l": Vector((0.251, 0.002, -0.967)).normalized()}
SHOULDER = (0.320, 0.077)              # m on the blade: its upper edge from the tip, middle of the boot beside the shaft
SOLE = Vector((0, 0.065, -0.133))      # from the ankle to the middle of the sole, foot straight
EARLY = 5                              # frames before the right hand opens the shovel goes to the left one: the script may be late
LEAD = 3                               # frames the hips are ahead of trunk and hands
HIP = 0.6                              # share of the lean that comes from the hips
EARTH = (-0.7, 0.7, 0.1)               # the side of the blade that carries the earth while it is pressed in
RIGHT_FOOT = (0.17, -0.05, -22)        # ankle right, forward, degrees the toes point left
NEAR, WIDE = (-0.17, 0.02, 14), (-0.29, 0.07, 22)   # left foot: beside the blade; for the lift

# frame, hips (right, forward, down), hips yaw, lean, chest yaw (+ = left), tip of the blade, a point the shaft goes through (its handle), earth side, left hand (m from the tip), roll of the blade (degrees, optional)
DIG_KEYS = [
    (0, (0.03, 0.0, 0.03), 0, 9, -6, (-0.13, 0.47, 0.07), (0.19, 0.29, 1.38), EARTH, 0.98, 0),
    (16, (0.03, 0.0, 0.04), 0, 13, -6, (-0.22, 0.45, 0.0), (0.15, 0.30, 1.32), EARTH, 1.0, 0),
    (26, (0.07, 0.0, 0.04), 0, 13, -6, (-0.22, 0.45, 0.0), (0.15, 0.30, 1.32), EARTH, 1.0, 0),
    (42, (0.06, 0.01, 0.05), 2, 14, -6, (-0.22, 0.45, -0.02), (0.15, 0.30, 1.30), EARTH, 1.0, 0),
    (58, (0.0, 0.05, 0.07), 4, 22, -6, (-0.22, 0.45, -0.10), (0.14, 0.32, 1.22), EARTH, 1.06, 0),
    (70, (-0.02, 0.07, 0.12), 4, 30, -10, (-0.22, 0.45, -0.19), (0.14, 0.34, 1.13), EARTH, 1.12, 0),
    (86, (0.01, 0.03, 0.12), 2, 33, -14, (-0.22, 0.45, -0.19), (0.19, 0.30, 1.12), EARTH, 1.12, 0),
    (106, (0.0, -0.07, 0.19), -6, 54, -30, (-0.24, 0.49, -0.17), (0.45, 0.14, 0.78), (-0.6, 0.45, 0.6), 1.12, 16),
    (112, (0.0, -0.07, 0.19), -6, 54, -30, (-0.24, 0.49, -0.17), (0.455, 0.14, 0.765), (-0.6, 0.45, 0.6), 1.12, 16),
    (123, (0.0, -0.12, 0.21), -6, 60, -32, (-0.27, 0.54, -0.12), (0.48, 0.15, 0.68), (-0.5, 0.35, 0.75), 1.08, 8),
    (132, (0.01, -0.15, 0.20), -4, 60, -28, (-0.33, 0.55, -0.05), (0.45, 0.12, 0.75), (-0.45, 0.25, 0.9), 0.99, -8),
    (140, (0.02, -0.13, 0.16), -4, 53, -24, (-0.45, 0.54, 0.06), (0.44, 0.10, 0.83), (-0.4, 0.2, 1.0), 0.95, -12),
    (152, (0.05, -0.07, 0.08), -4, 34, -20, (-0.63, 0.47, 0.26), (0.42, 0.06, 0.95), (-0.3, 0.1, 1.0), 0.90, 4),
    (164, (0.07, -0.03, 0.05), -4, 18, -20, (-0.74, 0.41, 0.42), (0.42, 0.14, 0.98), (-0.2, 0.1, 1.0), 0.87, 24),
    (175, (-0.02, 0.01, 0.05), 12, 15, 10, (-1.04, 0.50, 0.62), (0.22, 0.15, 0.98), (-0.1, 0.3, 1.0), 0.84, 18),
    (182, (-0.09, 0.03, 0.05), 22, 14, 28, (-1.15, 0.62, 0.79), (0.16, 0.24, 1.02), (0.0, 0.6, 0.9), 0.84, 34),
    (193, (-0.08, 0.02, 0.05), 20, 13, 24, (-1.10, 0.57, 0.70), (0.13, 0.17, 1.01), (0.0, 0.7, 0.8), 0.84, 40),
    (204, (-0.03, 0.0, 0.04), 12, 12, 8, (-0.88, 0.50, 0.46), (0.14, 0.16, 1.04), (-0.2, 0.4, 0.95), 0.84, 0),
    (217, (0.02, 0.0, 0.03), 4, 10, -2, (-0.50, 0.48, 0.22), (0.22, 0.27, 1.27), (-0.6, 0.6, 0.5), 0.84, 0),
    (223, (0.025, 0.0, 0.03), 2, 10, -4, (-0.37, 0.475, 0.17), (0.21, 0.28, 1.33), (-0.65, 0.65, 0.35), 0.84, 0),
    (231, (0.03, 0.0, 0.03), 0, 9, -6, (-0.24, 0.47, 0.12), (0.20, 0.29, 1.38), (-0.7, 0.7, 0.2), 0.96, 0),
    (245, (0.03, 0.0, 0.03), 0, 9, -6, (-0.13, 0.47, 0.07), (0.19, 0.29, 1.38), EARTH, 0.98, 0),
]
STAB, THROW, LOAD = 48, 178, 118                  # frames, 30 per second: the foot drives the blade in, the earth leaves it
# left foot of the dig: leaves the ground, stands on the blade, leaves it, is on the ground again (wide); steps back to its first place
STEP, STEP_BACK = (20, 38, 82, 105), (208, 226)
# changes of grip: hand, from, to (frame)
DIG_GRIPS = (("r", 89, 107), ("l", 113, 131), ("r", 202, 217), ("l", 223, 237))
PAT_KEYS = [
    (0, (0.03, 0.0, 0.03), 0, 9, -6, (-0.13, 0.47, 0.07), (0.19, 0.29, 1.38), EARTH, 0.98, 0),
    (14, (0.03, 0.0, 0.03), 0, 10, -8, (-0.18, 0.47, 0.09), (0.21, 0.27, 1.34), EARTH, 1.04, 0),
    (40, (0.05, -0.04, 0.05), -4, 18, -20, (-0.58, 0.44, 0.24), (0.37, 0.12, 0.99), (-0.3, 0.2, 0.9), 1.04, 0),
    (47, (0.05, -0.04, 0.05), -4, 18, -19, (-0.66, 0.44, 0.31), (0.38, 0.13, 0.995), (-0.26, 0.16, 0.95), 1.04, 4),
    (58, (0.05, -0.03, 0.05), -4, 17, -18, (-0.80, 0.44, 0.44), (0.40, 0.14, 1.00), (-0.2, 0.1, 1.0), 0.90, 10),
    (68, (-0.02, 0.0, 0.05), 12, 14, 8, (-1.03, 0.52, 0.62), (0.21, 0.20, 1.02), (-0.1, 0.2, 1.0), 0.96, 14),
    (75, (-0.07, 0.03, 0.12), 14, 30, 10, (-1.10, 0.56, 0.34), (0.17, 0.22, 0.88), (-0.1, 0.2, 1.0), 0.96, 14),
    (79, (-0.07, 0.03, 0.12), 14, 30, 10, (-1.10, 0.56, 0.34), (0.17, 0.22, 0.88), (-0.1, 0.2, 1.0), 0.96, 14),
    (90, (-0.02, 0.0, 0.05), 12, 14, 8, (-1.02, 0.48, 0.62), (0.21, 0.19, 1.02), (-0.1, 0.2, 1.0), 0.96, 14),
    (97, (-0.07, 0.03, 0.12), 14, 30, 8, (-1.08, 0.48, 0.34), (0.17, 0.20, 0.88), (-0.1, 0.2, 1.0), 0.96, 14),
    (101, (-0.07, 0.03, 0.12), 14, 30, 8, (-1.08, 0.48, 0.34), (0.17, 0.20, 0.88), (-0.1, 0.2, 1.0), 0.96, 14),
    (114, (-0.02, 0.0, 0.04), 10, 12, 6, (-0.86, 0.49, 0.46), (0.17, 0.20, 1.06), (-0.2, 0.4, 0.95), 0.96, 8),
    (132, (0.02, 0.0, 0.03), 4, 10, -2, (-0.46, 0.48, 0.22), (0.22, 0.27, 1.27), (-0.6, 0.6, 0.5), 0.96, 0),
    (146, (0.03, 0.0, 0.03), 0, 9, -6, (-0.22, 0.47, 0.12), (0.20, 0.29, 1.38), (-0.7, 0.7, 0.2), 0.96, 0),
    (158, (0.03, 0.0, 0.03), 0, 9, -6, (-0.13, 0.47, 0.07), (0.19, 0.29, 1.38), EARTH, 0.98, 0),
]
PATS = (75, 97)
PAT_GRIPS = (("r", 25, 41), ("l", 47, 61), ("r", 115, 130), ("l", 136, 150))
MOURN_KEYS = [
    (0, (0.03, 0.0, 0.03), 0, 9, -6, (-0.13, 0.47, 0.07), (0.19, 0.29, 1.38), EARTH, 0.98, 0),
    (18, (0.0, 0.0, 0.04), 0, 9, -6, (-0.10, 0.46, 0.11), (0.17, 0.29, 1.40), EARTH, 0.98, 0),
    (36, (0.0, 0.0, 0.02), 0, 9, -5, (-0.08, 0.45, 0.0), (0.15, 0.30, 1.32), EARTH, 1.06, 0),
    (70, (0.01, 0.0, 0.025), 0, 12, -5, (-0.08, 0.45, 0.0), (0.15, 0.30, 1.32), EARTH, 1.06, 0),
    (106, (0.015, 0.0, 0.02), 0, 11, -5, (-0.08, 0.45, 0.0), (0.15, 0.30, 1.32), EARTH, 1.06, 0),
    (120, (0.01, 0.0, 0.02), 0, 9, -5, (-0.08, 0.45, 0.0), (0.15, 0.30, 1.32), EARTH, 1.06, 0),
]
MOURN_TURN, MOURN_FACE = ((4, 18), (18, 32)), -25      # he turns to the grave: left foot, right foot (frames), then stands like this
def room(keys, first, last, blade, handle):
    """Blade and handle m forward between two poses: room for vests (Expand 2026-12-24). First and last pose stay: all three motions share them."""
    for i, k in enumerate(keys):
        if first < k[0] < last: keys[i] = k[:5] + ((k[5][0], k[5][1] + blade, k[5][2]), (k[6][0], k[6][1] + handle, k[6][2])) + k[7:]


room(DIG_KEYS, 0, 223, 0.05, 0.10)
for a_, b_, x_, y_ in ((14, 50, 0.02, 0.03), (50, 110, 0.07, 0.11), (110, 158, 0.06, 0.10)): room(PAT_KEYS, a_, b_, x_, y_)
def tune(keys, frames, low=None, lean=0, yaw=0, blade=0, handle=0):
    """Changes the poses at these frames: the left hand's place on the shaft (m from the tip), degrees more lean and chest yaw, m forward for blade and handle."""
    for i, k in enumerate(keys):
        if k[0] in frames: keys[i] = k[:3] + (k[3] + lean, k[4] + yaw, (k[5][0], k[5][1] + blade, k[5][2]), (k[6][0], k[6][1] + handle, k[6][2]), k[7], k[8] if low is None else low) + k[9:]


# Since room() the left arm did not reach its grip while the shovel hangs on it: the shovel slid and jumped up to 23 mm at the change of hands (run 20261224-152039).
# Lines "REACH" (mode `reach`) and "JUMP" must stay near 0.
TUNE = """
tune(DIG_KEYS, (106, 112), lean=4, yaw=-4)
tune(DIG_KEYS, (164, 175, 182, 193, 204, 217, 223), low=0.92)
tune(DIG_KEYS, (204, 217, 223), yaw=-5, handle=-0.02)
tune(PAT_KEYS, (68, 75, 79, 90, 97, 101, 114, 132), low=1.03)
tune(PAT_KEYS, (114, 132), yaw=-2, lean=2)
"""
exec(next((a_[4:] for a_ in sys.argv if a_.startswith("try=")), TUNE))   # "try=tune(DIG_KEYS, (217, 223), low=0.9)": other values for one run
held = {}


def delta(name):
    return P[name].matrix.to_3x3() @ REST[name].transposed()


JOINTS = [["bip01_%%s_finger%d%s" % (k, e) for e in ("", "1", "2")] for k in range(3)]
MIRROR = Matrix.Diagonal((-1, 1, 1))
use(bpy.data.actions[FIST[0]]); bpy.context.scene.frame_set(FIST[1]); bpy.context.view_layer.update()
FINGERS = {}                           # joint -> rotation off the hand (left hand)
for row in JOINTS:
    before = delta("bip01_l_hand"); acc = Matrix.Identity(3)
    for k, j in enumerate(row):
        now = delta(j % "l")
        ax, an = (before.transposed() @ now).to_quaternion().to_axis_angle()
        an = an if an <= math.pi else an - 2 * math.pi
        acc = acc @ Matrix.Rotation(an * (1 if row is JOINTS[0] else FIST[2]), 3, ax)
        FINGERS[j], before = acc.copy(), now

def square(a, b):
    a = a.normalized(); c = a.cross(b).normalized()
    return Matrix((a, c.cross(a), c)).transposed()


def hold(s):
    """Direction of the shaft (toward the thumb) and its place from the wrist, in the hand's own frame."""
    w = HEAD["bip01_l_hand"]; a, b = HEAD["bip01_l_finger1"] - w, HEAD["bip01_l_finger2"] - w
    t = (a - b).normalized(); f = a + b; f = (f - t * f.dot(t)).normalized(); n = f.cross(t)
    u, p = (t + f * SHAFT[0] + n * SHAFT[1]).normalized(), f * SHAFT[2] + n * SHAFT[3]
    return (u, p) if s == "l" else (MIRROR @ u, MIRROR @ p)



# ---- arms ----
nz = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
V3 = lambda v: np.array(v, float)
PHI, PSI = np.radians(np.arange(0, 360, 10)), np.radians(np.arange(-30, 101, 10))


def turn(k, a):
    """Rotations about the axes k (..., 3) by the angles a (...)."""
    k, a = np.broadcast_arrays(nz(V3(k)), V3(a)[..., None]); a = a[..., 0]
    K = np.zeros(a.shape + (3, 3)); x, y, z = k[..., 0], k[..., 1], k[..., 2]
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -z, y, z, -x, -y, x
    s, c = np.sin(a)[..., None, None], np.cos(a)[..., None, None]
    return np.eye(3) + s * K + (1 - c) * K @ K


def sqr(a, b):
    a, b = np.broadcast_arrays(a, b); a = nz(a); c = nz(np.cross(a, b))
    return np.stack((a, np.cross(c, a), c), -1)


ap = lambda m, v: (m @ v[..., None])[..., 0]
ARM = {}
for s_ in "lr":
    h = {k: V3(HEAD["bip01_%s_%s" % (s_, k)]) for k in ("clavicle", "upperarm", "forearm", "hand", "finger1", "finger2")}
    th = np.radians(np.arange(-45, 150, 1.0))
    a0, f0 = h["forearm"] - h["upperarm"], h["hand"] - h["forearm"]
    ang = np.arccos(np.clip(ap(turn(V3(HINGE[s_]), th), nz(f0)) @ nz(a0), -1, 1)); lo = ang.argmin()
    f1, f2 = h["finger1"] - h["hand"], h["finger2"] - h["hand"]
    t = nz(f1 - f2); fi = nz(f1 + f2); fi = nz(fi - t * (fi @ t)); n_ = np.cross(fi, t) * (1 if s_ == "l" else -1)      # fingers, palm side, thumb side
    gu, gp = (V3(v) for v in hold(s_))
    ARM[s_] = dict(cu=h["upperarm"] - h["clavicle"], a0=a0, f0=f0, th=th[lo:], ang=ang[lo:], axes=(fi, n_, t), gu=gu, gp=gp, side=1 if s_ == "r" else -1)


def reach(s, cl, qt, w, psi):
    """Arm to the wrist point w (..., 3), elbow turned by psi from "back and down" to the outside. Clavicle, upper arm, forearm rotations, elbow, miss."""
    A = ARM[s]
    out = ap(qt, A["cu"]); sh = cl + out; d = w - sh
    far = np.clip((np.linalg.norm(d, axis=-1) - 0.40) / 0.12, 0, 1)[..., None]
    o = nz(out); g = nz(o + nz(d) * 0.35 * far)
    ax = np.cross(o, g); an = np.arcsin(np.clip(np.linalg.norm(ax, axis=-1), 0, 1))
    qc = turn(ax + 1e-9, an) @ qt
    sh = cl + ap(qc, A["cu"]); v = w - sh
    l1, l2 = np.linalg.norm(A["a0"]), np.linalg.norm(A["f0"])
    L = np.linalg.norm(v, axis=-1); r = np.minimum(L, (l1 + l2) * 0.985); v = v / L[..., None]
    a = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    ref = ap(qt, V3((0, -1, -0.45)))
    e1 = nz(ref - v * (ref * v).sum(-1, keepdims=True)); e2 = np.cross(v, e1); e2 = e2 * np.where((e2 * ap(qt, V3((A["side"], 0, 0)))).sum(-1, keepdims=True) > 0, 1, -1)
    p = e1 * np.cos(psi)[..., None] + e2 * np.sin(psi)[..., None]
    el = sh + v * a[..., None] + p * np.sqrt(np.maximum(0, l1 * l1 - a * a))[..., None]; wr = sh + v * r[..., None]
    UA, FA = nz(el - sh), nz(wr - el)
    t = np.interp(np.arccos(np.clip((UA * FA).sum(-1), -1, 1)), A["ang"], A["th"])
    B = turn(V3(HINGE[s]), t)
    U = sqr(UA, FA) @ np.swapaxes(sqr(np.broadcast_to(A["a0"], UA.shape), ap(B, A["f0"])), -1, -2)
    return qc, U, U @ B, el, L - r, sh


def wrist(s, F, Q):
    """Degrees: whole bend, flexion (+ = toward the palm), sideways (+ = toward the thumb), turn of the forearm (0 palm down ... 90 thumb up ... 170 palm up)."""
    fi, pa, th = ARM[s]["axes"]; R = np.swapaxes(F, -1, -2) @ Q; fa = nz(ARM[s]["f0"])
    whole, fl, sd = (np.degrees(x) for x in (np.arccos(np.clip(ap(R, fi) @ fa, -1, 1)), np.arcsin(np.clip(ap(R, pa) @ fa, -1, 1)), np.arcsin(np.clip(ap(R, th) @ fa, -1, 1))))
    q = np.stack((R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]), -1) @ fa
    tw = np.degrees(2 * np.arctan2(q, 1 + np.trace(R, axis1=-2, axis2=-1))) * ARM[s]["side"]
    return whole, -fl, -sd, np.where(tw < -100, tw + 360, tw)


over = lambda x, lim, k: (np.maximum(0, x - lim) / k) ** 2


def tilt(s, slant):
    """Direction of the shaft in the hand, turned across the palm by so many degrees: a fist holds a stick a little diagonally."""
    A = ARM[s]; return ap(turn(A["axes"][1], np.radians(slant)), A["gu"])


def palm(s, S0, g, thumb, phi, slant=0):
    """Hand rotation and wrist point for a palm on the shaft; phi: from the earth side around the shaft to the shaft seen from the wrist."""
    tip, u, n = S0; A = ARM[s]
    Q = sqr(u * thumb, ap(turn(u, phi), n)) @ sqr(tilt(s, slant), A["gp"]).T
    return Q, tip + u * np.asarray(g)[..., None] - ap(Q, A["gp"])


def costs(s, body, S0, g, thumb, slant):
    """frames x PHI x PSI."""
    ex = lambda v, k: V3(v).reshape((len(v), 1, 1) + (3,) * k)
    cl, qt = ex([b[s] for b in body], 1), ex([b["q"] for b in body], 2)
    sh0 = tuple(ex([x[i] for x in S0], 1) for i in range(3))
    phi, psi = PHI[None, :, None], PSI[None, None, :]
    Q, w = palm(s, sh0, V3(g)[:, None, None], thumb, phi, slant)
    w = np.broadcast_to(w, (len(g), len(PHI), len(PSI), 3)); psi = np.broadcast_to(psi, w.shape[:3])
    qc, U, F, el, miss, sh = reach(s, cl, qt, w, psi)
    wh, fl, sd, tw = wrist(s, F, np.broadcast_to(Q, F.shape))
    e = ap(np.swapaxes(np.broadcast_to(qt, F.shape), -1, -2), el - sh); side = e[..., 0] * ARM[s]["side"]
    return (over(wh, 25, 8) + over(abs(sd), 8, 7) + over(abs(fl), 20, 8) + over(-tw, 0, 12) + over(tw, 150, 12) + ((tw - 70) / 90) ** 2
            + over(-side, 0.0, 0.03) + over(np.degrees(psi), 60, 12) + over(el[..., 2] - sh[..., 2], -0.12, 0.04) + ((np.degrees(psi) - 35) / 60) ** 2 * 0.4 + over(miss, 0, 0.004))


def path(C, step, first=None, last=None):
    """Cheapest way through the costs C (frames x states); step: states x states."""
    c = C[0] + (0 if first is None else np.where(np.arange(C.shape[1]) == first, 0, 1e6)); bk = []
    for x in C[1:]:
        m = c[:, None] + step; bk.append(m.argmin(0)); c = m.min(0) + x
    if last is not None: c = c + np.where(np.arange(C.shape[1]) == last, 0, 1e6)
    o = [int(c.argmin())]
    for k in bk[::-1]: o.append(int(k[o[-1]]))
    return o[::-1]


def soft(x, w=2.0):
    k = np.exp(-0.5 * (np.arange(-6, 7) / w) ** 2); k /= k.sum()
    return np.convolve(np.concatenate(([x[0]] * 6, x, [x[-1]] * 6)), k, "valid")


DPSI = np.degrees(PSI[:, None] - PSI[None]); DPHI = np.degrees(PHI[:, None] - PHI[None]); DPHI = (DPHI + 180) % 360 - 180
SPSI = (DPSI / 10) ** 2 * 1.5
SL = ((DPHI[:, None, :, None] / 10) ** 2 * 6 + (DPSI[None, :, None, :] / 10) ** 2 * 1.5).reshape(len(PHI) * len(PSI), -1)
SLANTS, SLANT = (-21, -14, -7, 0, 7, 14, 21), {("r", 1): -14, ("r", -1): 21}   # degrees the shaft lies diagonally in the fist: the best one per grip
FIXED = {1: 0, -1: 15}                 # right hand: thumb -> palm on the shaft (index of PHI), the same in all motions: the shovel is rigid on it.
#                                        Found by solve() on 2026-12-23 ({} searches again), kept: another palm changes pat and bowed head too


def phases(s, last, grips, loop):
    """Stretches of one grip: thumb, frames (of a loop: across its end)."""
    ch = [(a, b) for h_, a, b in grips if h_ == s]
    if not ch: return [(1, list(range(last + 1)))]
    if loop: return [(1, list(range(ch[1][1], last)) + list(range(0, ch[0][0] + 1))), (-1, list(range(ch[0][1], ch[1][0] + 1)))]
    return [(1, list(range(0, ch[0][0] + 1))), (-1, list(range(ch[0][1], ch[1][0] + 1))), (1, list(range(ch[1][1], last + 1)))]


START = {}


def solve(name, last, grips, loop, body, S0, low):
    """Both arms of all frames: clavicle, upper arm, forearm, hand rotations, how far the fingers are open."""
    out = {}
    for s in "rl":
        g = [TOP] * (last + 1) if s == "r" else low
        ph = phases(s, last, grips, loop); st = {}
        for i, (thumb, fr) in enumerate(ph):
            tried = {}
            for k in SLANTS if (s, thumb) not in SLANT else (SLANT[s, thumb],):
                C = costs(s, [body[f] for f in fr], [S0[f] for f in fr], [g[f] for f in fr], thumb, k); m = C.min(2)
                tried[k] = (float((m + m ** 2 / 40).sum(0).min()) if s == "r" else float(m.min(1).sum()), C)
            SLANT[s, thumb] = k = min(tried, key=lambda k: tried[k][0]); C = tried[k][1]
            if "plan" in sys.argv and s == "r":
                print("  cost by palm angle (columns) and frame"); print("      ", *("%4d" % x for x in np.degrees(PHI)))
                for f, row in list(zip(fr, C.min(2)))[::8]: print("   %3d" % f, *("%4d" % min(999, x) for x in row))
            begin = START.get(s) if i == 0 and not loop else None
            if s == "r":
                if thumb not in FIXED: FIXED[thumb] = int((C.min(2) + C.min(2) ** 2 / 40).sum(0).argmin())
                p = path(C[:, FIXED[thumb]], SPSI, begin and begin[1]); a = np.full(len(fr), np.degrees(PHI[FIXED[thumb]])); b = np.degrees(PSI[p])
            else:
                p = path(C.reshape(len(fr), -1), SL, begin and begin[0] * len(PSI) + begin[1])
                a = np.degrees(np.unwrap(PHI[[k // len(PSI) for k in p]])); b = np.degrees(PSI[[k % len(PSI) for k in p]])
            if loop and i == 0: START[s] = (FIXED[thumb] if s == "r" else p[fr.index(0)] // len(PSI), p[fr.index(0)] % len(PSI))
            a, b = soft(a), soft(b)
            if s == "l":                                   # the shovel hangs on this hand while the right one changes: its palm stays where it is
                for h_, x, y in grips:
                    if h_ != "r": continue
                    k = V3([min(smooth((fr.index(f) - (fr.index(x) - 17)) / 9), smooth((fr.index(y) + 14 - fr.index(f)) / 8)) if x in fr and y in fr else 0 for f in fr])
                    if k.any(): a = a + (a[fr.index(x):fr.index(y) + 1].mean() - a) * k
            for f, x, y in zip(fr, a, b): st[f] = (thumb, x, y)
            print("  slant %d" % SLANT[s, thumb], "  %s %s thumb %+d frames %d-%d palm %d..%d elbow %d..%d worst cost %.1f" % (name, s, thumb, fr[0], fr[-1], a.min(), a.max(), b.min(), b.max(), C.reshape(len(fr), -1).min(1).max()))
        if loop: st[last] = st[0]

        def fixed(f):
            thumb, a, b = st[f]
            Q, w = palm(s, S0[f], g[f], thumb, np.radians(a), SLANT[s, thumb])
            qc, U, F, el, miss, _ = reach(s, body[f][s], body[f]["q"], w, np.radians(b))
            return dict(qc=qc, U=U, F=F, Q=Q, w=w, psi=b, miss=float(miss), open=0.0)
        for f in st: out[s, f] = fixed(f)
        for h_, a, b in grips:
            if h_ != s: continue
            A, B = out[s, a], out[s, b]
            fr = lambda f: np.stack((S0[f][1], S0[f][2], np.cross(S0[f][1], S0[f][2])), -1)
            wa, wb = fr(a).T @ (A["w"] - S0[a][0]), fr(b).T @ (B["w"] - S0[b][0])
            ra, rb = (Matrix((X["F"].T @ X["Q"]).tolist()).to_quaternion() for X in (A, B))
            for f in range(a + 1, b):
                k = (f - a) / (b - a); e = smooth(k)
                w = wa + (wb - wa) * e
                off = w * (0, 1, 1); w = w + off / np.linalg.norm(off) * 0.05 * math.sin(math.pi * k)     # off the shaft, not through it
                w = S0[f][0] + fr(f) @ w; psi = A["psi"] + (B["psi"] - A["psi"]) * e
                qc, U, F, el, miss, _ = reach(s, body[f][s], body[f]["q"], w, np.radians(psi))
                out[s, f] = dict(qc=qc, U=U, F=F, Q=F @ np.array(ra.slerp(rb, e).to_matrix()), w=w, psi=psi, miss=float(miss), open=math.sin(math.pi * k) ** 0.7)
    return out


def close(s, q_h, opened):
    for row in JOINTS:
        for j in row:
            m = FINGERS[j].to_quaternion().slerp(Quaternion(), 0.75 * opened).to_matrix()
            set_world(j % s, q_h @ (m if s == "l" else MIRROR @ m @ MIRROR))


TRUNK = {}


def in_body(tip, u, low):
    """How deep (m) the shaft from the lower hand to its end lies in the trunk."""
    from mathutils.bvhtree import BVHTree
    skin = next(o for o in bpy.data.objects if o.type == "MESH" and "bip01_spine1" in o.vertex_groups)
    if not TRUNK:
        ids = {g.index for g in skin.vertex_groups if any(k in g.name for k in ("spine", "pelvis", "thigh", "neck"))}
        main = [max(v.groups, key=lambda g: g.weight).group in ids for v in skin.data.vertices]
        TRUNK["f"] = [tuple(q.vertices) for q in skin.data.polygons if all(main[i] for i in q.vertices)]
    e = skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
    tree = BVHTree.FromPolygons([e.matrix_world @ v.co for v in e.data.vertices], TRUNK["f"])
    deep = 0
    for k in range(12):
        c = tip + u * (low + k * (1.29 - low) / 11)
        at, normal, _, dist = tree.find_nearest(c)
        if (c - at).dot(normal) < 0 and all(tree.ray_cast(c, Vector(d))[0] for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))): deep = max(deep, dist)
    return deep



# ---- body ----
def back(lean, hyaw, yaw):
    """A straight back: the rest of the lean and of the turn is spread over the spine."""
    q = None
    for name, k in zip(("bip01_spine", "bip01_spine1", "bip01_spine2"), (0.33, 0.67, 1.0)):
        q = rz(hyaw + (yaw - hyaw) * k) @ rx(-lean * (HIP + (1 - HIP) * k))
        set_world(name, q)
    return q


def ground(p, yaw):
    """Ankle and rotation of a foot flat on the ground."""
    return Vector((p[0], p[1], HEAD["bip01_l_foot"].z)), rz(yaw)


def walk(a, b, k, high):
    (pa, qa), (pb, qb) = a, b
    p = pa.lerp(pb, smooth(k)); p.z += high * math.sin(math.pi * max(0, min(1, k)))
    return p, qa.to_quaternion().slerp(qb.to_quaternion(), smooth(k)).to_matrix()


def feet(name, f, tip, u, n):
    r, l = ground(RIGHT_FOOT, RIGHT_FOOT[2]), ground(NEAR, NEAR[2])
    if name == "cdr_dig_0" and f > STEP[0]:
        q = rz(38) @ rx(-10); side = u.cross(n); side *= 1 if side.x < 0 else -1
        on = tip + u * SHOULDER[0] + side * SHOULDER[1] - q @ SOLE
        wide = ground(WIDE, WIDE[2])
        if f <= STEP[2]: l = walk(l, (on, q), (f - STEP[0]) / (STEP[1] - STEP[0]), 0.10)
        elif f <= STEP[3]: l = walk((on, q), wide, (f - STEP[2]) / (STEP[3] - STEP[2]), 0.06)
        else: l = walk(wide, l, (f - STEP_BACK[0]) / (STEP_BACK[1] - STEP_BACK[0]), 0.05)
    if name == "cdr_mourn_0":                              # in the turned frame a planted foot turns the other way
        done = facing(name, f) - FACE
        for s, p0 in (("l", NEAR), ("r", RIGHT_FOOT)):
            a, b = MOURN_TURN[0 if s == "l" else 1]
            old = ground(tuple(rz(-done) @ Vector((p0[0], p0[1], 0)))[:2], p0[2] - done)
            new = ground(tuple(rz(MOURN_FACE - FACE - done) @ Vector((p0[0] * 0.85, 0.0, 0)))[:2], p0[2] + MOURN_FACE - FACE - done)
            w = walk(old, new, (f - a) / (b - a), 0.05)
            if s == "l": l = w
            else: r = w
    return {"l": l, "r": r}


def facing(name, f):
    return FACE + (MOURN_FACE - FACE) * smooth((f - MOURN_TURN[0][0]) / (MOURN_TURN[1][1] - MOURN_TURN[0][0])) if name == "cdr_mourn_0" else FACE


def shovel(f, keys):
    tip, h, e = (V3(curve(i, f, keys)) for i in (5, 6, 7))
    u = nz(h - tip); n = nz(e - u * (e @ u))
    return tip, u, turn(u, np.radians(float(curve(9, f, keys)))) @ n if len(keys[0]) > 9 else n


def lower(name, f, keys):
    """Hips, trunk, head, legs. Returns torso rotation and both clavicles."""
    hips, hyaw, lean, yaw = (curve(i, f, keys) for i in range(1, 5))
    last = keys[-1][0]
    hips = curve(1, (f + LEAD) % last if name == "cdr_dig_0" else min(f + LEAD, last), keys)
    hyaw, lean, yaw = float(hyaw), float(lean), float(yaw)
    q_hips = rz(hyaw) @ rx(-lean * HIP)
    mat = (q_hips @ REST["bip01_pelvis"]).to_4x4()
    mat.translation = HEAD["bip01_pelvis"] + Vector((hips[0], hips[1], -hips[2]))
    P["bip01_pelvis"].matrix = mat; bpy.context.view_layer.update()
    tip, u, n = (Vector(v) for v in shovel(f, keys))
    miss = max(leg_to(s, a, q_hips, q, 0.2 + (0.35 if s == "l" and a.z > 0.2 else 0.0)) for s, (a, q) in feet(name, f, tip, u, n).items())
    q = back(lean, hyaw, yaw)
    # the eyes follow the blade, a little ahead of it; a bowed head at the grave
    far = (f + 5) % last if name == "cdr_dig_0" else min(f + 5, last)
    look = Vector(shovel(far, keys)[0]) - P["bip01_neck"].head; look.z = min(look.z, -0.3)
    hy, hp = math.degrees(math.atan2(-look.x, look.y)), math.degrees(math.atan2(-look.z, math.hypot(look.x, look.y)))
    hy = yaw + max(-40, min(40, (hy - yaw) * 0.8)); hp = max(lean + 4, min(lean + 34, hp * 0.85))
    if name == "cdr_mourn_0":
        b = smooth((f - 30) / 26) * (1 - 0.5 * smooth((f - 108) / 12)); hp += (lean + 36 + 1.5 * math.sin(f / 11) - hp) * b; hy += (yaw - hy) * b
    set_world("bip01_neck", rz(yaw + (hy - yaw) * 0.45) @ rx(-(lean + (hp - lean) * 0.45)))
    set_world("bip01_head", rz(hy) @ rx(-hp))
    return dict(q=V3(q), l=V3(P["bip01_l_clavicle"].head), r=V3(P["bip01_r_clavicle"].head)), miss


ARMS, STATS = {}, {}


def poser(name, keys, grips):
    last = keys[-1][0]
    S0 = [shovel(f, keys) for f in range(last + 1)]; low = [float(curve(8, f, keys)) for f in range(last + 1)]

    def prepare():
        body = []
        for f in range(last + 1):
            for pb in P: pb.rotation_euler, pb.location = STAND[pb.name]
            bpy.context.view_layer.update(); body.append(lower(name, f, keys)[0])
        ARMS[name] = solve(name, last, grips, name == "cdr_dig_0", body, S0, low)

    def pose(f):
        if name not in ARMS: prepare()
        for pb in P: pb.rotation_euler, pb.location = STAND[pb.name]
        bpy.context.view_layer.update()
        _, miss = lower(name, f, keys)
        worst = miss
        for s in "rl":
            a = ARMS[name][s, f]
            for bone, k in (("clavicle", "qc"), ("upperarm", "U"), ("forearm", "F"), ("hand", "Q")): set_world("bip01_%s_%s" % (s, bone), Matrix(a[k].tolist()))
            close(s, Matrix(a["Q"].tolist()), a["open"])
            real = (P["bip01_%s_hand" % s].head - Vector(a["w"])).length; worst = max(worst, real)
            STATS.setdefault((name, s), []).append((f, *(float(x) for x in wrist(s, a["F"], a["Q"])), real))
        tip, u, n = S0[f]
        if f % 6 == 0:
            deep = in_body(Vector(tip), Vector(u), low[f] + 0.1)
            if deep > 0.02 or miss > 0.02: print("  %s %d shaft %.2f m in the body, legs miss %.3f" % (name, f, deep, miss))
        R = rz(facing(name, f)).to_4x4()
        P["bip01_pelvis"].matrix = R @ P["bip01_pelvis"].matrix; bpy.context.view_layer.update()
        R = np.array(R.to_3x3())
        held[name, f] = (R @ tip, R @ u, R @ n)
        return worst
    return pose


def offset(name, f, s):
    """Engine: position and rotation (degrees) of the shovel on the hand bone at this frame."""
    use(bpy.data.actions[name]); bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    m, t = shovel_matrix(name, f)
    pb = P["bip01_%s_hand" % s]; bm = BIND["bip01_%s_hand" % s][0]
    hand = S @ np.array(delta(pb.name)) @ S @ bm
    o, pos = hand.T @ m, hand.T @ (t - S @ np.array(pb.head))
    r = to_hpb(o); assert np.abs(hpb(*r) - o).max() < 1e-4
    return pos, np.degrees(r)


def shovel_matrix(name, f):
    """Engine axes: rotation (model y = shaft, z = earth side) and position of the tip."""
    tip, u, n = held[name, f]
    j, k = S @ u, S @ n
    return np.array((np.cross(j, k), j, k)).T, S @ tip


SETS = (("cdr_dig_0", DIG_KEYS, DIG_GRIPS), ("cdr_pat_0", PAT_KEYS, PAT_GRIPS), ("cdr_mourn_0", MOURN_KEYS, ()))
if "dig" in sys.argv: SETS = SETS[:1]                  # a quick look at the stroke alone
if "pat" in sys.argv: SETS = SETS[1:2]
if "reach" in sys.argv:                                # quick: how far the left hand is off the shaft while it carries the shovel (mm)
    for n, k, g in SETS:
        poser(n, k, g)(0)
        for h_, a_, b_ in g:
            if h_ == "r": print("REACH", n, a_, b_, " ".join("%d:%d" % (f, round(ARMS[n]["l", f]["miss"] * 1000)) for f in range(a_ - EARLY, b_ + 5)))
    sys.exit()
if "plan" in sys.argv:                                 # only the arms, as numbers
    for n, k, g in SETS:
        poser(n, k, g)(0)
        for s in "rl":
            for f in range(0, k[-1][0] + 1, 8):
                a = ARMS[n][s, f]; print("   %s %s %3d whole %3d flex %3d side %3d turn %3d elbow out %3d miss %.3f" % (n, s, f, *wrist(s, a["F"], a["Q"]), a["psi"], a["miss"]))
    sys.exit()
acts = [build(n, k, poser(n, k, g)) for n, k, g in SETS]
for (n, s), rows in STATS.items():
    r = np.array(rows)
    print("WRIST %s %s: whole max %d (frame %d), flexion %d..%d, sideways %d..%d, forearm turn %d..%d, miss %.3f" % (n, s, r[:, 1].max(), r[r[:, 1].argmax(), 0], r[:, 2].min(), r[:, 2].max(), r[:, 3].min(), r[:, 3].max(), r[:, 4].min(), r[:, 4].max(), r[:, 5].max()))
    if "table" in sys.argv:
        for x in rows[::6]: print("   %3d whole %3d flex %3d side %3d turn %3d miss %.3f" % x)
BIND = engine_bind()
for name, keys, grips in SETS:
    sw = [(0, "r")]
    for h, a, b in grips:
        if h == "r": sw += [(max(a - EARLY, 0), "l"), (b + 2, "r")]
    for (f0, s0), (f, s) in zip(sw, sw[1:]):
        (p0, r0), (p, r) = offset(name, f0, s0), offset(name, f, s0)
        print("JUMP %s %d ms: %.1f mm, %.2f degrees" % (name, round(f / 30 * 1000), np.linalg.norm(p - p0) * 1000, np.degrees(np.arccos(np.clip((np.trace(hpb(*np.radians(r0)).T @ hpb(*np.radians(r))) - 1) / 2, -1, 1)))))
    for f, s in sw:
        p, r = offset(name, f, s)
        print("SWAP %s %d ms bip01_%s_hand pos { %s } rot { %s }" % (name, round(f / 30 * 1000), s, ", ".join("%.4f" % x for x in p), ", ".join("%.2f" % x for x in r)))
        for g in range(max(f - 2, 0), min(f + 5, keys[-1][0]) + 1):       # both hands must hold still this long
            p2, r2 = offset(name, g, s); d = np.linalg.norm(p2 - p); w = np.degrees(np.arccos(np.clip((np.trace(hpb(*np.radians(r)).T @ hpb(*np.radians(r2))) - 1) / 2, -1, 1)))
            if d > 0.01 or w > 1.5: print("   not rigid at frame %d: %.3f m, %.1f degrees" % (g, d, w))
            o = "l" if s == "r" else "r"; a1, a2 = offset(name, f, o), offset(name, g, o)
            if f and np.linalg.norm(a1[0] - a2[0]) > 0.015: print("   the other hand moves at frame %d: %.3f m" % (g, np.linalg.norm(a1[0] - a2[0])))
if "pat" not in sys.argv: print("TIP height", [(f, round(float(held["cdr_dig_0", f][0][2]), 3)) for f in range(96, 180, 4)])
print("PATS", [round(f / 30 * 1000) for f in PATS]); print("STAB %d ms, THROW %d ms, lengths %s" % (STAB / 30 * 1000, THROW / 30 * 1000, [round((k[-1][0]) / 30 * 1000) for _, k, _ in SETS]))
def overlap(name, last, step=3):
    """How near (m, negative = inside) shovel, forearms and hands come to trunk, thighs and head: name -> [(frame, distance)]."""
    from mathutils.bvhtree import BVHTree
    skin = next(o for o in bpy.data.objects if o.type == "MESH" and "bip01_spine1" in o.vertex_groups)
    group = {g.index: g.name for g in skin.vertex_groups}
    main = [group[max(v.groups, key=lambda g: g.weight).group] for v in skin.data.vertices]
    soft_ = [any(k in m for k in ("spine", "pelvis", "thigh", "neck", "head")) for m in main]
    faces = [tuple(q.vertices) for q in skin.data.polygons if all(soft_[i] for i in q.vertices)]
    parts = {"%s %s" % (s, k): [i for i, m in enumerate(main) if m.startswith("bip01_%s_%s" % (s, k))][::3] for s in "rl" for k in ("hand", "finger", "forearm")}
    rod = np.array(cdr_ogf.submeshes(SHOVEL)[0]["pos"], float)[::4] * SCALE
    use(bpy.data.actions[name]); rows = {}
    for f in range(0, last + 1, step):
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        e = skin.evaluated_get(bpy.context.evaluated_depsgraph_get()); w = [e.matrix_world @ v.co for v in e.data.vertices]
        tree = BVHTree.FromPolygons(w, faces)
        m, t = shovel_matrix(name, f); pts = {"shovel": [Vector((S @ (m @ v + t)).tolist()) for v in rod]}
        for k, ids in parts.items(): pts[k] = [w[i] for i in ids]
        for k, cs in pts.items():
            d = 9
            for c in cs:
                at, n, _, dist = tree.find_nearest(c)
                if (c - at).dot(n) < 0 and dist < 0.25 and all(tree.ray_cast(c, Vector(v))[0] for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))): dist = -dist
                d = min(d, dist)
            rows.setdefault(k, []).append((f, d))
    for k, r in rows.items():
        inside = [f for f, d in r if d < 0]
        print("OVERLAP %s %-9s nearest %.3f m at frame %d; inside at %s" % (name, k, *min((d, f) for f, d in r), " ".join("%d:%.0f" % (f, -1000 * d) for f, d in r if d < 0) or "-"))
    return rows


if "overlap" in sys.argv:
    for name, keys, _ in SETS: overlap(name, keys[-1][0])
keep_only(acts)
if "export" in sys.argv: export(acts, OUT)

# ---- pictures ----
src = cdr_ogf.submeshes(SHOVEL)[0]
me = bpy.data.meshes.new("shovel"); me.from_pydata([tuple(v) for v in src["pos"].tolist()], [], src["tri"].tolist())
sho = bpy.data.objects.new("shovel", me); bpy.context.scene.collection.objects.link(sho); sho.color = (0.6, 0.3, 0.1, 1)
soil = None                                            # the earth on the blade (cdr_build_soil.py), as cdr_bury.script shows it: LOAD_MS .. THROW_MS
if os.path.exists(SOIL):
    q = cdr_ogf.submeshes(SOIL)[0]
    me = bpy.data.meshes.new("soil"); me.from_pydata([tuple(v) for v in q["pos"].tolist()], [], q["tri"].tolist())
    soil = bpy.data.objects.new("soil", me); scn_ = bpy.context.scene.collection; scn_.objects.link(soil); soil.color = (0.30, 0.2, 0.12, 1)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.4, 0.12)); body = bpy.context.active_object
body.scale = (1.8, 0.45, 0.24); body.color = (0.3, 0.4, 0.3, 1)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); bpy.context.active_object.color = (0.25, 0.22, 0.2, 1)
scn = bpy.context.scene
scn.render.engine = "BLENDER_WORKBENCH"
scn.display.shading.color_type = "OBJECT"; scn.display.shading.show_cavity = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"


def shot(name, f, where, look, scale, size):
    """where, look: digger's frame."""
    use(bpy.data.actions[name]); scn.frame_set(f)
    m, t = shovel_matrix(name, f)
    w = Matrix((S @ (m * SCALE)).tolist()).to_4x4(); w.translation = Vector((S @ t).tolist()); sho.matrix_world = w
    if soil: soil.matrix_world = w; soil.hide_render = not (name == "cdr_dig_0" and LOAD <= f < THROW)
    R = rz(FACE); a, b = R @ Vector(where), R @ Vector(look)
    cam.location = a; cam.rotation_euler = (a - b).to_track_quat("Z", "Y").to_euler(); cam.data.ortho_scale = scale
    scn.render.resolution_x, scn.render.resolution_y = size
    path_ = os.path.join(OUT, "_f%d.png" % os.getpid()); scn.render.filepath = path_
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path_, check_existing=False); r = np.array(img.pixels[:]).reshape(size[1], size[0], 4); bpy.data.images.remove(img)
    return r


def sheet(name, rows):
    a = np.concatenate([np.concatenate(r, 1) for r in rows[::-1]], 0)
    im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels = a.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(OUT, name + ".png"); im.file_format = "PNG"; im.save(); print("SHEET", im.filepath_raw)


FRONT, SIDE = ((-0.5, 5, 1.5), (-0.25, 0.2, 0.85)), ((-4.5, 1.5, 1.6), (-0.2, 0.2, 0.85))
if "movie" in sys.argv:                                # every second frame: front, side, hands (MO = the motion)
    which = os.environ.get("MO", "cdr_dig_0"); to = os.path.join(OUT, "movie_" + which); os.makedirs(to, exist_ok=True)
    for f in range(0, dict((n, k) for n, k, _ in SETS)[which][-1][0], 2):
        tip, u, n = held[which, f]; c = rz(-FACE) @ Vector(tip + u * 1.1)
        np.save(os.path.join(to, "%03d.npy" % f), (np.concatenate([shot(which, f, *FRONT, 2.2, (480, 540)), shot(which, f, *SIDE, 2.2, (480, 540)),
            shot(which, f, c + Vector((-0.6, 4, 0.7)), c, 0.95, (480, 540))], 1)[::-1, :, 2::-1] * 255).astype(np.uint8))
    print("MOVIE", to)
elif "nopics" not in sys.argv:
    fr = [int(x) for x in os.environ.get("FR", "0,18,38,58,72,87,98,106,116,124,134,145,157,170,178,190,200,213,224,232").split(",")]
    which = os.environ.get("MO", "cdr_dig_0")
    for k in range(0, len(fr), 5):
        part = fr[k:k + 5]
        rows = [[shot(which, f, *v, 2.3, (400, 420)) for f in part] for v in (FRONT, SIDE)]
        near = []
        for f in part:
            tip, u, n = held[which, f]; c = rz(-FACE) @ Vector(tip + u * 1.08)
            near.append(shot(which, f, c + Vector((-0.6, 4, 0.7)), c, 0.95, (400, 420)))
        sheet("%s_%d" % (which, k // 5), rows + [near])
