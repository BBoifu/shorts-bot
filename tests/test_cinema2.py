"""Opening jolt, heavy footfalls and the speed ramp before an attack."""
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
for ti in (1.0, 1.6, 2.4):
    ys = [toon.warp_time(i / 30, ti) for i in range(int(ti * 30) + 30)]
    sp = [(b - a) * 30 for a, b in zip(ys, ys[1:])]
    check(f"ramp ti={ti}: time only moves forward, the impact lands exactly on time, slow part under 0.5x, fast part under 1.3x",
          all(b > a for a, b in zip(ys, ys[1:])) and abs(toon.warp_time(ti, ti) - ti) < 1e-6 and min(sp) < 0.5 and max(sp) < 1.3)
check("a scene too short to ramp is left alone", toon.warp_time(0.3, 0.8) == 0.3)
a = np.asarray(toon.hook_frame(0.1, (255, 170, 40))).astype(int)
toon.HOOK_GLITCH["on"] = False
b = np.asarray(toon.hook_frame(0.1, (255, 170, 40))).astype(int)
toon.HOOK_GLITCH["on"] = True
check("the first moment is torn and split (it differs from the plain frame)", np.abs(a - b).mean() > 3)
c = np.asarray(toon.hook_frame(0.9, (255, 170, 40))).astype(int)
toon.HOOK_GLITCH["on"] = False; d = np.asarray(toon.hook_frame(0.9, (255, 170, 40))).astype(int); toon.HOOK_GLITCH["on"] = True
check("after 0.4 s the eyes are shown cleanly", (c == d).all())
rex, bird = toon.rex_spec(), {"kind": "bird", "scale": 1.0}
check("a rex is heavy, a bird is not", toon.weight_of(rex) > 0.5 and toon.weight_of(bird) == 0)
st = toon.dino_steps(rex, 4.0)
check(f"it has footfalls ({st})", len(st) >= 3 and all(y > x for x, y in zip(st, st[1:])))
from PIL import Image, ImageDraw
im = Image.new("RGB", (400, 400), (20, 20, 20)); ImageDraw.Draw(im).rectangle((100, 100, 300, 300), fill=(200, 200, 200))
before = np.asarray(im).copy()
toon.weight_fx(im, ImageDraw.Draw(im, "RGBA"), st[0] + 0.03, st, lambda n: 200, 300, 1.0)
check("a footfall jolts the picture", np.abs(np.asarray(im).astype(int) - before.astype(int)).mean() > 0.5)
im2 = Image.new("RGB", (400, 400), (20, 20, 20)); b2 = np.asarray(im2).copy()
toon.weight_fx(im2, ImageDraw.Draw(im2, "RGBA"), st[0] - 0.5, st, lambda n: 200, 300, 1.0)
check("nothing happens between footfalls", (np.asarray(im2) == b2).all())
print("ALL CINEMA CHECKS PASSED" if ok else "SOME CINEMA CHECKS FAILED")
sys.exit(0 if ok else 1)
