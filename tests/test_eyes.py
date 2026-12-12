"""Creatures with no, one, two or many eyes: every scene that shows eyes shows exactly that many."""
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
check("layouts have the right number of eyes", [len(toon.eye_layout(n)) for n in range(7)] == [0, 1, 2, 3, 4, 5, 6])
check("the one eye is big and in the middle", toon.eye_layout(1)[0][0] == 0.0 and toon.eye_layout(1)[0][2] > 1.4)
check("count_of: design number wins (0, 1, 5)", [toon.eye_count_of({"eyes": n}) for n in (0, 1, 5)] == [0, 1, 5])
check("count_of: head design and the default", toon.eye_count_of({"g": {"head": {"eye_count": 1}}}) == 1 and toon.eye_count_of({}) == 2 and toon.eye_count_of({"eyes": "none"}) == 0)
from scipy import ndimage
def blobs(im):
    a = np.asarray(im.convert("RGB")).astype(int)
    bright = (a[..., 0] > 200) & (a[..., 1] > 120) & (a[..., 2] < 140)      # the amber eyes
    lab, n = ndimage.label(ndimage.binary_dilation(bright, iterations=6))
    return n
res = {n: blobs(toon.hook_frame(toon.HOOK_CALM + 1.0, (255, 170, 40), neyes=n)) for n in (1, 2, 3, 4)}
check(f"the opening hook shows 1, 2, 3 and 4 eyes ({res})", res == {1: 1, 2: 2, 3: 3, 4: 4})
none = np.asarray(toon.hook_frame(toon.HOOK_CALM + 1.0, (255, 170, 40), neyes=0)).astype(int)
check("an eyeless creature has no eye-shaped glow in the hook (it has a mouth of teeth instead)", blobs(toon.hook_frame(toon.HOOK_CALM + 1.0, (255, 170, 40), neyes=0)) <= 1 and none.max() > 150)
for n in (0, 1, 2, 5):
    im = Image.new("RGB", (toon.W, toon.H), (6, 4, 8)); d = toon.ImageDraw.Draw(im, "RGBA")
    toon._eye_pair(d, 540, 900, 1.2, 0.5, (255, 170, 40), 1.0, False, n=n)
    b = blobs(im)
    check(f"the dark close-up scene shows {n} eye(s) (found {b})", b == n or (n == 0 and b <= 1))
sp = dict(toon.KINDS and {})
def beast(n):
    s = {"kind": "beast", "name": "x", "color": (60, 40, 50), "eye": (255, 40, 30), "traits": set(), "scale": 1.0, "hybrid": True, "horror": True, "eyes": n, "snout": 0.9, "horn": None, "spine": "bone"}
    return np.asarray(toon._sprite(s, 1.0, 0.7, facing=1)[0]).astype(int)
a0, a1, a2, a5 = beast(0), beast(1), beast(2), beast(5)
check("a beast's face really changes with its number of eyes", np.abs(a0 - a1).sum() > 0 and np.abs(a1 - a2).sum() > 0 and np.abs(a2 - a5).sum() > 0)
print("ALL EYE CHECKS PASSED" if ok else "SOME EYE CHECKS FAILED")
sys.exit(0 if ok else 1)
