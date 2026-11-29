"""AI scenes: prompt follows the sentence, bad images are rejected, failures fall back, a clip is produced, the service is dropped after repeated failures."""
import os, sys, io, pathlib, tempfile
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image
import aiscenes as A
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
def png(arr):
    b = io.BytesIO(); Image.fromarray(arr).save(b, "PNG"); return b.getvalue()
rnd = np.random.RandomState(1)
g = np.zeros((900, 500, 3), np.float32); g[..., 0] = np.linspace(20, 200, 900)[:, None]; g[..., 1] = np.linspace(200, 30, 500)[None, :]; g[300:600, 100:300, 2] = 220
good = png(g.astype(np.uint8))
flat = png(np.full((900, 500, 3), 128, np.uint8))
p = A.build_prompt("She saw an empty chair by the window.", "an old farmhouse", "a pale tall figure", "folklore", "omen")
check("prompt contains the sentence", "empty chair by the window" in p and "old farmhouse" in p)
d = tempfile.mkdtemp()
A.AI.update(on=True, max=10, used=0, fails=0)
check("flat image rejected, falls to next fetcher", A.paint_still("x", d + "/a.png", fetchers=[lambda q: (flat, "bad"), lambda q: (good, "ok")]) == d + "/a.png")
check("provider recorded", A.AI["provider"] == "ok")
A.AI.update(used=0, fails=0)
check("nothing works -> None", A.paint_still("x", d + "/b.png", fetchers=[lambda q: None, lambda q: (flat, "bad")]) is None and A.AI["fails"] == 1)
for _ in range(3):
    A.paint_still("x", d + "/c.png", fetchers=[lambda q: None])
check("service dropped after repeated failures", A.paint_still("x", d + "/c.png", fetchers=[lambda q: (good, "ok")]) is None)
A.AI.update(used=0, fails=0)
out = d + "/clip.mp4"
r = A.scene_clip("The door opened.", "house", "", "folklore", "stalk", out, 1.0, 2, cwd=d, fetchers=[lambda q: (good, "ok")])
check("clip is written", r and os.path.getsize(out) > 5000)
A.AI.update(used=0, fails=0)
check("failure -> False (drawn scene used)", A.scene_clip("x", "y", "", "folklore", "stalk", d + "/z.mp4", 1.0, 1, cwd=d, fetchers=[lambda q: None]) is False)
A.AI.update(on=False)
check("switch off -> False", A.scene_clip("x", "y", "", "folklore", "stalk", d + "/z.mp4", 1.0, 1, cwd=d, fetchers=[lambda q: (good, "ok")]) is False)
print("ALL AI SCENE CHECKS PASSED" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
