"""Series look (colour identity), film grain and impact flash."""
import os, sys, pathlib, importlib.util, time
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import numpy as np
import toon
from PIL import Image
spec = importlib.util.spec_from_file_location("ms", HERE / "make_short.py"); ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)

base = Image.new("RGB", (toon.OW, toon.OH), (110, 120, 130))
res = {}
for name in toon.SERIES_LOOK:
    toon.LOOK["name"] = name
    o = toon.look_grade(base, 0, grain=False)
    res[name] = np.asarray(o, np.float32).mean((0, 1))
check("every series has its own look (no two give the same colour)", len({tuple(np.round(v).astype(int)) for v in res.values()}) == len(res))
check("folklore is cooler than prehistoric (more blue, less red)", res["folklore"][2] - res["folklore"][0] > res["prehistoric"][2] - res["prehistoric"][0] + 8)
def _sat(name):
    toon.LOOK["name"] = name
    return float(np.asarray(toon.look_grade(Image.new("RGB", (64, 64), (200, 90, 60)), 0, grain=False).convert("HSV"), np.float32)[..., 1].mean())
check("modern horror is the most washed-out look and hybrid the most vivid", _sat("modern") < min(_sat(n) for n in ("folklore", "prehistoric", "nature")) and _sat("hybrid") > max(_sat(n) for n in ("folklore", "modern", "nature")))
toon.LOOK["name"] = None
check("with no series chosen the picture is untouched", toon.look_grade(base, 0) is base)
toon.LOOK["name"] = "folklore"; toon.LOOK["on"] = False
check("the look can be switched off", toon.look_grade(base, 0) is base)
toon.LOOK["on"] = True
g0, g1 = np.asarray(toon.look_grade(base, 0), np.float32), np.asarray(toon.look_grade(base, 1), np.float32)
ng = np.asarray(toon.look_grade(base, 0, grain=False), np.float32)
check(f"grain is there (std {g0[..., 0].std():.1f}) but light", 1.0 < g0[..., 0].std() < 9.0)
check("grain does not change the average brightness", abs(g0.mean() - ng.mean()) < 1.0)
check("grain changes from frame to frame", np.abs(g0 - g1).mean() > 1.0)
small = Image.new("RGB", (300, 300), (110, 120, 130))
check("grain is skipped on a picture that is not the video size", np.asarray(toon.look_grade(small, 0), np.float32)[..., 0].std() < 0.5)
t0 = time.time()
for i in range(6): toon.look_grade(base, i)
per = (time.time() - t0) / 6
check(f"the look costs under 0.25 s a frame ({per:.3f} s)", per < 0.25)
# impact flash
toon.REACT.update(t=1.0, power=1.4, x=500.0)
fl = np.asarray(toon.impact_flash(base, 1.02), np.float32).mean(); no = np.asarray(toon.impact_flash(base, 1.5), np.float32).mean()
check("the picture flashes just after a hard impact", fl > no + 10 and abs(no - np.asarray(base, np.float32).mean()) < 0.5)
toon.REACT.update(t=1.0, power=0.3, x=500.0)
check("a small bump does not flash", abs(np.asarray(toon.impact_flash(base, 1.02), np.float32).mean() - np.asarray(base, np.float32).mean()) < 0.5)
toon.REACT.update(t=-99.0, power=0.0)
# wiring
check("series names map correctly", ms.look_name("hybrid") == "hybrid" and ms.look_name("folklore", "prehistoric") == "prehistoric" and ms.look_name("folklore", "modern", "sea") == "nature"
      and ms.look_name("folklore", "modern", "house") == "modern" and ms.look_name("folklore") == "folklore")
src = pathlib.Path(ms.__file__).read_text()
check("both builders set the look", src.count('LOOK["name"] = look_name(') == 2)
toon.LOOK["name"] = "prehistoric"; toon._SINK[0] = []
toon.RENDER_PLAN.update(total=10.0, hr_wall=0.0, hr_vid=0.0, lo_wall=0.0, lo_vid=0.0, fast_wall=0.0, fast_vid=0.0, done=0.0, mark=None)
w = toon.World("a misty Irish village at night", 3)
toon.village_scene("x.mp4", 0.4, w, None, None)
fr = toon._SINK[0]; toon._SINK[0] = None; toon.LOOK["name"] = None
check("a real scene is rendered with the look applied", len(fr) >= 10 and np.asarray(fr[3], np.float32).std() > 5)
print("ALL LOOK CHECKS PASSED" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
