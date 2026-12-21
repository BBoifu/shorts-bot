"""Step 2 (dev): observers only with a reason; a veiled creature keeps its painted detail; framing is measured."""
import os, sys, pathlib, importlib.util
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("ms", HERE / "make_short.py"); ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)
import toon, numpy as np
from PIL import Image, ImageDraw
import cv2
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)

# --- observers: superseded by the stricter three-check rule; tested in tests/test_step3.py
# --- veil keeps detail
def detail(veil_env):
    if veil_env: os.environ["NIGHTREEL_FLAT_VEIL"] = "1"
    else: os.environ.pop("NIGHTREEL_FLAT_VEIL", None)
    sp = toon.pure_spec("wolf"); w = toon.World("a village at night", 3, {})
    im = w.frame(0.0, 0.5); bg = np.asarray(im.convert("L"), np.float32).copy(); d = ImageDraw.Draw(im, "RGBA")
    toon.draw_creature(d, dict(sp, veil=0.9), 540, toon.GROUND + 60, 0.5, 1, 0.9, {"t": 0.5, "moving": True})
    a = np.asarray(im.convert("L"), np.float32); m = np.abs(a - bg) > 6
    hp = a - cv2.GaussianBlur(a, (0, 0), 4)
    return float(a[m].mean()), float(hp[m].std())
m_flat, d_flat = detail(True); m_keep, d_keep = detail(False)
print("flat veil: mean %.1f detail %.2f | detail-keeping veil: mean %.1f detail %.2f" % (m_flat, d_flat, m_keep, d_keep))
check("veiled creature keeps clearly more detail than the flat veil", d_keep > d_flat * 1.4)
check("and stays about as dark (average level within 6 grey levels)", abs(m_keep - m_flat) < 6)
# --- framing report
tr = [(0.0, None)] + [(i / 30, toon._Box([0, 100, 400, 600])) for i in range(10)] + [(1.0, toon._Box([100, 100, 500, 600]))] * 10
rep = toon.framing_report(tr)
check("framing report: half the frames touch the left edge", abs(rep["left_frac"] - 10 / 20) < 1e-6 and rep["right_frac"] == 0)
check("framing report: empty track is safe", toon.framing_report([])["cut_frac"] == 0)
sys.exit(0 if ok else 1)
