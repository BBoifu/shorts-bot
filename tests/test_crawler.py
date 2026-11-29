"""A ceiling crawler must hang from a ceiling: its hands touch a surface, in the corridor and everywhere else."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import numpy as np
import toon
from PIL import Image
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
sp = dict(toon.animal_spec("wolf")); sp.update(kind="crawler", color=(60, 50, 58), eye=(255, 70, 50))
im = Image.new("RGB", (toon.W, toon.H), (120, 120, 140))
toon.reveal_creature(im, sp, 540, 1400, 0.7, 1.0, 1.0)
a = np.asarray(im).astype(int)
top = a[:300, 300:780]
check("a ceiling slab is drawn above a crawler in an ordinary scene (the top of the picture is dark, not open sky)", top.mean() < 60)
im2 = Image.new("RGB", (toon.W, toon.H), (120, 120, 140))
toon.reveal_creature(im2, sp, 540, 1400, 0.7, 1.0, 1.0, ceiling=False)
check("the slab can be switched off for scenes with a ceiling of their own", np.asarray(im2)[:300, 300:780].mean() > 100)
beast = dict(sp, kind="beast")
im3 = Image.new("RGB", (toon.W, toon.H), (120, 120, 140))
toon.reveal_creature(im3, beast, 540, 1400, 0.7, 1.0, 1.0)
check("other creatures get no ceiling", np.asarray(im3)[:300, 300:780].mean() > 100)
print("ALL CRAWLER CHECKS PASSED" if ok else "SOME CRAWLER CHECKS FAILED")
sys.exit(0 if ok else 1)
