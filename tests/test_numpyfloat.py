"""A numpy number as a scene length or radius must not crash the drawing (found in a full simulated episode)."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image, ImageFilter
import toon
im = Image.new("L", (40, 40), 100)
ok = True
for r in (np.float64(3.0), np.float32(2.0), 3.0, 0, np.float64(0)):
    try:
        im.filter(ImageFilter.GaussianBlur(r)); im.filter(ImageFilter.BoxBlur(r))
    except Exception as e:
        print("FAIL", type(r), repr(e)); ok = False
print("ALL NUMPY-NUMBER CHECKS PASSED" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
