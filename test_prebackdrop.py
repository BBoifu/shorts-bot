import os, sys, numpy as np
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image
import toon
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok = ok and bool(c)
check("the side-view backdrop is off by default", toon.SIDE_WORLD_PRE[0] is False)
im0 = Image.new("RGB", (1080, 1920), (0, 0, 0)); toon._panorama(im0, 1180, 0.5, 1, 1.0, 560, 500, 0.0)
toon.SIDE_WORLD_PRE[0] = True
for tint in ("ember", "night", "dusk"):
    toon.SIDE_PRE_TINT[0] = tint
    im = Image.new("RGB", (1080, 1920), (0, 0, 0)); toon._panorama(im, 1180, 0.5, 1, 1.0, 560, 500, 0.3)
    a = np.asarray(im, np.float32)
    check(f"{tint}: fills the whole frame", a[:1180].mean() > 20)
    check(f"{tint}: differs from the mountain backdrop", np.abs(a - np.asarray(im0, np.float32)).mean() > 5)
toon.SIDE_PRE_TINT[0] = "ember"
a1 = np.asarray(Image.new("RGB", (1080, 1920)), np.float32)
imA = Image.new("RGB", (1080, 1920)); toon._panorama(imA, 1180, 0.0, 1, 1.0, 560, 500, 0.0)
imB = Image.new("RGB", (1080, 1920)); toon._panorama(imB, 1180, 3.0, 1, 1.0, 560, 500, 0.0)
check("the forest slides with time", np.abs(np.asarray(imA, np.float32) - np.asarray(imB, np.float32)).mean() > 0.5)
toon.SIDE_WORLD_PRE[0] = False
im1 = Image.new("RGB", (1080, 1920), (0, 0, 0)); toon._panorama(im1, 1180, 0.5, 1, 1.0, 560, 500, 0.0)
check("switched off, the old mountains return unchanged", np.abs(np.asarray(im1, np.float32) - np.asarray(im0, np.float32)).mean() < 0.01)
import make_short as m
check("the story switch exists in the build", "SIDE_WORLD_PRE" in open(os.path.join(os.path.dirname(__file__), "..", "make_short.py")).read())
print("ALL BACKDROP CHECKS PASSED" if ok else "SOME CHECKS FAILED"); sys.exit(0 if ok else 1)
