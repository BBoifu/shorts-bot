"""Step 1 (dev): the kill is one continuous shot, the closing hold respects the walk cap, and repetition can be measured."""
import os, sys, pathlib, importlib.util
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("ms", HERE / "make_short.py"); ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)
import toon
from PIL import Image
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)

check("shot_runs counts a run of 3 and 2 walks", ms.shot_runs(["walk", "face", "face", "face", "walk"]) == (3, 2))
check("shot_runs on an empty list", ms.shot_runs([]) == (0, 0))
check("hold alternatives never repeat the shot before", ms.hold_alternatives("loom")[0] != "loom" and ms.hold_alternatives(None)[0] == "loom")
check("hold alternatives end on a face", ms.hold_alternatives("walk")[1] == "face")
check("hold alternatives are real scene functions", all(hasattr(toon, k + "_scene") for k in ms.hold_alternatives(None)))
check("walk cap is 2", ms.HOLD_WALK_CAP == 2)
im = Image.new("RGB", (216, 384), (10, 20, 30))
check("push-in: no change at k=0", toon._kill_push(im, 100, 200, 0.0) is None)
o = toon._kill_push(im, 900, 1500, 1.0)
check("push-in: same size, no crash at the corner", o is not None and o.size == im.size)
src = open(HERE / "toon.py").read()
check("kill cut-in rollback switch exists", "NIGHTREEL_KILL_CUT" in src)
sys.exit(0 if ok else 1)
