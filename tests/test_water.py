"""The river setting has real water, and river words choose it."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import numpy as np
import toon, make_short as ms
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
def band(place):
    w = toon.World(place, 3)
    a = np.asarray(w.ground.convert("RGB")).astype(float)
    h = a.shape[0]
    return a[int(h * 0.15):int(h * 0.45)]
r, v = band("a misty river bank"), band("a village at night")
check("the river's band is clearly lighter and bluer than plain ground", r.mean() > v.mean() + 15 and r[..., 2].mean() > r[..., 0].mean() + 15)
check("the water band is smooth (no rocks and tufts drawn on it)", r.std(axis=1).mean() < 30)
sents = [{"text": t} for t in ("The ferry stopped in the bright.", "Flesh rose from the reeds.", "A man walked home.")]
st = ms.assign_settings(sents, ["walk", "stalk", "home"])
check(f"river words choose the river setting ({st})", st[1] == "river")
print("ALL WATER CHECKS PASSED" if ok else "SOME WATER CHECKS FAILED")
sys.exit(0 if ok else 1)
