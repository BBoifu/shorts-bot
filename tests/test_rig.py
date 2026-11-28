"""Skeleton legs: bones keep their length, planted feet do not skate, the knee bends, it can be switched off."""
import os, sys, pathlib, math
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import numpy as np
import toon
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
hx, hy, l1, l2 = 40, -335, 165, 175
g = hy + (l1 + l2) * 0.985
th, sh, st_y, st_x, lifts, knee_fwd = [], [], [], [], [], []
for i in range(120):
    c = i / 120
    k, f = toon._leg_pose(hx, hy, c * 2 * math.pi, l1, l2, 150, 49, ground=g)
    th.append(math.hypot(k[0] - hx, k[1] - hy)); sh.append(math.hypot(f[0] - k[0], f[1] - k[1]))
    if c < 0.6: st_y.append(f[1]); st_x.append(f[0])
    else: lifts.append(g - f[1])
    knee_fwd.append(k[0] - (hx + f[0]) / 2)
check(f"the thigh keeps its length (spread {max(th) - min(th):.3f})", max(th) - min(th) < 0.01)
check(f"the shin keeps its length (spread {max(sh) - min(sh):.3f})", max(sh) - min(sh) < 0.5)
check("while it stands on a foot, that foot stays on the ground", max(st_y) - min(st_y) < 0.5)
dxs = np.diff(st_x)
check("and slides back at an even speed (no skating)", dxs.max() < 0 and dxs.std() < 1e-6)
check(f"the swinging foot lifts off the ground (up to {max(lifts):.0f})", max(lifts) > 30)
check("the knee bends forward", np.mean(knee_fwd) > 0)
a = np.asarray(toon._sprite(toon.rex_spec(), 1.0, 1.0, facing=1, moving=True)[0])
toon.RIG["on"] = False
b = np.asarray(toon._sprite(toon.rex_spec(), 1.0, 1.0, facing=1, moving=True)[0])
toon.RIG["on"] = True
check("it can be switched off (the legs then differ)", np.abs(a.astype(int) - b.astype(int)).sum() > 0)
print("ALL RIG CHECKS PASSED" if ok else "SOME RIG CHECKS FAILED")
sys.exit(0 if ok else 1)
