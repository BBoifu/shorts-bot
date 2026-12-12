"""Four-legged animals get fur (texture, shading) without changing their outline."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np, toon
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
sp = dict(toon.animal_spec("bison"))
toon.FUR["on"] = False
toon.REAL["on"] = True
a, _, _ = toon._sprite(sp, 1.0, 0.6, 1, True, 0.1)
toon.FUR["on"] = True
b, _, _ = toon._sprite(sp, 1.0, 0.6, 1, True, 0.1)
aa, ba = np.asarray(a.getchannel("A")), np.asarray(b.getchannel("A"))
toon.REAL["on"] = True

check("outline unchanged", (np.abs(aa.astype(int) - ba.astype(int)) < 3).all())
m = aa > 200
check("fur changes the colours", np.abs(np.asarray(a.convert("RGB")).astype(int)[m] - np.asarray(b.convert("RGB")).astype(int)[m]).mean() > 3)
dino = dict(toon.animal_spec("bison")); dino["kind"] = "bird"
check("fur is only for quad/beast", toon._fur_skin(a, dino) is a)
print("ALL FUR CHECKS PASSED" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
