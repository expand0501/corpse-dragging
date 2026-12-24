# see README.md: turn of each hand on the post and the elbows of cdr_cross_0. python 8_cross_arms.py <dir> [r turn, l turn] (cross.json from cdr_build_cross.py -- dump)
import json, os, sys, numpy as np
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "opt.py")).read())
D = json.load(open(S + "/cross.json"))
psis = np.radians(np.arange(-10, 131, 10))
for s in "rl":
    E = [e for e in D if e["s"] == s][::6]
    def cost(e, turn, psi, full=False):
        u, n, at, sh, sp = [np.array(e[k]) for k in ("u", "n", "at", "sh", "sp")]
        Q, gp = hand(s, "idle10", 1, np.radians(turn), u, n); w = at - Q @ gp
        U, F, el, miss = arm(s, sh, w, psi); b = bend(s, F, Q); tw = twist(s, F, Q)
        c = comfort(b, tw) + (max(0, b[0] - 40) / 12) ** 2 + (nn(q2(sp.T @ U), VU[s]) / 30) ** 2 + (max(miss, 0) / .02) ** 2
        return (round(c, 1), [round(float(x)) for x in b], round(float(tw)), round(float(miss), 3)) if full else c
    best = []
    for turn in ([int(sys.argv[2 if s == 'r' else 3])] if len(sys.argv) > 3 else range(-90, 91, 10)):
        T = np.array([[cost(e, turn, p) for p in psis] for e in E])
        # smooth elbow path: least cost with a price for each change
        acc, back = T[0].copy(), []
        for row in T[1:]:
            m = acc[None, :] + ((np.arange(len(psis))[:, None] - np.arange(len(psis))[None, :]) ** 2) * 0.5
            back.append(m.argmin(1)); acc = m.min(1) + row
        j = int(acc.argmin()); path = [j]
        for bk in reversed(back): path.append(int(bk[path[-1]]))
        best.append((acc.min() / len(E), turn, path[::-1]))
    best.sort(key=lambda x: x[0]); print(s, "TURN", [(round(b[0], 1), b[1]) for b in best[:5]])
    _, turn, path = best[0]
    print("  ELBOW", [(e["f"], int(round(np.degrees(psis[i])))) for e, i in zip(E, path)][::2])
    for e, i in zip(E, path): print("   ", e["f"], cost(e, turn, psis[i], True))
