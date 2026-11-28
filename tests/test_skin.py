"""Dinosaur skin: more realistic surface, exactly the same shape."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import numpy as np
import toon
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
for nm, sp in (("theropod", toon.rex_spec()), ("sauropod", toon.sauro_spec())):
    toon.SKIN["on"] = False; a = np.asarray(toon._sprite(sp, 1.0, 0.7, facing=1)[0]).astype(int)
    toon.SKIN["on"] = True;  b = np.asarray(toon._sprite(sp, 1.0, 0.7, facing=1)[0]).astype(int)
    check(f"{nm}: the outline is exactly the same (alpha identical)", (a[..., 3] == b[..., 3]).all())
    m = a[..., 3] > 200
    check(f"{nm}: the hide is different (mean change {np.abs(a[..., :3] - b[..., :3])[m].mean():.1f})", np.abs(a[..., :3] - b[..., :3])[m].mean() > 5)
    ys = np.where(m.any(1))[0]; top, bot = ys[0], ys[-1]
    def fine(x):          # how much neighbouring pixels differ inside the body: scales make it larger
        mm = m[:, 1:] & m[:, :-1]
        return np.abs(np.diff(x[..., :3].mean(2), axis=1))[mm].mean()
    check(f"{nm}: it has fine texture now (neighbour difference {fine(a):.2f} -> {fine(b):.2f})", fine(b) > fine(a) + 0.15)
    check(f"{nm}: nothing outside the body was painted", (b[..., 3][~m & (a[..., 3] == 0)] == 0).all())
other = {"kind": "beast", "color": (90, 60, 40), "traits": set(), "scale": 1.0, "hybrid": False, "snout": 0.9, "eye": (240, 230, 200)}
toon.SKIN["on"] = False; c = np.asarray(toon._sprite(other, 1.0, 0.7)[0]); toon.SKIN["on"] = True; d = np.asarray(toon._sprite(other, 1.0, 0.7)[0])
check("other creatures are not touched", (c == d).all())
print("ALL SKIN CHECKS PASSED" if ok else "SOME SKIN CHECKS FAILED")
sys.exit(0 if ok else 1)
