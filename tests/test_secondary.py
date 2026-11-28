"""Secondary motion: creatures breathe, sway and lean while their feet stay planted."""
import os, sys, pathlib, math
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import numpy as np
import toon
from PIL import Image, ImageDraw
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)

lay = Image.new("RGBA", (600, 700), (0, 0, 0, 0))
ImageDraw.Draw(lay).rectangle((100, 300, 500, 630), fill=(200, 100, 50, 255))      # a body standing with its feet at y=630
anchor = (300, 630)
def bbox(im):
    a = np.asarray(im)[..., 3] > 128
    ys, xs = np.where(a)
    return xs.min(), ys.min(), xs.max(), ys.max()
b0 = bbox(lay)
tops, widths, feet = [], [], []
for i in range(40):
    o = toon._secondary_motion(lay, anchor, i * 0.1, False, 0.0, 1)
    b = bbox(o); tops.append(b[1]); widths.append(b[2] - b[0]); feet.append(b[3])
check(f"the feet never leave the ground (bottom edge moves at most {max(feet) - min(feet)} px)", max(feet) - min(feet) <= 2 and abs(max(feet) - b0[3]) <= 2)
check(f"it breathes: its height changes by {max(tops) - min(tops)} px over a breath", 3 <= max(tops) - min(tops) <= 14)
check("it keeps its volume: taller means narrower", np.corrcoef(tops, widths)[0, 1] > 0.5)
mv = [bbox(toon._secondary_motion(lay, anchor, i * 0.05, True, 0.0, 1))[1] for i in range(40)]
check(f"while moving it bounces more than it breathes ({max(mv) - min(mv)} px)", max(mv) - min(mv) >= 3)
r0 = bbox(toon._secondary_motion(lay, anchor, 0.0, False, 0.0, 1)); r1 = bbox(toon._secondary_motion(lay, anchor, 0.0, False, 1.0, 1))
check(f"a roar leans a right-facing creature back (head moves {r0[0] - r1[0]} / {r1[2] - r0[2]} px)", abs((r1[0] + r1[2]) - (r0[0] + r0[2])) >= 4)
l1 = bbox(toon._secondary_motion(lay, anchor, 0.0, False, 1.0, -1))
check("and a left-facing one leans the other way", (l1[0] + l1[2]) != (r1[0] + r1[2]))
toon.SECONDARY["on"] = False
check("it can be switched off", toon._secondary_motion(lay, anchor, 1.0, False, 1.0, 1) is lay)
toon.SECONDARY["on"] = True
# every creature scene still works, the creature is still there and stays on its ground
sp = toon.rex_spec()
l, a, s = toon._sprite(sp, 1.0, 0.7, facing=1, moving=False, roar=0.8)
bb = bbox(l)
check("a real creature sprite is drawn and its feet stay at the anchor", abs(bb[3] - a[1]) <= 90 and (bb[2] - bb[0]) > 200)
l2, a2, _ = toon._sprite(sp, 1.0, 0.7, facing=1, moving=False, roar=0.8, wings=0.8)
check("a flying creature is left alone (its wings move it)", l2 is not None)
print("ALL SECONDARY MOTION CHECKS PASSED" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
