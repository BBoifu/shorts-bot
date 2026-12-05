import os, sys, tempfile, subprocess
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import make_short as m
import toon
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok = ok and bool(c)
st = m.PRE_TYPES["river"][1]
check("river story has the new order", st == ["rivdrone", "rivdrone", "rivside", "rivside", "rivgrab", "rivfight", "rivrip", "rivemerge", "rivemerge"])
check("one step text per scene", len(m.PRE_TYPES["river"][2]) == len(st))
S = [{"speaker": "narrator"} for _ in range(9)]
S.insert(3, {"speaker": "host"})
b = m.assign_pre_beats(len(S), "river", "", S)
check("a host line keeps the beat of the sentence before it", b[3] == b[2])
check("the narrator sentences follow the steps in order", [b[k] for k in range(10) if k != 3] == st)
check("the aerial flight can stop before the Spinosaurus appears", "no_spino" in toon.river_scene.__code__.co_varnames)
check("no billboard trees on the drone flight", toon.STANDING_TREES is False)
for beat in toon.SIDE_BEATS:
    a = np.asarray(toon.side_frame(beat, 0.1), np.int16); c = np.asarray(toon.side_frame(beat, 0.9), np.int16)
    check(f"{beat} draws and changes over time", a.shape == (1920, 1080, 3) and np.abs(a - c).mean() > 0.3)
import numpy as _np
_g = [toon.side_frame("rivrip", t) for t in (0.20, 0.285, 0.50)]
_m = [float(_np.asarray(f, _np.float32).mean()) for f in _g]
check("the tear has a white flash and the next frames come back dark", _m[1] > _m[0] + 40 and _m[2] < _m[1] - 40)
check("slow motion before the tear: the picture time moves slower between 0.20 and 0.36", (toon._TEAR_G[2] - toon._TEAR_G[1]) / (toon._TEAR_TAU[2] - toon._TEAR_TAU[1]) < 0.7 * (toon._TEAR_G[1] - toon._TEAR_G[0]) / (toon._TEAR_TAU[1] - toon._TEAR_TAU[0]))
td = tempfile.mkdtemp()
for beat in ("rivside", "rivemerge"):
    o = td + f"/{beat}.mp4"
    toon.river_scene(o, 1.0, None, None, phase=beat, a=0.0, b=0.5, cwd=td)
    check(f"{beat} renders a clip", os.path.getsize(o) > 5000)
print("ALL RIVER SIDE CHECKS PASSED" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
